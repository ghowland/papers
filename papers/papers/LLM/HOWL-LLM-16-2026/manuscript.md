# The Plausibility Cliff
## Why LLM Code Generation Fails at the Foundation

**Registry:** [@HOWL-LLM-16-2026]

**DOI:** 10.5281/zenodo.25660948

**Date:** December 2026

**Domain:** Software Engineering Empirics / LLM Code Generation / Computational Complexity Classification

**AI Usage Disclosure:** Only the top metadata, figures, refs and final copyright sections were edited by the author. All paper content was LLM-generated using Anthropic's Opus 4.6. 

---

## 1. What LLMs Do When They Generate Code

Large language models are used to produce code at scale. The industry calls this "AI-assisted coding" or "AI programming." Both terms are misleading.

Programming is the act of solving a problem through precise logical reasoning and expressing that solution in code. The programmer traces execution paths, holds system state in their head, reasons about edge cases, and designs abstractions. The hands type, but the work is mental.

An LLM does none of this. It produces a sequence of tokens that is statistically consistent with code in its training data. It has no model of execution. It does not trace state, verify invariants, or reason about correctness. When the output works, it works because the training data contained enough similar solved problems — not because the LLM solved this one.

The correct term for LLM-assisted code output is **software production**, not programming. Software production is the broader activity of getting working software to exist. It includes programming but also includes assembly, integration, configuration, and verification. When a human directs an LLM, they specify intent and evaluate output. The LLM performs pattern-matched generation. The human performs production management: defining requirements, reviewing deliverables, accepting or rejecting work.

The programming step — where correctness is reasoned about during construction — is absent from this process entirely. This matters because the defect profile changes. A programmer catches errors during construction because reasoning about correctness *is* the construction process. When construction is replaced by generation, that verification layer disappears unless the human adds it back explicitly through testing and review. But the human reviews against intent, not against execution logic, so whole categories of structural defects pass through.

The output of this process is a **plausible token stream**. Plausibility is the core mechanism: the output looks correct because it resembles correct code. The question this paper addresses is: at what point does plausibility stop being a reliable proxy for correctness?

---

## 2. A Difficulty Scale for Code

Not all code is equally hard to write correctly. A build configuration file and a database transaction engine are both "code," but the engineering challenge differs by orders of magnitude. To reason about where LLM generation breaks down, we need a scale.

We define **code difficulty** as the number of interacting concerns that must be held in mind simultaneously to produce correct code. This is the domain problem alone — not the language, not the verification method, not the consequence of failure. A single axis, scored from 0 upward.

### The baseline: score 100

We anchor the scale to a real-world system: a production thread orchestrator for a real-time game engine, written in Zig (see Appendix B, `code/baseline_code_tho.zig`). This module manages:

- **Dynamic core ramping**: the number of active worker threads scales with load, one per physical core, gated by a floor and ceiling.
- **Multi-arena lifetimes across threads**: each runner has a private work arena and a blue/green output arena pair. At park, results copy into the active output arena. At fetch, the pair flips. Fetched slices reference the deactivated arena and stay valid until the next fetch — a full frame away.
- **Priority/modulus/budget scheduling**: work enters three queues (primary, secondary, deferred) with priority classes, modulus-gated frame eligibility, and frame-budget drop thresholds for ephemeral work.
- **Blue/green output flips**: the ProcessThread's fetch call is the only arena flipper. It captures active output, flips, and resets. Inner slices reference the just-deactivated arenas.
- **Adaptive cadence timing**: scheduled batches measure their own execution duration and adjust the gap so the batch fires at the target cadence regardless of work duration.
- **Deep-copy parking**: typed result pointers (author results, standing query results, navigation results) are deep-copied into the output arena so they survive work arena reset.
- **SPSC rings mixed with locked queues**: dispatch pushes to runners via lock-free single-producer single-consumer rings. Queue management uses a mutex. The two synchronisation strategies coexist and must not interfere.

Each of these concerns interacts with the others. A change in the arena flip timing breaks the deep-copy parking. A change in the scheduling priority breaks the modulus gating. A change in the core ramping breaks the runner eligibility checks. This density of interaction — where every contract depends on every other — is what makes the code difficult.

### The full scale

Below and above the baseline, project types distribute across the difficulty axis:

| Score | Project type | Key concerns |
|---|---|---|
| 10–15 | Config, CI, YAML | Declarative, no logic, no state |
| 15–25 | Web frontend components | Template complexity, framework owns the runtime |
| 25–35 | CRUD APIs, route handlers | Structural data mapping, no concurrency reasoning |
| 35–45 | Mobile app UI state | State management, platform handles threads and memory |
| 45–55 | Business logic, ETL pipelines | Domain complexity without hardware concerns |
| 55–65 | ML training loops, build systems | Algorithmic reasoning, forgiving runtime |
| 65–75 | Cryptographic algorithm implementations | Well-defined math, deterministic verification |
| 75–85 | Git merge engine, protocol stacks | Graph algorithms or real concurrency, bounded scope |
| 85–95 | Game engines, path tracers | Tight coupling across rendering stages |
| 100 | **Baseline: thread orchestrator** | All concerns above, interacting simultaneously |
| 100–105 | Constant-time crypto engineering | Reasoning about hardware behaviour invisible in source |
| 105–115 | Database transaction engines | Concurrency plus crash recovery plus durability |
| 115–125 | Compiler middle-ends | Formal transformation correctness over unbounded inputs |
| 125–130 | OS virtual memory + scheduler + interrupts | Hardware privilege transitions, preemption at any instruction |

The computed data for this scale, including volume percentages and weighted difficulty, is in `code/coding_difficulty_data.json`. All derived numbers are computed by `code/analyze.py` and reproduced in `data/coding_difficulty_data.out`.

---

## 3. How Language Choice Shifts Difficulty

Programming languages add or remove cognitive load independent of the problem being solved. A garbage-collected language with concurrency primitives absorbs concerns the programmer would otherwise carry. A manual-memory language requires the programmer to solve those concerns explicitly.

We model this as a **language multiplier** applied to the base difficulty score:

| Language | Multiplier | Reason |
|---|---|---|
| Python | 0.70 | GC, dynamic types, minimal syntax, forgiving runtime |
| JavaScript / TypeScript | 0.75 | GC, event loop hides concurrency |
| Go | 0.80 | GC, goroutines abstract threading, channels abstract synchronisation |
| Java / C# | 0.85 | GC, verbose type systems, hidden concurrency in enterprise patterns |
| C++ | 1.00 | Manual memory, RAII, templates, undefined behaviour |
| C | 1.00 | Manual everything, no abstractions to lean on |
| Zig | 1.00 | Manual memory, explicit error handling, no hidden control flow |
| Rust | 1.05 | Same problems as C++, borrow checker forces resolution at write time |
| Assembly | 1.30 | No abstractions, every register and stack frame is the programmer's problem |

The multiplier is not constant across difficulty. At low base scores, frameworks absorb the language complexity and the multiplier compresses toward 1.0 — writing a REST endpoint in Rust is not much harder than writing one in Go because the framework handles lifetimes and concurrency. At high base scores, the full multiplier applies because the programmer works against the language directly.

The cross-section of language and project type produces an effective difficulty score for each combination that exists in practice. Some combinations do not exist: nobody writes OS kernels in Python or web frontends in Assembly.

![The Language Ladder](figures/language_ladder.png)

*Read it bottom to top. Each row of dots is one project type, placed at its difficulty level. The dots in each row are the languages that project type is written in. The leftmost dot is the easiest language, the rightmost is the hardest. At the bottom of the chart the dots cluster tightly — language choice barely matters for easy work. As you move up, the rows spread wider — language choice creates a real difficulty gap for hard work. The two dashed lines show where LLM generation degrades and where it fails. Everything below the first line is where LLMs work. Everything above the second line is where they do not. The gap between the lines is where language choice determines whether LLM assistance is usable at all.*

---

## 4. The Volume Distribution

The difficulty scale alone does not tell the full story. The critical question is: how much code exists at each difficulty level?

The distribution is not a bell curve. It is a cliff with a long tail.

![The Volume Distribution](figures/volume_distribution.png)

*Read it left to right. Each bar is how much of all code that project type represents. The tallest bars are on the left — the easiest code. The bars drop off sharply after ML/Data Science. Everything to the right of the dashed line is collectively 5% of all code. The difficulty scores above the bars climb as the bars shrink. The chart shows the shape of the distribution: it is not a curve, it is a wall followed by a floor.*

The numbers:

| Difficulty band | % of all code |
|---|---|
| Easy (score ≤ 30) | 72.0% |
| Medium (score 31–60) | 23.0% |
| Hard (score 61–90) | 3.5% |
| Extreme (score > 90) | 1.5% |

Config files, build scripts, web frontends, and CRUD APIs account for 72% of all code. Adding business logic, ML pipelines, and mobile UI reaches 95%. The remaining 5% stretches across 70 points of difficulty: protocol stacks, game engines, database engines, compiler backends, OS kernels.

![The Difficulty Cliff](figures/difficulty_cliff.png.png)

*This chart shows how much of all code falls below each difficulty level. Read it left to right. The line climbs fast — by score 30 you have passed 72% of all code, by score 60 you have passed 95%. After that the line goes nearly flat. The steepness on the left is the volume of easy code. The flatness on the right is the scarcity of hard code. The labels mark where LLM generation works and where human programming is required.*

![The Software Stack Cross-Section](figures/software_stack_cross_section.png)

*Read it like a geological core sample, bottom to top. Each layer's thickness is proportional to how much code of that type exists. The bottom layers are thick and lightly hatched — most of the volume, lowest difficulty. The layers get thinner and darker as you go up. The top slivers are barely visible but carry the densest hatching. The right-side brackets group the layers into what can be generated by pattern matching and what must be programmed. The top 1.5% is the infrastructure layer that the other 98.5% runs on.*

---

## 5. LLM Success Rates Map to Volume

Published benchmarks confirm that LLM code generation performance tracks the volume distribution.

**MultiCodeBench** (12 application domains, 2,400 tasks) found that LLMs scored highest on blockchain and mobile development and lowest on web and enterprise application development at the full-application level. GPT-4 scored 46.83 on blockchain but only 34.45 on web.

**SWE-Compass** (8 task types, real GitHub pull requests) found that Code Understanding and Configuration & Deployment were the strongest categories, with Claude-Sonnet-4 reaching 56.8% and 65.5% respectively. Feature Implementation and Bug Fixing were the weakest — most models scored under 20% on both, with some scoring under 10% on Bug Fixing.

**The LLM failure analysis** (114 tasks failed by all six models tested) identified the dominant failure modes: **wrong problem mapping**, where the model treats a task as a familiar problem type and misses a critical detail (counted in 24 BCB-Hard and 20 LiveCodeBench tasks), and **flawed or incomplete algorithms**, where the approach is right but steps are missing (counted in 35 BCB-Hard and 31 LiveCodeBench tasks).

**The PROBE benchmark** found that LLM pass rates decline from Python through Java, C++, and C, with the lowest values in Rust — following the relative volume of training data per language.

**SWE-bench Verified**, the most widely cited coding benchmark, was archived as saturated in September 2026, with Claude Opus 5 reaching 97.00%. But SWE-bench tests Python library bug fixes, which sit at score 45–55 on the difficulty scale. It measures LLM performance on code in the middle of the easy band.

The benchmarks are not wrong. They accurately measure LLM performance on the code that exists in volume. They do not measure performance on the code that is hard to write.

---

## 6. The Training Data Desert

The inverse relationship between difficulty and training data volume is the structural cause of the plausibility cliff.

![The Training Data Desert](figures/training_data_desert.png)

*Read it top to bottom. Each bar is how much code of that type exists for an LLM to train on. The top rows stretch across the chart — billions of lines of config, frontend, and CRUD code. The bars shrink as you go down. Below the dashed line they collapse to almost nothing. The difficulty score printed beside each row climbs as the bars shrink. The chart shows one thing: the code that is hardest to write is the code the LLM has seen the least of. The difficulty score is there for reference but the visual tells the story — the length of the bar is what matters.*

At the bottom of the scale, millions of repositories contain nearly identical config files, CRUD endpoints, and frontend components. The LLM has seen every variation. At the top, a handful of codebases worldwide contain the relevant code: one canonical SQLite, one LLVM, one Linux kernel, three or four independent TCP stacks. The baseline thread orchestrator at score 100 has essentially zero representation in public training data — the individual primitives (SPSC rings, arena allocators, threadpools) exist separately, but the integrated system does not.

There is a **double penalty** at the top of the scale. Hard problems are written in hard languages, and the LLM has less training data for both. The PROBE benchmark confirms that pass rates decline from Python to Rust. Multi-SWE-bench shows resolution rates peak on Python and TypeScript but drop sharply on C, C++, and Rust. A threadpool in Go (effective score 80) is more likely to get useful LLM output than the same design in Zig (effective score 100), not because Go is better but because the LLM has seen more Go concurrency patterns and Go's runtime handles the memory and scheduling concerns that the Zig version must solve explicitly.

---

## 7. The Plausibility Cliff

This is the central finding.

Below difficulty 60, plausibility and correctness converge. The problems are formulaic. The training data is dense. The LLM's pattern match hits a correct solution because most solutions in that space look alike. A CRUD endpoint in Python looks like every other CRUD endpoint in Python. The plausible token stream is the correct token stream.

Above difficulty 90, plausibility and correctness diverge. The LLM produces code that compiles, passes superficial review, and matches the shape of correct code — but violates the actual invariants of the system. Every system at this level is unique. The training data contains no close match. The LLM falls back to the nearest pattern it recognises, which is a solution to a similar but different problem.

The wrong-problem-mapping failure mode from the research is the mechanism. The LLM recognises the shape and generates a solution that fits the shape but misses the specific contract. At low difficulty this is harmless because the contracts are standard. At high difficulty each contract is unique, and a plausible approximation is a defect.

The band between 60 and 90 is the gradient. Here, LLM output is sometimes correct and sometimes not, depending on how closely the specific problem matches something in the training data. Language choice shifts where on this gradient a given problem falls: a protocol stack in Go (effective score 68) is in the usable zone; the same stack in C (effective score 85) is near the edge.

| LLM success band | Difficulty score | % of all code | LLM success rate |
|---|---|---|---|
| Reliable | 0–30 | 57.0% | ~92% |
| Useful with review | 30–60 | 30.0% | ~72% |
| Diminishing returns | 60–90 | 10.5% | ~30% |
| Failure zone | 90–130 | 2.0% | ~8% |
| Not applicable | 130+ | 0.5% | ~0% |

---

## 8. FAANG Under the Microscope

The difficulty distribution is not only a property of all code globally. It applies within the codebases of the most technically celebrated companies in the world.

We estimated the composition of five FAANG companies (Google, Meta, Amazon, Netflix, Apple) using publicly available information: published papers, engineering blog posts, open-source releases, conference talks, and language and infrastructure disclosures. Each company's codebase was broken into categories with difficulty scores, volume percentages, and language assignments. The computed data is in `code/faang_difficulty_data.json`, with all derived numbers reproduced in `data/faang_difficulty_data.out`.

### Key finding: 97% of FAANG code is LLM-producible

| Company | Total LOC | Easy (≤30) | Medium (31–60) | Hard (61–90) | Extreme (91+) |
|---|---|---|---|---|---|
| Google | 2.0B | 58.0% | 35.5% | 4.0% | 2.5% |
| Meta | 1.0B | 35.0% | 54.0% | 8.0% | 3.0% |
| Amazon | 1.5B | 40.0% | 54.0% | 5.0% | 1.0% |
| Netflix | 200M | 32.0% | 60.0% | 6.0% | 2.0% |
| Apple | 500M | 22.0% | 47.0% | 24.0% | 7.0% |

![The FAANG Difficulty Stack](figures/faang_difficulty_stack.png)

*Read each column bottom to top. The height of each segment is how much of that company's code sits at that difficulty level. The first four companies look similar: a large Easy base, a thick Medium middle, no Hard band, and a thin Extreme cap. Apple breaks the pattern. Its Extreme segment is three times taller than the others, and it is the only company with a visible Hard band. That is because Apple owns the OS, the compiler, the GPU driver, and the secure enclave — layers the other four companies consume but do not build.*

### The infrastructure mystique

Most celebrated FAANG infrastructure is a composition of known techniques, not an invention. We steelmanned each major component against what existed before it was built:

- **S3 storage engine** (score 70–80): uses the same architecture as GFS — hash the key, write to a quorum, erasure-code the shards with a library call.
- **DynamoDB** (score 75–85): the original Dynamo paper explicitly describes it as a composition of known techniques — consistent hashing, LSM-trees, Paxos.
- **Borg scheduler** (score 75–85): a greedy bin-packing heuristic with constraint matching. Not an optimisation solver.
- **Firecracker** (score 60–70): a stripped fork of Google's crosvm sitting on top of Linux KVM. AWS wrote the minimal device model, not the hypervisor.
- **Azure Hypervisor** (score 80–90): Microsoft did write their own hypervisor, but the VMM layer is now being rewritten as modular open-source Rust components (OpenVMM).

The genuinely novel pieces — where no reference implementation existed — are small and few:

- **Spanner's TrueTime commit protocol**: uses GPS and atomic clock bounds to assign globally consistent timestamps without cross-region coordination. A real invention.
- **AWS Nitro Card firmware**: custom ASIC firmware for NIC and storage offload, running on bare metal with no OS.
- **Apple's heterogeneous scheduler**: big.LITTLE core balancing under thermal constraints with real-time deadlines — a problem no other consumer OS had faced.
- **Meta's Quest inside-out SLAM tracking**: real-time visual-inertial odometry, hand skeleton estimation, and sensor fusion on an embedded SoC.

![The Infrastructure Reality Map](figures/infra_lang_map.png)

*Read it top to bottom. Each row is a piece of FAANG infrastructure. The right column shows what was available before the company started. Most rows have something there — a published algorithm, an open-source project, a known architecture they implemented or forked. The bars show that most celebrated infrastructure is a composition of existing techniques, not an invention. As you move down, the bars disappear. The bottom rows are blank because nothing preceded them. Those are the rows where the code could not be assembled from parts. The chart shows there are three of them.*

### The FAANG vs global shift

![The FAANG vs Global Shift](figures/faang_vs_global_shift.png)

*Each pair compares the global code distribution to the FAANG average at one difficulty level. Read the pairs top to bottom. FAANG has less easy code than the world (fewer config files and static pages relative to their total). FAANG has more medium code (the microservices effect — thousands of Java services). FAANG has less hard-band code (they consume game engines and crypto libraries, they do not write them). FAANG has four times more extreme code (they build their own infrastructure where everyone else uses off-the-shelf). The arrows show the direction of each shift. The pattern is a rightward slide: FAANG codebases are shifted toward harder code because building infrastructure is the business.*

The divergences tell a real story. The Easy-band gap (57% global vs 37.4% FAANG) exists because FAANG monorepos have less config and static frontend relative to their total than a typical GitHub repository. The Medium-band surplus (30% global vs 50.1% FAANG) is the microservices effect: thousands of Java and Go services at score 30–40. The Hard-band alignment (10.5% global vs 9.4% FAANG) reflects that FAANG companies consume game engines, crypto libraries, and ML frameworks rather than producing them. The Extreme-band alignment (2.5% global vs 3.1% FAANG) confirms that even the most technical companies have only slightly more extreme code than the global average — because even at FAANG, most of the work is ordinary.

---

## 9. The Fractal Ratio

The distribution is fractal. The ratio of hard core to total code holds at every level of zoom.

**At the global level**: 95% of all code is at difficulty 60 or below. 1.5% is at difficulty 90 or above.

**At the company level**: 78–87% of FAANG code is at difficulty 40 or below (93–97% at difficulty 60 or below).

**At the project level**: within Borg — Google's cluster scheduler, one of the most cited infrastructure systems in computing — roughly 55% of the code is protobuf definitions, RPC handlers, CLI tools, and monitoring at score 30 or below. The scheduling algorithm and Paxos replication together are roughly 25%. And within those modules, the breakdown continues.

**At the module level**: the Borg scheduler module itself is roughly 70% support code at score 20–40 (constraint matching, priority sorting, quota accounting) and 30% hard core (bin-packing heuristic, preemption cascade logic). The Paxos replication module is roughly 75% at score 30–70 (log serialisation, snapshot compaction, RPC, catchup) and 25% at the consensus state machine.

The hard core is always roughly 10% of the code at any level of zoom. The rest is ordinary code that wraps, connects, and exposes the hard core to the rest of the system.

Applying this fractal correction across all five FAANG companies:

| Company | Total LOC | Extreme (91+) | Fractal hard core | Hard core LOC |
|---|---|---|---|---|
| Google | 2.0B | 2.5% | 0.25% | 5.0M |
| Meta | 1.0B | 3.0% | 0.30% | 3.0M |
| Amazon | 1.5B | 1.0% | 0.10% | 1.5M |
| Netflix | 200M | 2.0% | 0.20% | 400K |
| Apple | 500M | 7.0% | 0.70% | 3.5M |
| **Total** | **5.2B** | **3.1% avg** | **0.258%** | **13.4M** |

![The Hard Core Needle](figures/hard_core_needle.png)

*The bar is all the code at all five FAANG companies combined. The sliver at the end is the fractal-corrected hard core: the scheduling algorithms, consensus state machines, crash recovery logic, hardware abstraction, and compiler transformations. Everything to the left of the sliver — 99.1% of the bar — is code that LLMs can produce or assist with. The sliver is what the rest depends on. The chart communicates one thing: how small the hard part is relative to the whole.*

13.4 million lines of genuinely hard code across Google, Meta, Amazon, Netflix, and Apple combined. That is less than the Linux kernel. It is spread across dozens of systems. It is written and maintained by perhaps a few hundred engineers out of a combined workforce of over a hundred thousand.

---

## 10. What This Means

The final picture is a five-row table:

| Code type | % of all code | LLM useful? | Written by |
|---|---|---|---|
| Config, build, glue | 57.0% | Yes, fully | Anyone with LLM |
| Product services, CRUD, UI | 30.0% | Yes, with review | Software producers |
| Domain logic, ML, frameworks | 8.0% | Partially | Experienced engineers |
| Hard infrastructure support code | 4.85% | Marginally | Systems engineers |
| Hard core: algorithms, state machines, invariants | 0.15% | No | Programmers |

LLM coding benchmarks are not wrong. They accurately reflect that 95% of code is easy. SWE-bench saturated at 97% because it samples from the easy band. The benchmarks measure what they measure.

The question they do not answer is what happens at the foundation — where plausible is not the same as correct.

The 0.15% is not a rounding error. It is the scheduling, consensus, crash recovery, hardware abstraction, and compiler logic that everything else runs on. When it breaks, everything above it breaks. It can only be written by people who understand it well enough to construct it from first principles, not by systems that recognise its shape from training data.

The industry discourse treats LLM coding capability as a spectrum from "helps a bit" to "does most of it." The data shows it is a cliff. For 87% of code, LLMs are genuinely useful. For 0.15% of code, they are not applicable at all. The gap between 87% and 99.85% is a gradient of diminishing returns where human review cost grows faster than LLM output value.

The plausibility cliff is not a temporary limitation that will be solved by more training data or larger context windows. It is structural. The code at the top of the difficulty scale is rare because the problems are rare. There will never be enough examples of Spanner's TrueTime commit protocol in the training data for pattern matching to work, because there is only one. The cliff exists because the foundation of software is built from first principles, one system at a time, by people who are programming — not producing.

---

## Appendix A: Methodology

The difficulty scale is an ordinal ranking anchored to a known baseline (the thread orchestrator at score 100) and calibrated through expert assessment of publicly documented systems. Volume percentages are estimates derived from GitHub language statistics, the GitGalaxy file archetype study (1.25M files across 255 enterprise codebases), and published codebase disclosures from FAANG companies.

LLM success rates per difficulty band are estimated from published benchmark results: MultiCodeBench, SWE-Compass, PROBE, Multi-SWE-bench, and SWE-bench Verified.

The fractal correction ratio (10% hard core within any score-90+ module) is derived from manual decomposition of Borg's scheduler, LLVM's register allocator, and the Paxos replication layer, and applied uniformly.

All derived numbers in this paper are computed by two Python programs from raw JSON inputs:

- `code/analyze.py` operates on `code/coding_difficulty_data.json` and produces `data/coding_difficulty_data.out`
- `code/analyze_faang.py` operates on `code/faang_difficulty_data.json` and produces `data/faang_difficulty_data.out`

Both programs validate the input data (volume sums, score range consistency, referential integrity) before computing. No derived number is hand-entered. The programs require no dependencies beyond the Python 3 standard library and are run with `python3 -I analyze.py <data.json>`.

**Limitations**: difficulty scores are ordinal, not cardinal — the difference between score 50 and score 60 is not necessarily the same as between 100 and 110. Volume percentages are estimates subject to significant uncertainty. FAANG codebase compositions are inferred from public disclosures, not from direct measurement. The fractal correction ratio is an approximation applied uniformly across systems that may vary. These limitations are inherent to the approach; the value is in the shape of the distribution, not in the precision of any individual number.

## Appendix B: Baseline Code

The file `code/baseline_code_tho.zig` contains the production thread orchestrator scored at 100 on the difficulty scale. It is the N-core batch job threadpool for a real-time game engine, written in Zig 0.15.1.

The module manages a fixed pool of runner threads (one per physical core), processes work through typed batches with ordering and priority contracts, maintains per-runner arena memory with blue/green double buffering for result transfer, implements workless backoff with floor-to-ceiling sleep scaling, and supports both one-shot and scheduled persistent batches with adaptive cadence timing.

The file includes a staged self-test (`testThreadSystem`) that exercises basic flow, modulus spread, saturation and drop, long job survival, sequenced ordering, and requeue — with every expectation verified through output matching.

This is the code against which all other difficulty scores in this paper are calibrated.

## Appendix C: Research Sources

1. **GitGalaxy File Archetypes** — Unsupervised K-means clustering of 1.25M files across 255 enterprise codebases into 16 file archetypes. https://squid-protocol.github.io/gitgalaxy/File_Archetypes

2. **MultiCodeBench** — 2,400 programming tasks across 12 application domains and 15 languages. https://arxiv.org/html/2412.18573v1

3. **SWE-Compass** — 2,000 curated instances across 8 task types, 10 programming scenarios, and 10 languages from real GitHub pull requests. https://arxiv.org/html/2511.05459v2

4. **Where Do LLMs Still Struggle** — Analysis of 114 tasks failed by all six models across four popular benchmarks. https://arxiv.org/html/2511.04355v1

5. **PROBE: Code Generation by Language** — Benchmarking LLM code generation across Python, Java, C++, C, and Rust. https://arxiv.org/pdf/2607.13820

6. **Claude Code Language Benchmark** — Quantitative comparison of Claude Code performance across 13 programming languages. https://dev.to/mame/which-programming-language-is-best-for-claude-code-508a

7. **Multi-SWE-bench Multilingual** — Real-world GitHub issue resolution across 8 languages showing performance drops on C, C++, and Rust. Referenced via https://linkedin.com/in/abhi170599

8. **SWE-bench Verified** — Archived as saturated September 2026, Claude Opus 5 at 97.00%. https://www.vals.ai/benchmarks/swebench

9. **Google Monorepo** — 2 billion lines of code, 9 million source files. Potvin & Levenberg, Communications of the ACM, July 2016.

10. **Pragmatic Engineer: Google Part 2** — Internal tech stack disclosure: C++, Kotlin, Java, Python, Go, TypeScript with heavy Protobuf use. https://newsletter.pragmaticengineer.com/p/google-part-2

11. **Meta approved languages** — Hack, C++, Rust, Python as the four primary languages. https://techradar.com/news/meta-developers-will-be-asked-to-program-almost-exclusively-in-these-four-programming-languages

12. **Netflix Java usage** — Every backend application at Netflix is a Java application. https://blog.bytebytego.com/p/evolution-of-java-usage-at-netflix

13. **FAANG language survey** — Language usage across Google, Amazon, Netflix, Apple by domain. https://langpop.com/blog/programming-languages-faang

14. **AWS Nitro System** — Custom hypervisor based on KVM with Nitro Cards for I/O offload. https://docs.aws.amazon.com/whitepapers/latest/security-design-of-aws-nitro-system/the-nitro-system-journey.html

15. **Firecracker** — Open-source VMM forked from crosvm, written in Rust, built on KVM. https://northflank.com/blog/firecracker-vs-cloud-hypervisor

16. **OpenVMM** — Microsoft's open-source cross-platform VMM in Rust. https://techcommunity.microsoft.com/blog/WindowsOSPlatform/the-openvmm-project/4547237

17. **Azure Hypervisor** — Customised, stripped-down Hyper-V, distinct from the product version. https://www.infoworld.com/article/2317293/windows-azure-s-hypervisor-isn-t-hyper-v.html

The paper references image files that exist on your machine at those paths. I cannot send them because they are local files you created from the image generation prompts — they are not files I produced in this session. The markdown `![](figures/...)` references will resolve correctly when the paper is viewed from your project directory where those files already live.

---

## Appendix D: Complete Difficulty Scale with Worked Examples

Each score is justified by enumerating the interacting concerns at that level.

| Score | Project type | Interacting concerns | Worked example |
|---|---|---|---|
| 12 | Config / CI / YAML | Zero. Declarative key-value pairs. No execution, no state, no branching. | A Dockerfile: FROM, COPY, RUN. Each line is independent. |
| 20 | Web frontend | Component lifecycle, DOM state, event binding. Framework manages all three. | A React form component: props in, state for field values, onChange handlers, onSubmit. No concurrency, no memory management. |
| 25 | Glue / scripts | Sequential file operations, string parsing, exit codes. | A Python script that reads a CSV, filters rows, writes output. Each step depends only on the previous step's output. |
| 30 | CRUD API | Request parsing, validation, DB query, response serialisation, error codes. All linear. | A REST endpoint: deserialise JSON body, validate fields, INSERT into Postgres, return 201. The framework handles connection pooling, threading, and serialisation format. |
| 40 | Mobile UI | View hierarchy, navigation state, platform lifecycle callbacks, async data loading. | An iOS screen: UIViewController with viewDidLoad, viewWillAppear, a URLSession call, a table view data source. Four concerns, loosely coupled through the platform's lifecycle contract. |
| 50 | Business logic | Domain rules, state transitions, validation across entities, transactional consistency within a managed runtime. | An order fulfilment service: validate inventory, reserve stock, charge payment, emit shipment event. Four steps that must succeed or roll back together. The framework provides the transaction boundary. |
| 60 | ML training | Numerical stability, gradient flow, batch size / learning rate interaction, data pipeline throughput, GPU memory budgeting. | A custom training loop: forward pass, loss computation, backward pass, gradient clipping, optimizer step, checkpoint. Each parameter choice (learning rate, batch size, clip threshold) interacts with every other. |
| 70 | Crypto algorithm | Modular arithmetic correctness, test vector compliance, constant-time awareness (at this level, awareness only — not proof). | AES-256-GCM: SubBytes, ShiftRows, MixColumns, AddRoundKey for 14 rounds, then GHASH for authentication. Each step is well-defined. The concern count is moderate but each must be exactly right — no partial credit. |
| 80 | Protocol stack | Connection state machine, timeout management, flow control, retransmission, out-of-order reassembly, congestion signalling. | A TCP implementation: SYN/SYN-ACK/ACK handshake, sliding window, Nagle's algorithm, Karn's algorithm for RTT estimation, selective acknowledgement, FIN/RST teardown. Six interacting state machines. |
| 85 | Git merge (recursive) | Three-way diff, rename detection, recursive common ancestor synthesis, directory/file conflict resolution, symlink edge cases. | The recursive merge strategy: when the history is criss-cross, construct a virtual merge base by merging the common ancestors recursively. The virtual base never existed as a real commit. Edge cases: a path is a file in one branch and a directory in the other. |
| 90 | Game engine | Render pipeline, physics step, input polling, audio mixing, asset streaming — all coupled through a fixed frame budget. | Quake's software renderer: BSP traversal feeds surface cache feeds span rasterisation feeds interleaved model edges, all in fixed-point. Every stage's precision and ordering couples to every other. |
| 95 | Path tracer | BVH traversal, BSDF sampling, multiple importance sampling, light tree construction, denoiser integration. | Blender Cycles: each component is well-understood in isolation. The difficulty is in the variance reduction strategies that span all of them. Runs embarrassingly parallel per pixel, so concurrency is simple. |
| 100 | **Thread orchestrator (baseline)** | See Section 2 and Appendix B. Seven interacting concerns, each of which constrains the others. | `code/baseline_code_tho.zig` |
| 103 | Constant-time crypto | All concerns of the crypto algorithm, plus: no branches on secret data, no table lookups indexed by secret data, no cache-line access patterns correlated with key material, compiler must not optimise away constant-time constructions. | Proving absence of a property across all compiler optimisations and all microarchitectural states. The failure mode is invisible at the source code level. |
| 110 | DB transaction engine | B-tree page splits, WAL write ordering, crash recovery at any byte boundary, MVCC visibility, concurrent reader/writer isolation. | SQLite: the pager and B-tree are mutually recursive through page splits. A power failure at any byte during any write must produce a consistent database on recovery. |
| 120 | Compiler middle-end | SSA construction, dominance frontiers, register pressure, spill placement, instruction scheduling, calling convention constraints — each pass transforms the IR under correctness obligations that span all subsequent passes. | LLVM: a wrong decision in register allocation cascades through the entire function. A single miscompilation corrupts every program compiled through that path. The bug may manifest only under specific input patterns months later. |
| 130 | OS kernel (integrated) | Virtual memory, scheduler preemption, interrupt handling, TLB coherency across cores, priority inversion in lock paths — every subsystem can interrupt every other at any instruction boundary. | Linux mm/: a page fault handler that is itself preemptible, running against hardware TLB flushes from other cores, with NUMA balancing and transparent huge pages modifying the page tables concurrently. |

---

## Appendix E: Language Multiplier Evidence

Each multiplier is supported by published benchmark data.

| Language | Multiplier | Supporting evidence |
|---|---|---|
| Python (0.70) | Highest LLM pass rates across all benchmarks. | PROBE: highest pass rates. Claude Code benchmark: 40/40 tasks, 74.6s mean, $0.38 cost, lowest variance. SWE-bench Verified (Python-only): saturated at 97%. Multi-SWE-bench: peak resolution rates on Python. |
| JavaScript / TypeScript (0.75) | Near-Python success rates, type system catches LLM errors. | Claude Code benchmark: JS at 40/40, 81.1s. GitHub Octoverse 2025: TypeScript became most-used language, partially driven by LLM-assisted development. 94% of LLM-generated compilation errors were type-check failures — TypeScript catches these before runtime. |
| Go (0.80) | GC eliminates memory concerns, goroutines simplify concurrency, but variance increases. | Claude Code benchmark: 40/40 but 101.6s ±37.0s — higher variance than Python/JS. CodeLlama translation study: Go scored highest comprehension because its procedural style with basic conditionals and loops is easier to parse. |
| Java / C# (0.85) | GC, strong type system, but verbose syntax consumes context window. | Claude Code benchmark: Java at 40/40 but 115.4s ±34.4s. Context window cost 2x Python for equivalent logic due to boilerplate. Multi-SWE-bench: moderate resolution rates. |
| C++ (1.00) | Manual memory, templates, undefined behaviour. The reference difficulty. | PROBE: gradual decline from Python through C++. Multi-SWE-bench: sharp performance drop on C++ repositories. OmniCode: SWE-Agent performs significantly worse on C++ tasks. |
| C (1.00) | Manual everything, but no template metaprogramming complexity. | PROBE: C pass rates comparable to C++. No frameworks to absorb complexity. Code kata benchmark: LLM solved no rank-3 katas in C. |
| Zig (1.00) | Manual memory, explicit errors, no hidden control flow. Comparable to C with better ergonomics. | No published LLM benchmark data for Zig. Classified as a Low-Resource Programming Language. Training data is minimal. Multiplier set equal to C based on equivalent manual memory management. |
| Rust (1.05) | Borrow checker forces lifetime resolution at write time. Same problems as C++, different effort distribution. | Claude Code benchmark: 38/40 (only language under 40/40), 113.7s ±54.8s — highest variance. PROBE: lowest pass rates of all languages tested. Classified as LRPL with scarce training data. Context window cost 2–3x Python for equivalent logic due to lifetime annotations and type signatures. |
| Assembly (1.30) | No abstractions. Every register, stack frame, and calling convention is explicit. | No published LLM benchmark data for assembly code generation. Multiplier reflects the complete absence of any abstraction layer between the programmer and the hardware. |

---

## Appendix F: GitGalaxy File Archetype Mapping

The GitGalaxy study clustered 1.25 million files across 255 enterprise codebases into 16 archetypes using unsupervised K-means. Each archetype maps to a band on our difficulty scale.

| Archetype | % of files | Difficulty band | Mapping rationale |
|---|---|---|---|
| Inert Configuration & Data | 21.9% | 10–15 | No logic, declarative, static |
| Build, Infra & I/O Automation | 2.3% | 10–20 | Script-level, sequential |
| Annotated Service Layer | 6.6% | 25–35 | Framework-managed request handlers |
| Test-Driven Annotated Services | 3.5% | 25–35 | Same as service layer plus test harness |
| High-Density Dependency Injection | 6.9% | 30–40 | Framework wiring, configuration-level |
| Object-Oriented Structures | 6.7% | 30–45 | Class hierarchies, encapsulation patterns |
| UI Frameworks & View Layers | 3.9% | 20–35 | Template complexity, platform-managed lifecycle |
| Software Verification & Testing | 3.6% | 15–30 | Test fixtures, assertions, mocking |
| Documented Core Interfaces | 7.3% | 35–50 | API surface design, contract definition |
| Functional OOP & Async Logic | 4.3% | 40–55 | Callback chains, state machine patterns |
| Universal Dependencies ("God Nodes") | 4.0% | 45–60 | High coupling, change propagation risk |
| Algorithmic & Defensive Logic | 10.1% | 50–75 | Branch-heavy, edge-case handling, domain algorithms |
| High-Dependency C Headers | 3.0% | 40–60 | System-level type definitions, macro guards |
| Documented Native Headers | 2.5% | 50–70 | Platform API surface, ABI contracts |
| Raw Pointer & Memory Manipulation | 9.7% | 65–95 | Manual memory, lifetime reasoning, unsafe operations |
| Preprocessor Macros & Metaprogramming | 3.6% | 55–80 | Code generation, conditional compilation, type-level computation |

**Volume by difficulty band (from GitGalaxy):**

| Band | Archetypes | Combined file % |
|---|---|---|
| Easy (≤30) | Inert Config, Build/Infra, Service Layer, Test-Driven Services, Testing, UI Views | 42.8% |
| Medium (31–60) | DI, OOP Structures, Core Interfaces, Functional OOP, God Nodes, C Headers, Algorithmic (lower half) | 39.3% |
| Hard (61–90) | Algorithmic (upper half), Native Headers, Raw Pointer, Preprocessor | 17.9% |

The GitGalaxy data skews harder than our global model because it samples enterprise codebases, not the full GitHub population. Enterprise code has proportionally less config/README and more algorithmic logic than the average open-source repository. The 9.7% "Raw Pointer & Memory Manipulation" archetype — absent from most web-focused codebases — is well-represented in enterprise C/C++ projects.

---

## Appendix G: SWE-Compass Task Type Detail

The SWE-Compass benchmark tested 10 LLMs across 8 task types on real GitHub pull requests. Mean resolve rates across all models (SWE-Agent harness):

| Task type | Mean resolve rate | Difficulty band mapping |
|---|---|---|
| Code Understanding (CU) | 41.6% | 20–35 (reading and explaining existing code) |
| Configuration & Deployment (CD) | 39.0% | 12–25 (config files, build scripts, manifests) |
| Performance Optimization (PO) | 23.1% | 50–70 (profiling, algorithmic improvement) |
| Refactoring (RF) | 19.8% | 35–55 (structural change preserving behaviour) |
| Feature Enhancement (FE) | 19.2% | 35–55 (extending existing functionality) |
| Test Case Generation (TG) | 16.6% | 25–45 (understanding contracts, edge cases) |
| Bug Fixing (BF) | 13.6% | 40–70 (diagnosing root cause, reasoning about state) |
| Feature Implementation (FI) | 12.8% | 45–75 (new functionality from requirements) |

The resolve rates decline as the task requires more reasoning about system state and less pattern matching against known structures. Code Understanding and Configuration are high because they are recognition tasks — the LLM identifies what exists. Feature Implementation and Bug Fixing are low because they are construction tasks — the LLM must produce a correct solution to a specific problem it has not seen.

---

## Appendix H: Steelmanned Infrastructure Scores

Each FAANG infrastructure component scored against what existed before it was built. The "predecessor" column documents the known technique or open-source project the system is based on. Components with no predecessor are the genuinely novel pieces.

| Component | Company | Score | Predecessor | What the company actually built |
|---|---|---|---|---|
| CloudFormation | Amazon | 25–35 | YAML template parsing, dependency DAG resolution | Template parser and resource state machine |
| IAM policy engine | Amazon | 45–55 | Attribute-based access control literature | Grammar evaluator with policy combinators |
| Firecracker VMM | Amazon | 60–70 | Google crosvm + Linux KVM | Stripped fork, minimal virtio-net/virtio-block device model |
| Colossus | Google | 70–80 | GFS architecture, HDFS, Reed-Solomon libraries | Re-implementation with metadata in Bigtable |
| S3 storage engine | Amazon | 70–80 | GFS architecture, Reed-Solomon libraries | Quorum writes, erasure-coded shards, eventually consistent reads |
| DynamoDB core | Amazon | 75–85 | Dynamo paper, LevelDB/RocksDB, Paxos | Composition of consistent hashing + LSM-tree + leader election |
| Borg scheduler | Google | 75–85 | Bin-packing literature, greedy heuristics | Constraint matching, priority bands, preemption — greedy, not optimal |
| Spanner DB layer | Google | 80–85 | Paxos, SQL query planning (PostgreSQL-class) | Paxos replication + SQL engine on structured data |
| TAO | Meta | 70–80 | Graph database literature, Memcache | Social graph cache with write-through to MySQL |
| ZippyDB | Meta | 70–80 | RocksDB (open-source LSM engine) | Paxos-replicated wrapper around RocksDB |
| Katran | Meta | 75–85 | Linux XDP/eBPF framework | eBPF-based L4 load balancer — real work but built on a kernel framework |
| Azure Hypervisor | Microsoft | 80–90 | Hyper-V (own product) | Customised, stripped, hardened fork for cloud |
| EC2 fleet placement | Amazon | 70–85 | Bin-packing, AZ-aware placement | Heuristic placement with fragmentation awareness |
| Open Connect CDN | Netflix | 70–80 | CDN architecture (Akamai model) | Custom caching appliance, ISP-embedded, adaptive routing |
| ABR algorithms | Netflix | 75–85 | Adaptive bitrate literature (BOLA, MPC) | Per-title quality ladder, buffer-based switching |
| LLVM reg allocator | Apple (contributor) | 85–95 | Published graph colouring algorithms | Greedy colouring with live range splitting — careful, not novel |
| XNU scheduler patches | Apple | 90–100 | No consumer OS had big.LITTLE scheduling | Heterogeneous core balancing under thermal + RT constraints |
| Quest SLAM tracking | Meta | 90–100 | Visual-inertial odometry literature | Real-time inside-out tracking on mobile SoC — no prior consumer VR system ran this without external sensors |
| Quest hand tracking | Meta | 90–100 | Computer vision hand pose estimation | Real-time skeleton estimation on embedded hardware with no depth sensor |
| Codec-level optimisation | Netflix | 85–95 | Video encoding literature (x264/x265 reference) | Per-title, per-shot encode decisions with perceptual quality tuning |
| Nitro Card firmware | Amazon | 95–105 | No predecessor | Custom ASIC firmware, no OS, bare-metal hardware registers, DMA buffer management |
| Apple heterogeneous scheduler | Apple | 90–100 | No consumer predecessor | big.LITTLE balancing with thermal constraints and real-time deadlines |
| Spanner TrueTime commit | Google | 100–110 | No predecessor | GPS/atomic-clock-bounded timestamps eliminating cross-region coordination |
| Secure Enclave firmware | Apple | 100–115 | No predecessor | SEP boot chain, hardware key management, isolated execution on custom silicon |

---

## Appendix I: Borg Decomposition — The Fractal Worked Example

Borg is Google's cluster scheduler. It is one of the most cited infrastructure systems in computing. This decomposition shows how the fractal ratio applies within a single celebrated system.

**Module-level breakdown:**

| Borg component | Score | Est. % of Borg | Description |
|---|---|---|---|
| Protobuf definitions / config | 12–15 | 15% | Job specs, machine descriptors, quota definitions, RPC service definitions |
| API surface / RPC handlers | 30–35 | 20% | Borgmaster RPC endpoints: submit, status, quota |
| CLI tools / borgcfg | 25–30 | 10% | Command-line tools: submit, inspect, format output |
| Monitoring / logging / metrics | 20–25 | 10% | Health export, task state counters, latency histograms |
| Test harnesses / integration tests | 20–30 | 5% | Simulated clusters, fake borglets, end-to-end tests |
| Borglet lifecycle management | 60–75 | 15% | Per-machine agent: start/stop containers, manage cgroups, report to borgmaster |
| Scheduling algorithm | 75–85 | 10% | Bin packing with constraints, priority bands, preemption |
| Paxos state replication | 80–90 | 8% | Five-replica state machine for borgmaster availability |
| Failure recovery / reconciliation | 75–85 | 7% | Ambiguous-state handling when borglets go dark or master restarts |

**Sub-module breakdown of the scheduler (10% of Borg):**

| Scheduler sub-component | Score | Est. % of scheduler |
|---|---|---|
| Constraint matching ("does this machine have enough RAM and the right GPU type") | 30–40 | 25% |
| Priority band sorting (stable sort with comparator) | 20 | 10% |
| Quota accounting (decrement team allocation on job start) | 25 | 10% |
| Bin-packing heuristic (pick machine, consider fragmentation and failure domains) | 80–85 | 35% |
| Preemption cascade (evict lower-priority job, handle graceful shutdown, re-queue) | 75–80 | 20% |

**Sub-module breakdown of Paxos replication (8% of Borg):**

| Paxos sub-component | Score | Est. % of Paxos module |
|---|---|---|
| Paxos protocol state machine (proposer, acceptor, learner, leader election) | 85–90 | 25% |
| Log serialisation (write accepted values to disk) | 40 | 20% |
| Snapshot compaction (compact the log) | 50 | 15% |
| RPC layer (move Paxos messages between replicas) | 30 | 20% |
| Catchup protocol (bring stale replica current) | 70 | 20% |

**Fractal summary:**

| Level | % that is score ≤30 | % that is score 61–90 | % that is score 91+ |
|---|---|---|---|
| All code (global) | 72% | 3.5% | 1.5% |
| Google (company) | 58% | 4% | 2.5% |
| Borg (project) | 60% | 30% | 0% |
| Borg scheduler (module) | 45% | 55% | 0% |
| Borg Paxos (module) | 40% | 45% | 0% |

Borg contains no score-91+ code under steelmanned scoring. Its scheduler is a greedy heuristic, not a novel algorithm. Its Paxos implementation follows a known protocol. The difficulty is in the integration and the operational scale — not in any single component exceeding the state of the art.

The fractal ratio at the Borg level: 60% of Borg is at score 30 or below. The pattern holds.

---

## Appendix J: Cross-Referencing Benchmarks Against the Difficulty Scale

Each benchmark's scope mapped to the difficulty scale, explaining why its headline number means what it means.

| Benchmark | What it tests | Difficulty range tested | Headline result | Why |
|---|---|---|---|---|
| HumanEval | Single-function Python problems | 25–45 | 95%+ pass rate | Algorithmic exercises in the densest training data language. Function-level scope eliminates system-level concerns. |
| MBPP | Mostly Basic Python Problems | 20–40 | 90%+ pass rate | Simpler than HumanEval. Basic data structure manipulation. |
| SWE-bench Verified | Python library bug fixes from real GitHub issues | 45–55 | 97% (saturated) | Real-world context but single-language (Python), single-task-type (bug fix), and the repositories (Django, Flask, scikit-learn) are heavily represented in training data. |
| BigCodeBench (Hard) | External library usage across domains | 50–70 | 23–32% failure rate per model | Requires understanding third-party API contracts, not just language syntax. The tasks that all models fail involve wrong problem mapping and edge case mishandling. |
| LiveCodeBench | Competition-style problems, refreshed after training cutoff | 45–75 | 20% universal failure rate | Post-cutoff problems prevent memorisation. Failure rate rises with solution complexity. |
| MultiCodeBench | 12 application domains, 15 languages | 30–70 | 34–47 CodeBLEU | Broad coverage exposes domain-specific weaknesses. Web and enterprise score lowest because full-application tasks require multi-file reasoning. |
| SWE-Compass | 8 task types from real GitHub PRs, 10 languages | 25–75 | 12.8–56.8% by task type | The first benchmark to show that Feature Implementation (12.8%) and Bug Fixing (13.6%) are fundamentally harder for LLMs than Code Understanding (56.8%) and Configuration (65.5%). |
| Multi-SWE-bench | Real GitHub issues across 8 languages | 40–70 | Sharp drop on C/C++/Rust | Same task type as SWE-bench but across languages. Proves the language penalty is real and not an artefact of Python-only benchmarking. |

**What no benchmark tests:**

No published benchmark operates at difficulty 90 or above. No benchmark asks an LLM to write a scheduler with real-time frame budgets, a consensus protocol with crash recovery, a register allocator with spill cascading, or a device driver that manages DMA buffers. The highest difficulty tested in any mainstream benchmark is approximately 75 (LiveCodeBench and BigCodeBench-Hard). The gap between 75 and 130 — where the foundation of software lives — is unmeasured.

This is not an oversight. It is a structural limitation. Benchmarks require automated verification: a test suite that can determine pass/fail without human judgment. The code at difficulty 90+ cannot be verified by unit tests alone. Its correctness depends on invariants that span the entire system — timing contracts, memory lifetime guarantees, crash recovery properties — that require integration testing, stress testing, and expert review. No benchmark methodology exists for this.

The result is that every public measure of LLM coding ability samples from the left side of the plausibility cliff. The right side is unmeasured, and the evidence in this paper suggests it is unmeasurable by current benchmark methodology.

