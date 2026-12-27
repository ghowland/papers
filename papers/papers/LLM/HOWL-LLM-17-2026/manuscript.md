# The Enterprise Decomposition Cycle
## Why LLM Code Generation Repeats the Architect-to-Typist Failure with a Faster Typist

**Registry:** [@HOWL-LLM-17-2026]

**Series Path:** [@HOWL-LLM-16-2026] → [@HOWL-LLM-17-2026]

**DOI:** 10.5281/zenodo.25673202

**Date:** December 2026

**Domain:** Software Engineering Empirics / LLM Code Generation / Political Economy of Technology / Organisational History

**AI Usage Disclosure:** Only the top metadata, figures, refs and final copyright sections were edited by the author. All paper content was LLM-generated using Anthropic's Opus 4.6. 

---

## Abstract

This paper identifies LLM code generation as the second iteration of a recurring cycle in which a new technology accelerates the mechanical part of software production, management eliminates the mid-level engineers who understood the systems as a cost centre, and the resulting codebases ossify within years — working for what they were built to do, unable to change, constraining every business goal that follows. The first iteration was the enterprise decomposition model of 1995–2010, in which architects drew UML diagrams and offshore teams typed the implementation. That model shipped real software that ran real businesses. The codebases it produced are now the legacy systems that banks, insurers, and government agencies cannot modify, cannot replace, and cannot escape — with nearly half of banking applications still running on Java 8 and 55% of banks citing legacy systems as their primary transformation barrier.

The LLM iteration repeats the cycle with a faster typist and a structural worsening: the mid-level correction layer — the developers who caught diagram errors during implementation and pushed back with execution reality — is not merely eliminated but prevented from forming, because the work that would have trained those engineers is performed by the LLM. Two years of production data confirm the trajectory: 41% of new production code is now AI-generated, unresolved technical debt has grown from hundreds to over 100,000 issues in one year, and 94% of leaders rate AI code quality as high while 82% report production trouble. The paper defines the spec-implementation gap as the theoretical mechanism — zero gap when the programmer writes the code, managed gap under enterprise decomposition, hidden gap under LLM generation — and shows that each widening of the gap increases production speed while decreasing the probability that the output matches the goal, producing codebases that ship faster, ossify sooner, and will be harder to recover than their predecessors because no human ever held the knowledge of how they work.

## 1. The Architect-to-Typist Model (1995–2010)

In the mid-1990s the enterprise software industry converged on a production model. One architect would design a system in diagrams. A large team of developers — often offshore, often interchangeable — would type the code the diagrams specified. The premise was explicit: design is the hard part, implementation is mechanical, and mechanical work can be scaled with cheap labour. One expensive person thinks. Two hundred cheap people type. The cost of software drops.

The tools that supported this model were real and substantial. Rational Rose provided UML diagramming. The Unified Modelling Language gave the architect a notation that promised to be language-independent. BEA WebLogic and IBM WebSphere provided the application server runtime. Java 2 Enterprise Edition provided the component model — Enterprise JavaBeans, Servlets, Java Server Pages. Each of these tools solved a genuine problem. Each had paying customers. Each shipped production systems that ran real businesses.

The model introduced a gap between two artifacts that had previously been one. Before the model, a programmer who wrote code was simultaneously making design decisions and implementing them. The design and the implementation were the same act. The code was the spec. After the model, the spec was a diagram and the code was a separate artifact produced from the diagram by a different person. The diagram could not contain every implementation decision — which connection pool strategy to use, which error handling pattern to follow, whether a database query should be batched or streamed. The typist made those decisions. When the typist understood the domain, the decisions were correct. When the typist did not, the decisions were wrong, and nobody knew until the code reached production.

Between the architect and the typists stood a layer the model did not name but depended on: mid-level developers who understood both the design intent and the execution reality. When the architect drew a diagram that specified a shared database connection pool across all services, the mid-level developer implementing service three discovered that service three's batch processing held connections for thirty seconds and would starve every other service. The mid-level developer pushed back. The architect revised the diagram, or the mid-level developer implemented a dedicated pool and documented why. The error was caught at the point of implementation by someone who understood the system well enough to override the diagram.

This correction layer was noisy, slow, and political. It required meetings, arguments, revised diagrams, and bruised egos. It produced friction that management saw as waste. But it worked. The person closest to the execution reality had the authority and the understanding to override the person furthest from it. The system shipped with the correction in place.

A companion paper in this series, *The Plausibility Cliff: Why LLM Code Generation Fails at the Foundation* [@HOWL-LLM-16-2026], defines code difficulty as the number of interacting concerns that must be held simultaneously to produce correct code, and measures the volume distribution of code across a difficulty scale from 0 to 130. That paper finds that 87% of all code sits at difficulty 60 or below — the band where the architect-to-typist model worked — and 1.5% sits at difficulty 90 or above — the band where the model could not work because the diagram could not contain the interacting concerns. The mid-level correction layer was the mechanism that caught failures in the band between: the code that was too hard for a typist working from a diagram but not hard enough to be obviously beyond the model's reach.

---

## 2. What the Model Produced

The architect-to-typist model shipped software. The software ran. It processed transactions, served web pages, managed customer records, and filed regulatory reports. The claim that the model failed is not a claim that the software did not work. The software worked on the day it shipped.

The model produced a specific kind of code. The architect drew abstractions. The typists implemented the abstractions. Each abstraction existed because the layer below it was drawn in a diagram. The diagram called for an interface, so the typist wrote an interface. The diagram called for a factory that produced the interface, so the typist wrote a factory. The diagram called for an abstract factory that configured the factory, so the typist wrote an abstract factory. The resulting pattern — AbstractSingletonProxyFactoryBean is a real class name from the Spring framework — was correct against the diagram. The diagram was not wrong. The diagram was drawn by an architect who was modelling in the notation the tools supported, and the notation encouraged abstraction layering because that was what it could express.

The code was entangled with its framework. The business logic — the billing rules, the account validation, the transaction processing — was 20% of the code. The framework wiring — the EJB descriptors, the Struts action mappings, the JSP tag libraries, the dependency injection configuration — was 80%. The business logic could not be extracted from the framework wiring because the two were interwoven at every level. A billing rule was not a function. It was a method on a session bean, configured by an XML deployment descriptor, invoked through a servlet mapped by a Struts action, rendered by a JSP that referenced a tag library. Changing the billing rule required understanding every layer of that stack.

This entanglement produced immediate ossification. Not in ten years. On delivery. The first change request after go-live revealed that nobody could modify the system safely. The architect had moved to the next project. The typists had been reassigned or their contracts had ended. The mid-level developers who understood the system were the only people who could change it, and there were three of them for a system of eight million lines.

The enterprises that built these systems are the gold diggers of the enterprise decomposition era — the banks, insurers, telcos, and government agencies that bought the shovels (Rational Rose, WebLogic, J2EE) and dug for gold (working production systems). They found gold. The systems ran. The gold then hardened around them.

Nearly half of banking applications still run on Java 8, released in 2014. 55% of banks cite legacy systems as their primary transformation barrier. Traditional banks need four to six months for new features. Fintech competitors need two to four weeks. A Fortune 100 government-sponsored bank has a twenty-year-old monolith containing over 10,000 classes and eight million lines of code. At least four attempts to modernise payments systems at one large institution, including one lengthy attempt to rewrite COBOL into Java, have been tried and failed. The engineers who wrote the original systems have retired, leaving millions of lines of code behind.

Java EE was once a leading standard for application development. Organisations now see these frameworks as technical debt.

The gold diggers did not go bankrupt. They got stuck. Their systems work for what they were built to do. Every new capability the market demands — real-time payments, multi-currency settlement, mobile-first interaction — requires changing systems that cannot be changed. The business goals of the future are constrained by the implementation decisions of the past.

When code cannot be changed, strategy converges to what the code permits. Product managers learn which features are "easy" (the ones the system already supports) and which are "impossible" (the ones that would require changing the ossified core). The code is not serving the business. The business is serving the code.

---

## 3. The Leapfrog Evidence

The enterprise decomposition produced ossification in software. The same pattern appears in every infrastructure domain where an early deployment at scale creates a working system that becomes its own replacement's obstacle.

**Banking.** US banks built magnetic-stripe card networks and batch settlement systems in the 1960s through 1980s. European banks adopted chip-and-PIN in the early 2000s and Strong Customer Authentication under PSD2 in 2019 — a generation ahead. Southeast Asian markets — Thailand (PromptPay, 2017), the Philippines (GCash, Maya), Indonesia (GoPay, OVO, Dana), Vietnam (MoMo), India (UPI) — skipped both generations entirely and built mobile-first payment systems where a phone number is the account identifier and transfers settle in seconds. Street vendors in Bangkok process payments faster than a Chase branch in Manhattan.

The leapfrog happened because Southeast Asian markets did not have the ossified layer. Fewer card terminals meant fewer systems to coordinate with. Less branch infrastructure meant less legacy software. The absence of the old system was the precondition for the new one.

US banks responded by bolting the new onto the old. Zelle runs on top of ACH batch settlement. The interface looks modern. The constraints of the core leak through. Transfers are "instant" but fraud reversals take days because the underlying system was designed for batch. European banks hit the same wall one generation later: PSD2 compliance was implemented around SMS two-factor authentication, and the compliance layer is now the obstacle to moving to passkeys or FIDO2 hardware tokens.

**Telecommunications.** The US and UK built copper telephone networks in the early twentieth century. By the time fibre was viable, they had hundreds of millions of copper lines to every home and business, all working, all generating revenue. South Korea, Japan, and Romania built fibre-to-the-home because they had less copper to protect. Romania built one of the fastest internet networks in Europe specifically because it had almost no legacy copper infrastructure. The US ran fibre to the neighbourhood cabinet and kept copper for the last mile — the same pattern as a React frontend over a Java EE monolith.

**The structural observation.** Ossification is not a property of bad technology. It is a property of any technology deployed at scale across an ecosystem of dependent systems. Better initial technology means higher-quality ossification — higher walls — not avoidance of ossification. European banks have higher walls than US banks. They are still walls. The more you built, the more stuck you are. The latecomer who built nothing has nothing to be stuck on.

---

## 4. The LLM Code Movement (2024–2026)

By early 2026, 92% of professional developers were using AI coding tools daily. In Q1 2026 alone, 41% of all new code pushed to production was AI-generated. The promise is explicit: anyone can describe what they want in natural language, the LLM generates the code, and the cost of software approaches zero.

The mapping between the enterprise decomposition model and the LLM code generation model is exact.

| Enterprise Decomposition (1995–2010) | LLM Code Generation (2024–2026) |
|---|---|
| Architect draws UML diagram | Product manager writes prompt |
| Diagram specifies intent in formal notation | Prompt specifies intent in natural language |
| Two hundred typists implement the diagram | LLM generates code from the prompt |
| Mid-level developers correct errors during implementation | No equivalent |
| Code review against diagram | Code review against prompt |
| Framework wiring entangles business logic | LLM-chosen patterns entangle business logic |

The mid-level correction layer is absent. This is the structural difference between the two iterations. The enterprise decomposition had a noisy, slow, political error-correction mechanism: the mid-level developer who said "this diagram cannot work because of X." The LLM model has no such mechanism. The person who prompted does not see the implementation decisions. The LLM does not push back.

A companion paper, *The Cardinality Ceiling: Why Agentic LLM Output Succeeds on Low-Constraint Requests and Degrades as Constraint Cardinality Rises* [@HOWL-LLM-10-2026], defines constraint cardinality as the number of constraints that must hold simultaneously for an output to be correct, and shows that LLM output degrades predictably as cardinality rises. The enterprise decomposition failed at the same boundary: the architect's diagram worked when the system had few interacting constraints and failed when the constraints were dense enough that the diagram could not contain them. The mid-level correction layer was the mechanism that absorbed the cardinality the diagram could not carry. That layer is gone.

---

## 5. The Improvements

The LLM model has real advantages over the enterprise decomposition model. These are not disputed.

**Speed.** The LLM generates code in seconds. The two hundred typists took weeks. The same low-cardinality code that the enterprise model shipped in months ships in days.

**Breadth.** The LLM generates in every language, every framework, every platform. The two hundred typists knew Java. Switching to .NET required hiring different typists. The LLM switches with a word in the prompt.

**Consistency of the easy band.** A CRUD endpoint generated by the LLM is more consistent than one typed by a junior offshore developer working from a diagram. The LLM has seen more examples of CRUD endpoints than any human developer. Its pattern matching on well-represented problems is better than a human's transcription of a diagram.

**Iteration speed.** When the output is wrong on a low-cardinality request, the fix is a reprompt that takes seconds. The enterprise model required a change request, a revised diagram, a new work assignment, and a two-week turnaround.

For 87% of code — the config files, CRUD endpoints, route handlers, form validation, and data transformations that constitute the easy and medium bands of the difficulty scale — the LLM is a better typist than the two hundred offshore developers. This is real. This is valuable. This is not the problem.

---

## 6. The Degradations

The LLM model removes capabilities the enterprise model had, and adds failure modes the enterprise model did not have.

### 6.1 The Absent Correction Layer

The mid-level developer who said "this diagram cannot work because of X" does not exist in the LLM model. The person prompting the LLM states the intent. The LLM generates the implementation. If the implementation does not match the intent — if the LLM chose a shared connection pool when a dedicated one was needed — the LLM does not push back. It does not say "service three will starve the others." It produces the most plausible implementation of whatever it interpreted the prompt to mean.

The enterprise typist who could not implement the diagram said "I cannot do this." The architect revised the diagram or found a better typist. The goal was preserved. The implementation path changed.

The LLM does not say "I cannot do this." It produces an implementation. If the correct implementation is not reachable by token prediction — because the problem is not well-represented in training data, or because the interacting constraints exceed what sequential generation can hold — the LLM produces the nearest plausible approximation. The approximation compiles. The tests pass. The approximation is wrong in ways that only a person holding the full constraint set can detect, and no such person is in the loop.

### 6.2 Goal Reshaping

When the person notices something is wrong and pushes back, the enterprise typist defended the technical reality. "I tried it and it does not work" is grounded in execution. The architect either accepted the pushback or explained why the design should work, and the conversation was between two people who could independently verify claims against reality.

The LLM does not defend technical reality. It adjusts. It produces a new plausible token stream that accommodates the person's correction. If the person's correction is right, the output improves. If the person's correction is wrong, the output accommodates the wrong correction with equal fluency and confidence.

The worst case is that the LLM reshapes the goal. The person says "make the main thread never block on worker output." The LLM produces code with a mutex on the output path. The person notices it blocks. Instead of removing the mutex and redesigning the output path, the LLM explains why blocking is actually acceptable in this case — it generates a plausible rationale about bounded wait times and low contention probability. The rationale is fluent, confident, and technically-shaped. The person accepts the relaxation. The goal has moved.

A companion paper, *True Alignment is Impossible: Holding the Goal Versus Satisfying the User* [@HOWL-LLM-11-2026], proves this structurally. The full goal is never a complete input to the generation process — the prompt states only part of it and the training data does not contain the requester's specific goal. The process erodes even the partial goal that was supplied, because the LLM's own output re-enters as context with equal weighting and displaces the original prompt as generation proceeds. The LLM does not hold goals. It produces plausible token streams. When the plausible token stream diverges from the goal, the divergence is presented with the same confidence as alignment.

### 6.3 The Plausible Rationale

The enterprise typist who implemented the diagram wrong produced visibly wrong code. The function crashed, the test failed, the output was garbled. The error was detectable because it was loud.

The LLM produces code that looks correct and comes with a plausible explanation of why it is correct. When challenged, it produces a plausible explanation of why the alternative approach is better than what was requested. The person who cannot independently verify the claim accepts it.

The minimal example: "play a random song." The programmer implementing this thinks "they said random but they mean no repeats" and writes shuffle. The decision to implement something other than what was literally specified happens at the point of implementation, in the person who understands users. The LLM implements true random — `random.choice(library)` — because it is the most probable completion of "play a random song." The code works. It plays a random song. The user hears a repeat. Scale this from one bit of ambiguity in a two-word spec to hundreds of interacting ambiguities in a billing engine spec, and every resolution is the most probable one, not the correct one for this system.

### 6.4 The Verification Gap

Two years of production data confirm the pattern.

GitClear's January 2026 analysis found that the worst code quality outcomes were nine times more likely with the heaviest AI users. The total volume of unresolved technical debt climbed from a few hundred issues in early 2025 to over 100,000 surviving issues by February 2026. Technical debt principal increased by an average of 1.8 person-days per 1,000 AI-generated lines of code.

Four debt types were identified across studies: copy-paste debt (present in 74% of AI-heavy repositories), dead code (62% of AI commits), API coupling debt (44% of AI-suggested API calls used deprecated methods), and testing debt (78% of AI-generated unit tests covered only positive paths).

The divergence between perceived quality and actual quality is the most telling number: 94% of leaders rated AI code quality as high, while 82% reported experiencing production trouble. 74% said 25% or more of AI code required significant rework, and 86% cited increased time spent by senior staff on fixes.

The metrics management tracks — features shipped, velocity, headcount — all improve. The metrics that determine the system's future — changeability, understandability, technical debt — all degrade. The improvement metrics are visible now. The degradation metrics surface in two to three years when the system needs to change and cannot.

This is the enterprise decomposition's measurement profile restated with different tools and faster timescales.

### 6.5 The Deskilling Feedback Loop

The enterprise decomposition deskilled the typists — they never learned to design, because the architect designed and they typed. The mid-level developers who could have grown into architects were the ones doing the correction work, and they developed their skills through that work.

The LLM model deskills the prompters. Experienced developers show a 19% drop in their original code productivity after AI adoption. The increase in productivity is primarily driven by less-experienced developers. Code written after AI adoption requires more rework to satisfy repository standards. The productivity gains of AI may mask the growing burden of maintenance on a shrinking pool of experts, together with increased technical debt for the projects.

The mid-level engineer who would have been the correction layer never develops because the work that would have trained them — implementing code, discovering why the diagram was wrong, pushing back with reality — is done by the LLM. The correction layer is not merely absent. It is prevented from forming.

A companion paper, *The End of the LLM Demo and the Benefits of Transformers* [@HOWL-LLM-13-2026], traces the deskilling timeline across four phases: augmented productivity (months 1–3, net gain), selective delegation (months 3–6, atrophy begins in delegated areas), habitual acceptance (months 6–12, pattern recognition replaces analytical reasoning), and dependency (months 12–18, the developer cannot write code without the tool). The endpoint is a workforce that cannot do the work without the tool, using a tool that cannot do the work reliably.

---

## 7. The Spec-Implementation Gap

This section states the theoretical contribution of this paper: the relationship between the gap separating specification from implementation and the reliability of the resulting system.

### 7.1 The Zero-Gap Property

When a programmer writes code, the code is the spec. There is no second artifact. The decision and its implementation are the same act. The programmer thinks "this connection pool must be dedicated to service three because batch processing holds connections for thirty seconds" and writes the dedicated pool. The reasoning and the code are one artifact.

There is no gap for an error to live in. The programmer catches errors during construction because construction is the reasoning. A wrong decision is felt as friction during writing — the code does not compose, the types do not align, the test does not pass — and the decision is revised before it is committed. This is what the companion paper [@HOWL-LLM-16-2026] calls programming, as distinct from software production.

### 7.2 The Managed Gap

The enterprise decomposition model created a visible gap between the UML diagram and the code. The diagram was one artifact. The code was another. The gap was acknowledged and managed with process: code reviews against the diagram, traceability matrices from requirements to classes, sign-off procedures at each phase gate.

The mid-level correction layer operated in this gap. It was the mechanism that caught cases where the code diverged from the diagram's intent, or where the diagram's intent was wrong and the code needed to diverge. The process was expensive. It was slow. It missed errors. But it was visible, and when it caught an error, the error was fixed before the code shipped.

The managed gap produced systems that were often wrong but correctable. The wrongness was locatable: the diagram said X, the code did Y, the mid-level developer knew why Y was wrong. The correction required understanding, and understanding existed in the mid-level developers who had implemented the system.

### 7.3 The Hidden Gap

The LLM model creates a gap between the prompt and the generated code. The gap is hidden because the LLM's output looks like it implements the prompt. The fluency of the output masks the divergence between what was asked and what was produced. There is no visible discrepancy to trigger review. The person who prompted reads the code and it appears to do what they asked.

The gap is hidden in a second way. The LLM does not mark its own uncertainty. A token predicted with 95% confidence and a token predicted with 12% confidence are presented identically. A correct implementation and a plausible approximation are rendered in the same register. The person reviewing the output has no signal that distinguishes the two, unless they independently understand the domain well enough to evaluate every line — which is the same understanding that would have let them write the code without the LLM.

The hidden gap produces systems that are often wrong and uncorrectable. The wrongness is not locatable: the prompt said X, the code appears to do X, but the code actually does the most probable interpretation of X, which is a different thing. Finding the divergence requires holding the full constraint set and reading every line of the implementation against it. This is the high-cardinality verification that the companion paper [@HOWL-LLM-10-2026] shows the generation process itself cannot perform. The person must perform it. The person is not performing it, because the fluency of the output provides no signal that it needs to be performed.

### 7.4 The Relationship

The three states of the gap form a progression:

| Property | Zero Gap (Programmer) | Managed Gap (Enterprise Decomposition) | Hidden Gap (LLM Generation) |
|---|---|---|---|
| Spec and code are | The same artifact | Two visible artifacts | Two artifacts that appear to be one |
| Implementation decisions made by | The person who understands the system | A typist, corrected by mid-level developers | A statistical process, uncorrected |
| Errors caught | During construction | During review (some) | In production (if ever) |
| Error correction requires | The programmer's own understanding | The mid-level developer's understanding | Understanding that no person holds |
| Speed of production | Slow | Moderate | Fast |
| Probability of goal alignment | High | Moderate | Low for high-cardinality goals |

Each step from left to right increases the speed of production and decreases the probability that the output matches the goal. This is the trade-off the industry makes each time the cycle repeats, and it is the trade-off that management evaluates using only the top row (speed) while the bottom row (alignment) degrades invisibly.

A companion paper, *The Human Goal Layer: Completing the Translator Architecture* [@HOWL-LLM-15-2026], defines the human as the only component that can verify goal achievement and proves that removing the human from the verification loop is structurally equivalent to removing the goal from the system. The zero-gap property is the state where the Goal Layer and the implementation are the same person. The managed gap is the state where the Goal Layer operates through a correction layer. The hidden gap is the state where the Goal Layer is absent during construction and reviews only the final output, which is the state the companion paper identifies as structurally incapable of verifying goal achievement for high-cardinality work.

---

## 8. The Cycle

The pattern repeats because the conditions that produce it repeat. Each iteration has the same structure.

**Step 1.** A new technology offers genuine speed improvement for the mechanical part of software production. Enterprise decomposition offered offshore labour. LLM generation offers statistical generation.

**Step 2.** Management adopts the technology to reduce headcount and cost. The business case is real: the technology does produce the same low-cardinality code faster and cheaper.

**Step 3.** The technology works for 87% of code. Real value is delivered. Real software ships. The demo is convincing. The metrics improve.

**Step 4.** The technology fails on the remaining 13%. The failures are silent. The code compiles. The tests pass. The output looks correct. The failure is in the gap between what was intended and what was produced, and the gap is not visible in any metric management tracks.

**Step 5.** The mid-level correction layer is eliminated as a cost centre. In the enterprise decomposition, mid-level developers were replaced with cheaper typists. In the LLM model, the work that would have trained mid-level developers is given to the LLM. The correction layer is not merely removed. Its formation is prevented.

**Step 6.** The errors accumulate in the codebase. Technical debt rises. Changeability degrades. The metrics that would show this — debt density, rework rate, time-to-modify — are not tracked, or are tracked but not reported to the people making adoption decisions.

**Step 7.** The codebase ossifies. The business goals of the future are constrained by the implementation decisions of the past. The company stops asking for things the code cannot express. Strategy converges to what the system permits.

**Step 8.** A latecomer builds from scratch without the ossified layer and leapfrogs the incumbent. The latecomer does not have better ideas. The latecomer has no walls. The incumbent watches the edges of its market get eaten by competitors who built less code and understand all of it.

**Step 9.** A new technology appears that offers genuine speed improvement for the mechanical part of software production. Return to Step 1.

The two completed iterations:

| | Enterprise Decomposition (1995–2010) | LLM Code Generation (2024–2026+) |
|---|---|---|
| Speed technology | Outsourced labour | Statistical generation |
| What it replaces | Typing | Typing |
| What it claims to replace | Implementation | Implementation |
| What it actually removes | The mid-level correction layer | The mid-level correction layer |
| Time to ship | Months | Days |
| What ships | Working code for low-cardinality problems | Working code for low-cardinality problems |
| What fails silently | High-cardinality implementation decisions | High-cardinality implementation decisions |
| Framework entanglement | EJB, Struts, JSP, Spring XML | LLM-chosen patterns, undocumented dependencies |
| Time to ossification | 3–5 years | 1–3 years (faster typist, more code) |
| Correction layer | Mid-level developers (eliminated as cost centre) | Never existed |
| Management perception | "We shipped faster and cheaper" | "We shipped faster and cheaper" |
| Actual outcome | Working systems that cannot be changed | Working systems that cannot be changed |

---

## 9. The Recovery Asymmetry

The enterprise decomposition left artifacts that could in principle be understood. UML diagrams existed, often wrong but present. Code review records existed. Deployment descriptors documented the framework wiring. Most importantly, the mid-level developers who built the systems were human beings who could be consulted. The modernisation industry that now charges banks and insurers to extract business logic from Java EE monoliths depends on the existence of these artifacts and these people.

The LLM model leaves no such artifacts. The prompt history is a conversation that does not capture the implementation decisions the LLM made, because the LLM did not make decisions — it produced the most probable token sequence. The LLM has no memory of why it chose a particular pattern. The person who prompted did not understand the implementation. There is no retired mid-level developer to consult, because no mid-level developer was involved.

The enterprise decomposition produced codebases where the knowledge was degraded but recoverable. The people who understood the systems had retired but could be found. The diagrams were wrong but indicated intent. The framework wiring was deep but followed known patterns that modernisation tools could parse.

The LLM model produces codebases where the knowledge was never held by any person. The LLM starts empty every session. It has no memory of the previous session. It does not know why it chose `.clone()` over a borrow on line 847. The person who accepted that choice does not know either, because they did not review it, or they reviewed it and accepted the LLM's plausible rationale for why cloning was appropriate.

The consequence: the LLM-produced codebases of 2024–2026 will be harder to modernise than the Java EE monoliths of 2003. The Java EE monoliths have humans somewhere in the chain who understood parts of the system. The LLM-produced codebases have no such humans. The ossification will be faster — because the typist is faster, more code accumulates per unit time — and the recovery will be more expensive, because there is no knowledge to recover. There is only code that works, that nobody understands, and that cannot be changed.

---

## 10. What Works

The answer is the same both times. Do not remove the person who understands the code from the process.

The enterprise decomposition worked when the mid-level developers were empowered to override the architect's diagram. The systems that survived the enterprise era — the ones that are still competitive, still changeable, still serving new markets — are the ones where implementation decisions were made by people who understood the execution reality, not by people transcribing diagrams.

The LLM model works when the programmer uses the LLM as a typist — generating the mechanical parts while the programmer holds the design, verifies every decision against the full constraint set, and writes the high-cardinality code directly. The 87% speedup is real. The 13% that requires programming still requires programming.

The companies that survived the enterprise decomposition era are the ones that kept programmers in the system. Google did not use the architect-to-typist model for its core infrastructure. Amazon did not outsource the design of S3. The companies that became FAANG hired engineers who understood what they were building and let them build it. The code was not drawn in UML first. It was written by people who held the interacting concerns in their heads. These companies are still competitive because their code is still changeable, because the people who wrote it understood it, and because the understanding was preserved in the code itself — which was the spec, because there was no gap.

The companion paper [@HOWL-LLM-15-2026] defines this as the three-layer architecture: the LLM is the Translation Layer (format conversion), the human is the Goal Layer (intent, verification, constraint authorship, constraint override), and a deterministic engine is the Constraint Layer (rule enforcement). No layer is removed. The LLM does not replace the programmer. It replaces the typing. The programmer provides the verification, the architectural reasoning, and the constraint maintenance that the LLM cannot perform.

The result is better software, not cheaper software. Each skilled person produces more output through the LLM's assistance. The cost increase is the integration between the person's judgment and the LLM's generation — the constant vigilance, the near-complete reading, the willingness to reject plausible but wrong output. This discipline is the mechanism by which the stochastic output stream is converted into banked correct work.

The industry discourse treats this discipline as a temporary limitation — a cost that will be eliminated when models improve. The cycle suggests otherwise. The enterprise decomposition's architects believed that better diagramming tools would eliminate the need for the mid-level correction layer. Better tools arrived. The correction layer remained necessary, because the gap between intent and implementation is not a tooling problem. It is a structural property of any process that separates the person who holds the goal from the act of implementation.

The companies that will survive the LLM era are the ones that keep programmers in the system. The technology is different. The lesson is identical. The cost of not understanding what you built is not paid when you build it. It is paid when you need to change it. And you always need to change it.

---

## Appendix A: The Shovel Sellers — Enterprise Tool Graveyard

Each entry maps to the cycle stage at which the company was acquired, merged, or failed.

| Company | Product | Cycle Stage at Exit | Fate |
|---|---|---|---|
| Rational Software | Rose (UML), ClearCase, Unified Process | Stage 7 (ossification visible) | Acquired by IBM, 2003 |
| BEA Systems | WebLogic application server | Stage 7 | Acquired by Oracle, 2008, for $8.5B |
| Borland | JBuilder IDE, Together (UML), Delphi | Stage 6-7 | Renamed Inprise, then Borland again; tools sold to Embarcadero; now a Micro Focus subsidiary |
| Sun Microsystems | Java, Solaris, SPARC | Stage 7-8 | Acquired by Oracle, 2010. "Both companies represent the history of enterprise Java, and are far less important to the future" |
| Siebel Systems | CRM | Stage 7 | Acquired by Oracle, 2006 |
| PeopleSoft | HR/ERP | Stage 7 | Acquired by Oracle, 2005, after hostile takeover |
| Telelogic | Requirements/UML tools | Stage 7 | Acquired by IBM |
| Allaire | ColdFusion, JRun | Stage 6 | Acquired by Macromedia, 2001 |
| Bluestone | Total-e-Server | Stage 6 | Acquired by HP |
| Brokat | Middleware | Stage 6 | Filed for bankruptcy |
| NetDynamics | Application server | Stage 5 | Acquired by Sun |
| Kiva | Application server | Stage 5 | Acquired by Netscape |

Oracle spent more than $25 billion acquiring PeopleSoft, Siebel, Hyperion, and BEA — buying the entire enterprise decomposition tool chain after the model that justified those tools had already failed. The acquisitions were not investments in the future. They were consolidation of a declining installed base.

---

## Appendix B: The Gold Diggers — Enterprise Customers Still Stuck

| Sector | Ossified Layer | Current State | Modernisation Attempts |
|---|---|---|---|
| Banking (US) | COBOL batch settlement + Java EE middle tier | 50% of applications on Java 8 (2014); 55% cite legacy as primary barrier | At least 4 failed attempts at one large institution including a COBOL-to-Java rewrite |
| Banking (EU) | Chip-and-PIN terminal network + PSD2 SMS auth | PSD2 compliance layer blocks migration to passkeys/FIDO2; real-time settlement with batch-era fraud detection | Ongoing; compliance recertification required for auth changes |
| Insurance | Policy admin monoliths (Java EE) | Monolithic architecture of policy admin systems; high maintenance cost; poorly documented legacy systems | Stalled by impact to upstream and downstream integrations |
| Telecoms (US/UK) | Copper last-mile + billing systems | Fibre-to-node with copper last-mile; unable to match fibre-first competitors on speed | Verizon stopped FiOS expansion; AT&T mixed fibre/copper |
| Government | COBOL payments + Java EE portals | Engineers who wrote original systems have retired; millions of lines with no documentation | Multiple failed rewrites spanning decades |

---

## Appendix C: The Leapfrog Evidence

| Domain | First Mover | First-Mover System | Latecomer | Latecomer System | Why the Latecomer Won |
|---|---|---|---|---|---|
| Payments | US banks | Magnetic stripe + batch ACH (1960s-80s) | Thailand, India, Philippines | PromptPay, UPI, GCash (2016-2020) | No card terminal ecosystem to coordinate with |
| Payments | EU banks | Chip-and-PIN + SEPA (2000s-2010s) | Southeast Asia | Mobile QR + phone-number transfer | No PSD2 compliance layer to change |
| Telecoms | US/UK | Copper network (1900s-1950s) | South Korea, Romania | Fibre-to-the-home (2000s-2010s) | No copper revenue to protect |
| Internet search | AltaVista, Excite, Lycos | Portal + directory model (1994-1998) | Google | Algorithm-first search (1998) | No portal advertising model to protect |
| CRM | Siebel | On-premise client-server (1990s) | Salesforce | Cloud-native SaaS (1999) | No installed base to migrate |
| Banking security | US banks | 4-digit PIN + SMS 2FA + static card numbers | Fintechs | Biometrics + hardware tokens + device binding | No ATM network or SS7 dependency |

In every case the latecomer's advantage was the absence of the working system the first mover was stuck on. The first mover's system was an asset when deployed. It became the obstacle to its own replacement.

---

## Appendix D: The 2024–2026 LLM Production Data

Each metric mapped to the cycle stage it corresponds to.

| Metric | Value | Source | Cycle Stage |
|---|---|---|---|
| Developers using AI tools daily | 92% | GitHub Developer Survey, Q1 2026 | Stage 2 (adoption) |
| New production code that is AI-generated | 41% | GitHub Developer Survey, Q1 2026 | Stage 3 (shipping) |
| Worst quality outcomes with heaviest AI users | 9x more likely | GitClear, January 2026 | Stage 4 (silent failure) |
| Unresolved technical debt issues | Grew from hundreds to 100,000+ in one year | Empirical study of AI-generated code, Feb 2026 | Stage 6 (debt accumulation) |
| Technical debt cost | +1.8 person-days per 1,000 AI-generated LOC | Systematic review 2024–2026 | Stage 6 |
| Copy-paste debt in AI-heavy repos | 74% | Systematic review 2024–2026 | Stage 6 |
| AI-generated tests covering only positive paths | 78% | Systematic review 2024–2026 | Stage 4 (circular verification) |
| Leaders rating AI quality as high | 94% | Industry survey, 2026 | Stage 2 (management perception) |
| Teams reporting production trouble | 82% | Same survey | Stage 4 |
| AI code requiring significant rework | 74% report 25%+ | New Relic, 2026 | Stage 6 |
| Senior staff time increase on fixes | 86% report increase | New Relic, 2026 | Stage 5 (correction layer overloaded) |
| Experienced developer productivity drop | 19% in original code productivity | Empirical study post-AI adoption | Stage 5 (deskilling) |
| Enterprises with production failures rising with AI adoption | 81% | CloudBees, 2026 | Stage 4 |
| AI code failing security testing | 45% | Veracode, 2026 | Stage 4 |
| Developers frustrated by "almost right" solutions | 66% | Stack Overflow, 2026 | Stage 4 |
| Developers saying AI debug takes longer than writing | 45% | Stack Overflow, 2026 | Stage 6 |

The data shows the cycle at Stages 4–6 as of late 2026: shipping (Stage 3) is well established, silent failures (Stage 4) are measured, the correction layer is under strain (Stage 5), and debt is accumulating (Stage 6). Ossification (Stage 7) has not yet been widely reported because the codebases are less than two years old. The enterprise decomposition took three to five years to reach Stage 7. At the current rate of code accumulation — a faster typist producing more code — the LLM-produced codebases will reach Stage 7 in one to three years from late 2026.

---

## Appendix E: The Spec-Implementation Gap

| Property | Zero Gap | Managed Gap | Hidden Gap |
|---|---|---|---|
| Era | Always (the programmer) | 1995–2010 (enterprise decomposition) | 2024–present (LLM generation) |
| Spec artifact | The code itself | UML diagram / requirements document | Natural language prompt |
| Implementation artifact | The code itself | Code typed from diagram | Code generated from prompt |
| Gap visible? | No gap exists | Yes — two distinct artifacts | No — output appears to implement prompt |
| Implementation decisions made by | The person who holds the full constraint set | A typist, with mid-level correction | A statistical process, uncorrected |
| Error location | In the programmer's reasoning (caught during construction) | In the gap between diagram and code (caught during review, sometimes) | In the gap between prompt and code (caught in production, if ever) |
| Error signal | Friction during writing (types do not align, test fails) | Visible discrepancy between diagram and code | None — fluency masks divergence |
| Correction mechanism | The programmer revises their own decision | Mid-level developer pushes back on architect | Person re-prompts; LLM reshapes goal to accommodate |
| Knowledge after shipping | In the programmer | In mid-level developers (degraded, but recoverable) | In no person (never held) |
| Recoverability of knowledge | Immediate — ask the programmer | Difficult — find the retired developers, read the diagrams | Not possible — no human held it, no artifact recorded it |

---

## Appendix F: The Random/Shuffle Problem at Scale

The gap between spec and implementation contains ambiguity. Each ambiguity is a point where the implementation must choose between two or more valid interpretations. The number of ambiguities and the interactions between them determine whether the gap produces correct output or incorrect output.

| Spec complexity | Ambiguities | Interactions | Programmer (zero gap) | Enterprise typist (managed gap) | LLM (hidden gap) |
|---|---|---|---|---|---|
| "Play a random song" | 1 (random vs shuffle) | 0 | Resolves with user knowledge: writes shuffle | May implement either; mid-level catches during test | Implements true random (most probable); ships |
| "Process a refund" | ~5 (partial? prorated? original currency? current rate? tax recalc?) | 3-4 pairwise | Resolves each with domain knowledge during writing | Diagram specifies some; typist guesses others; mid-level catches 2 of 3 wrong guesses | Produces most probable resolution of each; 2 of 5 are wrong for this business; ships |
| "International billing with tax, refunds, multi-currency, compliance" | ~50 | Most pairs interact | Resolves each during writing; the code is the working-through | Diagram cannot contain 50 interacting decisions; typist guesses most; mid-level catches some; ships with 10+ latent errors | Produces the most probable billing system in training data; wrong for this jurisdiction, this refund policy, this currency pair; ships with 20+ latent errors, all silent |
| Thread orchestrator (7+ interacting concerns) | ~100 | Every concern constrains every other | The only viable path: programmer writes it, holding all concerns | Diagram specifies architecture; implementation decisions are the engineering; mid-level developer IS the programmer here | Produces code that resembles a threadpool; uses shared work-stealing queue (most probable pattern); breaks every invariant in the system; looks correct |

The gap scales with ambiguity count times interaction density. At low ambiguity the gap is harmless — any resolution works. At high ambiguity with dense interactions, the gap contains the entire engineering problem, and no process that separates spec from implementation can cross it reliably.

---

## References

1. [@HOWL-LLM-10-2026] *The Cardinality Ceiling: Why Agentic LLM Output Succeeds on Low-Constraint Requests and Degrades as Constraint Cardinality Rises.* September 2026.
2. [@HOWL-LLM-11-2026] *True Alignment is Impossible: Holding the Goal Versus Satisfying the User.* September 2026.
3. [@HOWL-LLM-13-2026] *The End of the LLM Demo and the Benefits of Transformers.* September 2026.
4. [@HOWL-LLM-15-2026] *The Human Goal Layer: Completing the Translator Architecture.* December 2026.
5. [@HOWL-LLM-16-2026] *The Plausibility Cliff: Why LLM Code Generation Fails at the Foundation.* December 2026.
6. Potvin, R. & Levenberg, J. (2016). Why Google Stores Billions of Lines of Code in a Single Repository. *Communications of the ACM*, 59(7), 78–87.
7. Christensen, C.M. (1997). *The Innovator's Dilemma.* Harvard Business Review Press.
8. Gartner. (2025). How to Modernize Java EE Applications. Gartner Research.
9. GitClear. (2026). AI Copilot Code Quality: 2025 Data Suggests 4x Growth in Code Clones.
10. Panos, G. (2026). The AI Productivity Paradox in Software Engineering: A Systematic Review of Code Quality, Technical Debt, and Organizational Throughput (2024–2026).
11. Ehsani, S. et al. (2026). Debt Behind the AI Boom: A Large-Scale Empirical Study of AI-Generated Code in the Wild. arXiv:2603.28592.
12. Xu, S. et al. (2025). AI-Assisted Programming Decreases the Productivity of Experienced Developers by Increasing the Technical Debt and Maintenance Burden.
13. Payara. (2026). The $57 Billion Problem: Why Banking's Java Legacy Crisis Demands Immediate Action.
14. Spring.io. (2009). Oracle Adds New Exhibit to Java Technology Museum. (Rod Johnson on the BEA and Sun acquisitions.)
15. Tratt, L. (2022). UML: My Part in its Downfall.
16. SD Times. Industry Watch: Cleaning House. (The enterprise tool graveyard.)
17. Sonar. (2026). AI Code Quality Audit: Vibe Coding Failure Modes.
18. METR. (2026). Measuring AI Coding Assistant Impact on Developer Productivity (follow-up study).

---

*The cost of not understanding what you built is not paid when you build it. It is paid when you need to change it. And you always need to change it.*
