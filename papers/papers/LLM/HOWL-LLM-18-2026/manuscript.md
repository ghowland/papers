# Returning to Programming from Plausible Token Generation
## Why Software Projects Must Leave the LLM Cycle, When They Must Leave It, and How to Complete the Transition

**Registry:** [@HOWL-LLM-18-2026]

**Series Path:** [@HOWL-LLM-2-2026] → [@HOWL-LLM-7-2026] → [@HOWL-LLM-10-2026] → [@HOWL-LLM-11-2026] → [@HOWL-LLM-13-2026] → [@HOWL-LLM-15-2026] → [@HOWL-LLM-16-2026] → [@HOWL-LLM-17-2026] → [@HOWL-LLM-18-2026]

**DOI:** 10.5281/zenodo.25675230

**Date:** December 2026

**Domain:** Software Engineering Empirics / LLM Code Generation / Production Methodology

**AI Usage Disclosure:** Only the top metadata, figures, refs and final copyright sections were edited by the author. All paper content was LLM-generated using Anthropic's Opus 4.6. 

---

## Abstract

LLM-assisted code production reaches a terminal point. The terminal point is not a failure of the tool. It is the structural consequence of using a pattern-recognition engine to produce code that must satisfy constraints the engine cannot hold. This paper identifies the transition — the point at which a project must leave the LLM production cycle and return to direct programming — and describes the process by which the programmer reclaims the codebase.

The paper defines the crystal castle as the cognitive structure a programmer builds through the act of writing code: a loaded model of the entire system that permits immediate navigation to any location and immediate knowledge of what a change will do. The crystal castle is not familiarity with the code. It is the ability to make changes at the speed of editing rather than at the speed of rediscovery. The castle is built through construction — through typing code, making decisions, and resolving constraints during writing. It is not built through reading, reviewing, or approving.

LLM-assisted production prevents the crystal castle from forming because the programmer specifies the exterior of each module and the LLM fills the interior. The programmer approves the interior without constructing it. The approval verifies correctness against the goal. It does not load the interior decisions into the programmer's working model. The resulting state — a working system whose interior the programmer does not hold — is tolerable during production and fatal during completion.

The paper shows that the transition from LLM production to direct programming is reached by every project that uses LLMs for code generation, regardless of method quality. The best-case method — sole owner, hand-written data model, directed non-agentic chat, search/replace discipline — still reaches the terminal point. The paper describes the transition signals, the return process, and the continuing role of the LLM after the transition. The theoretical contribution is the constraint fulfilment boundary: the point at which the project's remaining work requires holding interacting constraints that pattern recognition cannot satisfy, and direct programming becomes the only viable method.

Unlimited context does not resolve the terminal point. A companion paper, *True Alignment is Impossible* [@HOWL-LLM-11-2026], proves that the full goal is never a complete input to the generation process, and that the process erodes even the partial goal that was supplied, because the model's own output re-enters as context with equal weighting and displaces the original request as generation proceeds. More context means more code for the model to condition on. More code means more opportunities for the model's output to diverge from the system's specific constraints. The alignment problem scales with context size, not against it.

---

## 1. The Terminal Point

A software project built with LLM assistance reaches a state where the LLM production method stops working. This state is not caused by a deficiency in the model, the prompting technique, or the programmer's skill. It is caused by the structural relationship between what the LLM produces and what the project now requires.

The terminal point has the following properties. The system is feature-complete or near feature-complete. Remaining work is fixes, improvements, and extensions to existing code. No new modules need to be created from scratch. Changes require understanding the interior of modules the programmer did not type. The LLM cannot assist because the changes are below the struct-contract level, inside execution code, in decisions the LLM made and the programmer approved but does not hold.

Context size for the remaining work exceeds what the LLM can hold without compaction, and compaction loses state that the changes depend on. Even without compaction, more context does not help — it increases the volume of tokens the model conditions on, which increases the probability of alignment drift as described in [@HOWL-LLM-11-2026]. The model's own output displaces the original constraints proportionally to context length. A larger window holds more code and produces more divergence, not less.

Each fix requires rediscovery of a module's interior before the change can be made. The cost of rediscovery dominates the cost of the change itself. A 2-line fix that would take 5 minutes in hand-written code takes 3 days because the programmer must locate the relevant module, understand its interior logic, identify which decision is wrong, verify that the correction does not violate other constraints, and make the edit. The edit is 5 minutes. The other 2 days and 23 hours and 55 minutes are the cost of not holding the crystal castle.

This point is reached by every project that uses LLMs for production, regardless of method quality. The best-case method — sole owner who designed every module, hand-written data model that carries all binding constraints, directed non-agentic chat with retry-until-correct discipline, search/replace output format that prevents overfulfillment — still reaches this point. The difference between the best case and the worst case is how much castle debt exists when it arrives. The best case has minimal debt because the programmer held the design and verified every output. The worst case — agentic generation with no human direction — has maximal debt because no person held any part of the system at any point.

---

## 2. The Crystal Castle

The crystal castle is the cognitive state in which a programmer can operate on a codebase at the speed of thought. It is not an abstraction. It is the loaded model of the entire system held in the programmer's working memory, built through the act of construction, that permits specific operations no other cognitive state permits.

A programmer with the crystal castle can navigate to any module without searching. They know where the navigation cost logic lives, where the arena flip happens, where the thread orchestrator parks idle runners, and where the building identity layer stamps owned tiles — not because they memorised the file names, but because they built each module and the act of building created a spatial model of the system in which each module has a location, a purpose, and connections to its neighbours.

A programmer with the crystal castle knows what a proposed change will affect before making it. When they change a constant in the navigation cost fallback, they know which entities will path differently, which level configurations are affected, and which test scenarios will produce different results. This knowledge is not derived from analysis at the time of the change. It is present in the loaded model because the constraints were loaded during construction.

A programmer with the crystal castle makes changes at the speed of editing. The bottleneck is typing, not understanding. The 2-line fix takes 5 minutes because the programmer goes directly to the correct line, changes the correct constant, and knows the result without testing — though they test anyway, because verification is part of programming.

A programmer with the crystal castle detects constraint violations through friction during writing. When a proposed change conflicts with a constraint elsewhere in the system, the programmer feels the conflict as a resistance — a sense that something does not fit — because the conflicting constraint is loaded in the same model as the proposed change. This friction is the mechanism by which programmers catch bugs during construction rather than during testing. It operates only when the full constraint set is loaded, which is only when the castle exists.

The practical measure of the crystal castle is change speed. Not the speed of typing. The speed of the full cycle: locate the change site, understand the surrounding constraints, make the edit, know the result. A programmer with the castle completes this cycle in minutes. A programmer without the castle completes it in days. The difference is entirely in the first two steps — locate and understand — which the castle eliminates and which the absence of the castle forces the programmer to perform from scratch every time.

---

## 3. How the Castle Is Built

The crystal castle is built through one activity and no other: construction. The programmer who types every line of a module builds the castle for that module as a side effect of the construction process. Each decision — which pattern, which constant, which fallback, which error path — is resolved against the full constraint set during writing. The resolution process loads the constraints into the programmer's working model. The loaded constraints are the castle.

The construction process builds the castle because it forces the programmer through every decision in the module in dependency order. The first decision constrains the second. The second constrains the third. By the time the module is complete, the programmer holds not just the individual decisions but the dependency chain that connects them. That chain is what permits navigation — the programmer can follow any thread from any entry point because they built every connection.

The novelist analogy is precise. A novelist who writes every line of a chapter knows that the dinner scene can carry one more thread because they built the scene and know its interior weight — the existing emotional load, the character dynamics in play, the threads already running through the dialogue. A novelist who prompted the chapter and edited it must reread the scene to discover whether it has room. The reread discovers what construction would have loaded automatically. The discovery is slower by the ratio of reading speed to construction speed, and the loaded state is shallower because reading does not force resolution of every decision against the full constraint set.

The same mechanism applies to foreshadowing. Placing a seed in an earlier chapter requires knowing every candidate scene well enough to identify which one has the right texture, the right characters present, the right emotional register, and enough room for the new element without overloading existing threads. The novelist who wrote every scene holds this knowledge. The novelist who approved LLM-generated scenes must search for a suitable location, read each candidate, evaluate its capacity, and make the placement. The search and evaluation are the rediscovery cost.

Construction builds the castle. Reading builds familiarity. Approval builds a sketch. The sketch records that the module exists, what it does, and how it connects to other modules. The sketch does not record the interior decisions, the constraint resolutions, or the dependency chains. The sketch is sufficient for production — for creating the next module that connects to this one. The sketch is insufficient for completion — for changing a decision inside this module without breaking the decisions that depend on it.

---

## 4. Why LLM Production Prevents the Castle

The LLM production method separates the exterior of each module from its interior. The programmer specifies the exterior: the interface, the goals, the contracts, the data types. The LLM fills the interior: the patterns, the constants, the fallbacks, the error handling, the control flow. The programmer reads the interior and approves it.

The separation is what makes the method fast. The programmer does not type the interior. The LLM types it in seconds. The programmer verifies it in minutes. A module that would take hours to construct is produced and approved in a fraction of the time.

The separation is also what prevents the castle from forming. The interior decisions are made by the LLM — selected from the training distribution based on the context. The programmer does not make them. The programmer verifies that the output looks correct against the stated goal. The verification loads the goal and the output into the programmer's attention. It does not load the interior decisions or their dependency chains, because the programmer did not resolve them and the verification process does not require resolving them.

The result is a specific cognitive state after LLM production. The programmer holds the data model completely — they wrote it by hand, every field, every default, every comment. The programmer holds the module interfaces — they designed the connections between modules. The programmer holds the system architecture — they decided which modules exist and how they relate. The programmer does not hold the module interiors — the LLM generated them, the programmer approved them, and the approval did not build the castle for them.

This state is not improved by better prompting, longer context, more retries, or more careful review. Each of these improves the quality of the LLM's output. None of them builds the castle. The castle is built only by construction. Review is not construction. Approval is not construction. Even correction — fixing a specific error the LLM made — builds the castle only for the corrected region, not for the surrounding code that was correct and therefore not examined.

The state is also not improved by unlimited context. A companion paper [@HOWL-LLM-11-2026] proves that the LLM's own output re-enters as context and displaces the original request as generation proceeds. More context means more of the LLM's own tokens in the window, which means more displacement of the programmer's constraints, which means more divergence from the system's specific requirements. The alignment problem grows with context size. A model with a million-token window conditioning on 300,000 lines of code is not better aligned to the system's constraints than a model with a 200,000-token window. It is worse, because more of the context is code the model generated rather than constraints the programmer specified.

---

## 5. The Completion Wall

Software projects pass through three phases that have different relationships to the crystal castle.

**Production** is the creation of new modules. The programmer specifies the exterior. The LLM generates the interior. New modules are assembled into the system. The crystal castle is not needed because each module is generated against the data model and the struct contracts carry the binding constraints. Production is fast. The LLM excels.

**Completion** is the process of fixing, improving, and extending existing modules to shippable quality. The system works but is not ready for users. Bugs must be found and fixed. Behaviours must be adjusted. Edge cases must be handled. Features must be polished. Every one of these changes requires understanding the interior of a module the programmer did not type. The crystal castle is needed and does not exist. Completion is slow, dominated by rediscovery.

**Maintenance** is ongoing changes after ship. The speed of maintenance depends on how much castle the programmer built during completion. Modules that were thoroughly fixed and annotated during completion have partial castles. Modules that were not touched during completion remain mysteries.

The completion wall is the transition from production speed to completion speed. It is experienced as a sudden slowdown — the programmer who was creating modules per day is now spending days on single fixes. The slowdown is not a failure of the method. It is the castle debt arriving. Every module the LLM typed without building the castle is a module that now costs rediscovery time before it can be changed.

The worked example: a navigation cost function, `determineNavCostAtZ`, generated by the LLM. The function walks tile layers, checks building identity, doors, walls, and content items, and returns a navigation cost for each tile. The function was originally unnamed in the programmer's mental model (it was called `foldNavCostAtZ`), uncommented, and generated as part of a larger module. It compiled. Navigation appeared to work.

Months later, entities stopped pathing through open areas. The fix: one constant. The function's fallback case — when no layer contributes to a tile — returned `NAV_BLOCKED` instead of `NAV_DEFAULT_PASSABLE`. The comment the LLM later added said "assume they can walk everywhere" but the code returned blocked. The design intent — unpopulated tiles are walkable — was in the programmer's head. It was not in the code, not in the struct, and not in any artifact the LLM could read.

The fix took 3 days. Day 1: observing the pathfinding failure, tracing through the navigation system, building a spatial logging tool to observe per-tile costs. Day 2: discovering that tiles without contributing layers are marked blocked, tracing into the cost determination function, reading the layer walk logic. Day 3: finding the wrong constant, understanding the fallback case, changing `NAV_BLOCKED` to `NAV_DEFAULT_PASSABLE`, verifying the fix.

The edit was one constant on one line. The other 2 days and 23 hours and 55 minutes were the cost of not holding the crystal castle for this function. If the programmer had typed it, the fallback case would have been resolved during construction — the programmer would have decided "empty tiles are walkable" and written the passable constant. The decision would be in the castle. The fix would take 5 minutes.

---

## 6. The Transition Signals

The terminal point does not arrive as a single event. It arrives as a set of signals that accumulate over days and weeks. Each signal indicates that the project has moved past the boundary where LLM production is effective and into the territory where direct programming is required.

**No new modules to create.** The system has all its components. Remaining work is changes to existing code. The LLM's primary value — generating new modules from struct contracts — has no remaining application.

**Rising context requirements.** The changes the programmer needs to make require loading more code into the LLM's context than the coherence window can hold. Compaction loses state. Even without compaction, the loaded code displaces the programmer's constraints in the model's attention, producing output that drifts from the system's requirements.

**Rising retry count.** The LLM requires more attempts to produce correct output for each change. The changes interact with constraints the LLM cannot hold — constraints that live in the interactions between modules, not in any single module's struct definition. Each retry consumes tokens and time without building understanding.

**Navigation by LLM.** The programmer is using the LLM to search and summarise code rather than to generate code. "What does this function do?" and "Where is the navigation cost determined?" are questions a programmer with the castle never asks. Asking them through the LLM is slower than navigating by castle and less reliable because the LLM's summary is a pattern-matched approximation, not a constraint-aware understanding.

**Diagnostic tool creation.** The programmer is building instrumentation — logging systems, spatial debuggers, state visualisers — to observe the system's behaviour from outside because they cannot understand it from inside. The spatial logging tool built to debug the navigation cost function is the diagnostic response to a missing castle. The tool makes the system's behaviour visible without requiring the programmer to hold the system's interior.

**Rediscovery dominance.** The ratio of time spent understanding to time spent editing is growing. Changes that should take minutes take days. The growing ratio is the direct measure of castle debt — each minute of rediscovery is a minute the castle would have eliminated.

These signals appear in the best case, not only in the worst case. The programmer who held the data model, designed every module, directed every generation, and approved every file still reaches this point. The signals are quieter and arrive later than in the agentic case, but they arrive.

---

## 7. The Return Process

The return to programming is the process of building the crystal castle through a codebase that already exists. It is not rework — the code does not need to be rewritten. It is construction that was never done — the castle-building activity that LLM production replaced with approval.

### Phase 1: Surface Claiming

The cheapest castle-building operations touch every file and change no logic. The programmer renames functions to match their mental model. They move files into directories that reflect the system's architecture as they understand it. They reformat comments and code style to match their conventions. They establish naming patterns across the codebase.

Each of these operations forces reading. Renaming a function requires understanding what the function does well enough to choose the right name. Moving a file requires understanding where it belongs in the system's architecture. Reformatting code requires reading every line to decide how it should look. The reading is the castle-building. The rename, move, and reformat are the evidence.

The car dealership uses this mechanism deliberately. Adjusting the seat, mirrors, and steering wheel to suit the driver creates physical ownership — the car is now configured for this person. Renaming, moving, and reformatting creates cognitive ownership — the code is now shaped to match this programmer's mental model. The LLM's naming conventions, directory structure, and formatting are replaced by the programmer's. The code becomes theirs.

This phase produces a codebase that is "more my style but not my style" — the surface is claimed, the interior is not. The programmer can navigate by file name and directory structure because those are now their own. They cannot navigate by interior knowledge because they have not yet worked through the interiors.

### Phase 2: Interior Annotation

The programmer adds comments that record design decisions the LLM did not capture. The LLM wrote no comments, or wrote comments that describe what the code does ("walk tile layers and return cost") rather than why the code is shaped the way it is ("unpopulated tiles must be passable because the game design requires walkable open ground").

Each annotation is a constraint the programmer has rediscovered and recorded. The rediscovery happens through reading the code, tracing the data flow, running the system, and observing behaviour. The recording happens as a comment at the point in the code where the constraint applies. The comment is not documentation for future readers. It is a room in the castle — a constraint that the programmer now holds because they resolved it and recorded the resolution.

Annotations include: design intent ("this fallback must return passable, not blocked"), constraint relationships ("this arena flip must happen before the deep copy in the parking step"), warning markers ("this conversion set allocator leaks — the ownership model across transaction lifetime is unresolved"), and boundary markers ("this is the seam between the thread orchestrator and the game logic — changes here affect every batch job type").

### Phase 3: Active Modification

The programmer makes changes to modules that need fixing. Each fix forces them through the module's interior. The first fix in a module is the most expensive — the full rediscovery cost. The second fix is cheaper because the first fix built partial castle for the surrounding code. After enough fixes in the same module, the programmer holds the module's interior and can operate at editing speed.

The fix process builds the castle because it forces constraint resolution. Finding the `NAV_BLOCKED` bug required understanding the layer walk, the fallback logic, the building identity encoding, the door state handling, and the content item navigation cost resolution. After fixing it, the programmer holds all of these. The castle for `determineNavCostAtZ` was built through the 3-day fix, not through the original LLM generation.

Each fix is an investment in the castle. The 3-day cost is paid once. Future changes in the same module are faster because the castle exists. The programmer who has fixed three bugs in the navigation cost module can fix the fourth in an hour because they now hold the module's interior.

### Phase 4: Selective Rewriting

Some modules are cheaper to rewrite by hand than to understand through archaeology. The programmer identifies modules where the interior is sufficiently opaque — where the LLM's decisions are numerous, undocumented, and interacting — that modification cost exceeds replacement cost.

The programmer writes the replacement module by hand, building the castle during construction. The old module is discarded. This is the inverse of the LLM production method: instead of the LLM typing and the programmer approving, the programmer types and the castle builds as a side effect of the typing.

Selective rewriting is not a rejection of the LLM's output. The original module worked. The replacement module does the same thing. The difference is that the programmer holds the replacement's interior because they constructed it. The rewrite cost is paid once. The castle it builds reduces all future change costs for that module to editing speed.

The decision to rewrite rather than annotate and fix depends on the module's constraint density. Low-constraint modules — helpers, format converters, data transformers — are cheaper to annotate and fix. High-constraint modules — where many decisions interact and each decision affects multiple other modules — are cheaper to rewrite because the castle built through rewriting covers all the interactions, while the castle built through individual fixes covers only the fixed regions.

---

## 8. The Continuing Role of the LLM

The return to programming does not eliminate the LLM from the workflow. It changes the LLM's role from code producer to typing assistant and reference tool. The LLM remains useful for specific tasks that do not require the crystal castle.

**New tools.** Diagnostic tools, debugging utilities, visualisation aids, and logging systems are new modules with clear requirements, low constraint count, and no binding to existing execution code interiors. The LLM can generate these because they are self-contained and their interface contracts are simple. A spatial logging system that records per-tile, per-thread debug entries into a ring buffer is a new module. Its constraints are stated in its specification: thread-safe staging, single-writer collection, ring buffer storage, filtered reading. The LLM generates it. The programmer uses it to observe the system whose interior they are rebuilding.

**Leaf code.** Helper functions, format conversions, data transformations, and utility operations that have clear inputs and outputs and do not interact with the system's constraint web. The LLM generates these at the programmer's direction, in search/replace format, scoped to individual functions. The programmer verifies the output against the struct contracts and accepts it. These operations do not require the castle because the constraints are fully specified in the types.

**Search and enumeration.** The LLM as a database: "enumerate the failure modes of this layer walk," "what edge cases exist for ring buffer wrap-around," "what does this function's control flow do." These queries use the LLM's training data breadth without requiring it to hold system-specific constraints. The programmer evaluates every result against their own knowledge — against the castle they are building — and discards what does not fit.

**Documentation drafting.** The LLM can draft documentation from code it reads. The programmer reviews and corrects. The documentation is not the castle. It supports future castle-building by others who will read the code, and it records constraints the programmer has resolved during the return process.

**One-shot artifacts.** Tests, scripts, configuration files, and build tooling — bounded, self-contained, verifiable outputs that do not require understanding the system's interior. These are the LLM's natural strength: low-constraint, well-represented in training data, verifiable by deterministic tools.

The LLM's role shrinks as the castle grows. Early in the return process, the programmer uses the LLM frequently for search and navigation because the castle does not exist and the LLM is faster than reading code. Late in the return process, the programmer navigates by castle and uses the LLM only for typing tasks on new leaf code. The transition from LLM-dependent navigation to castle-based navigation is itself a measure of castle construction progress.

---

## 9. The Constraint Fulfilment Boundary

This section states the theoretical contribution.

The LLM's utility boundary is not set by difficulty, line count, language choice, or model capability. It is set by the boundary between pattern recognition and constraint fulfilment.

**Pattern recognition** is the production of output that matches a known shape from training data. The LLM performs pattern recognition. Given context that activates a region of the training distribution, the LLM produces the most probable continuation — the statistical median of all code that appeared in similar contexts in the training corpus. When the most probable continuation happens to satisfy the system's constraints, the output is correct. When it does not, the output looks correct and violates a constraint the LLM cannot check.

**Constraint fulfilment** is the production of output that satisfies a specific set of interacting requirements unique to this system. Constraint fulfilment requires holding multiple constraints simultaneously and resolving them into a coherent decision. The resolution is a logical operation — checking each candidate decision against each constraint and accepting only decisions that satisfy all constraints. The LLM has no mechanism for this operation. It has no rejection step. It has no constraint store. It produces the most probable token given the context, and probability is not consistency.

At low system scale, the two converge. A small system has few constraints. The most probable pattern from training data often satisfies all of them because there are not enough constraints to create a gap between the probable and the correct. The LLM produces correct code. The programmer can use the LLM for production without building a castle because the constraint set is small enough that the struct contracts carry it entirely.

At high system scale, the two diverge. A large system has many interacting constraints. The most probable pattern increasingly violates one or more of them. The violations are silent — the output compiles, the tests pass, the behaviour looks correct — because the violated constraint is an interaction between modules, not a property of any single module. Finding the violation requires holding the interacting constraints simultaneously, which is what the crystal castle provides and what the LLM cannot do.

The transition from LLM production to direct programming is the point where the project crosses from convergence to divergence. The remaining work — fixes, improvements, extensions — requires constraint fulfilment. The LLM can only do pattern recognition. The programmer must return.

This boundary is not moved by more context. More context increases the number of tokens the model conditions on. It does not install a constraint checker. A model with a million-token window still selects the most probable next token. The probability is computed over a larger context, but probability is still not consistency. A constraint violation that is improbable in a 200,000-token context is equally improbable in a million-token context — but the system has more constraints than either context can represent, and each additional constraint is an additional opportunity for the most probable token to diverge from the correct one. The alignment problem scales with the constraint count of the system, not with the context size of the model.

---

## 10. The Compression Sequence and the Frontier

The boundary between pattern recognition and constraint fulfilment is not fixed. It moves as novel solutions are published, replicated, encapsulated, and absorbed into training data.

Every novel solution follows a compression sequence. The solution is designed by one person or a small group who hold the full crystal castle for the problem — every interacting concern, every constraint, every reason the solution must be shaped exactly this way. This is the design step. It requires the crystal castle because the solution does not exist in any training data.

The solution is then implemented. The first implementation is harder than subsequent ones because there is no reference code. The implementer builds their own castle from the design document, resolving every implementation decision against the design's constraints.

The solution is published. Others reimplement it. Each reimplementation is easier because reference code exists. The castle required shrinks because more decisions are answered by looking at existing implementations. Blog posts, tutorials, and conference talks accumulate.

Someone wraps the solution in a library. The library has an API. Using the library does not require understanding the solution's internals. The castle required shrinks to the API surface.

The library becomes a component in a framework or platform. Using it requires understanding the platform's configuration, not the solution. The castle required shrinks to configuration.

A cloud provider offers the solution as a managed service. The castle required is zero. The LLM generates the configuration file from training data.

Each step compresses the castle required to use the solution. The final step eliminates it. The design step required holding the entire constraint web. The managed service step requires holding none of it. The understanding was not removed. It was embedded in the layers of abstraction that accumulated around the original design.

Work that required a crystal castle in 1990 — file systems, TCP stacks, database query planners, garbage collectors — does not require one in 2026 because the compression sequence ran to completion for each of these. The LLM assembles them from components because thousands of implementations exist in training data. What was once frontier work is now known patterns.

Novel work — solutions that do not exist in training data — always requires a crystal castle because the design decisions have never been made and cannot be pattern-matched. A game engine whose resource system models an economy as an electrical circuit with inductance, coupling, parasitic emission, and oscillation detection is not in the training data. A thread orchestrator with blue/green arena flips, modulus-gated scheduling, and adaptive cadence timing is not in the training data. These are solutions to problems nobody else has solved this way. The LLM cannot generate them. A programmer with a crystal castle designed them.

The return to programming is therefore not a regression. It is the recognition that the project is at the frontier — the boundary of what can be assembled from known patterns — and that completing it requires constraint fulfilment that only direct programming provides. The frontier is where new solutions are created. The compression sequence runs behind it, turning each new solution into legos for the next generation. The LLM assembles the legos. It cannot create them.

---

## 11. The Conservation Law Applied

LLM production moves the cost of understanding from construction time to completion time. It does not remove the cost. The conservation law, stated in a companion paper [@HOWL-COMP-14-2026], applies directly: complexity cannot be removed, only relocated. The LLM relocated the complexity of understanding from the act of typing to the act of fixing.

The total cost of a shipped system built with LLM assistance is: production time (fast, LLM-typed, struct-constrained) plus completion time (slow, paying castle debt through rediscovery) plus maintenance time (depends on castle built during completion).

Without the LLM, the total cost would be: construction time (slower, castle built during typing) plus completion time (fast, castle exists, changes at editing speed) plus maintenance time (fast, castle persists).

The LLM moved cost from construction to completion. Whether the total is a net gain depends on the ratio of castle debt to production speed — how many interior decisions the LLM made that the programmer must rediscover before shipping, weighed against how much time the LLM saved during production.

The minimum castle debt case: a sole owner who designed every module, wrote the data model by hand, directed every LLM generation through non-agentic chat, retried until output was correct, and approved every file after reading it. Even in this case, castle debt exists. The programmer holds the data model and the architecture. They do not hold every module interior. The debt is proportional to the number of interior decisions across all LLM-generated modules.

The maximum castle debt case: agentic generation with no human direction, multiple contributors none of whom hold the full design, no hand-written data model, no struct contracts. The castle was never started. The debt is the full system. Completion may cost more than hand-writing the system from scratch, because the programmer must understand a system built by a process that held no constraints, left no rationale, and followed no specific person's design.

The debt is paid during completion, one fix at a time. Each fix builds a fragment of the castle. Each fragment reduces the cost of the next fix in the same region. The castle grows through the codebase as the programmer works through each module that needs changing. The programmer who has fixed enough bugs in enough modules eventually holds the full castle — the same state they would have had if they had typed the code themselves, built later and at higher total cost.

---

## 12. The Method After the Transition

After the return to programming, the working method stabilises into a hybrid. The programmer writes directly for high-constraint changes, uses the LLM for low-constraint typing, and uses no LLM at all for changes where the castle provides faster navigation than any external tool.

The hybrid has a characteristic shape. The programmer writes new code when the work is at the frontier — when the change requires resolving constraints that interact with other modules and the resolution must be held during construction. The programmer uses the LLM when the work is behind the frontier — when a new helper function, a format conversion, or a diagnostic tool needs to be created from a clear specification with few binding constraints. The programmer writes directly without any tool when the castle is complete for a region and the change is a small edit to a module they hold entirely.

The LLM's role in the hybrid is not code generation. It is typing assistance. The programmer knows what the code should be. The LLM types it. The programmer verifies the typing. This is the relationship described in a companion paper [@HOWL-LLM-2-2026]: the LLM is a typist with a library card — fast hands, wide but shallow reading, no understanding of the system. The programmer provides the understanding. The LLM provides the speed. The programmer never delegates understanding.

The hybrid method is slower than pure LLM production and faster than pure hand-writing. It captures the LLM's typing speed for low-constraint work while maintaining the castle-building process for high-constraint work. The constraint fulfilment boundary determines which work gets which treatment. The boundary is set by the system's constraint density at each point, not by a global rule.

Over time, the castle grows and the LLM's role shrinks. The programmer who has worked through every module holds the full system. Changes are made at editing speed. The LLM is used for typing new leaf code and for nothing else. The system is fully the programmer's — every module understood, every constraint held, every change made with full knowledge of its consequences.

This is the state that hand-writing would have produced from the start, arrived at later, through a different path. The LLM accelerated production. The return to programming built the castle that production skipped. The shipped system is the same in both cases: a system the programmer holds completely, built from their design, expressed in their code, maintainable at the speed of thought.

The difference is the path: construction-first builds the castle during production and ships from the castle. LLM-first builds the system during production and builds the castle during completion. Both paths end at the same state. The LLM path is faster to feature-complete and slower to ship. The construction path is slower to feature-complete and faster to ship. The total time depends on the project, the constraint density, and how many `NAV_BLOCKED` constants are waiting in the code.

---

## 13. Closing

The return to programming is the natural final phase of every project that uses LLMs for code production. The LLM typed the code. The programmer must now make it theirs. Making it theirs is programming — not in the sense of typing, but in the sense of holding every decision, knowing every room, navigating the entire system at the speed of thought rather than at the speed of search.

The practice is specific. Rename functions to match your mental model. Move files to match your architecture. Add comments that record design intent the LLM did not capture. Make fixes that force you through module interiors. Rewrite modules where construction is cheaper than archaeology. Build diagnostic tools that make the system's behaviour visible from outside when you cannot see it from inside. Do this until you can navigate every module without searching, change any line knowing what it will affect, and detect constraint violations through friction during editing rather than through debugging after the fact.

The crystal castle is not an optional nicety. It is the cognitive structure that makes software changeable. Without it, every change requires rediscovery. With it, every change requires only editing. The difference between rediscovery and editing is the difference between days and minutes, and that difference determines whether a system ships, whether it can be maintained, and whether it can grow to meet goals that were not planned when it was built.

The LLM was the fastest typist available. It produced a working system in less time than hand-writing would have taken. It left the programmer with a sketch instead of a castle. The sketch was sufficient for production. It is insufficient for shipping. The return to programming is the act of converting the sketch into a castle, through the code that already exists, by making every decision the programmer's own.

The castle is built only by the person who does the work. That was true before LLMs. It remains true after them. The work is programming. The return to it is not a step backward. It is the step that ships.

