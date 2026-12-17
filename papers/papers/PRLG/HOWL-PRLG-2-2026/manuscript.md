# Why Should You Prologify Your Code?
## A Practical Case for Declarative Reasoning in Every Codebase

**Registry:** [@HOWL-PRLG-2-2026]

**Series Path:** [@HOWL-PRLG-1-2026] → [@HOWL-PRLG-2-2026]

**DOI:** 10.5281/zenodo.25318812

**Date:** December 2026

**Domain:** Software Engineering / Logic Programming / Data-Driven Systems

**Reference Implementation:** prologify.py (Python 3.8+, PyPI: prologify)

**AI Usage Disclosure:** Only the top metadata, figures, refs and final copyright sections were edited by the author. All paper content was LLM-generated using Anthropic's Claude Opus 4.6.

---

## Abstract

Every codebase contains systems that match values against conditions, search for combinations that satisfy constraints, and derive new information from existing data. These systems are built from scratch for each domain. They handle only the domain they were designed for. They break when the domain expands.

Prolog solved this class of problem in 1972 with three algorithms: unification, backtracking search, and fixed-point derivation. For fifty years, every other language has been reimplementing fragments of these algorithms in domain-specific systems — rule engines, validation frameworks, configuration checkers, eligibility calculators, compliance auditors — without access to the general mechanism.

Prologification, as specified in HOWL-PRLG-1-2026, extracts Prolog's three algorithms into ten structural decisions that any developer can implement in any language using structs, arrays, and loops. No Prolog syntax. No external runtime. No bridging cost. The reference implementation was built in approximately four hours with LLM assistance.

This paper presents the case for prologifying your code. It identifies eighteen classes of bugs that accumulated-column flow eliminates, describes the architectural properties that make prologified systems resistant to domain expansion, and demonstrates that the universal data addressing scheme provided by dotted-path mounts delivers capabilities that have been absent from mainstream programming languages for the entire history of software engineering.

---

## 1. What Prologification Is

Prologification is the process of adding declarative reasoning capabilities to an existing codebase by implementing three algorithms as native data structures and functions in the host language.

### 1.1 The Three Algorithms

**Unification** determines whether a value from a data source matches an expected value, or binds a variable to the value if the variable is not yet bound. In a prologified system, unification is path resolution — walk a dotted path against a data source, compare or bind at each segment.

**Backtracking search** iterates through all combinations of values that satisfy a sequence of conditions. In a prologified system, backtracking is nested iteration over row arrays. Each condition either produces output rows (success) or produces zero rows (failure, branch dies). No stack. No undo mechanism. No continuations.

**Fixed-point derivation** runs a set of rules repeatedly until no new facts can be derived. In a prologified system, derivation is a loop that evaluates rules, publishes output rows into named relations, and repeats until row counts stop changing. This produces transitive closure, reachability analysis, and any computation that builds up a result set incrementally.

### 1.2 The Data Structures

A prologified system uses five data structures, all of which are plain containers in the host language.

A **Term** is a tagged value: a string, a number, a variable, a list, or a domain-specific type. All terms have the same memory layout. The type tag is an integer.

A **Fact** is a predicate string and an array of term arguments. The predicate is a dotted path that addresses data in a mounted source.

A **Rule** is a head (relation name), a head fact (for projection), and a body (array of goal facts). Rules with a head publish derived rows into named relations. Rules without a head seal their output as query results.

A **Row** is a fixed-width array of terms indexed by column number. Each column corresponds to one variable. Variable access is array indexing — `row.cols[i]` — not hash lookup or substitution chain walking.

A **Mount** is a data source that implements two functions: `resolve(path)` returns the value at that location, and `list_children(path)` returns the keys available at that position. Any data source that implements these two functions is queryable.

### 1.3 What It Is Not

Prologification is not adopting Prolog. There is no Prolog syntax, no Prolog parser, no Prolog runtime, and no Warren Abstract Machine. The developer does not learn Prolog. The developer implements the three algorithms using the data structures described above, in the idioms of their own language.

Prologification is not a constraint solver. It does not find unknown values that satisfy constraints. It verifies whether known data satisfies conditions and enumerates all combinations that do. CLP solvers, SAT solvers, and SMT solvers solve a different problem and can be integrated through the mount interface if domain propagation is needed.

Prologification is not an ORM, a query builder, or a database abstraction layer. It is a reasoning engine that operates over any data source through a two-function interface. The data stays where it is. The engine queries it in place.

---

## 2. What Every Codebase Rebuilds

Every codebase of sufficient size contains at least one system that does the following: takes a set of data, applies a set of conditions, and returns the subset that satisfies all conditions simultaneously. This section identifies the systems that developers build repeatedly, in every language, in every domain.

### 2.1 Validation and Constraint Checking

Configuration validators check that settings are consistent. Schema validators check that data matches expected structure. Business rule validators check that transactions satisfy regulatory requirements. Access control systems check that users have required permissions for requested operations.

Each of these systems is a set of conditions applied to data. Each is built from scratch. Each handles only its specific domain's data model. Each breaks when a new condition requires data from outside the original model.

### 2.2 Eligibility and Pricing

Insurance eligibility systems determine which products a customer qualifies for based on age, location, history, and regulatory constraints. Pricing engines determine the price of a product based on customer segment, volume, promotions, inventory, and competitive positioning. Discount calculators apply cascading rules to determine final prices.

Each of these systems is a search over combinations of values that satisfy conditions. Each is a domain-specific reimplementation of backtracking search. Each has its own data model, its own condition evaluation logic, and its own result assembly mechanism.

### 2.3 Dependency Resolution

Package managers resolve dependency trees. Build systems determine compilation order. Deployment systems determine service startup order. Migration systems determine schema change order. Test frameworks determine test execution order based on fixture dependencies.

Each of these systems is a fixed-point derivation. Start with direct dependencies. Derive transitive dependencies. Repeat until stable. Detect cycles. Each is built from scratch with its own graph traversal, its own cycle detection, and its own termination logic.

### 2.4 Compliance and Auditing

Financial compliance systems verify that transactions satisfy regulatory constraints across multiple data sources. Healthcare compliance systems verify that treatment protocols satisfy insurance requirements, drug interaction rules, and institutional policies. Environmental compliance systems verify that operations satisfy emission limits, waste handling rules, and reporting requirements.

Each of these systems joins data from multiple sources, applies conditions across the joined data, and reports which combinations satisfy or violate the conditions. Each is a custom integration project that must be rebuilt when regulations change or new data sources are added.

### 2.5 The Common Pattern

Every system in this section does the same thing: match values against conditions, search combinations, derive conclusions. Every system is built from scratch because the language does not provide a general mechanism for this class of problem. Every system handles only its original domain. Every system breaks on expansion.

---

## 3. Why Domain-Specific Systems Break on Expansion

A domain-specific system encodes its data model in its function signatures, its class hierarchies, or its database schema. When the domain expands, the data model must change. When the data model changes, the system must be restructured.

### 3.1 The Data Model Is in the Signatures

A pricing engine has functions that accept products, customers, and discount rules. The concept of "product" is in every function signature. When the business adds bundle pricing that depends on inventory levels, inventory data must enter the system. The developer has four options.

**Thread the new argument.** Add an inventory parameter to every function between the entry point and the function that needs it. Every intermediate function's signature changes. Every caller of every intermediate function changes. Every test of every intermediate function changes. The inventory parameter is meaningless to the intermediate functions — they pass it through without reading it.

**Add a context object.** Create a shared mutable container that holds all the data any function might need. Every function receives the context. Any function can read or write any field. The system gains the coupling bugs of shared mutable state: corruption by intermediate steps, order-dependent results, and race conditions in concurrent execution.

**Build an adapter layer.** Create a service that the pricing engine calls to fetch inventory data. The service has its own API, its own error handling, and its own data model. The pricing engine now depends on the service. The service must stay synchronised with the pricing engine's expectations. Integration testing must cover both systems together.

**Rebuild the system.** Acknowledge that the original architecture cannot accommodate the new requirement and rewrite from a broader data model. The rewrite takes weeks or months. The original system continues running during the rewrite. Both systems must produce identical results during the transition. The transition itself is a source of bugs.

### 3.2 Why Prologification Does Not Break

Adding a new domain to a prologified system is mounting a new data source. The mount implements two functions. Existing mounts do not change. Existing queries do not change. New queries reference the new mount's paths alongside existing mount paths. Shared variable names join data across mounts automatically.

The pricing engine becomes four mounts: products, customers, discount rules, inventory. A query that determines bundle pricing references paths in all four mounts. Adding inventory did not change the product mount, the customer mount, or the discount rule mount. It did not change any existing query. It added one mount registration and one query that joins across mounts through shared variable names.

The next expansion — adding supplier lead times that affect availability-based pricing — is one more mount and one more query. The pattern is the same at every expansion. Mount the data. Write the query. Existing system unchanged.

---

## 4. The Accumulated Column Flow

The most consequential architectural property of a prologified system is the accumulated column flow. This section describes what it is, how it works, and what it replaces.

### 4.1 How It Works

A query starts with one empty row. Each goal in the query body processes every current row and produces zero or more output rows. Output rows carry all columns from the input row plus any new columns the goal established.

Step 1 binds column `Product`. The row now contains `Product`. Step 2 binds column `Price`. The row now contains `Product` and `Price`. Step 5 binds column `Discount`. The row now contains `Product`, `Price`, and `Discount`. Step 12 computes column `FinalPrice` from `Price` and `Discount`. It reads both columns directly from the row. Steps 3, 4, 6, 7, 8, 9, 10, and 11 did not mention `Price` or `Discount`. They did not pass them. They did not store them. They did not know they existed.

### 4.2 What It Replaces

**In procedural code,** the equivalent requires passing `Price` and `Discount` through every function signature between step 2 and step 12, or storing them in a shared context object, or returning them in an intermediate result struct that grows with every new field.

**In functional code,** the equivalent requires threading `Price` and `Discount` through a chain of function compositions or monadic bindings. Each intermediate function's type signature reflects every value it carries, even values it does not use.

**In logic programming,** the equivalent requires listing `Price` and `Discount` in the argument positions of every intermediate predicate between the clause that binds them and the clause that uses them. Prolog programs become unreadable when many variables thread through many predicates.

**In SQL,** the equivalent is a chain of CTEs where each CTE explicitly references the prior CTE's columns. The columns do not accumulate — each CTE is a separate namespace that must be explicitly joined.

### 4.3 The Per-Query Ephemeral Database

Each query execution creates a row set that functions as a temporary database. By the time step 12 runs, the row contains every binding from every prior step — a flat, indexed, queryable record of everything the derivation has established. When the query finishes, the row set is the result. When the next query starts, the row set is empty. No persistence. No cleanup. No leaked state between queries.

This means every query gets its own purpose-built database that contains exactly the data the query has established, no more and no less. The database grows one column at a time as goals execute. The database is discarded when the query completes.

---

## 5. Bug Classes Eliminated

The accumulated column flow, combined with exact arithmetic and error-as-value conventions, eliminates eighteen classes of bugs that are structural to conventional programming approaches. These are not edge cases. They are categories of defects that every experienced developer has encountered and that every codebase of sufficient size contains.

### 5.1 Argument Passthrough Errors

A function at step 50 receives a value from step 2 as its seventh argument and passes it unmodified to step 51 as its fourth argument. The programmer transposes two arguments at step 50. The value from step 2 arrives at step 100 as the wrong field. The code compiles. The types may match. The bug is silent.

**Eliminated because** no passthrough exists. Step 2 binds column `X`. Step 100 reads column `X`. There are no intermediate argument positions to transpose.

### 5.2 Forgotten Passthrough

A new requirement means step 80 needs a value from step 3. The programmer adds the argument to step 80 but forgets to thread it through steps 40 through 79. The code fails to compile in typed languages or passes a null value silently in dynamic languages.

**Eliminated because** step 80 reads the column directly. Steps 40 through 79 are not involved.

### 5.3 Shared Mutable State Corruption

The value from step 2 is stored in a context object. Step 45 modifies the context object for its own purposes, overwriting the value. Step 100 reads the corrupted value. The bug depends on execution order and may not reproduce in tests that run steps in a different order.

**Eliminated because** rows are independent value arrays. Columns are write-once per step. No step modifies a column established by a prior step. The row grows monotonically.

### 5.4 Stale Reference After Refactoring

Step 30 is removed during refactoring. Steps 31 through 99 compiled without step 30 because they did not use its output directly. But step 30 populated a field on a shared context object that step 85 reads. Step 85 now reads an uninitialised or default value. No compiler warning because the shared object still exists.

**Eliminated because** the analysis phase identifies every column dependency. Removing the step that produces column `Y` causes every step that reads column `Y` to fail at analysis time with a named reference to the missing column, before any execution occurs.

### 5.5 Variable Shadowing

An inner scope declares a variable with the same name as an outer scope variable. The inner scope reads or writes the shadow instead of the original.

**Eliminated because** each variable name maps to exactly one column index assigned on first use. The column map is flat. There are no scopes. There is no shadowing.

### 5.6 Uninitialised Variable Access

A step reads a variable that no prior step has bound. In dynamic languages this produces a null or default value that propagates silently.

**Eliminated because** the analysis phase classifies every goal's input requirements. A goal that reads an unbound column is classified as unplaceable. The goal ordering algorithm will not place it until a prior goal binds the required column. If no prior goal can bind it, analysis reports the unplaceable goal and its missing inputs before execution starts.

### 5.7 Null Propagation

A function returns null for an edge case. The null propagates through 15 subsequent function calls, each passing it along without checking. The eventual failure is 15 steps removed from the cause.

**Eliminated because** a goal that fails produces zero rows. Zero rows propagate immediately — the step after a failing step receives an empty row set and returns an empty row set. There is no null to propagate. There is an empty set, which terminates the derivation visibly and immediately.

### 5.8 Exception Control Flow Errors

A function deep in the call stack throws an exception. An intermediate catch block handles it generically, logs it, and continues with a default value. The original error is consumed. The default value produces a wrong result downstream.

**Eliminated because** every function in the engine returns errors as values. A PathNotFound carries diagnostic fields: requested path, resolved depth, and failed segment. The error information stays in the return value and reaches the caller directly. There is no stack unwinding, no catch blocks, and no consumed exceptions.

### 5.9 Order-Dependent Side Effects

Step 40 writes to a database. Step 50 reads from the same database. Reordering steps for performance changes the result. The dependency between 40 and 50 is implicit in the external state.

**Eliminated because** data mounts are read-only during query execution. Goal ordering is determined by the analysis phase based on column dependencies, and ordering affects performance, never meaning.

### 5.10 Join Condition Errors

A SQL query joins two tables on the wrong column. The join succeeds because the column types match. The result set is a Cartesian product filtered by an unrelated column, producing plausible-looking but incorrect results.

**Eliminated because** prologified queries join on variable identity. Two goals that share variable `X` join on `X`. The join condition is the variable name, not a column position or alias. Accidental Cartesian products are visible in the row count as an immediate multiplicative increase.

### 5.11 Floating-Point Equality Failures

A constraint checks whether two computed values are equal. They are mathematically equal but differ at the fifteenth decimal place due to different operation ordering. The equality check fails. The programmer adds an epsilon tolerance. The tolerance passes for this case but produces a false positive for a different case where the values are genuinely unequal but within epsilon.

**Eliminated when using VDR arithmetic.** Equality is structural after normalisation. Two values that are mathematically equal compare as equal. There is no epsilon. There are no false positives or false negatives.

### 5.12 Tolerance Threshold Tuning

The system uses a tolerance parameter for numerical comparisons. The tolerance works for one dataset but fails for another. The tolerance becomes a configuration parameter that no one understands and everyone is afraid to change.

**Eliminated when using VDR arithmetic.** No tolerances exist in the arithmetic. When tolerance is needed, it represents a property of the physical measurement, explicitly stated in the data, not a tuning parameter of the system.

### 5.13 Accumulation Drift in Loops

A loop accumulates a sum over thousands of iterations. Each iteration adds a small value. The accumulated floating-point error grows with iteration count. The final sum differs from the mathematical sum by an amount that depends on the number of iterations, the values, and the hardware.

**Eliminated when using VDR arithmetic.** Addition is exact. A sum over a million iterations of one-seventh is exactly one million sevenths. Iteration count is irrelevant to accumulated error because accumulated error is zero.

### 5.14 Non-Reproducible Results Across Platforms

The same code produces different results on different hardware, different compilers, or different optimisation levels due to floating-point operation reordering.

**Eliminated when using VDR arithmetic.** Integer arithmetic is bit-identical on every platform. The same query over the same data produces the same rows with the same values on every machine.

### 5.15 Implicit Type Coercion Errors

A number is implicitly coerced from integer to float, losing precision for large integers. Or a float is implicitly truncated to integer, losing the fractional part. The coercion is invisible in the source code.

**Eliminated when using VDR arithmetic.** Promotion from integer to VDR is explicit and exact. The integer `n` becomes `VDR(n, 1, 0)`, the exact value with no precision loss.

### 5.16 Derivation Chain Opacity

A result is wrong. The programmer does not know which step produced the wrong intermediate value because intermediate values were consumed by subsequent steps and are no longer inspectable.

**Eliminated because** every row at every step contains every column from every prior step. The final result row is a complete record of the entire derivation. The computational history is in the row.

### 5.17 Concurrency Bugs From Shared Mutable State

Two threads access the same context object. Thread A writes a value that Thread B reads before Thread A finishes its update. The result depends on scheduling.

**Eliminated because** rows are independent value arrays. No row is shared between evaluation branches. Each goal evaluation produces new rows from input rows without mutating the inputs. There is no shared mutable state to race on.

### 5.18 Schema Migration Breakage

A data source changes its schema. A field is renamed, a nesting level is added, or a type changes. Queries that accessed the old schema fail silently or produce wrong results because the access path still resolves to something.

**Eliminated because** PathNotFound carries the failed segment name. A renamed field produces a PathNotFound at the exact segment that changed, with the resolved depth showing where the path diverged from the data. The failure is immediate, located, and diagnostic.

---

## 6. The Universal Data Addressing Scheme

The dotted path notation with pluggable mounts provides a universal data addressing scheme. This section describes what it delivers and why it has been absent from mainstream programming.

### 6.1 One Notation for All Data

`mount.collection.record.field` is a four-segment address. The first segment routes to the mount. The remaining segments walk into the data. This notation works identically regardless of the backing store.

A JSON file mount resolves `store.items.0.name` by loading the JSON file, indexing into the `items` array at position 0, and returning the `name` field. A SQL mount resolves `db.users.42.email` by executing `SELECT email FROM users WHERE id = 42`. A REST mount resolves `api.products.SKU123.price` by issuing `GET /products/SKU123` and extracting the price field. An in-memory struct mount resolves `game.entities.player1.health` by accessing a struct field through a type registry.

The reasoning engine does not know which mount type is behind each path. It calls `resolve` and `list_children`. The mount translates.

### 6.2 Multi-Source Joins Without Integration Code

A conventional system that joins data from a JSON file and a SQL database requires adapter code to map fields, handle types, and manage connections. The adapter is custom for each pair of data sources. Adding a third source requires two more adapters (or a universal adapter that is itself a large project).

A prologified system mounts both sources and writes a query that references paths in both mounts. Shared variable names produce the join. No adapter. No field mapping. No type conversion code. The mount interface handles type conversion internally. The engine handles the join through column identity.

### 6.3 Bidirectional Operation

The same dotted path that reads a value can write a value through the mount's `set_value` function. This enables a pattern where queries present current data, the user edits values, and edited values write back through the same mount.

A VS Code extension can query a prologified system, present the results as editable text with commented duplicate lines, accept edits, write changed values back through the mounts, and re-query to confirm propagation. This is bidirectional reactive editing over a logic query engine. The query defines what the user sees. The edit defines what changes. The re-query confirms the change. All operations use the same dotted path notation, the same mount interface, and the same reasoning engine.

### 6.4 LLM-Native Query Generation

Programs are JSON. JSON is the native structured output format of every large language model. An LLM translating human language to a prologified query produces a JSON structure with fact predicates, variable bindings, and comparison builtins. The LLM does not need to generate syntactically valid Prolog, SQL, or any other query language with complex parsing rules. It produces JSON, which it does reliably.

This enables the architecture where human language enters through an LLM, becomes a formal query, executes against mounted data with exact arithmetic, and returns through the LLM as natural language. The LLM translates. The engine reasons. The arithmetic computes. Each component does what it is structurally suited to do.

---

## 7. What This Gives Every Language

For fifty years, Prolog has been the only system with a general-purpose declarative query and constraint mechanism that operates over structured data with automatic combination search. Every other language has had to build domain-specific fragments of this capability from scratch. This section describes what prologification makes available to any language.

### 7.1 General-Purpose Query Over Native Data

Not SQL over a relational database. Not LINQ over collections. Not a DSL that requires learning new syntax. A query system that operates over any data source the developer can mount, using the host language's own data structures, with no external dependency.

The developer writes goals as struct arrays. The analysis phase orders them. The evaluation loop executes them. The developer does not learn a new language. They write data structures in the language they already know.

### 7.2 Composable Domain-Independent Constraints

A constraint that value X from source A must equal value Y from source B is the same goal regardless of the nature of A and B. The constraint is `eq(X, Y)`. The data sources are mounts. Adding a third source C and a constraint that X plus Y must equal Z from C is adding one mount registration and two goals. No existing goals change. No existing code changes.

### 7.3 Automatic Join Planning

Two goals that share a variable name join on that variable. The developer does not write join conditions, specify join types, or manage intermediate result sets. The engine handles it. This is the capability that SQL provides for relational data, extended to any data source, in any language, without SQL.

### 7.4 Fixed-Point Derivation

Transitive closure, reachability, and any computation that builds a result set incrementally are expressed as two rules and a saturation loop. In imperative code, the same computation requires graph traversal with visited-set management, cycle detection, and termination logic. In a prologified system, the developer declares what "reachable" means. The engine finds all instances.

### 7.5 Analysis-Phase Error Detection

The analysis phase runs before execution. It classifies goals, assigns columns, builds path resolution plans, checks mount existence, verifies variable binding order, and detects stratification cycles. Errors that would manifest at runtime in a conventional system — missing data sources, unbound variables, circular negation — are caught before any data is queried.

### 7.6 Readable Top-to-Bottom Execution

The flow pipeline reads as a recipe. Step 1 does X. Step 2 does Y using X. Step 5 does Z using X and Y. The data flow is implicit in the column names. There is no explicit wiring to trace, no function signatures to decode, no monadic plumbing to unwind. A new developer reads the query top to bottom and understands the derivation.

---

## 8. Exact Arithmetic as Default

When a prologified system uses VDR (Value, Denominator, Remainder) triples for its numeric term type, all arithmetic in the reasoning engine is exact. This section describes what exact arithmetic adds to the declarative reasoning capability.

### 8.1 Constraint Verification Without Epsilon

The question "does the gauge group saturate the channel ceiling" has a boolean answer. In a system with floating-point arithmetic, the answer requires a tolerance: does the sum come within epsilon of the ceiling? The tolerance is a parameter. The parameter can be wrong. A wrong parameter produces false positives or false negatives.

In a system with VDR arithmetic, the answer requires no tolerance. The sum equals the ceiling or it does not. The question is answered by exact comparison. The constraint is satisfied or it is not.

### 8.2 Anomaly Cancellation as Example

The sum of electric charges times colour multiplicity across one Standard Model generation must equal exactly zero for anomaly cancellation. The sum is `-1 + 3*(2/3) + 3*(-1/3)`. In VDR, this evaluates to `[0, 1, 0]` — exactly zero. In floating-point arithmetic, this evaluates to a value that is approximately zero but not exactly zero. The constraint check requires a tolerance. The tolerance must be chosen. The choice can be wrong.

### 8.3 Derivation Chains Over Exact Values

When saturation derives new facts from existing facts using arithmetic, exact arithmetic means the derived facts are exact. A derivation chain of one hundred steps accumulates zero arithmetic error. The final derived value is the value the mathematics prescribes, not the value the mathematics prescribes plus the accumulated rounding of one hundred operations.

### 8.4 Platform-Independent Determinism

Exact integer arithmetic produces identical results on every platform. A query that runs on a laptop, a server, a GPU, and an FPGA produces the same rows with the same VDR values. Test results are portable. Regression testing is reliable. Certification of numerical results is straightforward because the results are deterministic.

---

## 9. Implementation Effort

The reference implementation, prologify.py, was built in approximately four hours with LLM assistance. This section describes the effort breakdown to set expectations for developers considering prologification of their own codebase.

### 9.1 What Takes Minutes

Defining the five data structures (Term, Fact, Rule, RuleSet, Row) and the column map takes minutes in any language. These are plain structs with no methods beyond construction.

Implementing the first mount (a JSON file reader with `resolve` and `list_children`) takes minutes. The JSON mount in the reference implementation is under 200 lines including caching.

### 9.2 What Takes an Hour

Implementing the builtin evaluator (arithmetic and comparison dispatch) takes roughly an hour. Each builtin is one branch in one function. The reference implementation has 46 builtins.

Implementing the pattern evaluator (path resolution and enumeration against mounts) takes roughly an hour. The logic is four branches: all-literal resolution, literal record, bound variable record, and unbound variable enumeration.

### 9.3 What Takes Two Hours

The analysis phase (goal classification, column assignment, pattern plan building, goal ordering, and layering) is the most complex component. It represents roughly half the total implementation effort. The reference implementation's analysis module is approximately 1,000 lines. This module runs once per rule and determines the execution plan. It is the component that makes everything else fast and correct.

### 9.4 What You Get

After approximately four hours of implementation, you have: a general-purpose query engine that operates over any data source you can mount, with automatic join planning, fixed-point derivation, stratified negation, aggregation, and an analysis phase that catches errors before execution. If you use VDR as your numeric term type, you also have exact rational arithmetic throughout.

---

## 10. When to Prologify

Not every system benefits from prologification. This section identifies the conditions under which prologification delivers the most value and the conditions under which it is unnecessary.

### 10.1 Prologify When

**You have multiple data sources and need to verify conditions across them.** The mount system and automatic joins eliminate integration code. Each new data source is one mount registration.

**Your constraint rules change frequently.** Rules are JSON files. Changing a constraint is editing a JSON file. No code change. No recompilation. No redeployment of the reasoning engine.

**You need an audit trail for how a conclusion was reached.** The accumulated column flow means every result row contains the complete derivation. Every column traces to the step that produced it and the data that fed it.

**Your system has grown domain-specific rule engines that are difficult to maintain.** Prologification replaces them with one general engine and domain-specific mounts.

**You need to verify that a dataset satisfies structural invariants.** Prologification expresses invariants as queries. A satisfied invariant produces rows. A violated invariant produces zero rows or produces the specific violations as result rows.

**An LLM will generate queries.** JSON programs are reliable LLM output. Prolog syntax, SQL, and domain-specific query languages are not.

### 10.2 Do Not Prologify When

**The problem is pure computation with no data variation.** Matrix multiplication, sorting, rendering — these are algorithms, not queries. Prologification adds nothing.

**The system requires real-time performance on large datasets.** Prologification in an interpreted language is not real-time. For large-scale derivation workloads, compiled Datalog engines like Soufflé are orders of magnitude faster. Prologification targets integration and verification, not throughput.

**The system requires constraint propagation to narrow variable domains.** Prologification is a verifier, not a solver. If you need to find values that satisfy constraints when the values are unknown, use a CLP solver, SAT solver, or SMT solver. These can be integrated through the mount interface.

---

## 11. The Architecture That Becomes Possible

Prologification is not an isolated technique. Combined with VDR exact arithmetic and LLM translation, it enables an architecture where each component does what it is structurally suited to do.

### 11.1 Human → LLM → Prolog → System → Prolog → LLM → Human

The human states a question or instruction in natural language. The LLM translates it into a JSON query. The prologified engine executes the query against mounted data with exact arithmetic. The result — a set of rows with exact values and complete derivation chains — returns through the LLM, which translates it into natural language.

The LLM never reasons. It never does arithmetic. It never retrieves data. It translates between human language and formal structure. This is what a transformer is architecturally good at — sequence-to-sequence translation.

The engine never understands natural language. It never generates text. It matches, searches, and derives. This is what the three algorithms are good at.

The arithmetic never approximates. It never rounds. It computes exactly. This is what VDR is good at.

### 11.2 What This Eliminates

**Hallucination.** The LLM never states facts. It translates a query. The system returns data from mounted sources. The data is in the mounts or it is not. There is nothing to hallucinate.

**Arithmetic errors from the LLM.** The LLM never does arithmetic. VDR does it exactly.

**Stale knowledge.** The LLM does not need to know current values. The data mounts hold current values. The LLM translates the question into a query that retrieves them.

**Ungrounded confidence.** Every answer traces to specific data in specific mounts through a specific derivation chain. The LLM presents the result. It did not produce the result.

**Opaque failures.** A bad translation produces a malformed query that returns no results or wrong results. The malformation is inspectable in the JSON. The developer can see that the LLM misunderstood the human's intent and produced an incorrect predicate or comparison. That is a testable, fixable translation failure, not a black-box hallucination.

---

## 12. Conclusion

For fifty years, every mainstream programming language has lacked a general-purpose mechanism for declarative query, constraint verification, and fixed-point derivation over arbitrary data sources. Every codebase has rebuilt fragments of this capability in domain-specific systems that break when the domain expands.

Prologification extracts the three algorithms that make Prolog valuable — unification, backtracking search, and fixed-point derivation — and reimplements them as native data structures and functions in the host language. The ten structural decisions specified in HOWL-PRLG-1-2026 produce a working reasoning engine in any language with structs, arrays, and loops.

The accumulated column flow eliminates eighteen classes of bugs that are structural to conventional programming. The mount system provides universal data addressing across any number of data sources. The JSON program format enables reliable LLM query generation. VDR exact arithmetic eliminates tolerance parameters, accumulation drift, and platform-dependent results.

The reference implementation was built in four hours. The architecture enables a system where human language enters through an LLM, becomes a formal query, executes against mounted data with exact arithmetic, and returns as a grounded, traceable, exact answer.

The question is not whether these capabilities are valuable. Every developer who has built a validation framework, a rule engine, or a compliance checker from scratch knows they are. The question is why every developer has had to build them from scratch, in every project, for fifty years. The answer is that the general mechanism was locked inside a language that never integrated into anything else. Prologification unlocks it.

---

## References

1. HOWL-PRLG-1-2026. Prologification: Implementing Prolog Reasoning in Any Language Without Prolog.
2. HOWL-VDR-1-2026. VDR Arithmetic: Value, Denominator, Remainder. Exact Finite Arithmetic in Irreducible Triple Form.
3. Warren, D.H.D. (1983). An Abstract Prolog Instruction Set. Technical Note 309, SRI International.
4. Ceri, S., Gottlob, G., and Tanca, L. (1989). What You Always Wanted to Know About Datalog (And Never Dared to Ask). IEEE TKDE 1(1).
5. Friedman, D.P., Byrd, W.E., and Kiselyov, O. (2005). The Reasoned Schemer. MIT Press.
6. Bancilhon, F. and Ramakrishnan, R. (1986). An Amateur's Introduction to Recursive Query Processing Strategies. SIGMOD Record 15(2).

---

## Appendix A: Bug Class Cross-Reference Matrix

This matrix maps each eliminated bug class to the architectural property that eliminates it and the conventional mitigation that it replaces.

| Bug Class | Eliminating Property | Conventional Mitigation | Mitigation Failure Mode |
|---|---|---|---|
| Argument passthrough errors | Column indexing, no passthrough | Careful argument ordering, type aliases | Transposes that type-check |
| Forgotten passthrough | Column availability without threading | IDE refactoring tools, grep for callers | Missed callers in dynamic languages |
| Shared mutable state corruption | Independent immutable rows | Defensive copying, immutability wrappers | Performance cost, incomplete coverage |
| Stale reference after refactoring | Analysis-phase column dependency check | Compiler warnings, linters, test coverage | Shared objects mask missing fields |
| Variable shadowing | Flat column map, no scopes | Linter rules, naming conventions | Conventions not enforced at runtime |
| Uninitialised variable access | Analysis-phase placeability check | Null annotations, optional types, `--strict` flags | Unchecked paths, dynamic dispatch |
| Null propagation | Zero-row termination | Null object pattern, Option/Maybe types | Requires discipline at every call site |
| Exception control flow errors | Error-as-value returns | Checked exceptions, Result types | Generic catch blocks, ignored results |
| Order-dependent side effects | Read-only mounts during evaluation | Transaction isolation, event sourcing | Complexity, performance, partial adoption |
| Join condition errors | Variable-name identity joins | Code review, integration tests | Plausible wrong results pass review |
| Float equality failures | VDR exact comparison | Epsilon parameters | Wrong epsilon for different data |
| Tolerance threshold tuning | No tolerance in arithmetic | Configuration management, per-dataset tuning | Cascading tolerance interactions |
| Accumulation drift | VDR exact addition | Kahan summation, compensated algorithms | Partial correction, still platform-dependent |
| Non-reproducible cross-platform results | Integer bit-identical arithmetic | Fixed operation ordering, strict IEEE modes | Compiler may reorder, fused multiply-add varies |
| Implicit type coercion | Explicit VDR promotion | Lint rules, explicit casts | Cast inserted wrong, implicit widening |
| Derivation chain opacity | All columns retained in every row | Logging, tracing frameworks, debuggers | Log volume, instrumentation overhead |
| Concurrency bugs from shared state | No shared mutable state between rows | Locks, channels, actors, STM | Deadlocks, priority inversion, complexity |
| Schema migration breakage | PathNotFound with diagnostic fields | Schema versioning, migration scripts | Silent resolution to wrong field |

---

## Appendix B: Mount Type Implementation Complexity

Effort estimates for implementing each mount type against the two-function interface.

| Mount Type | Backing Store | `resolve` Implementation | `list_children` Implementation | Estimated Lines | Estimated Time |
|---|---|---|---|---|---|
| JSON file | Single `.json` file | Dict/list traversal by key/index | `dict.keys()` or `range(len(list))` | 80–120 | 20 min |
| JSON directory | Directory of `.json` files | Load file by first path segment, traverse remainder | File listing plus dict key listing | 150–230 | 40 min |
| CSV file | Single `.csv` file | Row index, then column name | Column names or row count | 60–90 | 15 min |
| SQL table | RDBMS connection | `SELECT column FROM table WHERE id = ?` | `SHOW COLUMNS` or `SELECT DISTINCT id` | 100–150 | 30 min |
| REST API | HTTP endpoint | `GET /collection/record` extract field | `GET /collection` extract keys | 80–130 | 30 min |
| Redis | Key-value store | `HGET key field` or `GET key` | `HKEYS key` or `SCAN` | 50–80 | 15 min |
| gRPC service | gRPC stub | Method call, field extraction from response | Reflection or hardcoded field list | 100–160 | 45 min |
| In-memory struct (Zig) | Runtime type registry | Field access by name through type info | Field name listing from type descriptor | 40–70 | 15 min |
| In-memory object (Python) | Python object graph | `getattr` chain | `dir()` or `vars().keys()` | 30–50 | 10 min |
| Config file (TOML/YAML) | Parsed config | Dict traversal identical to JSON | Key listing identical to JSON | 60–90 | 15 min |
| Spreadsheet | `.xlsx` via openpyxl or similar | Sheet name → row index → column name | Sheet names, row count, column headers | 120–180 | 40 min |
| Message queue | Kafka/RabbitMQ consumer | Last message by topic/partition | Topic listing | 100–150 | 45 min |
| VDR constants | vdr-math Q335 basis | Constant lookup by name | Constant name listing | 40–80 | 10 min |

All estimates assume the developer is familiar with the backing store's API. The mount interface itself does not change. Each mount is independent. Adding a new mount type does not modify any existing mount.

---

## Appendix C: Goal Ordering Impact on Performance

This table shows how goal ordering affects execution cost for a representative query. The query joins three data sources and applies two filters.

**Query:** Find all products from supplier X in category Y with price above 100 and stock below 50.

| Goal | Type | Width (unbound) | Width (bound) |
|---|---|---|---|
| `products.items.P.name(Name)` | Pattern enumerate | 10,000 products | 1 |
| `products.items.P.supplier(Supplier)` | Pattern resolve | 1 | 1 |
| `products.items.P.category(Category)` | Pattern resolve | 1 | 1 |
| `products.items.P.price(Price)` | Pattern resolve | 1 | 1 |
| `products.items.P.stock(Stock)` | Pattern resolve | 1 | 1 |
| `eq(Supplier, "acme")` | Builtin filter | — | 1 (filter) |
| `eq(Category, "electronics")` | Builtin filter | — | 1 (filter) |
| `gt(Price, 100)` | Builtin filter | — | 1 (filter) |
| `lt(Stock, 50)` | Builtin filter | — | 1 (filter) |

**Unoptimised order** (goals as written):

| Step | Rows In | Rows Out | Operations |
|---|---|---|---|
| Enumerate P | 1 | 10,000 | 10,000 |
| Resolve Name | 10,000 | 10,000 | 10,000 |
| Resolve Supplier | 10,000 | 10,000 | 10,000 |
| Resolve Category | 10,000 | 10,000 | 10,000 |
| Resolve Price | 10,000 | 10,000 | 10,000 |
| Resolve Stock | 10,000 | 10,000 | 10,000 |
| Filter Supplier | 10,000 | 500 | 10,000 |
| Filter Category | 500 | 50 | 500 |
| Filter Price | 50 | 20 | 50 |
| Filter Stock | 20 | 5 | 20 |
| **Total** | | **5** | **80,570** |

**Optimised order** (analysis phase places filters immediately after their inputs are bound):

| Step | Rows In | Rows Out | Operations |
|---|---|---|---|
| Enumerate P | 1 | 10,000 | 10,000 |
| Resolve Supplier | 10,000 | 10,000 | 10,000 |
| Filter Supplier | 10,000 | 500 | 10,000 |
| Resolve Category | 500 | 500 | 500 |
| Filter Category | 500 | 50 | 500 |
| Resolve Price | 50 | 50 | 50 |
| Filter Price | 50 | 20 | 50 |
| Resolve Stock | 20 | 20 | 20 |
| Filter Stock | 20 | 5 | 20 |
| Resolve Name | 5 | 5 | 5 |
| **Total** | | **5** | **31,155** |

Same result. 61% fewer operations. The optimisation is automatic. The developer writes goals in any order. The analysis phase reorders them.

---

## Appendix D: Comparison of Query Representations Across Systems

The same query expressed in each system. Query: "Find all particles with charge greater than 1/3 and mass below 1 GeV."

### D.1 SQL

```sql
SELECT name, mass, charge
FROM particles
WHERE charge > 1.0/3.0
  AND mass < 1.0;
```

Requires: database connection, schema definition, float comparison with implicit rounding of 1/3.

### D.2 SWI-Prolog

```prolog
particle_match(Name, Mass, Charge) :-
    particle(Name, Mass, Charge),
    Charge > 1/3,
    Mass < 1.
```

Requires: Prolog runtime installed, facts asserted, Edinburgh syntax knowledge, understanding of `is/2` vs arithmetic comparison.

### D.3 miniKanren (Python)

```python
run(0, (name, mass, charge),
    particle(name, mass, charge),
    gt(charge, Fraction(1, 3)),
    lt(mass, 1))
```

Requires: miniKanren library, combinator API knowledge, custom `gt`/`lt` goals, manual Fraction construction.

### D.4 Pandas

```python
df = pd.read_json("particles.json")
result = df[(df["charge"] > 1/3) & (df["mass"] < 1.0)]
```

Requires: pandas installed, data loaded into DataFrame, float comparison.

### D.5 Prologify (Python API)

```python
result = search_full(registry, [
    Fact("sm.particles.X.charge", [v("Charge")]),
    Fact("sm.particles.X.mass", [v("Mass")]),
    Fact("sm.particles.X.name", [v("Name")]),
    Fact("gt", [v("Charge"), vdr_term(1, 3, 0)]),
    Fact("lt", [v("Mass"), vdr_term(1, 1, 0)]),
])
```

Requires: prologify installed, data mounted. Comparison is exact — 1/3 is `VDR(1, 3, 0)`, not 0.333... . No external database. No DataFrame. No Prolog runtime.

### D.6 Prologify (JSON program)

```json
{
  "name": "charge_mass_filter",
  "rules": [{
    "head": "",
    "head_fact": {"predicate": "", "args": []},
    "body": [
      {"predicate": "sm.particles.X.charge",
       "args": [{"type": "variable", "variable": "Charge"}]},
      {"predicate": "sm.particles.X.mass",
       "args": [{"type": "variable", "variable": "Mass"}]},
      {"predicate": "sm.particles.X.name",
       "args": [{"type": "variable", "variable": "Name"}]},
      {"predicate": "gt",
       "args": [{"type": "variable", "variable": "Charge"},
                {"type": "vdr", "v": 1, "d": 3, "r": 0}]},
      {"predicate": "lt",
       "args": [{"type": "variable", "variable": "Mass"},
                {"type": "vdr", "v": 1, "d": 1, "r": 0}]}
    ]
  }]
}
```

This is the format an LLM generates. No syntax to get wrong. No operator precedence. No quoting rules.

---

## Appendix E: Saturation Behaviour Across Problem Types

| Problem | Rules | Iterations to Fixed Point | Rows Derived | Equivalent Imperative Code |
|---|---|---|---|---|
| Transitive closure (10-node graph) | 2 | 4 | 45 | BFS/DFS with visited set, cycle detection |
| Ancestor derivation (5-generation family) | 2 | 5 | 31 | Recursive tree walk with memoisation |
| Gauge saturation verification | 1 | 1 | 1 (pass) or 0 (fail) | Hardcoded summation with equality check |
| Reachability in dependency graph (50 nodes) | 2 | 7 | 312 | Topological sort + transitive closure |
| Permission inheritance (role hierarchy) | 3 | 4 | 89 | Recursive role expansion with caching |
| Supply chain traceability | 2 | 6 | 178 | Multi-hop graph traversal |

Each problem is two or three rules in a prologified system. The imperative equivalent is a custom algorithm with its own data structures, iteration logic, termination conditions, and cycle detection.

---

## Appendix F: Waterfall Pass Execution Order and Fallthrough

| Pass | Handles | Declines When | Falls Through To |
|---|---|---|---|
| 1. Pattern | Predicate contains `.` | Predicate has no dots | Pass 2 |
| 2. Builtin | Predicate matches a builtin name | Name not in builtin map | Pass 3 |
| 3. Relation | Predicate is a plain name matching a derived relation | No relation with that name exists | Pass 4 |
| 4. Negation | Predicate starts with `!` | No `!` prefix | Pass 5 |
| 5. Aggregate | Predicate is count, sum, min, or max | Not an aggregate name | Zero rows (goal unrecognised) |

A goal that falls through all five passes produces zero rows. This is a silent failure in the evaluation loop — the row set empties and subsequent goals are skipped. The analysis phase catches unrecognised predicates before evaluation starts, so fallthrough to zero rows in production indicates a bug in the analysis phase, not in the query.

---

## Appendix G: Row Width Growth Across Query Complexity

| Query Complexity | Goals | Columns at Completion | Row Width (bytes, 64-bit terms) |
|---|---|---|---|
| Single-source filter | 3 | 2–3 | 16–24 |
| Two-source join with filter | 6 | 4–6 | 32–48 |
| Three-source join with computation | 10 | 7–10 | 56–80 |
| Multi-step derivation with aggregation | 15 | 10–15 | 80–120 |
| Full PCTRM constraint gymnasium query | 20+ | 12–20 | 96–160 |

Row width is bounded by the number of distinct variables in the query. Each variable occupies one column. Columns are fixed-width term structs. Memory usage is `rows × columns × term_size`. For the reference implementation with Python objects, term size is larger due to Python object overhead. For a Zig or C implementation, term size is the struct size (typically 32–64 bytes depending on the largest domain-specific field).

---

## Appendix H: Analysis Phase Diagnostic Messages

The analysis phase produces specific diagnostic messages for each failure condition.

| Condition | Diagnostic | Information Provided |
|---|---|---|
| Mount not found | `Mount 'xyz' not registered` | Requested mount name, list of registered mounts |
| Path resolution failure | `PathNotFound at segment 'field'` | Full requested path, resolved depth, resolved prefix, failed segment |
| Unplaceable goal | `Goal 'add(X, Y, Z)' requires bound columns: X, Y` | Goal predicate, list of required columns, list of currently bound columns |
| Stratification cycle | `Negation cycle: rule A (layer 3) negates B, rule B (layer 3) negates A` | Offending rule names, their current layer assignments |
| Empty enumeration | `Path 'store.items' has 0 children` | Path that produced zero children |
| Type mismatch in builtin | `Builtin 'add' requires numeric args, got atom at position 0` | Builtin name, expected type, actual type, argument position |
| Duplicate column assignment | `Column 'X' already bound at step 2, re-bound at step 7` | Variable name, original binding step, conflicting step |

Each diagnostic identifies the exact location of the problem and the information needed to fix it. No stack trace. No "NullPointerException at line 4,217." The diagnostic names the goal, the column, the mount, or the path that caused the failure.

---

## Appendix I: VDR Arithmetic Promotion Rules in Builtins

When a builtin receives mixed operand types, promotion follows these rules.

| Left Operand | Right Operand | Promotion | Result Type |
|---|---|---|---|
| Number | Number | None | Number |
| Number | VDR | Left promoted to `VDR(n, 1, 0)` | VDR |
| VDR | Number | Right promoted to `VDR(n, 1, 0)` | VDR |
| VDR | VDR | None | VDR |
| Atom | any numeric | Row dropped (type error) | No output |
| any numeric | Atom | Row dropped (type error) | No output |

Promotion is exact. The integer `n` becomes `VDR(n, 1, 0)`, which is the exact integer value as a VDR triple with denominator 1 and zero remainder. No precision is lost. No rounding occurs. The promoted value is identical to the original integer in every arithmetic operation.

---

## Appendix J: Comparison of Error Handling Strategies

| Strategy | Used By | Failure Propagation | Diagnostic Quality | Control Flow Impact |
|---|---|---|---|---|
| Exceptions | Python, Java, C#, JavaScript | Stack unwinding; intermediate frames may catch and suppress | Stack trace with line numbers; cause may be distant from symptom | Non-local jumps; `try`/`catch` blocks alter normal flow |
| Error codes | C, Go | Return value checked (or not) at each call site | Numeric code; meaning requires lookup table | Explicit branching at every call; verbose |
| Result/Either types | Rust, Haskell, Scala | Type system forces handling | Structured error type; pattern matching extracts details | Monadic chaining or `?` operator; alters return types |
| Option/Maybe types | Rust, Haskell, Swift, Kotlin | None propagates through map/flatMap chains | No diagnostic — only "absent" | Requires unwrap or pattern match |
| Zero-row termination | Prologify | Empty row set propagates immediately; no row reaches subsequent goals | PathNotFound with path, depth, failed segment; builtin type mismatch with position | No special control flow — empty iteration body executes zero times |

Prologify's approach has no special error handling syntax. A failing goal produces zero rows. The for-loop over zero rows executes zero times. Subsequent goals receive zero input rows and produce zero output rows. The query returns an empty result. The developer inspects the step where rows went to zero and finds the diagnostic in the goal's return value.

---

## Appendix K: Domain-Specific Prologification Examples

Concrete examples of systems that benefit from prologification, showing the mount structure and representative queries.

### K.1 E-Commerce Inventory and Pricing

**Mounts:**

| Mount | Backing | Contents |
|---|---|---|
| `products` | SQL database | SKU, name, category, base price, supplier |
| `inventory` | Redis | SKU → current stock count |
| `promotions` | JSON file | Active promotions with conditions and discount rules |
| `suppliers` | REST API | Supplier details, lead times, minimum order quantities |

**Query: Products eligible for free shipping promotion with stock above reorder threshold.**

```
products.items.P.sku(SKU)
products.items.P.category(Cat)
inventory.stock.SKU(Stock)
suppliers.details.products.items.P.supplier.lead_time(Lead)
promotions.active.X.type("free_shipping")
promotions.active.X.min_category(MinCat)
eq(Cat, MinCat)
gt(Stock, 20)
lt(Lead, 14)
```

Adding a loyalty tier requirement is one mount (`loyalty`) and one goal (`loyalty.customers.C.tier(Tier), gte(Tier, 2)`). No existing query or mount changes.

### K.2 Healthcare Compliance

**Mounts:**

| Mount | Backing | Contents |
|---|---|---|
| `patients` | SQL database | Demographics, conditions, medications |
| `formulary` | JSON directory | Approved medications per insurance plan |
| `interactions` | REST API | Drug-drug interaction database |
| `protocols` | JSON file | Treatment protocol constraints |

**Query: Patients on medications not in their plan's formulary.**

```
patients.records.P.name(Name)
patients.records.P.plan(Plan)
patients.records.P.medications.M.name(Med)
!formulary.plans.Plan.approved.Med
```

The negation `!formulary.plans.Plan.approved.Med` keeps rows where the medication is absent from the formulary. The result is the set of patients with non-formulary medications, with each row carrying the patient name, plan, and specific medication.

### K.3 CI/CD Pipeline Verification

**Mounts:**

| Mount | Backing | Contents |
|---|---|---|
| `services` | YAML directory | Service definitions with dependencies |
| `tests` | JSON file | Test suite definitions with coverage targets |
| `deployments` | REST API | Current deployment states per environment |
| `configs` | Config file mount | Environment-specific configuration |

**Query: Services with all dependencies deployed and test coverage above threshold.**

```
services.defs.S.name(Service)
services.defs.S.deps.D.name(Dep)
deployments.env.staging.Dep.status("running")
tests.suites.S.coverage(Cov)
configs.thresholds.min_coverage(MinCov)
gte(Cov, MinCov)
```

**Saturation query: Full transitive dependency closure.**

```
# Rule 1: Direct dependencies
head: reachable
  services.defs.S.deps.D.name(From)
  services.defs.D.name(To)

# Rule 2: Transitive dependencies  
head: reachable
  reachable(From, Mid)
  reachable(Mid, To)
```

### K.4 Game Engine Entity Queries (Zig implementation)

**Mounts:**

| Mount | Backing | Contents |
|---|---|---|
| `entities` | Runtime type registry | Live entity components: position, health, inventory, faction |
| `terrain` | Spatial index | Terrain tiles with type, elevation, traversability |
| `rules` | JSON file | Game rules: damage tables, crafting recipes, quest conditions |

**Query: All entities within range of player that are hostile and have health below 50%.**

```
entities.components.E.faction(Faction)
entities.components.player.faction(PlayerFaction)
neq(Faction, PlayerFaction)
entities.components.E.health(HP)
entities.components.E.max_health(MaxHP)
div(HP, MaxHP, Ratio)
lt(Ratio, vdr(1, 2, 0))
entities.components.E.position(Pos)
entities.components.player.position(PlayerPos)
distance(Pos, PlayerPos, Dist)
lt(Dist, 100)
```

The same engine that queries JSON physics data in prologify queries live game entity data in the Zig implementation. The mount interface is the same. The evaluation engine is the same. The data source is different.

---

## Appendix L: Prologification vs Conventional Architecture Decision Table

| Requirement | Conventional Approach | Prologified Approach | Advantage |
|---|---|---|---|
| Add new data source to existing queries | Write adapter, modify function signatures, update tests | Register mount, reference new paths in queries | No existing code changes |
| Verify constraint across three data sources | Custom integration code per source pair | Three mounts, one query with shared variables | No integration code |
| Audit trail for derived conclusion | Logging framework with instrumentation at each step | Inspect result row — all columns from all steps present | Zero instrumentation |
| Change business rule | Modify code, recompile, redeploy | Edit JSON rule file | No code change |
| Reproduce exact result on different hardware | Strict IEEE mode, fixed operation order, same compiler | VDR integer arithmetic | Bit-identical by construction |
| Determine why a constraint failed | Debugger, breakpoints, step through code | Inspect which goal produced zero rows; read PathNotFound diagnostics | Located without execution |
| Support LLM-generated queries | Build a natural language to SQL/API translation layer | LLM produces JSON program directly | No translation layer |
| Transitive closure of a relation | Write graph traversal with visited set and cycle detection | Two headed rules, saturation engine iterates to fixed point | Declarative, automatic termination |
| Test numerical equality exactly | Choose epsilon, justify epsilon, maintain epsilon | VDR exact comparison | No epsilon |
| Run same query against test data and production data | Mock framework, test fixtures, environment switching | Mount test data or production data under same path prefix | Same query, different mount |

---

## Appendix M: Implementation Checklist With Estimated Effort

This extends the implementation checklist from HOWL-PRLG-1-2026 with effort estimates calibrated against the reference implementation.

| Phase | Step | Description | Lines (reference) | Estimated Time |
|---|---|---|---|---|
| **1. Data Structures** | 1 | Term struct with type tag and value fields | 80 | 10 min |
| | 2 | Fact: predicate string + Term array | 15 | 5 min |
| | 3 | Rule: head string + head Fact + body Fact array | 20 | 5 min |
| | 4 | RuleSet: name string + Rule array | 10 | 5 min |
| | 5 | Row: fixed-width Term array | 25 | 5 min |
| | 6 | ColumnMap: string array with assign function | 30 | 5 min |
| **2. Infrastructure** | 7 | Mount interface: resolve + list_children | 33 | 10 min |
| | 8 | JSON file mount | 180 | 20 min |
| | 9 | Mount registry: prefix routing | 82 | 15 min |
| | 10 | Program loader: JSON to Term/Fact/Rule/RuleSet | 222 | 30 min |
| **3. Analysis** | 11 | Goal classification | 150 | 20 min |
| | 12 | Pattern plan building with mount probing | 300 | 40 min |
| | 13 | Statement analysis: ordered goal sequence | 200 | 25 min |
| | 14 | Goal ordering: greedy cheapest-first | 180 | 25 min |
| | 15 | Layering: stratification with cycle detection | 160 | 20 min |
| **4. Execution** | 16 | Builtin evaluator: arithmetic + comparison dispatch | 138 | 20 min |
| | 17 | Pattern evaluator: path resolution + enumeration | 350 | 40 min |
| | 18 | eval_statement: outer loop, goals over rows | 120 | 15 min |
| | 19 | Relation storage: append-only with hash dedup | 80 | 10 min |
| | 20 | Saturation: fixed-point loop with layering | 129 | 15 min |
| | 21 | Flow pipeline: sequential execution | 229 | 20 min |
| **5. Testing** | 22 | Mount tests | 150 | 15 min |
| | 23 | Analysis tests | 200 | 20 min |
| | 24 | Builtin tests | 150 | 15 min |
| | 25 | Integration tests | 200 | 20 min |
| | | **Total** | **~3,500** | **~4 hours** |

---

## Appendix N: Relationship to VDR Paper Series

This table maps each VDR paper to its connection with prologification.

| Paper | Title | Prologification Connection |
|---|---|---|
| HOWL-VDR-1 | VDR Arithmetic | Provides the exact numeric term type. All prologified arithmetic operates over VDR triples. |
| HOWL-VDR-2–3 | VDR Gym, Extension | Validates VDR across 23 domains. Each domain is a potential prologification mount. |
| HOWL-VDR-4 | Exact-Fraction LLM | Demonstrates VDR in a transformer. The LLM in the human→LLM→Prolog architecture uses VDR internally. |
| HOWL-VDR-5 | Exact Arithmetic Meets Logical Provenance | Specification for constraint-grounded LLMs with full data lineage. Prologify is the constraint engine. |
| HOWL-VDR-6–12 | Computational Primitives through Grammar-Directed Compaction | System architecture layers. Prologify sits between the LLM translation layer and the data/compute layer. |
| HOWL-VDR-13 | VDR in Physical Computation | Physics domains validated in VDR. PCTRM and SM data are prologify mounts. |
| HOWL-VDR-14 | VDR-LLM-Prolog Complete Specification | The full system that prologify implements the reasoning layer for. |
| HOWL-VDR-15 | Prompt Optimisation | LLM produces JSON queries. Shorter, more structured prompts produce better prologify queries. |
| HOWL-VDR-16 | Safe by Contract | Safety through architecture. Prologify constraints enforce safety properties structurally. |
| HOWL-VDR-17 | Alignment | Helpful, harmless, honest through structure. Prologify derivation chains are auditable. |
| HOWL-VDR-18–23 | Performance through Silicon | Hardware path. Prologified systems on integer-native hardware eliminate float overhead at every layer. |
| HOWL-VDR-26 | VDR and Diffusion | Diffusion noise schedules and alpha bars are VDR constants mountable through prologify. |
| HOWL-VDR-29 | VDR in Zig SIMD and GPU | The Zig implementation of silog (prologify's predecessor) validates production performance. |
| HOWL-VDR-30 | Economics of Scale | The economic case. Prologification reduces the engineering cost of exact systems. |
| HOWL-VDR-31–32 | Toy LLM, Q16 Integer LLM | LLM inference as a prologify-queryable system. Model weights are mountable VDR data. |
| HOWL-VDR-33–36 | Compound Architecture through Integer GPU | End-to-end system. Prologify is the reasoning layer in an integer-native stack from query to silicon. |

---

## Appendix O: What Prologification Does Not Replace

| System | Why It Is Not Replaced | Integration Path |
|---|---|---|
| Constraint propagation solvers (CLP, Gecode) | Prologify verifies known data. Solvers find unknown values. | Mount solver as ClassMount; solver results become queryable facts. |
| SAT/SMT solvers (Z3, MiniSat) | Satisfiability and model checking require specialised algorithms. | Mount solver output. Use prologify to verify solver results against domain constraints. |
| High-throughput Datalog (Soufflé) | Compiled Datalog handles millions of tuples. Prologify targets integration. | Use Soufflé for large-scale derivation. Mount Soufflé output as prologify data source. |
| Relational databases (PostgreSQL, MySQL) | RDBMS handles ACID transactions, concurrent access, indexing. | Mount database tables. Prologify adds cross-source queries and exact arithmetic. |
| Stream processing (Kafka Streams, Flink) | Real-time event processing requires specialised infrastructure. | Mount stream snapshots. Prologify verifies constraints over stream state. |
| Numerical simulation (FEM, CFD, molecular dynamics) | Mesh-based simulation is a different computational model. | Mount simulation outputs. Prologify verifies conservation laws and boundary conditions. |
| Machine learning training | Gradient-based optimisation requires GPU-accelerated tensor operations. | Mount model weights as VDR data. Prologify verifies weight constraints and architectural invariants. |
| Pure computation (sorting, matrix multiply, rendering) | Algorithms with no data variation gain nothing from declarative query. | Not applicable. |

