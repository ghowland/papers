# Prologification
## Implementing Prolog Reasoning in Any Language Without Prolog

**Registry:** [@HOWL-PRLG-1-2026]

**DOI:** 10.5281/zenodo.25316888

**Date:** December 2026

**Domain:** Logic Programming / Data-Driven Reasoning / Language-Independent Constraint Systems

**Reference Implementation:** prologify.py (Python 3.8+, PyPI: prologify)

**AI Usage Disclosure:** Only the top metadata, figures, refs and final copyright sections were edited by the author. All paper content was LLM-generated using Anthropic's Claude Opus 4.6.

---

## Abstract

Prolog's reasoning model — term unification, backtracking search, and fixed-point derivation — has remained the most effective approach to constraint verification, declarative search, and fact assertion for over fifty years. The language that carries these algorithms has not. Prolog never integrated well into IO, UI, system functions, or modern software ecosystems. It remained a domain language.

This paper presents a method for implementing Prolog's reasoning capabilities in any host language using only structs, arrays, and loops. No parser, no abstract machine, no special runtime, and no Prolog syntax are required. The method was developed through prologify.py, a Python implementation that executes Prolog-equivalent queries against JSON data sources using exact rational arithmetic. The same architecture has been validated in a Zig game engine operating against live runtime data.

The paper specifies ten structural decisions that together reproduce the useful subset of Prolog in any language. Each decision is independent of the host language and independent of the problem domain. The result is a recipe that any developer can follow to add declarative reasoning to their existing codebase without adopting Prolog.

---

## 1. The Problem

Prolog solves a class of problems better than any other system. Given a set of facts and a set of rules, Prolog can determine which combinations of values satisfy all the rules simultaneously. It can enumerate all solutions. It can derive new facts from existing ones until no more can be derived. It can verify that a constraint holds across a dataset without the programmer writing the search loop.

These capabilities are valuable in every domain: configuration validation, access control verification, schedule feasibility, data integrity checking, inventory constraint satisfaction, compliance auditing, test coverage analysis, dependency resolution, and any problem where the question is "which combinations of my data satisfy these conditions."

The barrier to using these capabilities has never been the algorithms. The barrier has been Prolog itself. Prolog programs exist in a separate runtime. Data must be marshalled into Prolog's format. Results must be marshalled back. The host application cannot call Prolog functions as ordinary functions. Prolog cannot call the host application's functions. Integration requires a bridge layer that is difficult to build, difficult to maintain, and always slower than native code.

The question this paper answers is: what is the minimum set of data structures and algorithms needed to reproduce Prolog's useful capabilities inside a host language, with zero bridging cost?

---

## 2. What Prolog Actually Does

Before describing the implementation, this section identifies the three algorithms that produce Prolog's capabilities. Everything else in the Prolog language — the syntax, the cut operator, the assert/retract mechanism, the difference lists, the definite clause grammars — is either a convenience built on these three algorithms or a workaround for limitations in Prolog's own implementation.

### 2.1 Unification

Unification determines whether two terms can be made identical by substituting values for variables. The term `f(X, 3)` unifies with `f(7, Y)` by substituting X=7 and Y=3. If no substitution exists that makes two terms identical, unification fails.

In a traditional Prolog implementation, unification is a recursive algorithm that walks two term trees simultaneously, binding variables as it goes. In a data-driven implementation, unification reduces to a simpler operation: checking whether a value from the data matches the expected value, or binding a variable to the value if the variable is not yet bound.

### 2.2 Backtracking Search

Backtracking search iterates through all possible combinations of values that satisfy a sequence of goals. Each goal either succeeds (producing one or more sets of bindings) or fails (producing zero). When a goal fails, the search abandons that branch and tries the next combination from the previous goal.

In a traditional Prolog implementation, backtracking is managed through a stack of choice points with trail-based undo of variable bindings. In a data-driven implementation, backtracking is simply nested iteration over arrays. No stack, no trail, no undo.

### 2.3 Fixed-Point Derivation

Fixed-point derivation runs a set of rules repeatedly until no new facts can be derived. Each pass evaluates every rule against the current set of known facts. Any new facts derived are added to the set. When a pass produces no new facts, the system has reached a fixed point and all derivable facts have been found.

This is the core of Datalog, a subset of Prolog that restricts recursion to guarantee termination. It is the algorithm behind transitive closure, reachability analysis, and any computation that builds up a result set incrementally.

---

## 3. The Ten Structural Decisions

The following ten decisions together produce a working Prolog-equivalent reasoning engine in any host language. Each decision is described in terms of what to build, why that design was chosen over the alternatives, and what properties the design guarantees. The decisions are ordered by dependency: each builds on the ones before it.

### 3.1 Terms Are Same-Sized Tagged Structs

A Term is the atomic unit of the system. It represents a single value: a string, a number, a variable, a list, or a domain-specific type.

**What to build.** Define a Term struct with an integer type tag and a value field for each supported type. All Term instances have the same memory layout. The inactive fields hold zero or null values.

```
Term {
    term_type: int          // 0=Atom, 1=Variable, 2=Number, 3=List, ...
    atom_str: string        // active when term_type == 0
    variable_name: string   // active when term_type == 1
    number_value: float     // active when term_type == 2
    list_items: Term[]      // active when term_type == 3
    // domain-specific fields follow the same pattern
}
```

**Why same-sized.** An array of Terms must be contiguous in memory for efficient column access. If Terms had different sizes depending on their type, array indexing would require indirection. Same-sized structs guarantee that `terms[i]` is a fixed-stride pointer operation in languages where that matters (C, Zig, Rust). In languages where it does not matter for performance (Python, JavaScript), it still matters for consistency: every Term has the same fields, and code that processes Terms does not need type-specific branching to access the struct layout.

**Why an integer tag, not the host language's type system.** The type tag is a plain integer compared with if-else chains. This avoids coupling the reasoning engine to the host language's polymorphism, inheritance, or algebraic data type mechanism. The engine remains portable. A developer can add a new term type by adding a new integer constant and a new value field without modifying any existing code.

**Domain-specific extension.** The prologify reference implementation includes VDR (Value, Denominator, Remainder) as a term type for exact rational arithmetic. Any domain can add its own types: a geometry type for spatial queries, a timestamp type for temporal reasoning, a currency type for financial calculations. The only requirement is that each new type gets a unique integer tag and a value field on the Term struct.

### 3.2 Variables Are Column Indices

A variable in a Prolog query is a placeholder that gets filled with a value during search. In traditional Prolog, variables are stored in a chain of environment frames. Looking up a variable's value requires walking the chain from the most recent frame to the one that contains the binding.

**What to build.** Define a ColumnMap that assigns each unique variable name an integer index the first time it appears. Define a Row as a fixed-width array of Terms indexed by column number.

```
ColumnMap {
    names: string[]    // names[i] is the variable name for column i
}

Row {
    cols: Term[]       // cols[i] is the value bound to column i
}
```

A variable read is `row.cols[column_index]`. A variable write is `row.cols[column_index] = value`. No hash map. No environment frame. No scope chain. No substitution walk.

**Why this eliminates the substitution walk.** In traditional Prolog, unifying X with f(Y) and then Y with a requires walking from X to f(Y) to f(a). Deep chains produce O(n) lookup cost per access. The column approach eliminates this because every variable has exactly one storage location. There is no chain.

**Why variable detection is not case-based.** Edinburgh Prolog uses uppercase first letters to identify variables. This is a convention of the text syntax. The implementation can use any method: an explicit type tag on the Term struct, a prefix character, a naming convention, or a flag. The type tag integer already distinguishes Variable terms from Atom terms.

### 3.3 Facts and Rules Are Arrays of Terms

**What to build.** Define a Fact as a predicate string and an array of Term arguments. Define a Rule as a head string, a head Fact (for projection), and a body array of Facts. Define a RuleSet as a name string and an array of Rules.

```
Fact { predicate: string, args: Term[] }
Rule { head: string, head_fact: Fact, body: Fact[] }
RuleSet { name: string, rules: Rule[] }
```

**Why this matters.** These are flat data containers. They have no methods beyond construction. The entire knowledge base is a list of RuleSets. This means programs can be serialized to JSON, stored in databases, generated by code, or transmitted over networks. The language boundary disappears because the program is data.

No parser is required. The JSON loader for prologify is 130 lines. A Prolog parser that handles the same expressiveness would be several thousand lines and would need to handle operator precedence, quoted atoms, and all the ambiguities of Edinburgh syntax.

### 3.4 Data Sources Implement Two Functions

Traditional Prolog matches goals against asserted facts in a global fact database. This design replaces the global database with an adapter interface.

**What to build.** Define a mount interface with two functions:

```
resolve(path) -> value | NotFound
list_children(path) -> string[]
```

`resolve` takes a path and returns the value at that location. `list_children` takes a path and returns the keys available at that position. Any data source that implements these two functions can serve as the fact database.

**Reference implementations.** The prologify codebase includes four mount types: JsonFileMount (single JSON file), JsonDirMount (directory of JSON files with caching), ClassMount (Python callables), and VdrConstantMount (mathematical constants). Each is under 100 lines.

**Domain-specific mounts.** A SQL mount would implement `resolve` as a SELECT query and `list_children` as a column or table listing. A REST mount would implement `resolve` as a GET request and `list_children` as an endpoint listing. A game engine mount would implement `resolve` as a struct field access and `list_children` as a field name listing from the type registry. The reasoning engine does not change.

**Open-world semantics.** A NotFound result does not mean the fact is false. It means the data source does not contain that path at this time. This is the opposite of Prolog's closed-world assumption, and it is the correct semantics for external data sources whose contents the reasoning engine cannot know in advance.

### 3.5 Goal Evaluation Is a Waterfall of Passes

**What to build.** A function that takes a goal and a set of input rows, and returns a set of output rows. The function tries each evaluation pass in order:

1. **Pattern pass.** If the goal's predicate contains dots, resolve the path against the mount registry. Variable segments enumerate. Literal segments resolve directly.
2. **Builtin pass.** If the predicate matches a known builtin name (add, eq, gte, ...), read the arguments from the row, perform the operation, and either bind the result or filter the row.
3. **Relation pass.** If the predicate matches a named relation from prior derivation, join against the relation's rows.
4. **Negation pass.** If the predicate is prefixed with `!`, succeed when the positive form produces zero results.
5. **Aggregate pass.** If the predicate is an aggregate (count, sum, min, max), compute across the named relation.

Each pass either handles the goal and returns rows, or declines (returns a sentinel). The waterfall tries each pass in order until one handles the goal.

**Why a waterfall, not a resolution engine.** SLD resolution (the algorithm traditional Prolog uses) interleaves unification with clause selection and backtracking management. This makes the engine complex and difficult to extend. The waterfall separates goal dispatch from row production. Each pass is a self-contained function. Adding a new pass means adding one function and one branch to the waterfall. No existing pass needs to change.

### 3.6 Backtracking Is Nested Iteration

**What to build.** The eval_statement function starts with a single empty row. For each goal in the body, it passes every current row through the goal evaluator, which returns zero or more extended rows.

```
function eval_statement(goals, start_rows):
    current = start_rows
    for goal in goals:
        next = []
        for row in current:
            produced = evaluate_goal(goal, row)
            append produced to next
        current = next
        if current is empty:
            break
    return current
```

**Why this is backtracking.** When a goal produces zero rows for a given input, that branch dies — the row does not propagate. When a goal produces multiple rows (enumerating children at a path position, or matching multiple relation rows), each output row propagates independently. This is the same search behaviour as Prolog's backtracking, produced by nested iteration over arrays.

**What it eliminates.** No choice point stack. No trail of variable bindings to undo. No continuation passing. No coroutines. Each row is independent and carries its own complete set of bindings. Failed rows are discarded. Nothing is mutated and nothing needs to be undone.

**Early termination.** If the current row set becomes empty after any goal, all remaining goals are skipped. This is a natural consequence of the loop structure and provides significant performance improvement when filtering goals are placed early.

### 3.7 Saturation Is Fixed-Point Iteration

**What to build.** A loop that runs all headed rules, publishes their output rows into named relations, and repeats until no new rows appear.

```
function run_saturation(headed_rules):
    relations = []
    loop:
        before = count_all_rows(relations)
        for rule in headed_rules:
            rows = eval_statement(rule)
            publish_to_relation(rule.head, rows)
        after = count_all_rows(relations)
        if before == after:
            break
    return relations
```

**Why this works.** Each headed rule projects its output into a named relation. Relations are append-only during saturation. Duplicate rows are rejected by hash deduplication. The fixed-point check is a comparison of total row counts. When counts stop changing, all derivable facts have been derived.

**What it eliminates.** Traditional Prolog uses `assert` and `retract` to modify the global fact database at runtime. This creates mutable global state that depends on evaluation order. Saturation eliminates both mechanisms. Derived relations grow monotonically. The final set is deterministic regardless of rule evaluation order.

**Stratification.** When rules negate or aggregate other relations, the system must evaluate layers in order: layer 0 first, then layer 1 (which may negate layer 0 relations), then layer 2, and so on. The layering algorithm propagates layer requirements through dependency edges. Mutual negation cycles are detected and rejected.

### 3.8 The Flow Pipeline Provides Sequential Composition

**What to build.** A function that executes rules in order within a RuleSet. Each rule sees all columns from prior rules. Headed rules publish to relations. Unheaded rules seal their output into result sets.

**Why this matters.** Traditional Prolog uses recursive predicates to chain computations. The result of one predicate is passed to the next through shared variables. This requires the programmer to thread variable names through argument positions across predicate boundaries.

The flow pipeline accumulates columns. A rule at position 5 can read any column established by rules 0 through 4 without passing arguments. The ColumnMap grows monotonically. The execution trace is a linear sequence of steps, readable from top to bottom.

### 3.9 Builtins Are Named Function Dispatch

**What to build.** A dispatch function that matches predicate names to operations.

```
function eval_builtin(goal, row):
    if goal.predicate == "add":
        a = read_arg(0); b = read_arg(1)
        return bind_arg(2, a + b)
    if goal.predicate == "eq":
        a = read_arg(0); b = read_arg(1)
        return a == b ? keep_row : drop_row
    ...
    return DECLINE
```

**Why names first, operators later.** Named dispatch is explicit, testable, and portable. Every builtin is one branch in one function. Adding a new builtin is adding one branch. Operator overloading can be layered on top once the named dispatch is correct and tested.

**Domain-specific builtins.** The prologify implementation includes VDR arithmetic builtins (exact rational add, subtract, multiply, divide) and transcendental function builtins (sin, cos, ln, exp, arctan via Taylor series with configurable depth). Any domain can add its own builtins: string manipulation, date arithmetic, spatial operations, currency conversion. Each new builtin is one branch in the dispatch function.

### 3.10 Goal Analysis Separates Planning From Execution

**What to build.** An analysis phase that runs once per rule before evaluation. The analysis classifies each goal (pattern, builtin, relation, negation, aggregate), assigns column indices to variables, builds path resolution plans, and orders goals for efficiency.

**Why analysis matters.** Without analysis, the evaluator would need to classify goals, resolve variable names, and determine path structure on every row of every evaluation. With analysis, these decisions are made once. The evaluator receives a pre-computed plan and executes it mechanically.

**Mount probing.** A critical function of analysis is distinguishing variable path segments from literal path segments that happen to start with an uppercase letter. The path `pctrm.gauge.index.U1` contains `U1`, which starts with uppercase. A naive implementation would treat it as a variable. The analysis phase calls `list_children` on the mount to check if `U1` is an actual key. If it matches a real key, it is treated as a literal. This probe runs once during analysis, not during every evaluation pass.

**Goal ordering.** The analysis phase reorders goals within a rule body to maximize early termination. The algorithm is greedy: at each step it places the cheapest currently-placeable goal. A pattern that enumerates N keys has width N. A filter with all inputs bound has width 1. Placing filters before enumerators reduces the number of rows that reach expensive enumeration goals.

---

## 4. What This Approach Does Not Implement

This section lists Prolog features that the method deliberately omits, and explains why each omission does not reduce the system's capability for data-driven reasoning.

**Cut.** The cut operator `!` prevents Prolog from backtracking past the cut point. The row-iteration approach does not need cut because there is no backtracking stack. Filtering is achieved by goals that produce zero rows for unwanted inputs. The same effect as a green cut (optimization) is achieved by goal ordering. The same effect as a red cut (semantics change) is achieved by negation.

**Assert/Retract.** Dynamic modification of the fact database at runtime. Saturation provides the same capability (deriving new facts from rules) without mutable global state. External data modification goes through the mount's `set_value` function.

**Difference Lists.** A technique for efficient list construction using unification variables. The row-based approach builds result lists through array appending, which is the natural operation in every host language.

**DCG (Definite Clause Grammars).** Prolog's grammar notation for text parsing. This approach does not parse text. Programs are structured data.

**CLP (Constraint Logic Programming).** Solver-based constraint systems like CLP(FD) and CLP(R) propagate constraints and narrow variable domains. The builtin evaluator handles constraints through direct computation and filtering. For problems that require domain propagation, a CLP solver can be mounted as a ClassMount and called through builtin dispatch.

---

## 5. Applying the Method to Your Domain

The ten decisions in Section 3 are domain-independent. This section describes how to specialize the method for a specific domain.

### 5.1 Choose Your Term Types

The base types (Atom, Variable, Number, List) are sufficient for most domains. Add a domain-specific type when your data has a natural representation that none of the base types capture efficiently.

Examples: VDR triples for exact rational arithmetic. Timestamp terms for temporal reasoning. GeoPoint terms for spatial queries. Currency terms with denomination tracking. Tensor terms for machine learning data.

Each new type requires: an integer tag value, a value field on the Term struct, an equality function, and a display function.

### 5.2 Choose Your Mount Types

Start with a file-based mount (JSON, CSV, YAML, or whatever format your data already uses). Add mounts as your integration needs grow.

Examples: SQL mount for relational databases. REST mount for web APIs. gRPC mount for microservices. Redis mount for cached data. Struct mount for in-process data (the approach used in the Zig game engine reference implementation). Config mount for application settings.

Each mount requires: `resolve(path)` and `list_children(path)`. Optionally `set_value(path, value)` for bidirectional editing.

### 5.3 Choose Your Builtins

Start with arithmetic (add, sub, mul, div) and comparison (eq, neq, lt, lte, gt, gte). Add domain-specific builtins as your query needs demand.

Examples: `string_contains(Haystack, Needle)` for text filtering. `date_diff(A, B, Days)` for temporal queries. `geo_distance(P1, P2, Meters)` for spatial queries. `currency_convert(Amount, FromCurrency, ToCurrency, Result)` for financial operations. `regex_match(Text, Pattern)` for pattern matching.

Each builtin requires: a predicate name, an argument count, and a dispatch branch that reads inputs, computes, and either binds the output or filters the row.

### 5.4 Choose Your Path Notation

The dotted path notation (`mount.collection.record.field`) is one valid choice. The requirement is that any notation must support two operations: resolve a specific location, and list children at a location.

Alternatives: slash-separated paths (`mount/collection/record/field`). SQL-style qualified names (`mount.table.column`). XPath-style paths (`mount/collection[@id='3']/field`). Array-index notation (`mount.collection[3].field`).

The notation is hidden behind the mount interface. The reasoning engine never parses paths directly. It passes path strings to the mount's resolve and list_children functions.

### 5.5 Choose Your Program Format

JSON is the reference format. Any structured format that can represent nested dictionaries and arrays works.

Alternatives: YAML for human-readable programs. Protocol Buffers for high-performance serialization. MessagePack for compact binary encoding. TOML for configuration-style programs. Database rows for programs stored in a database.

The program loader is a separate module that reads the format and constructs Term, Fact, Rule, and RuleSet instances. The reasoning engine never touches the program format directly.

---

## 6. Performance Characteristics

The method produces an engine with the following performance profile.

**Variable access.** O(1). Column index into a fixed-width array. No hash lookup. No chain walk.

**Goal evaluation.** O(rows × width) per goal, where rows is the current row count and width is the number of values the goal produces per input row. Filtering goals have width ≤ 1 (they reduce rows). Enumeration goals have width equal to the number of children at the enumeration point.

**Goal ordering.** The analysis phase places filtering goals before enumeration goals. This reduces the input row count for expensive enumerations. The ordering affects performance, never meaning.

**Early termination.** When any goal produces zero output rows, all subsequent goals are skipped. This makes the system self-pruning: impossible branches are abandoned immediately.

**Saturation.** O(iterations × rules × rows) per layer. The number of iterations is bounded by the number of derivable facts, which is finite for Datalog programs. Each iteration produces at least one new fact or terminates.

**Memory.** O(columns × rows) for the working set. Each row is a fixed-width array of Terms. No pointers between rows. No shared mutable state. Rows can be allocated from a pool and recycled.

---

## 7. Comparison With Existing Approaches

### 7.1 Embedded Prolog (SWI-Prolog, SICStus)

Embedded Prolog runtimes provide full Prolog capability but require a foreign function interface for integration. Data must be marshalled between the host language's representation and Prolog's internal terms. The FFI layer adds latency, complexity, and a maintenance burden. The prologification approach eliminates the FFI entirely because the reasoning engine is native code in the host language.

### 7.2 Logic Programming Libraries (miniKanren, core.logic)

miniKanren and Clojure's core.logic embed logic programming as library functions in a host language. They provide unification and search but require the programmer to express queries using the library's combinators, which have a learning curve and do not integrate with external data sources. The prologification approach expresses queries as arrays of Fact structs, which are ordinary data in every language, and integrates with external data through the mount interface.

### 7.3 Datalog Engines (Soufflé, Datomic)

Datalog engines provide fixed-point derivation with strong termination guarantees. They are optimized for large-scale fact derivation. The prologification approach includes Datalog-equivalent saturation but adds the mount system for external data integration, the builtin system for domain-specific computation, and the flow pipeline for sequential composition. A Soufflé-compiled Datalog program will outperform prologify on pure derivation workloads. The prologification approach is designed for integration, not for maximum derivation throughput.

### 7.4 Rule Engines (Drools, CLIPS)

Rule engines provide forward-chaining inference with priority-based conflict resolution. They are designed for reactive systems where rules fire in response to changes. The prologification approach is designed for query systems where the question is "which combinations satisfy these conditions." The two approaches are complementary: a rule engine can use the mount system to integrate prologify queries as conditions.

---

## 8. The Implementation Checklist

This section provides the build order for a new implementation. Each item depends only on the items above it.

### Phase 1: Data Structures

1. Define the Term struct with integer type tag and value fields.
2. Define Fact as a predicate string and Term array.
3. Define Rule as a head string, head Fact, and body Fact array.
4. Define RuleSet as a name string and Rule array.
5. Define Row as a fixed-width Term array.
6. Define ColumnMap as a string array with an assign function.

### Phase 2: Infrastructure

7. Define the mount interface: resolve and list_children.
8. Implement one concrete mount (JSON file is simplest).
9. Implement the mount registry: routes path prefixes to mounts.
10. Implement the program loader: reads structured data, constructs Term/Fact/Rule/RuleSet.

### Phase 3: Analysis

11. Implement goal classification: pattern, builtin, relation, negation, aggregate.
12. Implement pattern plan building: parse path segments, probe mounts for variable/literal distinction, assign column indices.
13. Implement statement analysis: process a Rule body into an ordered sequence of analyzed goals.
14. Implement goal ordering: greedy placement of cheapest placeable goal.

### Phase 4: Execution

15. Implement the builtin evaluator: arithmetic and comparison dispatch.
16. Implement the pattern evaluator: path resolution and enumeration against mounts.
17. Implement eval_statement: the outer loop that iterates goals over rows.
18. Implement relation storage: append-only relation with hash deduplication.
19. Implement saturation: fixed-point loop over headed rules with layering.
20. Implement the flow pipeline: sequential execution with accumulated columns.

### Phase 5: Testing

21. Mount tests: verify resolve and list_children for each mount type.
22. Analysis tests: verify column assignment, goal classification, pattern plans.
23. Builtin tests: verify each arithmetic and comparison operation.
24. Integration tests: load programs, execute, verify row counts and values.
25. Constraint tests: domain-specific verification against real data.

---

## 9. Reference Implementation

The reference implementation is prologify.py, available on PyPI as `prologify`.

```
pip install prologify
```

The package includes:

- Complete implementation of all ten structural decisions.
- VDR (Value, Denominator, Remainder) exact rational arithmetic as a domain-specific term type.
- JSON file and directory mounts, callable-backed mounts, and a transcendental constants mount.
- 46 builtin operations including arithmetic, comparison, VDR construction/decomposition, and transcendental functions.
- A PCTRM (Planck Cell-Tick Remainder Model) physics dataset with 12 data files and 5 test batteries (146 tests).
- A Standard Model particle physics dataset with 6 data files.
- A constraint gymnasium (pctrm_gym.py) that runs 71 tests across 8 categories.
- 6 test suites covering types, analysis, evaluation, saturation, data queries, and integration.

The implementation is 100% procedural Python 3.8+. No decorators. No metaclasses. No abstract base classes beyond the mount interface. Every function returns errors as values. No exceptions in the engine.

The design lessons from this implementation are documented in `docs/prolog_lessons.md`. Practical usage examples covering 22 categories of operations are documented in `docs/how_to.md`.

---

## 10. Conclusion

Prolog's reasoning model is three algorithms operating on structs and arrays. The algorithms are unification (comparing and binding terms), backtracking search (nested iteration over row arrays), and fixed-point derivation (repeated rule evaluation until convergence).

None of these algorithms requires Prolog syntax, a Prolog runtime, or a Prolog parser. Each can be implemented in any language that has structs, arrays, and loops. The ten structural decisions presented in this paper — same-sized tagged structs, column-indexed variables, fact/rule arrays, a two-function mount interface, a waterfall evaluator, row-based iteration, fixed-point saturation, sequential flow pipelines, named builtin dispatch, and analysis-phase planning — together reproduce the useful subset of Prolog with zero bridging cost to the host language.

The method is domain-independent. The reference implementation demonstrates it against particle physics data with exact rational arithmetic. The same architecture has been validated against game engine runtime data in Zig. Any domain with structured data and verification requirements can apply the same ten decisions to add declarative reasoning to its existing codebase.

The prologification of a language is not an adoption of Prolog. It is an extraction of the three algorithms that make Prolog valuable and their reimplementation in the idioms of the host language. The result is a system that reasons like Prolog, integrates like native code, and extends by adding struct fields and function branches.

---

## Appendix A: Terminology

| Term | Definition |
|------|------------|
| Atom | A string literal term. |
| Variable | A bindable placeholder term, identified by its type tag. |
| Row | A fixed-width array of Terms, indexed by column number. |
| Column | An integer index assigned to a variable name by the ColumnMap. |
| Fact | A predicate string and an array of Term arguments. |
| Rule | A head (relation name), a head Fact (for projection), and a body (array of goal Facts). |
| RuleSet | A named collection of Rules, executed as a sequential derivation chain. |
| Mount | A data source that implements resolve and list_children. |
| Pattern Goal | A goal whose predicate contains dots, resolved against mounted data. |
| Builtin Goal | A goal whose predicate matches a known operation name. |
| Relation | An append-only collection of rows derived by headed rules during saturation. |
| Saturation | Fixed-point iteration: run all headed rules until no new relation rows appear. |
| Flow Pipeline | Sequential execution of rules within a RuleSet with accumulated columns. |
| Waterfall | The ordered sequence of evaluation passes (pattern, builtin, relation, negation, aggregate). |
| VDR | Value, Denominator, Remainder — an exact rational number representation. |

## Appendix B: JSON Program Format

A minimal program that queries a mount:

```json
{
  "name": "example",
  "rules": [{
    "head": "",
    "head_fact": {"predicate": "", "args": []},
    "body": [
      {"predicate": "mount.collection.X.field",
       "args": [{"type": "variable", "variable": "Value"}]},
      {"predicate": "gte",
       "args": [{"type": "variable", "variable": "Value"},
                {"type": "number", "number": 10}]}
    ]
  }]
}
```

This program enumerates all records in mount.collection, binds each record's field to the variable Value, and keeps only rows where Value is greater than or equal to 10.

## Appendix C: Related Work

- Warren, D.H.D. (1983). An Abstract Prolog Instruction Set. Technical Note 309, SRI International.
- Ceri, S., Gottlob, G., and Tanca, L. (1989). What You Always Wanted to Know About Datalog (And Never Dared to Ask). IEEE TKDE 1(1).
- Byrd, L. (1980). Understanding the Control Flow of Prolog Programs. Logic Programming Workshop, Debrecen.
- Friedman, D.P., Byrd, W.E., and Kiselyov, O. (2005). The Reasoned Schemer. MIT Press.
- Bancilhon, F. and Ramakrishnan, R. (1986). An Amateur's Introduction to Recursive Query Processing Strategies. SIGMOD Record 15(2).

---

## Appendix D: Builtin Operation Reference

Complete list of all 46 builtin operations in the reference implementation, grouped by category.

### D.1 Comparison Builtins

| Predicate | Args | Input Requirements | Output | Failure Condition |
|-----------|------|--------------------|--------|-------------------|
| `eq` | 2 | Both bound | None (filter) | Values not equal |
| `neq` | 2 | Both bound | None (filter) | Values equal |
| `lt` | 2 | Both bound, both numeric | None (filter) | Left >= Right |
| `lte` | 2 | Both bound, both numeric | None (filter) | Left > Right |
| `gt` | 2 | Both bound, both numeric | None (filter) | Left <= Right |
| `gte` | 2 | Both bound, both numeric | None (filter) | Left < Right |

Cross-type comparison: when one operand is Number and the other is VDR, both are promoted to VDR before comparison.

### D.2 Arithmetic Builtins

| Predicate | Args | Input Requirements | Output | Failure Condition |
|-----------|------|--------------------|--------|-------------------|
| `add(A, B, Out)` | 3 | A, B bound numeric | Out = A + B | Type error |
| `sub(A, B, Out)` | 3 | A, B bound numeric | Out = A - B | Type error |
| `mul(A, B, Out)` | 3 | A, B bound numeric | Out = A * B | Type error |
| `div(A, B, Out)` | 3 | A, B bound numeric | Out = A / B | B is zero |
| `mod(A, B, Out)` | 3 | A, B bound numeric | Out = A mod B | B is zero |
| `set(Target, Source)` | 2 | Source bound | Target = Source | None |

When either operand is VDR, both are promoted and the result is VDR. When both are Number, the result is Number.

### D.3 Aggregate Builtins

| Predicate | Args | Input Requirements | Output | Failure Condition |
|-----------|------|--------------------|--------|-------------------|
| `count(relation, Out)` | 2+ | Relation name as Atom | Out = row count | None (returns 0) |
| `sum(relation, Out)` | 2+ | Relation name as Atom | Out = sum of last column | None (returns 0) |
| `min(relation, Out)` | 2+ | Relation name as Atom | Out = min of last column | Empty relation (drops row) |
| `max(relation, Out)` | 2+ | Relation name as Atom | Out = max of last column | Empty relation (drops row) |

Middle arguments (between relation name and output) are filter arguments. They are matched against relation row columns to restrict which rows participate in the aggregate.

### D.4 VDR Construction Builtins

| Predicate | Args | Input Requirements | Output | Failure Condition |
|-----------|------|--------------------|--------|-------------------|
| `vdr_construct(V, D, R, Out)` | 4 | V, D, R bound numeric | Out = VDR(V, D, R) | D is zero |
| `vdr_decompose(In, V, D, R)` | 4 | In bound VDR | V, D, R as Numbers | In not VDR |
| `vdr_rebase(In, NewD, Out)` | 3 | In bound VDR, NewD numeric | Out = rebased VDR | Type error |
| `vdr_normalize(In, Out)` | 2 | In bound VDR | Out = canonical VDR | Type error |
| `vdr_to_float(In, Out)` | 2 | In bound VDR | Out = Number (lossy) | Type error |
| `vdr_is_closed(In)` | 1 | In bound VDR | None (filter) | Remainder is nonzero |

### D.5 VDR Arithmetic Builtins

| Predicate | Args | Input Requirements | Output | Failure Condition |
|-----------|------|--------------------|--------|-------------------|
| `vdr_sqrt(In, Depth, Out)` | 3 | In bound VDR, Depth numeric | Out = sqrt via Newton | Negative input |
| `vdr_pow(Base, Exp, Out)` | 3 | Base bound VDR, Exp numeric | Out = Base^Exp | Type error |
| `vdr_gcd(A, B, Out)` | 3 | A, B bound VDR | Out = gcd(A, B) | Type error |
| `vdr_lcm(A, B, Out)` | 3 | A, B bound VDR | Out = lcm(A, B) | Type error |
| `vdr_mod(A, B, Out)` | 3 | A bound VDR, B numeric | Out = A mod B | B is zero |

### D.6 VDR Transcendental Builtins

| Predicate | Args | Input Requirements | Output | Failure Condition |
|-----------|------|--------------------|--------|-------------------|
| `vdr_sin(In, Depth, Out)` | 3 | In bound VDR, Depth numeric | Out = sin(In) Taylor | Computation error |
| `vdr_cos(In, Depth, Out)` | 3 | In bound VDR, Depth numeric | Out = cos(In) Taylor | Computation error |
| `vdr_ln(In, Depth, Out)` | 3 | In bound VDR, Depth numeric | Out = ln(In) arctanh | Non-positive input |
| `vdr_exp(In, Depth, Out)` | 3 | In bound VDR, Depth numeric | Out = exp(In) Taylor | Computation error |
| `vdr_arctan(In, Depth, Out)` | 3 | In bound VDR, Depth numeric | Out = arctan(In) | Computation error |
| `vdr_pi_machin(Terms, Out)` | 2 | Terms numeric | Out = pi via Machin | Computation error |
| `vdr_elliptic_k(Param, Terms, Out)` | 3 | Param VDR, Terms numeric | Out = K(Param) | Computation error |
| `vdr_elliptic_e(Param, Terms, Out)` | 3 | Param VDR, Terms numeric | Out = E(Param) | Computation error |
| `vdr_zeta(S, Terms, Out)` | 3 | S VDR, Terms numeric | Out = zeta(S) Borwein | Computation error |

The Depth or Terms argument controls the number of terms in the series expansion. Higher values produce more precise results at the cost of computation time. Typical values: 10-20 for general use, 160 for Q335 precision.

### D.7 VDR Linear Algebra Builtins

| Predicate | Args | Input Requirements | Output | Failure Condition |
|-----------|------|--------------------|--------|-------------------|
| `vdr_vec_dot(A, B, Out)` | 3 | A, B bound VdrVec | Out = A · B as VDR | Dimension mismatch |
| `vdr_vec_norm_sq(A, Out)` | 2 | A bound VdrVec | Out = ‖A‖² as VDR | Type error |
| `vdr_mat_mul(A, B, Out)` | 3 | A, B bound VdrMat | Out = A × B as VdrMat | Dimension mismatch |
| `vdr_mat_det(A, Out)` | 2 | A bound VdrMat | Out = det(A) as VDR | Non-square matrix |
| `vdr_mat_inv(A, Out)` | 2 | A bound VdrMat | Out = A⁻¹ as VdrMat | Singular matrix |
| `vdr_mat_solve(A, B, Out)` | 3 | A VdrMat, B VdrVec | Out = A⁻¹B as VdrVec | Singular or mismatch |
| `vdr_mat_trace(A, Out)` | 2 | A bound VdrMat | Out = tr(A) as VDR | Non-square matrix |

### D.8 VDR Verification Builtin

| Predicate | Args | Input Requirements | Output | Failure Condition |
|-----------|------|--------------------|--------|-------------------|
| `vdr_within_tolerance(P, M, T)` | 3 | All bound VDR | None (filter) | \|P - M\| > T |

---

## Appendix E: Goal Classification Rules

The analysis phase classifies each goal into one of six classes. Classification determines which waterfall pass handles the goal.

| Class | Detection Rule | Waterfall Pass | Width Estimate |
|-------|---------------|----------------|----------------|
| Pattern | Predicate contains `.` | Pattern pass | Number of enumerable keys at the variable segment, or 1 if all segments are literal |
| BuiltinFunction | Predicate matches a name in the builtin map | Builtin pass | 1 (arithmetic produces one output per input row) |
| Relation | Predicate is a plain name, not negated, not a builtin | Relation pass | 1 if all args bound, 4 estimated if unbound args |
| Negation | Predicate starts with `!`, remainder is a plain name | Negation pass | 1 (filter: keeps or drops each row) |
| Aggregate | Predicate matches count, sum, min, or max | Aggregate pass | 2 estimated |
| ZeroRows | Analysis failed (mount not found, negated pattern, too many goals) | Immediate empty return | 0 |

### E.1 Goal Ordering Priority

The greedy ordering algorithm evaluates each unplaced goal's width against the current set of bound columns. Lower width is placed first.

| Situation | Width | Placement Priority |
|-----------|-------|--------------------|
| All-literal pattern path, leaf bound | 1 | Highest (pure filter) |
| Comparison builtin with both inputs bound | 1 | High (filter) |
| Arithmetic builtin with both inputs bound | 1 | High (compute + bind) |
| Pattern with bound record variable | 1 | High (direct resolve) |
| Set builtin with source bound | 1 | High (bind target) |
| Negation with all args bound | 1 | High (filter) |
| Pattern with unbound record variable, 3 keys | 3 | Medium (enumerate) |
| Relation with unbound args | 4 | Medium-low (join) |
| Pattern with unbound record variable, 50 keys | 50 | Low (broad enumerate) |
| Builtin with unbound required input | None | Unplaceable until input is bound |

### E.2 Placeability Requirements

A goal is unplaceable (returns None width) when its required inputs are not yet bound. The ordering algorithm skips unplaceable goals and returns to them after other goals have bound the required columns.

| Goal Class | Required Bound Columns |
|------------|----------------------|
| Pattern | None required (unbound variables enumerate) |
| Arithmetic (add, sub, mul, div, mod) | Input args 0 and 1 |
| Comparison (eq, neq, lt, lte, gt, gte) | Both args |
| Set | Source arg (arg 1) |
| Negation | All args |
| Aggregate | Middle args (between relation name and output) |
| vdr_construct | V, D, R (args 0-2) |
| vdr_decompose | Input (arg 0) |
| vdr_is_closed | Input (arg 0) |
| All other VDR builtins | All args except the last (output) |

---

## Appendix F: Layering Rules for Stratified Evaluation

Headed rules are assigned to integer layers. The saturation engine processes layers in ascending order. Within each layer, rules iterate to fixed point before the next layer begins.

| Dependency Type | Layer Rule | Example |
|----------------|-----------|---------|
| None | Layer 0 | A rule with only pattern and builtin goals |
| Reads relation R | Layer >= layer(R) | Rule that queries a derived relation |
| Negates relation R | Layer > layer(R) | Rule with `!R(...)` in its body |
| Aggregates relation R | Layer > layer(R) | Rule with `count(R, N)` in its body |

### F.1 Layer Propagation Algorithm

```
repeat until no changes:
    for each headed statement S:
        required_layer = 0
        for each goal G in S:
            if G is Relation:
                dep = layer_of_relation(G.name)
                required_layer = max(required_layer, dep)
            if G is Negation:
                dep = layer_of_relation(G.name) + 1
                required_layer = max(required_layer, dep)
            if G is Aggregate:
                dep = layer_of_relation(G.args[0]) + 1
                required_layer = max(required_layer, dep)
        if required_layer > S.layer:
            S.layer = required_layer
            mark changed
```

The algorithm terminates when no layer increases. It detects cycles (mutual negation) by bounding the number of iterations to `4 * rule_count + 8`. If the bound is exceeded, the rulebase is rejected.

### F.2 Cycle Detection

A negation cycle occurs when rule A negates relation B and rule B negates relation A. Each propagation pass increases both layers by 1. The iteration bound catches this infinite increase and reports the cycle with the offending rules and their current layers.

Relation-only dependencies (without negation or aggregation) do not create cycles. Two rules that read each other's relations are placed in the same layer and iterate together to fixed point.

---

## Appendix G: Pattern Path Resolution

The pattern evaluator resolves dotted predicate paths against mounted data. This appendix documents the resolution algorithm step by step.

### G.1 Path Segment Classification

Each segment after the mount name is classified during analysis.

| Classification | Condition | Behaviour |
|---------------|-----------|-----------|
| Mount name | Segment 0 | Routes to the named mount |
| Literal key | Lowercase first letter, or uppercase but matches an actual child key in the mount | Resolves directly as a dict key or list index |
| Variable | Uppercase first letter and does NOT match an actual child key | Enumerates all children at this position |
| Integer literal | Parseable as int, no variable segments in path | Resolves as list index or dict key |

### G.2 Mount Probing for Variable/Literal Distinction

The analysis phase calls `list_children` on the parent path to determine if an uppercase segment is a data key or a variable name.

```
path: pctrm.gauge.index.U1

segment 3: "U1" starts with uppercase
parent path: "pctrm.gauge.index"
children at parent: ["U1", "SU2", "SU3"]
"U1" is in children → classify as literal
```

```
path: store.items.X.name

segment 2: "X" starts with uppercase
parent path: "store.items"
children at parent: ["0", "1", "2"]
"X" is not in children → classify as variable
```

This probe runs once during analysis. The result is stored in the pattern plan. The evaluator never probes the mount.

### G.3 Resolution Branches

The pattern evaluator selects one of four branches based on the pattern plan.

| Branch | Condition | Algorithm |
|--------|-----------|-----------|
| All-literal, no record | No variable segments, no integer segment | Resolve the full dotted path directly |
| Literal record | No variable segments, one integer segment identified | Resolve with the integer as a path segment |
| Bound variable record | Variable at record position, variable is bound in current row | Resolve using the bound value as the path segment |
| Unbound variable record | Variable at record position, variable is unbound | Call list_children, iterate all keys, stage each key as a binding |

### G.4 Tail Steps

Segments after the record position are tail steps. Each tail step is either a literal key (resolved directly) or a variable (enumerated by calling list_children at that position).

Tail step enumeration is recursive. If a path has two variable segments after the record position, the evaluator enumerates the first, then for each result enumerates the second.

```
path: store.categories.X.items.Y.name

mount_name: store
record variable: X (enumerates categories)
tail variable: Y (enumerates items within each category)

For each X in list_children("store.categories"):
    For each Y in list_children("store.categories.X.items"):
        resolve("store.categories.X.items.Y.name")
```

---

## Appendix H: Row Lifecycle

A row progresses through the following states during evaluation.

| State | Storage | Description |
|-------|---------|-------------|
| Seed | eval_statement creates it | A single row with all columns set to unbound Variable terms |
| Extended | Goal evaluator creates it | A new row copied from an input row with staged bindings applied |
| Staged | Within a single goal pass | Temporary bindings held in the Staged buffer, applied when creating the extended row |
| Sealed | Flow pipeline seals it | Row becomes part of a ResultSet, no further modification |
| Published | Saturation publishes it | Row is projected into a Relation through head args |

### H.1 Staged Bindings

The Staged buffer is a fixed-size parallel array (12 slots in the reference implementation) of column indices and Term values. Within a single goal evaluation, staged bindings accumulate. When the goal succeeds, a new row is created by copying the input row and applying all staged bindings. The staged buffer is then rewound to its mark point for the next iteration.

```
input row:  [atom("sword"), unbound, unbound]
staged:     [(col=1, num(100)), (col=2, num(5))]
output row: [atom("sword"), num(100), num(5)]
```

The staged buffer never crosses goal boundaries. Each goal starts with an empty or rewound buffer.

### H.2 Row Deduplication

Relations use hash-based deduplication. The row hash combines the type tag and value of each column into a tuple hash. Duplicate rows (same hash) are rejected on insertion. This prevents infinite loops during saturation: a rule that derives a row already in the relation does not trigger further iterations.

---

## Appendix I: Error Handling Conventions

Every function in the system returns errors as values. No exceptions are thrown by the engine.

| Return Type | Success Value | Error Value | Used By |
|-------------|--------------|-------------|---------|
| Value or PathNotFound | The resolved value | PathNotFound with diagnostics | Mount resolve |
| string[] | List of child keys | Empty list | Mount list_children |
| bool | True | False | Mount set_value |
| Row[] | List of output rows | Empty list | Goal evaluation |
| Term or None | Computed term | None | Builtin arithmetic |
| bool or None | Comparison result | None | Builtin comparison |
| RuleSet | Loaded program | ValueError raised | Program loader (only exception point) |

The program loader is the only component that raises exceptions (ValueError for invalid term types, IOError for file access). All other components use return values exclusively. This makes the engine suitable for embedded environments and languages without exception support.

### I.1 PathNotFound Diagnostics

The PathNotFound sentinel carries four fields for diagnosis.

| Field | Type | Content |
|-------|------|---------|
| requested_path | string | The full dotted path that was requested |
| resolved_depth | int | How many segments were resolved before failure |
| resolved_path | string | The dotted path that was successfully resolved |
| failed_segment | string | The segment that could not be resolved |

Example: resolving `store.items.99.name` against a list with 3 elements produces:
```
requested_path: "store.items.99.name"
resolved_depth: 2
resolved_path:  "store.items"
failed_segment: "99"
```

---

## Appendix J: VDR Constant Library

The VdrConstantMount exposes the following constants at Q335 precision (335 correct decimal digits). Each constant is a VDR object accessible through the mount path `vdr_constants.<name>`.

| Path | Symbol | Approximate Value | Description |
|------|--------|-------------------|-------------|
| `vdr_constants.pi` | π | 3.14159265... | Archimedes' constant |
| `vdr_constants.pi_sq` | π² | 9.86960440... | Pi squared |
| `vdr_constants.pi_cu` | π³ | 31.00627668... | Pi cubed |
| `vdr_constants.pi_qu` | π⁴ | 97.40909103... | Pi to the fourth |
| `vdr_constants.e` | e | 2.71828182... | Euler's number |
| `vdr_constants.e_pi` | e^π | 23.14069263... | Gelfond's constant |
| `vdr_constants.ln2` | ln(2) | 0.69314718... | Natural log of 2 |
| `vdr_constants.ln2_sq` | ln²(2) | 0.48045301... | Square of ln(2) |
| `vdr_constants.ln2_qu` | ln⁴(2) | 0.23083470... | Fourth power of ln(2) |
| `vdr_constants.ln3` | ln(3) | 1.09861228... | Natural log of 3 |
| `vdr_constants.ln5` | ln(5) | 1.60943791... | Natural log of 5 |
| `vdr_constants.ln10` | ln(10) | 2.30258509... | Natural log of 10 |
| `vdr_constants.sqrt2` | √2 | 1.41421356... | Square root of 2 |
| `vdr_constants.sqrt3` | √3 | 1.73205080... | Square root of 3 |
| `vdr_constants.sqrt5` | √5 | 2.23606797... | Square root of 5 |
| `vdr_constants.sqrt7` | √7 | 2.64575131... | Square root of 7 |
| `vdr_constants.zeta2` | ζ(2) | 1.64493406... | Basel problem (π²/6) |
| `vdr_constants.zeta3` | ζ(3) | 1.20205690... | Apéry's constant |
| `vdr_constants.zeta5` | ζ(5) | 1.03692775... | Riemann zeta at 5 |
| `vdr_constants.catalan` | G | 0.91596559... | Catalan's constant |
| `vdr_constants.phi` | φ | 1.61803398... | Golden ratio |

---

## Appendix K: PCTRM Data Schema

The reference implementation includes a complete PCTRM (Planck Cell-Tick Remainder Model) dataset. This appendix documents the schema of each data file for developers who want to study the reference queries or build their own physics constraint programs.

### K.1 Constants (constants.json)

| Path | Type | Description |
|------|------|-------------|
| `pctrm.constants.beta` | VDR | Fundamental coupling scale |
| `pctrm.constants.channel_ceiling` | VDR | Maximum channel index sum (6) |
| `pctrm.constants.sub_quantum_floor` | VDR | Minimum quantization unit |
| `pctrm.constants.tree_level_alpha_inv` | VDR | Tree-level fine structure constant inverse |

### K.2 Gauge Structure (gauge.json)

| Path | Type | Description |
|------|------|-------------|
| `pctrm.gauge.cost.<group>` | VDR | Channel cost for U1, SU2, SU3 |
| `pctrm.gauge.index.<group>` | VDR | Gauge index for U1 (1), SU2 (2), SU3 (3) |
| `pctrm.gauge.saturation` | VDR | Total saturation value (6) |
| `pctrm.gauge.cost_exact.<group>` | string | Exact trigonometric expression |

### K.3 Channels (channels.json)

Array of 9 channel records. Each record:

| Field | Type | Description |
|-------|------|-------------|
| `name` | string | Channel name (electromagnetic, strong_confinement, ...) |
| `gauge_group` | string | Associated gauge group |
| `gauge_index` | int | Index within the gauge group |
| `consumes_tangle` | bool | Whether this channel consumes tangle budget |
| `description` | string | Physical description |

### K.4 Hierarchy (hierarchy.json)

Array of 7 hierarchy level records.

| Field | Type | Description |
|-------|------|-------------|
| `name` | string | Level name (substrate, subatomic, ..., cosmological) |
| `level` | int | Level number (0-6) |
| `description` | string | Physical description |

### K.5 Cosmology (cosmology.json)

| Path | Type | Description |
|------|------|-------------|
| `pctrm.cosmology.omega_b` | VDR | Baryon density (13/264) |
| `pctrm.cosmology.omega_dm` | VDR | Dark matter density (~π/12) |
| `pctrm.cosmology.omega_lambda` | VDR | Dark energy density |
| `pctrm.cosmology.dm_baryon_ratio` | VDR | DM/baryon ratio (~22π/13) |
| `pctrm.cosmology.h0_ratio` | VDR | H0(SH0ES)/H0(Planck) = 12/11 |
| `pctrm.cosmology.n_eff` | VDR | Effective neutrino species |

### K.6 Predictions (predictions.json)

Array of 17 prediction records.

| Field | Type | Description |
|-------|------|-------------|
| `name` | string | Prediction identifier |
| `status` | string | confirmed, predicted, or pending |
| `predicted_value` | VDR | PCTRM predicted value |
| `measured_value` | VDR | Experimentally measured value |
| `description` | string | Physical description |

### K.7 Falsification Criteria (falsification.json)

Array of 16 falsification records.

| Field | Type | Description |
|-------|------|-------------|
| `name` | string | Criterion identifier |
| `severity` | string | immediate, strong, or moderate |
| `description` | string | What experimental result would falsify PCTRM |

### K.8 Test Batteries (tests/*.json)

Each battery file contains:

| Field | Type | Description |
|-------|------|-------------|
| `battery_name` | string | Battery identifier |
| `total` | int | Total test count |
| `pass` | int | Passing test count |
| `fail` | int | Failing test count |
| `pending` | int | Pending test count |
| `tests` | array | Individual test records |

Each test record:

| Field | Type | Description |
|-------|------|-------------|
| `id` | int | Test number |
| `name` | string | Test identifier |
| `status` | string | pass, fail, or pending |
| `predicted` | VDR dict | Predicted value |
| `measured` | VDR dict | Measured value |
| `tolerance` | VDR dict | Acceptable difference |
| `deliberate` | bool | Whether a failure is expected |

Five batteries are included:

| Battery | Tests | Description |
|---------|-------|-------------|
| gauge_structure_cd_v2 | 44 | Gauge group structure and channel costs |
| fsc_running_battery | 37 | Fine structure constant running |
| higgs_d_k_battery | 33 | Higgs sector D/K fractions |
| alpha_dk_running | 16 | Coupling constant D/K running |
| ew_dk_conservation | 16 | Electroweak D/K conservation |

---

## Appendix L: Standard Model Data Schema

### L.1 Particles (particles.json)

17 particle records keyed by name. Each record:

| Field | Type | Description |
|-------|------|-------------|
| `mass` | VDR dict | Rest mass in GeV/c² |
| `charge` | VDR dict | Electric charge in units of e |
| `isospin` | VDR dict | Weak isospin third component |
| `color_multiplicity` | int | Number of color states (1 for leptons, 3 for quarks) |
| `spin` | VDR dict | Spin quantum number |
| `width` | VDR dict | Decay width in GeV (0 for stable) |

Particles included: electron, muon, tau, electron_neutrino, muon_neutrino, tau_neutrino, u, d, c, s, t, b, W, Z, higgs, photon, gluon.

### L.2 Couplings (couplings.json)

| Path | Type | Description |
|------|------|-------------|
| `sm.couplings.alpha_em` | VDR dict | Fine structure constant at zero momentum |
| `sm.couplings.alpha_s` | VDR dict | Strong coupling at M_Z |
| `sm.couplings.sin2_theta_W` | VDR dict | Weak mixing angle |
| `sm.couplings.G_F` | VDR dict | Fermi coupling constant |
| `sm.couplings.VEV` | VDR dict | Higgs vacuum expectation value |

### L.3 CKM Matrix (ckm.json)

| Path | Type | Description |
|------|------|-------------|
| `sm.ckm.wolfenstein.*` | VDR dict | Wolfenstein parameters (lambda, A, rho_bar, eta_bar) |
| `sm.ckm.elements.V_<ij>` | VDR dict | All 9 CKM matrix elements |

### L.4 PMNS Matrix (pmns.json)

| Path | Type | Description |
|------|------|-------------|
| `sm.pmns.theta_12` | VDR dict | Solar mixing angle |
| `sm.pmns.theta_23` | VDR dict | Atmospheric mixing angle |
| `sm.pmns.theta_13` | VDR dict | Reactor mixing angle |
| `sm.pmns.delta_m21_sq` | VDR dict | Solar mass-squared difference |
| `sm.pmns.delta_m32_sq` | VDR dict | Atmospheric mass-squared difference |

### L.5 Beta Coefficients (beta_coefficients.json)

| Path | Type | Description |
|------|------|-------------|
| `sm.beta_coefficients.b1` | VDR dict | U(1) one-loop beta coefficient (41/10) |
| `sm.beta_coefficients.b2` | VDR dict | SU(2) one-loop beta coefficient (-19/6) |
| `sm.beta_coefficients.b3` | VDR dict | SU(3) one-loop beta coefficient (-7) |

### L.6 Color Factors (color_factors.json)

| Path | Type | Description |
|------|------|-------------|
| `sm.color_factors.C_F` | VDR dict | Fundamental Casimir (4/3) |
| `sm.color_factors.C_A` | VDR dict | Adjoint Casimir (3) |
| `sm.color_factors.T_F` | VDR dict | Fundamental index (1/2) |

---

## Appendix M: File Inventory

Complete file listing of the reference implementation with line counts and purpose.

### M.1 Core Package

| File | Lines | Purpose |
|------|-------|---------|
| `prologify/__init__.py` | 18 | Package exports |
| `prologify/cli.py` | 16 | Console script entry point |
| `prologify/prologify.py` | 686 | CLI and interactive shell |
| `prologify/display.py` | 162 | Query result formatting |

### M.2 Core Types

| File | Lines | Purpose |
|------|-------|---------|
| `prologify/core/__init__.py` | 0 | Package marker |
| `prologify/core/enums.py` | ~120 | TermType, GoalClass, BuiltinOp, ComparisonType, PrologOperation, LeafKind |
| `prologify/core/types.py` | 363 | Term, Fact, Rule, RuleSet, KnowledgeBase, Row, QueryResult, ResultSet, PathNotFound |

### M.3 Mount System

| File | Lines | Purpose |
|------|-------|---------|
| `prologify/mount/__init__.py` | 0 | Package marker |
| `prologify/mount/data_mount.py` | 33 | Base mount class |
| `prologify/mount/json_file_mount.py` | 180 | Single JSON file mount |
| `prologify/mount/json_dir_mount.py` | 233 | JSON directory mount with caching |
| `prologify/mount/class_mount.py` | 52 | Callable-backed mount |
| `prologify/mount/mount_registry.py` | 82 | Path routing registry |
| `prologify/mount/vdr_constants_mount.py` | 79 | Q335 transcendental constants |

### M.4 Engine

| File | Lines | Purpose |
|------|-------|---------|
| `prologify/engine/__init__.py` | 0 | Package marker |
| `prologify/engine/path_resolve.py` | 42 | Path splitting and variable detection |
| `prologify/engine/silog_analysis.py` | 989 | Goal classification, pattern plans, ordering, layering |
| `prologify/engine/silog_engine.py` | 1160 | Waterfall evaluator, all pass functions |
| `prologify/engine/silog_saturation.py` | 129 | Fixed-point iteration |
| `prologify/engine/silog_query.py` | 138 | Public query API |
| `prologify/engine/silog_flow.py` | 229 | Typed execution pipeline |
| `prologify/engine/silog_helpers.py` | 254 | Term builders, substitution, sort, format |
| `prologify/engine/vdr_builtins.py` | 138 | VDR arithmetic and comparison |

### M.5 Programs

| File | Lines | Purpose |
|------|-------|---------|
| `prologify/programs/__init__.py` | 0 | Package marker |
| `prologify/programs/program_loader.py` | 222 | JSON program load/save |
| `prologify/programs/examples/*.json` | 6 files | Example query programs |
| `prologify/programs/examples/pctrm_gym.py` | ~550 | PCTRM constraint gymnasium |

### M.6 Data

| Directory | Files | Purpose |
|-----------|-------|---------|
| `prologify/data/pctrm/` | 12 JSON files | PCTRM physics data |
| `prologify/data/pctrm/tests/` | 5 JSON files | VDR test batteries (146 tests) |
| `prologify/data/sm/` | 6 JSON files | Standard Model reference data |

### M.7 Tests

| File | Tests | Purpose |
|------|-------|---------|
| `prologify/tests/test_turn1.py` | 15 | Types, mounts, path resolution, program loader |
| `prologify/tests/test_turn2.py` | 23 | Analysis, column map, goal classification, ordering |
| `prologify/tests/test_turn3.py` | 28 | Evaluation engine, all pass types |
| `prologify/tests/test_turn4.py` | 22 | Saturation, query API, flow pipeline, helpers |
| `prologify/tests/test_turn5.py` | 19 | PCTRM mount queries, SM mount queries |
| `prologify/tests/test_turn6.py` | 19 | CLI display, shell parser, integration |
| `prologify/tests/run_all.py` | 42 | Test suite runner |

### M.8 Documentation

| File | Purpose |
|------|---------|
| `README.md` | Project documentation and usage guide |
| `docs/prolog_lessons.md` | Design decisions and engineering lessons |
| `docs/how_to.md` | 22 categories of practical usage examples |
| `docs/HOWL-PRLG-1-2026.md` | This paper |

### M.9 Build

| File | Purpose |
|------|---------|
| `pyproject.toml` | Package metadata and build configuration |
| `build.sh` | Build and publish script |
| `MANIFEST.in` | Source distribution file inclusion |
| `LICENSE` | MIT license |

