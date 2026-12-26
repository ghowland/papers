// thread_orchestrator.zig (THO) - N-core batch job threadpool
//
// A fixed pool of runner threads, one per used core.  Work is a ThreadStagedChange (what to run, input refs + stamps, a result target, a
// droppability contract) grouped into a ThreadStagedChangeBatch (the ordering, priority, and modulus contract).  A batch runs whole on ONE runner, changes
// in array order, so Sequenced order is preserved by construction.
//
// The ProcessThread drives everything: fetchAllOutputs() in the window (the only arena flipper), dispatch(game_frame) after the window.  Runners execute
// through ONE injected function pointer (execute_change) - this module never imports MemDb or the Author runtime.
//
// Memory: each runner has a private work arena (reset per batch - the executor allocates there) and a blue/green output arena pair.  At park, the completed
// change and its payload COPY into the active output arena under the output lock - the one copy, the result merge.  fetchAllOutputs flips the pair and
// resets the newly-activated arena, so fetched slices reference the just-deactivated arena and stay valid until the next fetch, a full frame
// away.  Long jobs are safe: their work arena is private and never flipped.
//
// Runners sleep on the needs_render edge with workless backoff (floor to ceiling, reset on work); locks guard only pointer-level push/pop/flip, never computation.
//
// All structs here are ephemeral runtime state - never serialized, so they live in this module, not _shared/.

const std = @import("std");
const platform = @import("platform.zig");
const SpscRing = @import("code_gen/_shared/spsc_ring.zig").SpscRing;

const thread_context = @import("thread_context.zig");

const arena_manager = @import("arena_manager.zig");
const module_manager = @import("module_manager.zig");

const scene = @import("code_gen/_shared/scene.zig");

const Text = @import("code_gen/_shared/text.zig").Text;

const thread_pinning = @import("thread_pinning.zig");

const navigation_multi_floor = @import("navigation_multi_floor.zig");

const AuthorResult = @import("thread_author_program.zig").AuthorResult;
const StandingResultSide = @import("code_gen/_shared/silog_standing_order.zig").StandingResultSide;
const StandingQueryRequest = @import("thread_silog_query.zig").StandingQueryRequest;
const StagedFlowEnvelope = @import("silog_core.zig").StagedFlowEnvelope;

const Vec3Int = @import("code_gen/_shared/vec3int.zig").Vec3Int;

// Execute Thread Change Modules
const author_program_manager = @import("author_program_manager.zig");
const thread_author_program = @import("thread_author_program.zig");
const thread_silog_flow = @import("thread_silog_flow.zig");
const thread_silog_query = @import("thread_silog_query.zig");
const thread_level_layer_cache = @import("thread_level_layer_cache.zig");
const thread_actor_current_update = @import("thread_actor_current_update.zig");
const thread_content_tile_production = @import("thread_content_tile_production.zig");
const thread_multi_floor_nav = @import("thread_multi_floor_nav.zig");
const thread_level_layer_stamp = @import("thread_level_layer_stamp.zig");
const game_editor_core = @import("game/game_editor_core.zig");
const thread_system_execute = @import("thread_system_execute.zig");
const thread_tile_render = @import("thread_tile_render.zig");
const thread_update_pair_data = @import("thread_update_pair_data.zig");
const thread_update_entity = @import("thread_update_entity.zig");
const thread_nav_path = @import("thread_nav_path.zig");
const render_thread = @import("render_thread_vulkan.zig");
const spatial_log = @import("spatial_log.zig");
const scene_actor_log = @import("scene_actor_log.zig");

// Allocators
var gpa = std.heap.GeneralPurposeAllocator(.{}){};
var gpa_allocator = gpa.allocator();
const CountingAllocator = @import("mem_allocator.zig").CountingAllocator;
var countingAllocator: ?CountingAllocator = null;
pub var allocator: ?std.mem.Allocator = null;

const ThreadContext = @import("thread_context.zig").ThreadContext;
const ThreadContextTripleBuffer = @import("thread_context.zig").ThreadContextTripleBuffer;

// Thread Monitor
const ArenaHelper = @import("arena_helper.zig").ArenaHelper;
const thread_monitor = @import("thread_monitor.zig");
var monitor_handle = thread_monitor.ModuleHandle.init("thread_orch");
var monitor_arena: ?ArenaHelper = null;
var monitor_tc: ?*ThreadContext = null;

fn ensureMonitorArena() void {
    if (monitor_arena != null) return;
    monitor_arena = ArenaHelper.init(allocator.?);
    monitor_tc = ThreadContext.initAlloc(.Temp, -1, monitor_arena.?.allocator()) catch return;
}

fn monitorStart(function: []const u8, step: []const u8) void {
    if (allocator == null) return;
    ensureMonitorArena();
    if (monitor_tc) |tc| {
        thread_monitor.start(tc, &monitor_handle, function, step);
    }
}

fn monitorStop() void {
    thread_monitor.stop(&monitor_handle);
}
pub fn getModuleMemAllocated() usize {
    if (countingAllocator == null) return 0;
    return countingAllocator.?.bytes_allocated;
}

pub fn initModule() void {
    // Idempotent
    if (allocator != null) return;

    countingAllocator = CountingAllocator.init(gpa_allocator);
    allocator = countingAllocator.?.allocator();
    _ = arena_manager.register("thread_orchestrator");
    module_manager.registerModule(Text.init("thread_orchestrator"), true);
    platform.print("THREAD: initModule\n", .{});
}

// Constants

//NOTE: Was 512 because Clay runs forever and has Triple Buffer, but now I limit the batches the workers will send while still in flight
pub const BATCH_POOL_SIZE: i32 = 128; // Fixed pool: batch pointers must stay stable, never reallocated

// Bulk worker pool floor: always at least this many runners eligible for work, so there is baseline parallelism even on a quiet frame
pub const BULK_MIN: i32 = 2;

// Ramp state.  Bulk runners are runner index 1..cores_used-1 (index 0 is the render runner).  active_bulk_count of them are eligible to pull work; the rest sit idle until dispatch ramps the count up under load
var max_bulk_count: i32 = BULK_MIN;
pub var active_bulk_count: std.atomic.Value(i32) = .{ .raw = BULK_MIN };
pub const MAX_CHANGES_PER_BATCH: i32 = 64; // Fixed per-slot change buffer: breach crashes, raise the constant.  Waste for stability
pub const MAX_RUNNERS: i32 = 64; // Fixed fetch staging: waste for stability
pub const CORES_RESERVED: i32 = 4; //2; // Left for the ProcessThread and the OS
const INTAKE_RING_SIZE: usize = 256;

// Idle-runner pacing: runners sleep this long per check until needs_render says a frame has passed.  The flag read is before any lock, so idle runners generate no mutex traffic.  Recompile-controlled
pub var IDLE_SLEEP_NS: u64 = 1_000_000; // 1ms: the idle quantum FLOOR (fast pickup when busy)
pub var IDLE_SLEEP_MAX_NS: u64 = 4_000_000; // 4ms: workless backoff CEILING (idle runners decay to this)

// Classifications

// Where a completed change's result applies at the window merge.  The ProcessThread switches on this; this module never interprets payloads
pub const TargetKind = enum(i32) {
    None = -1,
    MemDbRecord = 0,
    TileChunk,
    HeatMap,
    DrawList,
    Export,
    TestPrint, // Stage 1 self-test: the payload prints to platform.print
    PairData, // in-place worker write: the window case is a no-op, nothing installs
    EntityData, // in-place worker write: window drains recorded envelopes, nothing else installs
    NavPathResult, // window applies the solved path into the actor's empty nav list
    MultiFloorNavResult, // window installs the multi-floor nav structures via navigation_multi_floor.installResult
    StandingQueryResult, // window installs the returned StandingResultSide into the pool slot's write side by slot index; no flip here, the requester flips A/B
    ResourceCacheResult, // window flips the blue/green resource cache buffers via thread_level_layer_cache.flipCaches()
    UIBatchResult, // window installs the UI frame output (blue-green swap) so the render thread draws the latest UI
    UnifiedDrawList, // window installs the unified draw list (double-buffer swap) so the render thread draws the correct Z-ordered sequence
    CommandRenderResult, // A/B/C swap done by the worker, no main-thread install needed
    TileRenderResult, // Triple-buffered tile render output, consumed by the Clay thread
};

// Batch ordering contract.  Governs WHEN results land, never WHAT they are
pub const OrderContract = enum(i32) {
    Independent = 0, // apply on completion, any order
    Sequenced, // apply in changes[] order (one runner guarantees it)
};

// Scheduling priority.  Primaries never defer or drop; secondaries degrade under load
pub const PriorityClass = enum(i32) {
    Primary = 0,
    Secondary,
};

// Lifecycle of one change
pub const ChangeState = enum(i32) {
    Queued = 0,
    Running,
    Parked, // completed, awaiting the window merge
    Merged, // applied (terminal; stage 2 sets this)
    Dropped, // ephemeral, over budget, no core (terminal)
    Requeued, // storage-bound, stale at merge; back through the deferred queue
};

// Scheduled-work timer patterns.  IntervalMs fires every N ms regardless of task duration; GapAfterFinishMs fires N ms after the last completion, giving space after the work instead of churning
pub const ScheduleMode = enum(i32) {
    None = -1,
    IntervalMs = 0,
    GapAfterFinishMs,
};

// How a change names its work
pub const WorkKind = enum(i32) {
    None = -1,
    Program = 0, // an Author program
    OpSet, // a Silo operation set
    RenderBuild, // a viewport draw-list build; target_ref = viewport index, the buffer is the output
    RenderBuild2D, // a viewport 2D draw-list build; target_ref = viewport index, the 2D buffer is the output
    PairData, // the N^2 actor pair build; target_ref = scene id, writes in place into scene.actor_pair_data (single writer)
    AuthorTick, // the Author manager tick: scan due slots, submit rect batches.  scene id in target_ref
    EntityUpdate, // one entity's full update on the worker, writes its own actor data live.  owner_actor_index = the actor
    NavPath, // one entity's nav solve on the worker.  Path applied to the actor's EMPTY nav list on the main thread.  owner_actor_index = the actor
    SilogFlow, // one silog flow config on the worker.  op_set_id = config id, program_id = game_id, owner_actor_index = actor.  Write intents drained on the main thread from the payload
    SilogStanding, // one standing query on the worker: read-only, no write intents.  target_ref = pool slot index, program_id = game_id.  Request messenger travels in payload; the worker returns a StandingResultSide in payload, installed into the slot's write side by silog_query_manager on the main thread
    LevelLayerCacheScan, // spatial resource cache rebuild: scans tile layers for resource conversion sets and groups, writes to the inactive blue/green buffer.  level_id and scene_id in the change, z = floor or -1 for all
    ActorCurrentUpdate, // single-writer stamp of ActorCurrent tile layer: clears all chunks, writes every actor's pos_tile as actor id (positive) and target_tile as intent (negative).  level_id and scene_id in the change
    ContentTileProduction, // iterates ContentItem tile layers, resolves frames, runs their resource_conversion_sets against ResourceGroup tile layers.  level_id and scene_id in the change
    MultiFloorNavBuild, // builds ladder registry, islands, stored paths, and closure on a worker.  level_id and scene_id in the change.  Result installed at fetch via installResult
    UIBuild, // walks captured Clay render commands on a worker, fills UI batch + text atlas.  Result installed at fetch via ui_frame swap
    ClayRender, // Clay layout + game rendering on a dedicated thread.  Produces UnifiedDrawList
    TileRender, // Flat tile render: walks all layers, fills per-viewport instance buffers with Z-sorted tiles
    CommandRender, // fills one command render slot's A/B/C write buffer independently
    LevelLayerStamp, // cascading rebuild of BuildingIdentity, BuildingContent/Over, and Navigation layers.  level_id and scene_id in the change
};

// The marker set for the dedicated render runner: any batch whose first change is one of these routes to render_runner_index and nowhere else
pub fn isRenderAll(kind: WorkKind) bool {
    return kind == .RenderBuild or kind == .RenderBuild2D;
}

// One nav-path result: the solved path for one actor, carried to the main thread.  Applied ONLY when the actor's nav list is empty (count == 0); a populated list is never touched.  The list is never recoded
pub const NavPathResult = struct {
    actor_index: i32 = -1,
    tile_count: i32 = 0,
    tiles: [MAX_NAV_TILES_THREAD]Vec2IntPacked = [_]Vec2IntPacked{.{}} ** MAX_NAV_TILES_THREAD,
};

// One envelope recorded on a worker, added to scene.resource_envelopes on the main thread at window time.  Full argument set - the thread defers the write, it does not change the data
pub const StagedEnvelopeRecord = struct {
    owner_index: i32 = -1,
    target_index: i32 = -1,
    conversion_set_id: i32 = -1,
    duration_turns: i32 = 0,
    scale: i64 = 1_000_000,
    is_forced: bool = false,
};

// Plain-int Vec2Int copy so the result struct stays a value type here
pub const Vec2IntPacked = struct { x: i32 = 0, y: i32 = 0 };

pub const MAX_NAV_TILES_THREAD: usize = 50;

pub const StagedTileChange = struct {
    z: i32 = 0,
    filter_type: i32 = 0,
    filter_value0: i32 = 0,
    filter_value1: i32 = 0,
    filter_value2: i32 = 0,
    tile_x: i32 = 0,
    tile_y: i32 = 0,
    value: i64 = 0,
    layer_index: i32 = -1,
};

// The work unit

pub const ThreadStagedChange = struct {
    id: i32 = -1,
    is_deleted: bool = true,

    // What to run
    work_kind: WorkKind = .None,
    program_id: i32 = -1,
    op_set_id: i32 = -1,

    // Author program addressing.  program_id alone does not say WHERE the work happens - the level, the story, the rect, and the scene context come with the change
    // N rects is N batches, never N rects inside one batch
    level_id: i32 = -1,
    scene_id: i32 = -1,

    // The ABSOLUTE story this batch runs at.  A GameSpec group declares a Z BAND, and the scheduler expands that band into one slot per Z, so ONE
    // AuthorProgram record runs at every story inside its band.  The program's AuthorLayerRef.z values are RELATIVE and resolve against this: 0 is this story, -1 is the one below, +1 is the one above.
    //
    // Also part of the slot identity at return time: two running slots of the same program on different stories are indistinguishable without it, and a
    // returning batch would decrement the wrong one's outstanding count
    z: i32 = -1,

    rect_min_x: i32 = 0,
    rect_min_y: i32 = 0,
    rect_max_x: i32 = 0,
    rect_max_y: i32 = 0,

    // Dispatch stamps: workers read time and loop identity from HERE only, never the live clock, so a batch is deterministic on every peer regardless of when the runner executes it
    dispatched_time_fixed: i64 = 0, // scene.game_time_fixed at submit (Fixed us)
    delta_time_fixed: i64 = 0, // scene.delta_time_fixed at submit (Fixed us)
    loop_count: i32 = -1, // domain loop count at submit
    loop_reset_count: i32 = -1, // domain loop reset count at submit

    // Author addressing back to the scheduler
    schedule_slot_index: i32 = -1,
    pass_id: i32 = -1,
    rect_index: i32 = -1,
    rect_count: i32 = 0,

    // The acting actor for envelope-launched programs.  -1 on the scheduler-sweep path (no envelope, no actor).  Set from envelope.owner_entity_id at launch.
    // Field ops read resource values on this actor and edit its instance values
    owner_actor_index: i32 = -1,

    // Typed result pointers.  The executor allocates on work_alloc; park() copies the struct into the active output arena and repoints, so it survives to the next fetch.  Null = nothing to carry for that type
    author_result: ?*AuthorResult = null,
    standing_result: ?*StandingResultSide = null,
    standing_request: ?*StandingQueryRequest = null,

    // Multi-floor nav build result
    multi_floor_nav_result: ?*navigation_multi_floor.MultiFloorNavResult = null,

    // Content construction commit: the worker stages the tile position here, the main thread calls building_manager.commitPlannedItem at window time
    staged_content_commit: Vec3Int = Vec3Int.unset(),

    // SilogFlow result: staged envelopes
    staged_flow_envelopes: []StagedFlowEnvelope = &.{},

    // Staged tile changes: worker records tile writes here, main thread applies via level_layer_cache.setTileZ
    staged_tile_changes: []StagedTileChange = &.{},

    // Staged goal targets: worker builds the full new list, main thread replaces scene.goal_targets via scene_data.replaceGoalTargets
    staged_goal_targets: []scene.GoalTarget = &.{},
    staged_goal_target_count: i32 = 0,

    // Command render slot index for WorkKind.CommandRender
    command_render_slot_index: i32 = -1,

    // When true, the main thread clears all ActorCurrent layer chunks before applying staged_tile_changes
    clear_actor_current_before_apply: bool = false,

    // NavPath result: the solved path.  tile_count == 0 means no path this loop
    nav_result: NavPathResult = .{},

    // Envelopes recorded on the worker, added to scene.resource_envelopes at window time
    staged_envelopes: []StagedEnvelopeRecord = &.{},

    // Output target.  Results land in the buffer target_ref names (viewport draw buffers, the pair table) - no payload travels through this struct
    target_kind: TargetKind = .None,
    target_ref: i32 = -1,
    result_ready: bool = false,

    // Contract
    is_storage_bound: bool = false, // true = never dropped, only deferred/requeued
    frame_budget: i32 = -1, // ephemeral drop threshold in frames (-1 = never age-drop)
    dispatched_frame: i32 = -1,

    state: ChangeState = .Queued,
};

// The batch

pub const ThreadStagedChangeBatch = struct {
    id: i32 = -1,
    is_deleted: bool = true,

    // Fixed per-slot buffer: allocated with the pool, never freed, never grown. changes slices into it.  A count over MAX_CHANGES_PER_BATCH crashes at createBatch - raise the constant
    changes_buffer: [MAX_CHANGES_PER_BATCH]ThreadStagedChange = [_]ThreadStagedChange{.{}} ** MAX_CHANGES_PER_BATCH,
    changes: []ThreadStagedChange = &.{}, // 1..N, a view into changes_buffer

    // Scheduled work: a batch with schedule_mode != .None is persistent - it lives in scheduled_batches, never enters the three queues, never drops, never frees its slot
    // One in flight per scheduled batch, always
    schedule_mode: ScheduleMode = .None,
    schedule_ms: i64 = 0,
    last_started_ms: i64 = 0, // written by the dispatch scan under queue_lock
    last_finished_ms: i64 = 0, // written by the runner at completion, unlocked - single writer, torn read costs one missed tick
    schedule_running: bool = false,

    // Adaptive timing: target_cadence_ms > 0 means the scheduler computes the gap as (target_cadence_ms - last_execution_duration_ms) so the batch fires at the target period regardless of work duration
    // 0 = use schedule_ms as-is
    target_cadence_ms: i64 = 0,
    last_execution_duration_ms: i64 = 0,
    execution_start_ms: i64 = 0,

    order_contract: OrderContract = .Independent,
    same_frame: bool = false, // declared, inert in v1
    priority_class: PriorityClass = .Secondary,
    modulus: i32 = 1, // eligible every Nth frame
    modulus_phase: i32 = 0,

    assigned_runner: i32 = -1,
    dispatched_frame: i32 = -1,
    submitted_frame: i32 = -1, // age base for the budget drop

    pub fn lenIsOne(self: *const ThreadStagedChangeBatch) bool {
        return self.changes.len == 1;
    }
};

// The runner

pub const ThreadRunner = struct {
    index: i32 = -1,
    thread: std.Thread = undefined,

    // Triple-buffered thread contexts. The runner writes into the write context, publishes after each batch. The main thread consumes and reads from the read context. No mutex required.
    context_triple: ThreadContextTripleBuffer = undefined,

    // Intake: dispatch pushes (producer), the runner pops (consumer).  Lock-free SPSC ring, no mutex
    intake_ring: SpscRing(*ThreadStagedChangeBatch, INTAKE_RING_SIZE) = SpscRing(*ThreadStagedChangeBatch, INTAKE_RING_SIZE).init(),
    running: std.atomic.Value(bool) = .{ .raw = true },
    is_busy: std.atomic.Value(bool) = .{ .raw = false },

    // Diagnostics: runner-writes, approximate reads without lock
    batches_run: i64 = 0,
    changes_run: i64 = 0,
};

// The executor injection - the module's ONE outward dependency

// Module state

pub var runners: []ThreadRunner = &.{};
pub var cores_used: i32 = 0;

// The dedicated render runner: assigned by systemInit (runner 0), never changes for the entire run.  Render batches go only to it; it takes no
// other work.  needs_render is ITS wake flag alone - no other runner reads or writes it
pub var render_runner_index: i32 = -1;

pub var batch_pool: []ThreadStagedChangeBatch = &.{}; // fixed size: stable pointers
pub var queue_primary: std.array_list.Managed(*ThreadStagedChangeBatch) = undefined;
pub var queue_secondary: std.array_list.Managed(*ThreadStagedChangeBatch) = undefined;
pub var queue_deferred: std.array_list.Managed(*ThreadStagedChangeBatch) = undefined;

// Scheduled batches: persistent residents, scanned by dispatch on the ms clock.  Never queued, never dropped, never modulus-gated
pub var scheduled_batches: std.array_list.Managed(*ThreadStagedChangeBatch) = undefined;
pub var queue_lock: std.Thread.Mutex = .{};

var next_change_id: i32 = 0;
var next_batch_id: i32 = 0;

pub var drop_counter_len1: i64 = 0;
pub var drop_counter_lenN: i64 = 0;
pub var dispatched_this_frame: i32 = 0;
pub var fetched_last_frame: i32 = 0;

// Fetch staging: fixed, reused every fetch.  Inner slices reference the runners' just-deactivated output arenas
var fetch_slices: [MAX_RUNNERS][]ThreadStagedChange = undefined;

pub const FetchResult = struct {
    per_runner: [][]ThreadStagedChange = &.{},
    total_changes: i32 = 0,
};

// Lifecycle

pub fn systemInit() !void {
    // Query real physical-core topology and pin the MAIN thread to physical core 0's primary (raylib + Windows interrupts live there by design)
    thread_pinning.init();
    thread_pinning.pinMain();

    // Runner threads: one render runner (index 0, pinned to the next true physical core) plus a BULK pool the OS schedules unpinned.  We spawn the
    // full possible set up front - they sleep on backoff at ~zero cost - and gate how many are eligible for work via active_bulk_count, which dispatch
    // ramps with load.  Cap = one render core + (physical_cores - 2) bulk, leaving physical core 0 for main and one true core free for the OS.  Floor 2 bulk runners so there is always parallelism.
    const phys = thread_pinning.physicalCoreCount();
    var bulk_cap: i32 = phys - 2; // minus core 0 (main) and one core for the OS
    if (bulk_cap < BULK_MIN) bulk_cap = BULK_MIN;
    if (bulk_cap > MAX_RUNNERS - 1) bulk_cap = MAX_RUNNERS - 1;

    cores_used = 1 + bulk_cap; // render runner + bulk pool
    if (cores_used < 1) cores_used = 1;
    if (cores_used > MAX_RUNNERS) cores_used = MAX_RUNNERS;

    max_bulk_count = bulk_cap;
    active_bulk_count.store(BULK_MIN, .seq_cst); // start at the floor, ramp up

    // Fixed batch pool: every slot deleted, claimed by createBatch
    batch_pool = try allocator.?.alloc(ThreadStagedChangeBatch, @intCast(BATCH_POOL_SIZE));
    for (batch_pool) |*slot| {
        slot.* = ThreadStagedChangeBatch{};
    }

    queue_primary = std.array_list.Managed(*ThreadStagedChangeBatch).init(allocator.?);
    queue_secondary = std.array_list.Managed(*ThreadStagedChangeBatch).init(allocator.?);
    queue_deferred = std.array_list.Managed(*ThreadStagedChangeBatch).init(allocator.?);
    scheduled_batches = std.array_list.Managed(*ThreadStagedChangeBatch).init(allocator.?);

    // Fixed runner slice: threads hold pointers into it, never resized
    runners = try allocator.?.alloc(ThreadRunner, @intCast(cores_used));
    for (runners, 0..) |*runner, index| {
        runner.* = ThreadRunner{};
        runner.index = @intCast(index);
        runner.context_triple = try ThreadContextTripleBuffer.init(.SystemExecutor, @intCast(index));
        runner.intake_ring = SpscRing(*ThreadStagedChangeBatch, INTAKE_RING_SIZE).init();
        runner.running.store(true, .seq_cst);
        runner.is_busy.store(false, .seq_cst);
    }

    // Spawn after every slot is fully initialized
    for (runners) |*runner| {
        runner.thread = try std.Thread.spawn(.{}, runnerMain, .{runner});
    }

    // Runner 0 is the render thread for the entire run
    render_runner_index = 0;

    platform.print("THREAD: systemInit: cores detected {} using {}  idle sleep ns {}  render runner {}\n", .{ phys, cores_used, IDLE_SLEEP_NS, render_runner_index });
}

pub fn systemDeinit() void {
    // Wake sleepers: they re-check running within one sleep quantum regardless, and a raised edge lets a flag-waiting runner exit immediately
    needs_render = true;
    for (runners) |*runner| {
        runner.running.store(false, .seq_cst);
    }

    for (runners) |*runner| {
        runner.thread.join();
    }
    for (runners) |*runner| {
        runner.context_triple.deinit();
    }
    if (runners.len > 0) allocator.?.free(runners);
    runners = &.{};

    if (batch_pool.len > 0) allocator.?.free(batch_pool);
    batch_pool = &.{};

    queue_primary.deinit();
    queue_secondary.deinit();
    queue_deferred.deinit();
    scheduled_batches.deinit();

    platform.print("THREAD: systemDeinit\n", .{});
}

// Submitting work

// The render runner's wake flag.  Root sets true once per frame; ONLY the render runner reads it and sets it false when it takes its render batch.
// One writer-side raiser, one reader, no sharing.  All other runners wake on their own intake length
pub var needs_render: bool = true;

// Claim a deleted pool slot, deep-copy the changes into it, assign ids.  Crashes when the pool is exhausted - fail fast, raise BATCH_POOL_SIZE
pub fn createBatch(changes: []const ThreadStagedChange, order: OrderContract, priority: PriorityClass, modulus: i32, phase: i32) *ThreadStagedChangeBatch {
    defer monitorStop();
    monitorStart("createBatch", "entry");
    // Locked: the ProcessThread and the Author manager runner both call this now, so the slot scan and the id assignment must be atomic or two threads claim the same slot / the same id
    queue_lock.lock();
    defer queue_lock.unlock();

    var slot: ?*ThreadStagedChangeBatch = null;
    for (batch_pool) |*candidate| {
        if (candidate.is_deleted) {
            slot = candidate;
            break;
        }
    }

    if (slot == null) {
        platform.print("THREAD: createBatch: batch pool exhausted ({})\n", .{BATCH_POOL_SIZE});
        std.process.exit(1);
    }
    const batch = slot.?;

    // Fixed buffer: a count over the cap crashes - fail fast, raise the constant
    if (changes.len > MAX_CHANGES_PER_BATCH) {
        platform.print("THREAD: createBatch: {} changes exceeds MAX_CHANGES_PER_BATCH ({})\n", .{ changes.len, MAX_CHANGES_PER_BATCH });
        std.process.exit(1);
    }

    batch.* = ThreadStagedChangeBatch{};
    batch.is_deleted = false;
    batch.id = next_batch_id;
    next_batch_id += 1;
    batch.order_contract = order;
    batch.priority_class = priority;
    batch.modulus = if (modulus < 1) 1 else modulus;
    batch.modulus_phase = phase;

    // Value-copy into the slot's fixed buffer.  No alloc, no free, ever
    for (changes, 0..) |change, index| {
        batch.changes_buffer[index] = change;
        batch.changes_buffer[index].id = next_change_id;
        next_change_id += 1;
        batch.changes_buffer[index].is_deleted = false;
        batch.changes_buffer[index].state = .Queued;
        batch.changes_buffer[index].result_ready = false;
    }
    batch.changes = batch.changes_buffer[0..changes.len];

    return batch;
}

pub fn submitBatch(batch: *ThreadStagedChangeBatch, game_frame: i32) void {
    defer monitorStop();
    monitorStart("submitBatch", "entry");
    batch.submitted_frame = game_frame;
    queue_lock.lock();
    defer queue_lock.unlock();

    switch (batch.priority_class) {
        .Primary => queue_primary.append(batch) catch {},
        .Secondary => queue_secondary.append(batch) catch {},
    }
}

// Move a created batch onto the ms schedule.  It becomes a persistent resident: never queued, never dropped, slot never freed.  last_started_ms
// seeds to now so an IntervalMs batch first fires one full interval from registration
pub fn scheduleBatch(batch: *ThreadStagedChangeBatch, mode: ScheduleMode, ms: i64) void {
    defer monitorStop();
    monitorStart("scheduleBatch", "entry");
    batch.schedule_mode = mode;
    batch.schedule_ms = ms;
    const now = std.time.milliTimestamp();
    batch.last_started_ms = now;
    batch.last_finished_ms = now;
    batch.schedule_running = false;

    queue_lock.lock();
    defer queue_lock.unlock();
    scheduled_batches.append(batch) catch {
        platform.print("THREAD: scheduleBatch: list append failed\n", .{});
        std.process.exit(1);
    };
}

// Schedule a batch with adaptive timing. The scheduler measures execution duration and adjusts the gap so the batch fires at the target cadence
// regardless of how long the work takes. Falls back to target_cadence_ms as schedule_ms until a measurement exists.
pub fn scheduleAdaptiveBatch(batch: *ThreadStagedChangeBatch, target_cadence_ms: i64) void {
    batch.target_cadence_ms = target_cadence_ms;
    scheduleBatch(batch, .GapAfterFinishMs, target_cadence_ms);
}

// Remove a scheduled batch and return its slot to the pool.  No free - the fixed buffer is part of the slot.  Callers must not unschedule a batch
// whose schedule_running is true (an in-flight walk would read a reclaimed slot); gate on schedule_running and defer
pub fn unscheduleBatch(batch: *ThreadStagedChangeBatch) void {
    queue_lock.lock();
    defer queue_lock.unlock();

    for (scheduled_batches.items, 0..) |candidate, index| {
        if (candidate != batch) continue;
        _ = scheduled_batches.orderedRemove(index);
        break;
    }
    batch.schedule_mode = .None;
    batch.is_deleted = true;
}

// Storage-bound work found stale at merge re-enters ahead of new secondaries
pub fn requeueStale(batch: *ThreadStagedChangeBatch, game_frame: i32) void {
    for (batch.changes) |*change| {
        change.state = .Requeued;
        change.result_ready = false;
    }
    batch.assigned_runner = -1;
    batch.submitted_frame = game_frame;

    queue_lock.lock();
    defer queue_lock.unlock();
    queue_deferred.append(batch) catch {};
}

// Dispatch: the ProcessThread calls after its window

var dispatch_trace_counter: i32 = 0;

pub fn dispatch(game_frame: i32) void {
    // Reset the module-level monitor arena each frame so ephemeral text keys from monitorStart do not accumulate.
    if (monitor_arena != null) {
        monitor_arena.?.reset();
        if (monitor_tc) |tc| {
            tc.change_output.* = std.array_list.Managed(ThreadStagedChange).init(tc.alloc);
            tc.trace_count = 0;
        }
    }

    dispatched_this_frame = 0;
    var dropped_this_frame: i32 = 0;

    queue_lock.lock();
    defer queue_lock.unlock();

    dispatch_trace_counter +%= 1;
    if (@mod(dispatch_trace_counter, 120) == 0) {
        // platform.print("TRACE thread.dispatch: call {}  frame {}  queues d {} p {} s {}\n", .{ dispatch_trace_counter, game_frame, queue_deferred.items.len, queue_primary.items.len, queue_secondary.items.len });
    }

    // Load-driven ramp: if any bulk work is still queued after last frame's dispatch, raise the eligible bulk count by one (up to the cap); if the
    // queues drained, lower it by one (down to the floor).  The OS schedules the newly-eligible runner onto a free true core using live load info
    {
        const pending = queue_primary.items.len + queue_secondary.items.len + queue_deferred.items.len;
        var active = active_bulk_count.load(.seq_cst);
        if (pending > 0 and active < max_bulk_count) {
            active += 1;
        } else if (pending == 0 and active > BULK_MIN) {
            active -= 1;
        }
        active_bulk_count.store(active, .seq_cst);
    }

    // 1. Deferred first: requeued storage-bound work goes ahead of new secondaries
    dispatchQueue(&queue_deferred, game_frame, false, &dropped_this_frame);

    // 2. Primary: every frame, never modulus-gated, never dropped
    dispatchQueue(&queue_primary, game_frame, false, &dropped_this_frame);

    // 3. Secondary: modulus-gated; over-budget ephemerals drop when no core takes them
    dispatchQueue(&queue_secondary, game_frame, true, &dropped_this_frame);

    // 4. Scheduled scan: the ms clock.  Pointer-level and integer compares only - this runs under queue_lock.  A tick with no free runner or a
    // still-running batch is skipped, never stacked; the next dispatch retries.  Worst-case pickup latency after assign is one idle backoff quantum (4ms), inside the 15ms cadence
    const now_ms = std.time.milliTimestamp();
    for (scheduled_batches.items) |batch| {
        if (batch.schedule_running) continue;
        const base_ms = switch (batch.schedule_mode) {
            .IntervalMs => batch.last_started_ms,
            .GapAfterFinishMs => batch.last_finished_ms,
            .None => continue,
        };
        const effective_gap = if (batch.target_cadence_ms > 0 and batch.schedule_mode == .GapAfterFinishMs) blk: {
            const computed_gap = batch.target_cadence_ms - batch.last_execution_duration_ms;
            break :blk @max(computed_gap, 1);
        } else batch.schedule_ms;
        if (now_ms - base_ms < effective_gap) continue;

        const runnerMaybe = findFreeRunner();
        if (runnerMaybe == null) continue;

        batch.schedule_running = true;
        batch.last_started_ms = now_ms;
        batch.execution_start_ms = now_ms;
        assignBatch(runnerMaybe.?, batch, game_frame);
        dispatched_this_frame += 1;
    }

    if (dispatched_this_frame > 0 or dropped_this_frame > 0) {
        // platform.print("THREAD: dispatch frame {}: assigned {} dropped {}\n", .{ game_frame, dispatched_this_frame, dropped_this_frame });
    }
}

fn dispatchQueue(queue: *std.array_list.Managed(*ThreadStagedChangeBatch), game_frame: i32, gated: bool, dropped: *i32) void {
    var index: usize = 0;
    while (index < queue.items.len) {
        const batch = queue.items[index];

        // Modulus gate (secondaries only)
        if (gated and @mod(game_frame, batch.modulus) != batch.modulus_phase) {
            index += 1;
            continue;
        }

        // RenderAll batches go only to the render runner; everything else never lands on it
        const runnerMaybe = if (batch.changes.len > 0 and isRenderAll(batch.changes[0].work_kind))
            renderRunnerIfFree()
        else
            findFreeRunner();

        if (runnerMaybe != null) {
            assignBatch(runnerMaybe.?, batch, game_frame);
            _ = queue.orderedRemove(index);
            dispatched_this_frame += 1;
            continue; // same index now holds the next batch
        }

        // No free runner.  Ephemeral over budget drops; everything else waits
        if (gated) {
            const first = &batch.changes[0];
            if (!first.is_storage_bound and first.frame_budget != -1 and
                (game_frame - batch.submitted_frame) > first.frame_budget)
            {
                for (batch.changes) |*change| change.state = .Dropped;
                if (batch.lenIsOne()) drop_counter_len1 += 1 else drop_counter_lenN += 1;
                batch.changes = &.{};
                batch.is_deleted = true;
                _ = queue.orderedRemove(index);
                dropped.* += 1;
                continue;
            }
        }

        index += 1;
    }
}

fn findFreeRunner() ?*ThreadRunner {
    const active = active_bulk_count.load(.seq_cst);
    for (runners, 0..) |*runner, index| {
        const idx: i32 = @intCast(index);
        if (idx == render_runner_index) continue; // the render thread takes no other work
        // Bulk runner index i is eligible only while i <= active (index 1 is the first bulk runner).  Beyond active_bulk_count they stay dormant
        if (idx > active) continue;
        if (runner.is_busy.load(.seq_cst)) continue;
        if (runner.intake_ring.count() == 0) return runner;
    }
    return null;
}

fn renderRunnerIfFree() ?*ThreadRunner {
    if (render_runner_index < 0) return null;
    const runner = &runners[@intCast(render_runner_index)];
    if (runner.is_busy.load(.seq_cst)) return null;
    if (runner.intake_ring.count() != 0) return null;
    return runner;
}

fn assignBatch(runner: *ThreadRunner, batch: *ThreadStagedChangeBatch, game_frame: i32) void {
    // platform.print("TRACE thread.assign: batch {} -> runner {}  frame {}\n", .{ batch.id, runner.index, game_frame });
    batch.assigned_runner = runner.index;
    batch.dispatched_frame = game_frame;
    for (batch.changes) |*change| {
        change.state = .Running;
        change.dispatched_frame = game_frame;
    }

    if (!runner.intake_ring.push(batch)) {
        platform.print("THREAD: assignBatch: intake ring FULL for runner {}\n", .{runner.index});
    }
}

// The runner loop: sleep until the frame edge, then check the intake

fn runnerMain(runner: *ThreadRunner) !void {
    platform.print("RUNNER {}: started (render_runner={})\n", .{ runner.index, render_runner_index });

    // The render runner runs a dedicated Vulkan render loop instead of the normal batch executor.  It creates its own VkCommandPool on its thread and records/submits/presents directly
    if (runner.index == render_runner_index) {
        platform.print("RUNNER {}: entering render loop\n", .{runner.index});
        render_thread.renderLoop(runner);
        platform.print("RUNNER {}: render loop exited\n", .{runner.index});
        return;
    }

    // Workless backoff: sleep starts at the floor and doubles per workless pass up to the ceiling, so idle runners cost almost nothing.  The moment a batch arrives the quantum snaps back to the floor
    // The needs_render edge flow is unchanged
    var idle_sleep_ns: u64 = IDLE_SLEEP_NS;
    const is_render_runner = runner.index == render_runner_index;

    while (runner.running.load(.seq_cst)) {
        // The render runner sleeps on ITS flag, needs_render, raised by root once per frame.  Every other runner wakes on its own intake length.  No shared signal, no edge to steal
        if (is_render_runner and !needs_render) {
            std.Thread.sleep(idle_sleep_ns);
            idle_sleep_ns *= 2;
            if (idle_sleep_ns > IDLE_SLEEP_MAX_NS) idle_sleep_ns = IDLE_SLEEP_MAX_NS;
            continue;
        }

        var batchMaybe: ?*ThreadStagedChangeBatch = null;
        if (runner.intake_ring.pop()) |batch| {
            batchMaybe = batch;
        }

        if (batchMaybe == null) {
            std.Thread.sleep(idle_sleep_ns);
            idle_sleep_ns *= 2;
            if (idle_sleep_ns > IDLE_SLEEP_MAX_NS) idle_sleep_ns = IDLE_SLEEP_MAX_NS;
            continue;
        }

        // New job starts: the render runner resets its flag for the next frame
        if (is_render_runner) needs_render = false;
        idle_sleep_ns = IDLE_SLEEP_NS; // work arrived: back to the fast quantum
        const batch = batchMaybe.?;

        // platform.print("TRACE thread.runner {}: picked batch {}  changes {}\n", .{ runner.index, batch.id, batch.changes.len });
        runner.is_busy.store(true, .seq_cst);

        // Reset the write context arena for this batch. All executor allocation goes through this arena. change_output starts empty.
        runner.context_triple.resetWriteArena();

        // runner.context_triple.printArenaStats("batch-start", runner.index);
        const write_context = runner.context_triple.getWriteContext();

        // Ensure we always have the correct Scene and Level
        write_context.ensureSceneLevel() catch return;

        // Changes run sequentially in array order - the Sequenced guarantee
        for (batch.changes) |*change| {
            write_context.change = change.*;
            write_context.scene_id = change.scene_id;
            // write_context.ensureSceneLevel() catch {};
            try executeThreadChange(write_context);
            write_context.change.result_ready = true;
            write_context.change.state = .Parked;
            park(runner, write_context.change) catch {};
            runner.changes_run += 1;
        }
        runner.batches_run += 1;

        // Publish the write context so the main thread can consume it
        runner.context_triple.publish();

        if (batch.schedule_mode == .None) {
            // The batch slot returns to the pool; the results live on as parked copies.  No free - the fixed buffer is part of the slot
            queue_lock.lock();
            batch.changes = &.{};
            batch.is_deleted = true;
            queue_lock.unlock();
        } else {
            // Scheduled batch: persistent.  Stamp completion, release the one-in-flight gate, keep the slot and buffer for the next fire
            const finish_ms = std.time.milliTimestamp();
            batch.last_execution_duration_ms = finish_ms - batch.execution_start_ms;
            batch.last_finished_ms = finish_ms;
            batch.schedule_running = false;
        }

        runner.is_busy.store(false, .seq_cst);
    }
}

// Park: append the change to the ACTIVE output list under the lock.  The payload is a Text value inside the change - self-contained, copied by the struct copy, no arena aliasing
fn park(runner: *ThreadRunner, change: ThreadStagedChange) !void {
    const write_context = runner.context_triple.getWriteContext();

    // Copy any typed result into the write context arena so it outlives until the main thread consumes and reads it. One create + assign per non-null pointer.
    var parked = change;
    const out_alloc = write_context.alloc;
    if (change.author_result != null) {
        const copy = try out_alloc.create(AuthorResult);
        copy.* = change.author_result.?.*;
        parked.author_result = copy;
    }
    if (change.standing_result != null) {
        const copy = try out_alloc.create(StandingResultSide);
        copy.* = change.standing_result.?.*;
        parked.standing_result = copy;
    }
    if (change.standing_request != null) {
        const copy = try out_alloc.create(StandingQueryRequest);
        copy.* = change.standing_request.?.*;
        parked.standing_request = copy;
    }
    if (change.multi_floor_nav_result != null) {
        const nav_multi = @import("navigation_multi_floor.zig");
        const copy = out_alloc.create(nav_multi.MultiFloorNavResult) catch {
            platform.print("THREAD: park: multi_floor_nav_result copy failed, runner {}\n", .{runner.index});
            std.process.exit(1);
        };
        const src = change.multi_floor_nav_result.?;
        copy.* = src.*;

        // Deep copy all inner slices onto the output arena
        if (src.global_ladders.len > 0) {
            var gl_slice = try out_alloc.alloc(nav_multi.LadderEntryFlat, src.global_ladders.len);
            for (0..src.global_ladders.len) |gl_i| {
                gl_slice[gl_i] = src.global_ladders[gl_i];
                if (src.global_ladders[gl_i].connected_floors.len > 0) {
                    var cf = try out_alloc.alloc(i32, src.global_ladders[gl_i].connected_floors.len);
                    for (0..cf.len) |ci| cf[ci] = src.global_ladders[gl_i].connected_floors[ci];
                    gl_slice[gl_i].connected_floors = cf;
                }
            }
            copy.global_ladders = gl_slice;
        }
        if (src.floor_registries.len > 0) {
            var fr_slice = try out_alloc.alloc(nav_multi.FloorRegistryFlat, src.floor_registries.len);
            for (0..src.floor_registries.len) |fr_i| {
                fr_slice[fr_i] = src.floor_registries[fr_i];
                if (src.floor_registries[fr_i].ladders.len > 0) {
                    var ladders = try out_alloc.alloc(nav_multi.LadderEntryFlat, src.floor_registries[fr_i].ladders.len);
                    for (0..ladders.len) |l_i| {
                        ladders[l_i] = src.floor_registries[fr_i].ladders[l_i];
                        if (src.floor_registries[fr_i].ladders[l_i].connected_floors.len > 0) {
                            var cf = try out_alloc.alloc(i32, src.floor_registries[fr_i].ladders[l_i].connected_floors.len);
                            for (0..cf.len) |ci| cf[ci] = src.floor_registries[fr_i].ladders[l_i].connected_floors[ci];
                            ladders[l_i].connected_floors = cf;
                        }
                    }
                    fr_slice[fr_i].ladders = ladders;
                }
            }
            copy.floor_registries = fr_slice;
        }
        if (src.stored_paths.len > 0) {
            var sp_slice = try out_alloc.alloc(nav_multi.StoredPathFlat, src.stored_paths.len);
            for (0..src.stored_paths.len) |sp_i| {
                sp_slice[sp_i] = src.stored_paths[sp_i];
                if (src.stored_paths[sp_i].tiles.len > 0) {
                    var tiles = try out_alloc.alloc(Vec3Int, src.stored_paths[sp_i].tiles.len);
                    for (0..tiles.len) |ti| tiles[ti] = src.stored_paths[sp_i].tiles[ti];
                    sp_slice[sp_i].tiles = tiles;
                }
            }
            copy.stored_paths = sp_slice;
        }
        if (src.closure_lists.len > 0) {
            var cl_slice = try out_alloc.alloc(nav_multi.ClosureEntryFlat, src.closure_lists.len);
            for (0..src.closure_lists.len) |cl_i| {
                cl_slice[cl_i] = src.closure_lists[cl_i];
                if (src.closure_lists[cl_i].reachable.len > 0) {
                    var r = try out_alloc.alloc(i32, src.closure_lists[cl_i].reachable.len);
                    for (0..r.len) |ri| r[ri] = src.closure_lists[cl_i].reachable[ri];
                    cl_slice[cl_i].reachable = r;
                }
            }
            copy.closure_lists = cl_slice;
        }
        parked.multi_floor_nav_result = copy;
    }

    // Deep copy staged slices into the output arena so they survive work_arena reset
    if (change.staged_envelopes.len > 0) {
        const copy = try out_alloc.alloc(StagedEnvelopeRecord, change.staged_envelopes.len);
        @memcpy(copy, change.staged_envelopes);
        parked.staged_envelopes = copy;
    }
    if (change.staged_tile_changes.len > 0) {
        const copy = try out_alloc.alloc(StagedTileChange, change.staged_tile_changes.len);
        @memcpy(copy, change.staged_tile_changes);
        parked.staged_tile_changes = copy;
    }
    if (change.staged_flow_envelopes.len > 0) {
        const copy = try out_alloc.alloc(StagedFlowEnvelope, change.staged_flow_envelopes.len);
        @memcpy(copy, change.staged_flow_envelopes);
        parked.staged_flow_envelopes = copy;
    }
    if (change.staged_goal_targets.len > 0) {
        const copy = try out_alloc.alloc(scene.GoalTarget, change.staged_goal_targets.len);
        @memcpy(copy, change.staged_goal_targets);
        parked.staged_goal_targets = copy;
        parked.staged_goal_target_count = change.staged_goal_target_count;
    }

    try write_context.change_output.append(parked);
}

// Fetch: the ProcessThread's window call, the only arena flipper

// Per runner: capture the active output, flip, reset the newly-activated arena (its previous cycle was consumed a full frame ago).
// Returned inner slices reference the just-deactivated arenas - valid until the next fetch
pub fn fetchAllOutputs() FetchResult {
    defer monitorStop();
    monitorStart("fetch", "entry");
    var result = FetchResult{};
    var used: usize = 0;

    for (runners) |*runner| {
        // Try to consume the latest published write context. If the runner has not published since the last consume, skip this runner.
        if (!runner.context_triple.consume()) continue;

        const read_context = runner.context_triple.getReadContext();

        // Drain spatial debug logs from this runner into the shared ring buffer
        spatial_log.collectFromTC(read_context);
        scene_actor_log.collectFromTC(read_context);

        const captured = read_context.change_output.items;

        if (captured.len > 0) {
            fetch_slices[used] = captured;
            used += 1;
            result.total_changes += @intCast(captured.len);
        }
    }

    result.per_runner = fetch_slices[0..used];
    fetched_last_frame = result.total_changes;
    return result;
}

// Diagnostics

pub fn printStats() void {
    platform.print("THREAD: stats: drops len1 {} lenN {}  fetched last {}\n", .{ drop_counter_len1, drop_counter_lenN, fetched_last_frame });
    for (runners) |*runner| {
        platform.print("THREAD:   runner {}: batches {} changes {} busy {}\n", .{ runner.index, runner.batches_run, runner.changes_run, runner.is_busy.load(.seq_cst) });
    }
}

// Stage 1 self-test - invoked directly from root.zig

// Simulated work cost: pure CPU spin, no sleeping.  program_id scales the burn
fn spinWork(units: i32) i64 {
    var acc: i64 = 1;
    var i: i64 = 0;
    const limit: i64 = @as(i64, units) * 200_000;
    while (i < limit) : (i += 1) {
        acc = acc *% 6364136223846793005 +% 1442695040888963407;
    }
    return acc;
}

// The trivial test executor: formats a visible payload, burns program_id units.  The payload goes into the change's own Text buffer - work_alloc is for temporaries only in this executor
fn testExecutor(TC: *ThreadContext) void {
    const burn = spinWork(TC.change.program_id);
    platform.print("THREAD: test exec: change {} program {} target {} (burn {})\n", .{ TC.change.id, TC.change.program_id, TC.change.target_ref, @mod(burn, 1000) });
}

fn testChange(program_id: i32, target_ref: i32, storage_bound: bool, budget: i32) ThreadStagedChange {
    return ThreadStagedChange{
        .is_deleted = false,
        .work_kind = .Program,
        .program_id = program_id,
        .target_kind = .TestPrint,
        .target_ref = target_ref,
        .is_storage_bound = storage_bound,
        .frame_budget = budget,
    };
}

// The staged proof: basic flow, modulus spread, saturation + drop, the long job, Sequenced order, requeue.  Every expectation is a print pattern
pub fn testThreadSystem() !void {
    platform.print("THREAD:═ test start═\n", .{});

    initModule();
    try systemInit();

    var long_job_seen: bool = false;
    var requeue_done: bool = false;
    var requeue_seen: bool = false;
    var seq_seen: i32 = 0;

    var frame: i32 = 0;
    while (frame < 120) : (frame += 1) {
        // The window: fetch and consume
        const fetch = fetchAllOutputs();
        for (fetch.per_runner) |runner_slice| {
            for (runner_slice) |change| {
                if (!change.result_ready) continue;
                platform.print("THREAD: frame {}: MERGED change {} target {}\n", .{ frame, change.id, change.target_ref });
                if (change.target_ref == 9000) long_job_seen = true;
                if (change.target_ref >= 500 and change.target_ref < 505) seq_seen += 1;
                if (change.target_ref == 600) requeue_seen = true;
            }
        }

        // Submit this frame's work

        // Phase 1, frames 0-19: one Primary per frame, 1 unit of work.  Expect: every payload merges promptly, no drops
        if (frame < 20) {
            const batch = createBatch(&[_]ThreadStagedChange{testChange(1, 100 + frame, false, -1)}, .Independent, .Primary, 1, 0);
            submitBatch(batch, frame);
        }

        // Phase 2, frames 20-39: three Secondaries at modulus 3, phases 0/1/2.  Expect: merges spread across frames in a 3-cadence
        if (frame >= 20 and frame < 40 and @mod(frame, 3) == 0) {
            var phase: i32 = 0;
            while (phase < 3) : (phase += 1) {
                const batch = createBatch(&[_]ThreadStagedChange{testChange(1, 200 + phase, false, -1)}, .Independent, .Secondary, 3, phase);
                submitBatch(batch, frame);
            }
        }

        // Phase 3, frames 40-59: saturation.  4x core count ephemeral Secondaries per frame, heavy work, budget 1.  Expect: drop_counter_len1 climbs while the per-frame Primary (also submitted) never misses
        if (frame >= 40 and frame < 60) {
            const batchP = createBatch(&[_]ThreadStagedChange{testChange(1, 300, false, -1)}, .Independent, .Primary, 1, 0);
            submitBatch(batchP, frame);

            var n: i32 = 0;
            while (n < cores_used * 4) : (n += 1) {
                const batch = createBatch(&[_]ThreadStagedChange{testChange(20, 400 + n, false, 1)}, .Independent, .Secondary, 1, 0);
                submitBatch(batch, frame);
            }
        }

        // Phase 4, frame 60: THE long job - storage-bound, heavy burn, never droppable.  Expect: one core grinds for many frames while everything else keeps merging; its payload (target 9000) appears once, later
        if (frame == 60) {
            const batch = createBatch(&[_]ThreadStagedChange{testChange(2000, 9000, true, -1)}, .Independent, .Secondary, 1, 0);
            submitBatch(batch, frame);
        }

        // Phase 5, frame 90: Sequenced batch of 5.  Expect: seq targets 500..504 merge in exactly that order, from one fetch or consecutive
        if (frame == 90) {
            var seq: [5]ThreadStagedChange = undefined;
            var s: i32 = 0;
            while (s < 5) : (s += 1) {
                seq[@intCast(s)] = testChange(1, 500 + s, true, -1);
            }
            const batch = createBatch(&seq, .Sequenced, .Secondary, 1, 0);
            submitBatch(batch, frame);
        }

        // Phase 6, frame 100: requeue proof - a storage-bound batch submitted through the deferred queue.  Expect: it runs and merges like any other
        if (frame == 100 and !requeue_done) {
            requeue_done = true;
            const batch = createBatch(&[_]ThreadStagedChange{testChange(1, 600, true, -1)}, .Independent, .Secondary, 1, 0);
            requeueStale(batch, frame);
        }

        // After the window
        dispatch(frame);
    }

    // Drain: keep fetching until EVERY expected result merges and the machine is empty.  Completion-based, never iteration-capped - the long job takes as long as it takes.  Wall-clock cap only as the crash guard
    const drain_start = std.time.milliTimestamp();
    var drain: i32 = 0;
    while (true) : (drain += 1) {
        const fetch = fetchAllOutputs();
        for (fetch.per_runner) |runner_slice| {
            for (runner_slice) |change| {
                if (!change.result_ready) continue;
                platform.print("THREAD: drain: MERGED change {} target {}\n", .{ change.id, change.target_ref });
                if (change.target_ref == 9000) long_job_seen = true;
                if (change.target_ref >= 500 and change.target_ref < 505) seq_seen += 1;
                if (change.target_ref == 600) requeue_seen = true;
            }
        }
        dispatch(120 + drain);

        const complete = long_job_seen and seq_seen >= 5 and requeue_seen and allQueuesEmpty() and allRunnersIdle();
        if (complete) break;

        if (std.time.milliTimestamp() - drain_start > 120_000) {
            platform.print("THREAD: drain TIMEOUT after 120s - reporting incomplete state\n", .{});
            break;
        }
    }

    // Final fetch: anything parked between the last loop fetch and idle
    const final = fetchAllOutputs();
    for (final.per_runner) |runner_slice| {
        for (runner_slice) |change| {
            if (!change.result_ready) continue;
            platform.print("THREAD: final: MERGED change {} target {}\n", .{ change.id, change.target_ref });
            if (change.target_ref == 9000) long_job_seen = true;
            if (change.target_ref >= 500 and change.target_ref < 505) seq_seen += 1;
            if (change.target_ref == 600) requeue_seen = true;
        }
    }

    printStats();
    platform.print("THREAD: long job merged: {}  sequenced merged: {}/5  requeue merged: {}\n", .{ long_job_seen, seq_seen, requeue_seen });
    systemDeinit();
    platform.print("THREAD:═ test complete═\n", .{});
}

fn allQueuesEmpty() bool {
    queue_lock.lock();
    defer queue_lock.unlock();
    return queue_primary.items.len == 0 and queue_secondary.items.len == 0 and queue_deferred.items.len == 0;
}

fn allRunnersIdle() bool {
    for (runners) |*runner| {
        if (runner.is_busy.load(.seq_cst)) return false;
        if (runner.intake_ring.count() != 0) return false;
    }
    return true;
}

fn getThreadType(work_kind: WorkKind) thread_context.ThreadType {
    const thread_type: thread_context.ThreadType = switch (work_kind) {
        // Render
        .ClayRender => .SystemExecutor,
        .TileRender => .TileRender,
        .LevelLayerStamp => .LevelLayerStamp,
        .LevelLayerCacheScan => .LevelLayerCacheScan,

        // Entity
        .EntityUpdate => .ActorEntityUpdate,
        .PairData => .ActorPairData,
        .ContentTileProduction => .ActorContentTileProduction,
        .ActorCurrentUpdate => .ActorCurrentUpdate,

        // Author Programs
        .AuthorTick => .AuthorTick,
        .Program => .SystemExecutor,

        // Navigation
        .NavPath => .ActorNavPath,
        .MultiFloorNavBuild => .NavMultiFloorBuild,

        // Search
        .SilogFlow => .SilogFlow,
        .SilogStanding => .SilogStanding,

        // No-Op
        .UIBuild => .SystemExecutor,
        .CommandRender => .CommandRender,
        .RenderBuild => .RenderBuild3D,
        .RenderBuild2D => .RenderBuild2D,
        .OpSet, .None => .SystemExecutor,
    };

    return thread_type;
}

pub fn executeThreadChange(TC: *ThreadContext) !void {
    // Ensure TC is always correct
    try TC.ensureSceneLevel();

    const thread_type = getThreadType(TC.change.work_kind);
    TC.setWorkerThreadType(thread_type);

    // if (TC.scene != null) platform.print("Execute Thread Change: {s}: {s}\n", .{ @tagName(thread_type), (TC.printText() catch Text.init("-Failed-")).toText() });

    switch (TC.change.work_kind) {
        // Render
        .ClayRender => try thread_system_execute.executeBatch(TC),
        .TileRender => try thread_tile_render.executeChange(TC),
        .LevelLayerStamp => try thread_level_layer_stamp.executeChange(TC),
        .LevelLayerCacheScan => try thread_level_layer_cache.executeChange(TC),

        // Entity
        .EntityUpdate => try thread_update_entity.updateEntity(TC),
        .PairData => try thread_update_pair_data.updatePairData(TC),
        .ContentTileProduction => try thread_content_tile_production.executeChange(TC),
        .ActorCurrentUpdate => try thread_actor_current_update.executeChange(TC),

        // Author Programs
        .AuthorTick => try author_program_manager.tick(TC),
        .Program => try thread_author_program.executeChange(TC),

        // Navigation
        .NavPath => try thread_nav_path.navPath(TC),
        .MultiFloorNavBuild => try thread_multi_floor_nav.executeChange(TC),

        // Search
        .SilogFlow => thread_silog_flow.executeChange(TC),
        .SilogStanding => thread_silog_query.executeStandingChange(TC),

        // No-Op
        .UIBuild => {}, // UI Build on it's own thread is already occuring when I moved Clay into the TSE thread
        .CommandRender => {}, // Command Render is an optimization of putting the rendering on it's own thread, and may be handled already
        .RenderBuild => {}, // 3D removed until post-launch
        .RenderBuild2D => {}, // Everything renders without this, it's not the render path anymore
        .OpSet, .None => {},
    }
}

