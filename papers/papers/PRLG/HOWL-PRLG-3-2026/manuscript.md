# PLF: A Text Interface Specification for Prologified Systems
## How to Give Any Language a Working Prolog System in Its Own Syntax

**Registry:** [@HOWL-PRLG-3-2026]

**Series Path:** [@HOWL-PRLG-1-2026] → [@HOWL-PRLG-2-2026] → [@HOWL-PRLG-3-2026]

**DOI:** 10.5281/zenodo.25320385

**Date:** December 2026

**Domain:** Logic Programming / Language Design / Developer Tooling

**Reference Implementation:** prologify.py (Python 3.8+, PyPI: prologify)

**AI Usage Disclosure:** Only the top metadata, figures, refs and final copyright sections were edited by the author. All paper content was LLM-generated using Anthropic's Claude Opus 4.6.

---

## Abstract

HOWL-PRLG-1-2026 specifies ten structural decisions that reproduce Prolog's reasoning capabilities in any host language using structs, arrays, and loops. HOWL-PRLG-2-2026 presents the case for why every codebase benefits from these capabilities. Neither paper addresses how developers interact with the resulting system.

The JSON program format specified in HOWL-PRLG-1-2026 is complete and machine-friendly. It is not suitable for interactive exploration, rapid iteration, or human authoring. Developers working with a prologified system need a text format they can type, read, and edit.

This paper specifies PLF (Prologify Language Format), a text interface for any prologified system. PLF is not a programming language. It is a human-readable serialisation format that maps one-to-one onto the data structures the engine already consumes, combined with a session management layer for interactive use.

The specification is language-independent. It defines seven structural requirements that any PLF implementation must satisfy, a minimum token set and grammar, an operator mechanism where no built-in operation has syntax that a user-registered function cannot also have, and standard components for help, explanation, and function import. Language-specific guidance covers compiled, dynamic, JVM, and functional language families.

The reference implementation adds PLF to prologify.py in approximately 2,500 lines. Any prologified system in any language can follow the same specification to give its developers an interactive reasoning environment in their own syntax.

---

## 1. The Problem

A prologified system built from the ten structural decisions of HOWL-PRLG-1-2026 has a JSON program format. Programs are typed dictionaries encoding terms, facts, and rules. This format is unambiguous, serialisable, and directly constructable by LLMs.

It is also unacceptable for interactive use. The query "find all particles with charge greater than 1/3" looks like this in JSON:

```json
{
  "name": "charge_query",
  "rules": [{
    "head": "",
    "head_fact": {"predicate": "", "args": []},
    "body": [
      {"predicate": "sm.particles.X.charge",
       "args": [{"type": "variable", "variable": "Charge"}]},
      {"predicate": "gt",
       "args": [{"type": "variable", "variable": "Charge"},
                {"type": "vdr", "v": 1, "d": 3, "r": 0}]}
    ]
  }]
}
```

The same query in PLF:

```
?- sm.particles.X.charge(Charge), Charge > (1, 3).
```

The information content is identical. The human effort is not. A developer iterating on queries, exploring data, and verifying constraints cannot work at the speed of thought through JSON construction. PLF exists to close this gap.

---

## 2. What PLF Is and Is Not

PLF is a text serialisation format for engine data structures. The parser takes text and produces Term, Fact, Rule, and RuleSet instances — the same structures the JSON program loader produces. The engine does not know and cannot determine whether its input came from PLF text, JSON data, or programmatic construction.

PLF is not a programming language. It has no control flow beyond the goal sequencing that the engine already provides. It has no type system beyond the term type tags that the engine already uses. It has no module system beyond the mount registry and import mechanism that the engine already supports. It has no runtime beyond the engine evaluation loop.

PLF is not Prolog syntax. It borrows Prolog's `?-` and `:-` conventions for recognition, but it is not constrained by Edinburgh Prolog's parsing rules, operator precedence, quoting conventions, or grammar ambiguities. Each PLF implementation chooses syntax appropriate to its host language and domain.

PLF is not fixed across implementations. This specification defines structural properties that every PLF must have. It does not mandate specific characters, keywords, or formatting. A Python PLF uses `%` for comments. A Zig PLF might use `//`. A Java PLF might use `#`. The structural properties hold regardless of these choices.

---

## 3. The Seven Structural Requirements

These requirements apply to every PLF implementation in every host language. They are consequences of the ten structural decisions in HOWL-PRLG-1-2026 and cannot be relaxed without breaking the correspondence between the text interface and the engine.

### 3.1 The Parser Output Is the Engine Input

The parser produces the data structures the engine consumes: Term, Fact, Rule, RuleSet. No intermediate representation exists between the parser and the engine.

This requirement prevents representational drift. When the engine gains a new goal class, term type, or evaluation pass, only the parser needs to change to expose it. An intermediate representation would require changes in three places (parser, IR, engine adapter) and would create a synchronisation burden that grows with every extension.

The parser is a deserialiser. The JSON program loader is a deserialiser. Both produce the same output type. Both are replaceable. The engine is the authority on what the data structures mean.

### 3.2 Nothing Is Privileged

Every operation available in PLF text is available through the same extension mechanism. Built-in arithmetic, domain-specific functions, and user-imported functions all register in the same dispatch table and are dispatched through the same goal evaluation path.

The parser does not have special cases for built-in operations. It recognises syntax patterns — operator symbols, function call notation, assignment expressions — and translates them to goal structs with predicate names. Those names are looked up in the dispatch table at evaluation time. The dispatch table does not distinguish between built-in and imported entries.

This requirement ensures that the system is as extensible as it is capable. A user who registers a cross-product function gets the same dispatch performance, the same error handling, and the same help system integration as the built-in dot-product function. If the user also registers an operator symbol for it, the parser desugars it through the same operator table that handles `+` and `*`.

### 3.3 Operators Desugar to Named Functions

Every operator in PLF is syntactic sugar over a named function call. The operator table is a data structure — not code — that maps symbols to predicate names. Adding a new operator is adding a row to the table. No parser modification is required for new operators that fit existing positional patterns (prefix, postfix, infix).

The table specifies, for each operator:

- **Symbol.** The text the parser recognises.
- **Position.** Prefix, postfix, or infix.
- **Precedence.** An integer controlling binding tightness. Lower numbers bind tighter.
- **Predicate name.** The builtin or registered function this operator maps to.
- **Argument mapping.** Which operands become which arguments of the predicate.

The parser reads the operator table during initialisation. It applies standard precedence climbing (Pratt parsing or equivalent) to resolve expressions into goal structs. The engine never sees operator symbols.

### 3.4 Variables Are Resolved Against Data First

PLF does not use a syntactic convention to distinguish variables from literals. Each bare identifier is resolved against the mounted data at the current path position. If the identifier matches a key in the data, it is a literal. If it does not match, it is a variable. An explicit marker forces variable treatment regardless of data matches.

This is data-first resolution. It replaces Edinburgh Prolog's uppercase convention, which is a parser-level decision made without knowledge of the data. Data-first resolution is correct for systems where the data schema is not known at language-design time — which is every prologified system, because the data comes from mounts that the user configures.

The resolution requires the analysis phase to probe mounts during or immediately after parsing. This probe runs once per name per rule. It is the same mount probing that HOWL-PRLG-1-2026 specifies in structural decision 10 (goal analysis). PLF reuses it for variable detection.

The explicit variable marker is implementation-specific. The reference implementation uses `?` as a prefix: `?X` is always a variable. Other implementations may use `$`, `_`, or any character that does not conflict with the host language's conventions. The requirement is that one exists and is documented.

### 3.5 Numeric Literals Are Exact From Parse Time

Any numeric literal that contains a decimal point or scientific notation is converted to the system's exact numeric representation during tokenisation. No floating-point value is created at any point in the parse-to-execution pipeline.

The text `3.14` becomes the exact rational 314/100. The text `1.5e-3` becomes the exact rational 15/10000. The text `0.001` becomes the exact rational 1/1000. The conversion function is part of the system's exact arithmetic library and is called by the tokeniser.

Integer literals remain integers. They are promoted to the exact type when they enter arithmetic with an exact operand, following the same promotion rules the engine already uses.

This requirement prevents the accidental introduction of floating-point values through the text interface. If the engine uses exact arithmetic internally but the parser creates floats from decimal literals, the exactness guarantee is violated at the entry point.

### 3.6 The REPL Accumulates State Across Commands

The REPL maintains a session object that persists across commands within a single interactive session. The session holds:

- The mount registry (which data sources are connected).
- The import table (which host-language functions are registered as builtins).
- The derived relations (relations populated by headed rules during saturation).
- The operator table (including user-added operators).
- The result of the last query.

Each query executes against the full current session state. This makes the REPL an exploration tool: mount a data source, query it, mount another, query across both, derive a relation, query the relation, import a function, use it in a query. Each step builds on the previous steps.

PLF file execution starts with a clean session. Directives and rules in the file are processed top to bottom. The file is reproducible — the same file produces the same results regardless of prior REPL state. A REPL command that loads a PLF file merges the file's directives into the current session.

### 3.7 Directives Are Not Goals

Directives modify session state. Goals produce rows. These are separate operations handled by separate code paths.

Directives are recognised by a prefix character and dispatched to session management functions. They do not enter the goal evaluation waterfall. They do not produce rows. They do not participate in saturation.

The minimum directive set for any PLF:

| Directive | Purpose |
|---|---|
| mount | Register a data source |
| unmount | Remove a data source |
| mounts | List registered data sources |
| import | Register a host-language function as a builtin |
| set | Write a value to a mounted data source |
| inspect | Display the value at a path |
| list | Display the children at a path |
| load | Execute a PLF file |
| help | Display documentation |
| explain | Display analysis of a PLF fragment |
| quit | Exit the REPL |

Implementations may add domain-specific directives. The requirement is that directives and goals are syntactically and semantically distinct.

---

## 4. The Minimum Grammar

This section specifies the grammar that every PLF implementation must support. The specific characters are from the reference implementation. Other implementations may substitute equivalent characters as described in Section 3.

### 4.1 Token Set

| Token | Pattern | Purpose |
|---|---|---|
| INTEGER | `-?[0-9]+` | Integer literal |
| DECIMAL | `-?[0-9]+\.[0-9]+(e[+-]?[0-9]+)?` | Decimal literal, converted to exact at tokenisation |
| STRING | `"[^"]*"` | Quoted atom |
| IDENTIFIER | `[a-zA-Z_][a-zA-Z0-9_]*` | Bare name, resolved against data |
| DOTPATH | Identifier containing at least one `.` | Mount path |
| OPEN_PAREN | `(` | Grouping or exact-number open |
| CLOSE_PAREN | `)` | Grouping or exact-number close |
| OPEN_BRACKET | `[` | List open |
| CLOSE_BRACKET | `]` | List close |
| COMMA | `,` | Goal separator, argument separator |
| PERIOD | `.` at end of statement | Statement terminator |
| QUERY_PREFIX | `?-` | Query marker |
| RULE_SEPARATOR | `:-` | Head-body separator |
| NEGATION | `!` | Goal negation prefix |
| VAR_MARKER | `?` before identifier | Force-variable |
| DIRECTIVE_PREFIX | `:` at start of line | Directive marker |
| COMMENT | `%` to end of line | Comment |
| OPERATOR | From operator table | Arithmetic, comparison, domain-specific |

The implementing language adds tokens for its domain-specific literal types. The requirement is that domain-specific literals are unambiguously distinguishable from other tokens by the tokeniser.

### 4.2 Grammar Productions

```
program         = (directive | rule | query)*

directive       = DIRECTIVE_PREFIX keyword arguments NEWLINE

rule            = head RULE_SEPARATOR goal_list PERIOD
query           = QUERY_PREFIX goal_list PERIOD

head            = IDENTIFIER OPEN_PAREN arg_list CLOSE_PAREN

goal_list       = goal (COMMA goal)*

goal            = negated_goal
                | assignment_goal
                | function_call_goal
                | operator_goal
                | pattern_goal
                | builtin_goal

negated_goal    = NEGATION goal

assignment_goal = IDENTIFIER '=' expression

function_call_goal = IDENTIFIER '=' IDENTIFIER OPEN_PAREN arg_list CLOSE_PAREN

operator_goal   = expression OPERATOR expression

pattern_goal    = DOTPATH OPEN_PAREN arg_list CLOSE_PAREN

builtin_goal    = IDENTIFIER OPEN_PAREN arg_list CLOSE_PAREN

arg_list        = arg (COMMA arg)*

arg             = exact_literal | INTEGER | DECIMAL | STRING
                | IDENTIFIER | VAR_MARKER IDENTIFIER | list_literal

exact_literal   = implementation_specific

list_literal    = OPEN_BRACKET (arg (COMMA arg)*)? CLOSE_BRACKET

expression      = term (('+' | '-') term)*
term            = factor (('*' | '/' | '%') factor)*
factor          = arg
                | OPEN_PAREN expression CLOSE_PAREN
                | '-' factor
                | factor '**' factor
                | '|' expression '|'
                | factor '!'
```

The grammar is LL(1) for all productions except expression parsing, which uses standard precedence climbing. A recursive descent parser handles the full grammar.

### 4.3 Desugaring Rules

The parser applies these transformations during parsing. The engine receives only goal structs with predicate names.

**Assignment with expression:**
```
Sum = A + B * C
```
Desugars to:
```
mul(B, C, _tmp0)
add(A, _tmp0, Sum)
```
Temporary variables are generated with names that cannot conflict with user variables (the reference implementation uses `_tmp` prefix with incrementing index).

**Assignment with function call:**
```
Result = sqrt(X, 10)
```
Desugars to:
```
sqrt(X, 10, Result)
```
The output variable moves to the last argument position.

**Operator comparison:**
```
Charge > (1, 3)
```
Desugars to:
```
gt(Charge, VDR(1, 3, 0))
```

**Chained comparison:**
```
0 < X < 1
```
Desugars to:
```
gt(X, 0)
lt(X, 1)
```
Two separate goals joined by implicit conjunction.

**Negation:**
```
!visited(X)
```
Desugars to a Fact with negation flag set and predicate `"visited"`.

---

## 5. The Operator Table Mechanism

The operator table is the mechanism that makes PLF non-privileged. This section specifies how it works and how it is extended.

### 5.1 Table Structure

Each row in the operator table contains:

| Field | Type | Purpose |
|---|---|---|
| symbol | string | The text the parser recognises |
| position | enum | PREFIX, POSTFIX, or INFIX |
| precedence | integer | Binding tightness (lower binds tighter) |
| predicate | string | The builtin name this operator maps to |
| arg_map | list | Mapping from operand positions to predicate argument positions |

### 5.2 Minimum Operator Set

Every PLF implementation must support at least these operators:

| Symbol | Position | Precedence | Predicate |
|---|---|---|---|
| `+` | INFIX | 4 | `add` |
| `-` | INFIX | 4 | `sub` |
| `-` | PREFIX | 1 | `neg` |
| `*` | INFIX | 3 | `mul` |
| `/` | INFIX | 3 | `div` |
| `==` | INFIX | 5 | `eq` |
| `!=` | INFIX | 5 | `neq` |
| `<` | INFIX | 5 | `lt` |
| `<=` | INFIX | 5 | `lte` |
| `>` | INFIX | 5 | `gt` |
| `>=` | INFIX | 5 | `gte` |
| `=` | INFIX | 6 | `set` |

### 5.3 Extension

Domain-specific operators are added to the table through a directive or programmatic registration. The parser re-reads the table on each addition.

```
:operator "**" infix 2 vdr_pow
:operator "." infix 3 dot
:operator "@" infix 3 matmul
```

Or programmatically in the host language:

```
register_operator("**", INFIX, 2, "vdr_pow")
```

The reference implementation pre-loads domain-specific operators for VDR mathematics. Other implementations pre-load operators appropriate to their domain. The mechanism is the same.

### 5.4 Complex Operators

Some operators do not map to a single predicate call. These require desugaring rules beyond the simple operator table.

| Operator | Complexity | Desugaring |
|---|---|---|
| `\|X\|` | Delimiter pair | Parse as unary function: `abs(X, Result)` |
| `N!` | Postfix, ambiguous with negation prefix | Disambiguate by position: postfix on a value is factorial, prefix on a goal is negation |
| `\|\|V\|\|` | Delimiter pair | Parse as unary function: `sqrt(norm_sq(V), default_depth)` |
| `~= @ T` | Ternary infix | Parse as `vdr_within_tolerance(Left, Right, T)` |
| `in [...]` | Infix with list | Desugar to disjunction of `eq` goals |
| `not_in [...]` | Infix with list | Desugar to conjunction of `neq` goals |
| `a..b` | Range | Desugar to list generation |
| `a < X < b` | Chained | Desugar to two comparison goals |
| `sum(I, a, b, expr)` | Aggregate with expression body | Desugar to loop generation and accumulation |
| `prod(I, a, b, expr)` | Aggregate with expression body | Desugar to loop generation and accumulation |

Complex operators are handled by desugaring functions in the parser, not by the operator table. The table handles simple infix, prefix, and postfix operators. Complex operators are a fixed set per implementation, documented in the help system.

---

## 6. The Import Mechanism

The import mechanism makes host-language functions available as PLF builtins. It is the mechanism that ensures nothing is privileged: every built-in function could have been an import, and every import behaves identically to a built-in.

### 6.1 Registration Data

Each registered function provides:

| Field | Type | Purpose |
|---|---|---|
| plf_name | string | The name the user types in PLF |
| function_ref | host-specific | A reference to the host-language function (module path, function pointer, callable) |
| args_in | list of descriptors | Input arguments: name, type, description, optional default |
| args_out | list of descriptors | Output arguments: name, type, description |
| is_method | boolean | Whether the first input argument is `self` |
| is_filter | boolean | Whether the function returns a boolean filter rather than a value |
| category | string | Category for help system grouping |

### 6.2 Dispatch

When the engine evaluates a builtin goal, it looks up the predicate name in the dispatch table. If found, it:

1. Reads input arguments from the row at the specified column indices.
2. Promotes types as needed (integer to exact number, etc.).
3. Calls the registered function with the input arguments.
4. If the function returns a value, binds the output argument(s) to the result.
5. If the function is a filter, keeps or drops the row based on the boolean result.
6. If the function raises an error or returns an error sentinel, drops the row.

This dispatch path is identical for built-in and imported functions. The dispatch table does not distinguish between them.

### 6.3 Standard Library Registration

Each prologified system ships a standard library registration that maps its domain functions into PLF. The registration is a list of registration entries stored as host-language data structures (not JSON) inside the package.

The reference implementation ships `plf/stdlib/vdr_math.py` containing a `REGISTRY` list of dicts. Each dict has the fields specified in Section 6.1. The registration is loaded at startup.

A game engine implementation might ship `plf/stdlib/physics.py` registering `dot`, `cross`, `normalize`, `distance`, `raycast`. A financial implementation might ship `plf/stdlib/finance.py` registering `compound_interest`, `npv`, `irr`, `amortize`.

The registration files are the connection between the host language's existing libraries and the PLF text interface. Writing them is the work of making existing functions accessible to PLF. No function modification is required — the registration wraps existing functions with metadata.

### 6.4 User Extension

Users register additional functions through the import directive:

```
:import mymodule.my_function as my_fn
```

Or by providing an external JSON registration file:

```
:stdlib extensions/my_functions.json
```

The JSON format matches the registration data structure specified in Section 6.1. The loader reads the JSON, imports the referenced functions from the host language's module system, and adds them to the dispatch table.

This is the mechanism by which users extend PLF without modifying the PLF implementation. It is also the mechanism by which domain-specific PLF distributions are built: a standard library registration plus a set of data mounts constitute a complete domain-specific reasoning environment.

---

## 7. The Help System

The help system makes a PLF implementation self-documenting. Every function, operator, syntax construct, mount type, and directive has a help entry that the user can access from the REPL.

### 7.1 Entry Structure

Each help entry contains:

| Field | Type | Purpose |
|---|---|---|
| name | string | The name the user types to get help |
| title | string | One-line description |
| syntax | string | Usage pattern |
| description | string | Full description |
| args | list | Argument descriptors (name, type, description, default) |
| returns | descriptor | Return type and description |
| examples | list | Input/output pairs with optional notes |
| related | list of strings | Names of related help entries |
| notes | string | Additional information |

### 7.2 Storage

Help entries are stored as host-language data structures in source files inside the package. They are not JSON files. They are regular code files exporting data variables. This ensures they work in every installation mode (pip install, editable install, zipapp, frozen executable) without path resolution issues.

Entries are grouped by category. Each category is one source file containing all entries for that category. Categories compose through an index that maps category names to source file references.

Entries are loaded lazily. The index is loaded on first help command. Each category file is loaded on first access to any entry in that category. Loaded data is cached for the session.

### 7.3 Auto-Generation From Registrations

When a function registration (Section 6.1) does not have a corresponding help entry, the help system auto-generates a minimal entry from the registration's metadata: PLF name as the name, argument descriptors as the args, category from the registration. The auto-generated entry is functional but sparse — it has no examples, no notes, and no related entries.

This ensures that every registered function is discoverable through the help system, even if no one has written a full help entry for it.

### 7.4 User-Supplied Help

Users who provide extension registration files via `:stdlib` can include help entries in the same file or in a separate file loaded via `:help_data path/to/file.json`. User-supplied help entries are searchable and displayable alongside built-in entries.

### 7.5 Commands

| Command | Behaviour |
|---|---|
| `help` | List top-level categories |
| `help <category>` | List entries in a category |
| `help <name>` | Display one entry |
| `help <category> <name>` | Display one entry with category context |
| `help? <keyword>` | Search all entries by keyword |

---

## 8. The Explain System

The explain system displays the analysis-phase output for a PLF fragment in human-readable form. It does not execute the fragment. It shows what the engine would do.

### 8.1 Input

A quoted PLF fragment containing one or more goals, optionally with a rule head:

```
explain 'sm.particles.X.charge(Charge), Charge > (1, 3), sm.particles.X.mass(Mass)'
```

### 8.2 Output

The explain output shows, for each goal:

- **Goal classification.** Pattern, builtin, relation, negation, or aggregate.
- **Mount and path resolution.** Which mount, which path segments, which segments enumerate.
- **Column bindings.** Which variables are bound by this goal, at which column indices.
- **Input requirements.** Which columns must be bound before this goal can execute.
- **Width estimate.** How many output rows per input row.

After all goals, the output shows:

- **Execution order after optimisation.** The order the analysis phase chose, with rationale (which filters were moved before which enumerations).
- **Columns at completion.** The full column list available at the end.
- **Estimated output rows.** Based on width estimates.

### 8.3 Purpose

Explain serves three functions:

1. **Learning.** A developer unfamiliar with prologified evaluation can type `explain` before any query and see exactly how the system will process it.

2. **Debugging.** When a query returns unexpected results, explain shows the goal ordering, binding dependencies, and width estimates that may reveal why.

3. **Optimisation.** The width estimates and execution order show where the system spends its evaluation effort. A developer can restructure the query to place filters earlier or reduce enumeration width.

---

## 9. The REPL

The REPL is a read-evaluate-display loop that provides interactive access to the prologified system through PLF text.

### 9.1 Loop Structure

```
create session with default mounts and standard library
display banner
loop:
    read line
    if line is empty: continue
    if line is directive: dispatch to session management
    if line is rule or query: parse, execute, display result
    if line is bare goals: wrap as query, parse, execute, display
    if line is quit: break
```

### 9.2 Session Object

The session holds:

| Field | Persistence | Modification |
|---|---|---|
| Mount registry | Until unmount directive | mount, unmount directives |
| Import table | Session lifetime | import directive |
| Operator table | Session lifetime | operator directive |
| Derived relations | Session lifetime, grow monotonically | Headed rule execution and saturation |
| Last query result | Until next query | Query execution |
| Help cache | Session lifetime, lazy-loaded | help commands |

### 9.3 Display Format

Query results display as aligned column tables. Each column header shows the variable name and type tag. VDR values display as exact tuples with lossy float in parentheses:

```
Name:atom    Charge:vdr           Mass:vdr
---------    ------------------   ------------------
u            (2, 3)  (0.6667)    (216, 100000)  (0.00216)
c            (2, 3)  (0.6667)    (1275, 1000)  (1.275)
t            (2, 3)  (0.6667)    (17321, 100)  (173.21)
3 rows
```

The exact form is the value. The float in parentheses is a convenience for human readers. The display function formats both from the VDR triple.

---

## 10. The File Runner

The file runner executes a `.plf` file from the command line or from a REPL `:load` directive.

### 10.1 Execution Model

A PLF file is a sequence of directives and rules. Execution is top to bottom:

1. All directives are processed in order. Mounts are registered. Imports are loaded. Operator registrations are applied.
2. All headed rules are collected and assigned to layers.
3. Saturation runs for headed rules.
4. Unheaded rules (queries) execute in order and display results.

### 10.2 Fresh Session vs Merge

When invoked from the command line (`prologify run file.plf`), the file runner creates a fresh session. The file is reproducible.

When invoked from the REPL (`:load file.plf`), the file's directives merge into the current session. Mounts add to the registry. Imports add to the table. Rules add to the rule set. This allows the REPL user to build up a session incrementally by loading multiple files.

### 10.3 Entry Points

```
prologify                              # REPL mode
prologify run example.plf              # Execute PLF file
prologify query "?- sm.particles.X.name(Name)."   # One-shot query
prologify serve                        # Web UI server
prologify serve --port 9090            # Custom port
prologify verify                       # Run test batteries
prologify shell                        # Legacy JSON-style shell
```

---

## 11. Building PLF for Your Language

This section provides implementation guidance for adding PLF to a prologified system in any host language. The steps assume the developer has implemented the ten structural decisions from HOWL-PRLG-1-2026.

### 11.1 Implementation Order

| Phase | Component | Depends On | Estimated Effort |
|---|---|---|---|
| 1 | Tokeniser | Nothing | 150 lines |
| 2 | Operator table (data) | Nothing | 60 lines |
| 3 | Parser | Tokeniser, operator table | 300 lines |
| 4 | REPL loop | Parser, engine | 200 lines |
| 5 | File runner | Parser, engine | 80 lines |
| 6 | Import mechanism | Dispatch table | 80 lines |
| 7 | Operator registration directive | Operator table, parser | 40 lines |
| 8 | Standard library registration | Import mechanism | Domain-specific |
| 9 | Help data files | Nothing | Domain-specific |
| 10 | Help system (loader, search, display) | Help data | 200 lines |
| 11 | Explain system | Analysis phase | 180 lines |
| 12 | Display formatting | Nothing | 100 lines |

Total estimated effort for the PLF layer: 1,400–2,500 lines depending on the number of domain-specific operators, help entries, and standard library registrations.

### 11.2 Compiled Languages

The tokeniser and parser operate on byte strings or UTF-8 slices. Term structs are stack-allocated or pool-allocated. The operator table is a compile-time constant array or a static initialiser. The REPL uses the platform's line-reading facility. Help data is embedded as static arrays of structs or generated by a build-time code generator.

The import mechanism in compiled languages requires a function pointer table or a dynamic dispatch mechanism. In Zig, this is a tagged union of function pointers. In C, it is a function pointer array indexed by predicate name hash. In Rust, it is a `HashMap<String, Box<dyn Fn>>` or a trait object table.

### 11.3 Dynamic Languages

The tokeniser and parser operate on strings. The operator table is a dict or list. The REPL uses the language's input function. Help data is source-code data structures imported as modules.

The import mechanism in dynamic languages uses the language's module import and function reflection. In Python, `importlib.import_module` and `getattr`. In JavaScript, dynamic `import()` and property access. In Ruby, `require` and `method`.

### 11.4 JVM Languages

The tokeniser and parser produce Java objects. The operator table is a `Map`. The REPL uses `JLine` or `Console`. Help data is loaded via the classloader.

The import mechanism uses reflection: `Class.forName`, `getMethod`, `invoke`. Or, in Kotlin, function references. The class-mount type maps naturally to Java's reflection, making any object graph queryable.

### 11.5 Functional Languages

The tokeniser and parser produce algebraic data types. Term is a sum type. The operator table is a list of records or a map. The REPL uses the language's IO facility.

The import mechanism uses first-class functions: registered functions are values of function type stored in a map. The row-based evaluation model maps naturally onto the functional paradigm.

---

## 12. Exact Number Literal Syntax

Each PLF implementation must define a syntax for its exact numeric type that is unambiguously distinguishable from other tokens. This section provides guidance for common exact representations.

| Exact Type | Suggested Syntax | Rationale |
|---|---|---|
| VDR triple | `(V, D)` or `(V, D, R)` | Matches the triple structure. R defaults to 0. |
| stdlib Fraction | `V/D` | Natural fraction notation. Requires disambiguation from division operator (use in literal position only, not expression). |
| Fixed-point | `V:D` or `V#D` | Separator character distinct from arithmetic operators. |
| Rational pair | `V//D` | Double-slash distinguishes from single-slash division. |
| Arbitrary-precision decimal | `d"3.14159..."` | Prefix tag with quoted decimal string. |

The requirement is not a specific syntax but a specific property: the parser must convert the literal to the exact type at tokenisation time, before any arithmetic or evaluation occurs. No floating-point intermediate value is created.

Nesting is supported when the exact type supports it. VDR allows `(2, 3, (1, 7))` where the R slot contains another VDR. Other exact types that support hierarchical structure should define a nesting syntax.

---

## 13. Bidirectional Operation

PLF supports not only querying data but writing data back through the same paths that read it. This enables a pattern where queries present current values, the user edits values, and edited values propagate back through the mount.

### 13.1 The Set Directive

```
:set mount.path.to.field value
```

The directive calls `set_value` on the mount identified by the first path segment. The mount translates the write into whatever its backing store requires: a JSON file write, a SQL UPDATE, a REST PUT, a struct field assignment, a Redis SET.

### 13.2 The Query-Edit-Write Pattern

1. **Query.** The user runs a query that displays current values.
2. **Inspect.** The user identifies a value to change.
3. **Set.** The user issues a `:set` directive with the same dotted path and the new value.
4. **Re-query.** The user runs the same query to confirm the change propagated.

This pattern works for any mount that implements `set_value`. The reasoning engine does not change. The mount translates reads and writes. The dotted path is the universal address for both operations.

### 13.3 Programmatic Write-Back

Host-language code can call `set_value` on the mount registry directly. This enables automated workflows where a prologified query identifies records that need updating and a subsequent write-back loop applies the updates through the same mount paths.

---

## 14. The Web Server

A PLF implementation may include an HTTP server that exposes the same capabilities as the REPL through a JSON API. The server holds the session. Clients send PLF text or structured query requests and receive result rows as JSON.

### 14.1 Minimum Endpoints

| Endpoint | Method | Purpose |
|---|---|---|
| `/query` | POST | Execute a PLF query, return result rows |
| `/mount` | POST | Register a data source |
| `/unmount` | POST | Remove a data source |
| `/mounts` | GET | List registered data sources |
| `/inspect` | POST | Resolve a path, return value |
| `/list` | POST | List children at a path |
| `/set` | POST | Write a value to a path |
| `/import` | POST | Register a function |
| `/run` | POST | Execute a PLF file |

### 14.2 Web UI

The server may serve a single HTML page at `/` that provides a browser-based interface to the same capabilities. The page includes a query input, result table display, path browser, and edit-in-place for values.

The web UI is not required by this specification. It is a convenience that makes PLF accessible to users who do not have access to a terminal. The reference implementation includes a self-contained HTML page served from an embedded string with no external JavaScript dependencies.

---

## 15. Relationship to Prior Papers

| Paper | What It Specifies | What PLF Adds |
|---|---|---|
| HOWL-PRLG-1-2026 | Ten structural decisions for prologification | A human-readable text interface to those structures |
| HOWL-PRLG-2-2026 | Why every codebase benefits | The interactive tool that makes the benefits accessible |
| HOWL-VDR-1-2026 | VDR exact arithmetic | The exact number literal syntax and VDR function registration |
| HOWL-VDR-5-2026 | Constraint-grounded LLMs | The text format that LLMs generate and the query interface they translate into |

PLF does not extend the prologification model. It does not add new goal classes, new evaluation passes, or new data structures. It adds a text serialisation format, a session management layer, and standard tooling components (help, explain, import) that make the existing model accessible to human developers.

---

## 16. Conclusion

Every prologified system needs a text interface. The JSON program format is complete but unsuitable for interactive use. PLF provides the text interface without introducing a new language.

PLF is seven structural requirements, a minimum grammar, an operator table mechanism, and standard tooling components. The structural requirements follow from the ten structural decisions in HOWL-PRLG-1-2026. The grammar maps one-to-one onto the engine's data structures. The operator table ensures that no built-in operation is privileged over user extensions. The help and explain systems make the system self-documenting.

The specification is language-independent. The reference implementation in Python demonstrates one set of syntactic choices. A Zig implementation, a Java implementation, a Rust implementation, or a JavaScript implementation can follow the same specification with syntax appropriate to its host language and domain. The result in every case is the same: a working Prolog system made for the developer's own domain, in their own native language, accessible through text they can type, read, and edit.

The implementation effort for the PLF layer is 1,400–2,500 lines on top of an existing prologified engine. Combined with the approximately four-hour implementation effort for the engine itself, a developer can go from zero to a complete interactive reasoning environment with exact arithmetic, declarative queries, automatic join planning, fixed-point derivation, a help system, and a web interface in a single day.

---

## References

1. HOWL-PRLG-1-2026. Prologification: Implementing Prolog Reasoning in Any Language Without Prolog.
2. HOWL-PRLG-2-2026. Why Should You Prologify Your Code? A Practical Case for Declarative Reasoning in Every Codebase.
3. HOWL-VDR-1-2026. VDR Arithmetic: Value, Denominator, Remainder. Exact Finite Arithmetic in Irreducible Triple Form.
4. Warren, D.H.D. (1983). An Abstract Prolog Instruction Set. Technical Note 309, SRI International.
5. Pratt, V. (1973). Top Down Operator Precedence. Proceedings of the 1st Annual ACM SIGACT-SIGPLAN Symposium on Principles of Programming Languages.

---

## Appendix A: Complete Token Disambiguation Rules

The parser encounters ambiguous tokens in several contexts. This table specifies the resolution for each ambiguity.

| Ambiguity | Context | Resolution | Example |
|---|---|---|---|
| `(` as grouping vs exact number | Followed by INTEGER COMMA INTEGER | If second token after open is COMMA and third is INTEGER, parse as exact number literal | `(1, 3)` → exact number; `(A + B)` → grouping |
| `(` as exact number vs nested exact | Third element is `(` | Recurse: parse inner as exact number for remainder slot | `(2, 3, (1, 7))` → nested VDR |
| `-` as subtraction vs negation | Start of expression or after operator | PREFIX if at start of expression, after `(`, after COMMA, or after another operator; INFIX otherwise | `-X` → neg; `A - B` → sub |
| `!` as negation vs factorial | Before a goal vs after a value | PREFIX position in goal context → negation; POSTFIX position after a bound value or integer literal → factorial | `!visited(X)` → negation; `10!` → factorial |
| `.` as dotpath separator vs statement terminator | Inside DOTPATH vs end of statement | Terminator if preceded by CLOSE_PAREN or final arg and followed by NEWLINE or EOF; separator otherwise | `sm.particles.X.name(Name).` → path then terminator |
| `?` as var marker vs query prefix | Followed by `-` vs identifier | `?-` → QUERY_PREFIX; `?X` → VAR_MARKER + IDENTIFIER | `?- query.` vs `?Var` |
| `:` as directive vs rule separator | Start of line vs after head | Start of line → DIRECTIVE_PREFIX; after IDENTIFIER OPEN_PAREN arg_list CLOSE_PAREN → check for `:-` | `:mount sm "data"` vs `head(X) :- body.` |
| `=` as assignment vs equality | Standalone vs doubled | `=` → assignment (set); `==` → equality comparison (eq) | `X = 5` → set; `X == 5` → eq |
| Bare IDENTIFIER as atom vs variable | In path position | Probe mount data at current path position; match → literal atom; no match → variable | `electron` in `sm.particles.electron` → literal; `X` in `sm.particles.X` → variable |
| IDENTIFIER as function vs variable | In goal position with OPEN_PAREN | Check import table and builtin table; match → function call; no match → check as pattern or relation | `harmonic(10)` → function if imported; `visited(X)` → relation |

---

## Appendix B: Operator Precedence Table With Associativity

| Precedence | Associativity | Operators | Category |
|---|---|---|---|
| 1 | Right | `**` | Exponentiation |
| 1 | — | `-` (prefix), `\|X\|`, `\|\|V\|\|`, `N!` | Unary |
| 2 | Left | `'` (postfix transpose) | Matrix |
| 3 | Left | `*`, `/`, `%`, `//`, `.`, `@` | Multiplicative, dot, matmul |
| 4 | Left | `+`, `-` (infix) | Additive |
| 5 | None | `==`, `!=`, `<`, `<=`, `>`, `>=`, `~=`, `in`, `not_in` | Comparison (non-associative, but chainable) |
| 6 | Right | `=` | Assignment |

Non-associative comparisons cannot be nested directly (`A == B == C` is a parse error), but they can be chained (`A < B < C`) which desugars to two separate comparison goals.

Right associativity for `**` means `2 ** 3 ** 4` parses as `2 ** (3 ** 4)`, matching mathematical convention.

Right associativity for `=` means `A = B = expr` parses as `A = (B = expr)`, which desugars to `set(B, expr), set(A, B)`.

---

## Appendix C: Desugaring Catalogue

Every complex syntax form and its expansion into engine-level goal structs.

### C.1 Arithmetic Expressions

| PLF | Desugars To | Notes |
|---|---|---|
| `Z = A + B` | `add(A, B, Z)` | |
| `Z = A - B` | `sub(A, B, Z)` | |
| `Z = A * B` | `mul(A, B, Z)` | |
| `Z = A / B` | `div(A, B, Z)` | Zero divisor drops row |
| `Z = A % B` | `mod(A, B, Z)` | Zero divisor drops row |
| `Z = A // B` | `floordiv(A, B, Z)` | |
| `Z = A ** N` | `vdr_pow(A, N, Z)` | Integer exponent: exact |
| `Z = A ** (1, 2)` | `sqrt(A, _default_depth, Z)` | Rational exponent: Newton root |
| `Z = -A` | `neg(A, Z)` | |

### C.2 Compound Expressions

| PLF | Desugars To | Notes |
|---|---|---|
| `Z = A + B * C` | `mul(B, C, _t0), add(A, _t0, Z)` | Precedence: `*` before `+` |
| `Z = (A + B) * C` | `add(A, B, _t0), mul(_t0, C, Z)` | Parentheses override |
| `Z = A * B + C * D` | `mul(A, B, _t0), mul(C, D, _t1), add(_t0, _t1, Z)` | Left-to-right at same precedence |
| `Z = A ** 2 + B ** 2` | `vdr_pow(A, 2, _t0), vdr_pow(B, 2, _t1), add(_t0, _t1, Z)` | |

Temporary variable names use `_t` prefix with incrementing index, starting at 0 for each statement. These names are reserved and cannot be used by the developer.

### C.3 Complex Operators

| PLF | Desugars To | Notes |
|---|---|---|
| `Z = \|A\|` | `abs(A, Z)` | |
| `Z = \|A - B\|` | `sub(A, B, _t0), abs(_t0, Z)` | |
| `Z = N!` | `factorial(N, Z)` | |
| `Z = \|\|V\|\|` | `norm_sq(V, _t0), sqrt(_t0, _default_depth, Z)` | |
| `Z = \|\|V\|\| ** 2` | `norm_sq(V, Z)` | Optimisation: skip sqrt |
| `Z = M'` | `transpose(M, Z)` | |
| `Z = A . B` | `dot(A, B, Z)` | Vector dot product |
| `Z = A @ B` | `matmul(A, B, Z)` | Matrix multiplication |

### C.4 Comparisons

| PLF | Desugars To |
|---|---|
| `A == B` | `eq(A, B)` |
| `A != B` | `neq(A, B)` |
| `A < B` | `lt(A, B)` |
| `A <= B` | `lte(A, B)` |
| `A > B` | `gt(A, B)` |
| `A >= B` | `gte(A, B)` |
| `A ~= B @ T` | `vdr_within_tolerance(A, B, T)` |
| `0 < X < 1` | `gt(X, 0), lt(X, 1)` |
| `A <= B <= C` | `lte(A, B), lte(B, C)` |
| `A < B < C < D` | `lt(A, B), lt(B, C), lt(C, D)` |

### C.5 Set Operations

| PLF | Desugars To |
|---|---|
| `X in [1, 2, 3]` | Three alternative rows: `eq(X, 1)` ∨ `eq(X, 2)` ∨ `eq(X, 3)` |
| `X not_in [4, 5]` | `neq(X, 4), neq(X, 5)` |
| `I in 1..10` | Generate list `[1, 2, ..., 10]`, then `I in [1, 2, ..., 10]` |
| `I in 0..2..10` | Generate list `[0, 2, 4, 6, 8, 10]`, then `I in [...]` |

The `in` disjunction produces multiple output rows from one input row — one row per matching element. The `not_in` conjunction keeps the row only if all inequality checks pass.

### C.6 Aggregation Expressions

| PLF | Desugars To | Notes |
|---|---|---|
| `R = sum(I, 1, 100, I**2)` | Generate `I` from 1 to 100; for each, compute `I**2`; accumulate with `add` | Loop unrolled or generated as internal iteration |
| `R = prod(I, 1, 10, I)` | Generate `I` from 1 to 10; for each, compute `I`; accumulate with `mul` | |
| `R = sum(I, 0, N, (1, I!))` | Requires `N` bound; generate `I` from 0 to `N`; compute `factorial(I)` then `div(1, _t, _t2)`; accumulate | Nested desugaring |

### C.7 Function Call Assignment

| PLF | Desugars To |
|---|---|
| `R = sqrt(X, 10)` | `sqrt(X, 10, R)` |
| `R = harmonic(N)` | `harmonic(N, R)` |
| `R = sin(X, 16)` | `sin(X, 16, R)` |
| `R = det(M)` | `det(M, R)` |
| `V, D, Rem = decompose(X)` | `vdr_decompose(X, V, D, Rem)` |

The output variable (or variables) moves to the last argument position(s) of the predicate.

---

## Appendix D: Variable Resolution Walkthrough

A step-by-step trace of variable resolution for a representative query.

**Query:**
```
?- sm.particles.X.charge(Charge), Charge > (1, 3), sm.particles.X.name(Name).
```

**Step 1: Tokenise**

| Token | Type |
|---|---|
| `?-` | QUERY_PREFIX |
| `sm.particles.X.charge` | DOTPATH |
| `(` | OPEN_PAREN |
| `Charge` | IDENTIFIER |
| `)` | CLOSE_PAREN |
| `,` | COMMA |
| `Charge` | IDENTIFIER |
| `>` | OPERATOR |
| `(` | OPEN_PAREN |
| `1` | INTEGER |
| `,` | COMMA |
| `3` | INTEGER |
| `)` | CLOSE_PAREN |
| `,` | COMMA |
| `sm.particles.X.name` | DOTPATH |
| `(` | OPEN_PAREN |
| `Name` | IDENTIFIER |
| `)` | CLOSE_PAREN |
| `.` | PERIOD |

**Step 2: Parse Dotpath Segments**

Path `sm.particles.X.charge`:

| Segment | Position | Classification |
|---|---|---|
| `sm` | 0 (mount) | Mount name — routes to sm mount |
| `particles` | 1 | Probe: `list_children("sm")` → `["particles", "couplings", "ckm", ...]`. Match → literal |
| `X` | 2 | Probe: `list_children("sm.particles")` → `["electron", "muon", "u", "d", ...]`. No match for `X` → **variable** |
| `charge` | 3 | Tail step, literal (resolved per record) |

**Step 3: Resolve Argument Identifiers**

| Identifier | Context | Resolution |
|---|---|---|
| `Charge` (first occurrence) | Argument of pattern goal | Not in any mount path at this position → **variable**, assigned column 1 |
| `Charge` (second occurrence) | Left operand of `>` | Already assigned column 1 → **same variable** |
| `(1, 3)` | Right operand of `>` | Exact number literal → VDR(1, 3, 0) |
| `Name` | Argument of pattern goal | Not in any mount path → **variable**, assigned column 2 |

**Step 4: Column Map**

| Column | Variable | Bound By |
|---|---|---|
| 0 | X | Goal 1 (enumerate) |
| 1 | Charge | Goal 1 (resolve) |
| 2 | Name | Goal 3 (resolve) |

**Step 5: Goal Structs Produced**

| Goal | Predicate | Args | Classification |
|---|---|---|---|
| 1 | `sm.particles.X.charge` | `[Variable("Charge")]` | Pattern (enumerate X, resolve charge) |
| 2 | `gt` | `[Variable("Charge"), VDR(1,3,0)]` | Builtin comparison |
| 3 | `sm.particles.X.name` | `[Variable("Name")]` | Pattern (X bound, resolve name) |

---

## Appendix E: PLF-to-JSON Correspondence

For each PLF construct, the corresponding JSON program format structure.

### E.1 Query

PLF:
```
?- sm.particles.X.name(Name), sm.particles.X.charge(Charge).
```

JSON:
```json
{
  "name": "",
  "rules": [{
    "head": "",
    "head_fact": {"predicate": "", "args": []},
    "body": [
      {"predicate": "sm.particles.X.name",
       "args": [{"type": "variable", "variable": "Name"}]},
      {"predicate": "sm.particles.X.charge",
       "args": [{"type": "variable", "variable": "Charge"}]}
    ]
  }]
}
```

### E.2 Headed Rule

PLF:
```
heavy(Name, Mass) :- sm.particles.X.name(Name), sm.particles.X.mass(Mass), Mass > (1, 1).
```

JSON:
```json
{
  "head": "heavy",
  "head_fact": {"predicate": "heavy", "args": [
    {"type": "variable", "variable": "Name"},
    {"type": "variable", "variable": "Mass"}
  ]},
  "body": [
    {"predicate": "sm.particles.X.name",
     "args": [{"type": "variable", "variable": "Name"}]},
    {"predicate": "sm.particles.X.mass",
     "args": [{"type": "variable", "variable": "Mass"}]},
    {"predicate": "gt",
     "args": [{"type": "variable", "variable": "Mass"},
              {"type": "vdr", "v": 1, "d": 1, "r": 0}]}
  ]
}
```

### E.3 Operator Expression

PLF:
```
Total = Price * Quantity + Tax
```

JSON (after desugaring):
```json
[
  {"predicate": "mul",
   "args": [{"type": "variable", "variable": "Price"},
            {"type": "variable", "variable": "Quantity"},
            {"type": "variable", "variable": "_t0"}]},
  {"predicate": "add",
   "args": [{"type": "variable", "variable": "_t0"},
            {"type": "variable", "variable": "Tax"},
            {"type": "variable", "variable": "Total"}]}
]
```

### E.4 Negation

PLF:
```
!visited(X)
```

JSON:
```json
{"predicate": "!visited",
 "args": [{"type": "variable", "variable": "X"}]}
```

### E.5 VDR Literal

PLF:
```
(2, 3, (1, 7))
```

JSON:
```json
{"type": "vdr", "v": 2, "d": 3, "r": {"v": 1, "d": 7, "r": 0}}
```

### E.6 Decimal Literal

PLF:
```
3.14
```

JSON (after parse_decimal):
```json
{"type": "vdr", "v": 314, "d": 100, "r": 0}
```

### E.7 List

PLF:
```
[(1, 3), (2, 7), 5]
```

JSON:
```json
{"type": "list", "items": [
  {"type": "vdr", "v": 1, "d": 3, "r": 0},
  {"type": "vdr", "v": 2, "d": 7, "r": 0},
  {"type": "number", "number": 5}
]}
```

---

## Appendix F: REPL Session Transcript

A complete interactive session demonstrating progressive exploration.

```
$ prologify

  Prologify REPL v1.0
  Type 'help' for documentation, ':quit' to exit.

?- :mount sm "data/sm"
  Mounted 'sm' (JsonDirMount: data/sm)

?- :mount pctrm "data/pctrm"
  Mounted 'pctrm' (JsonDirMount: data/pctrm)

?- :mounts
  sm        JsonDirMount   data/sm
  pctrm     JsonDirMount   data/pctrm
  vdr_constants  VdrConstantMount  (built-in)

?- :list sm
  particles
  couplings
  ckm
  pmns
  beta_coefficients
  color_factors

?- :list sm.particles
  electron
  muon
  tau
  electron_neutrino
  muon_neutrino
  tau_neutrino
  u
  d
  c
  s
  t
  b
  W
  Z
  higgs
  photon
  gluon

?- :inspect sm.particles.electron.mass
  (511, 1000)  (0.511)

?- sm.particles.X.name(Name), sm.particles.X.charge(Charge).

  Name:atom           Charge:vdr
  ---------           ----------
  electron            (-1, 1)  (-1.0)
  muon                (-1, 1)  (-1.0)
  tau                 (-1, 1)  (-1.0)
  electron_neutrino   (0, 1)  (0.0)
  muon_neutrino       (0, 1)  (0.0)
  tau_neutrino        (0, 1)  (0.0)
  u                   (2, 3)  (0.6667)
  d                   (-1, 3)  (-0.3333)
  c                   (2, 3)  (0.6667)
  s                   (-1, 3)  (-0.3333)
  t                   (2, 3)  (0.6667)
  b                   (-1, 3)  (-0.3333)
  W                   (1, 1)  (1.0)
  Z                   (0, 1)  (0.0)
  higgs               (0, 1)  (0.0)
  photon              (0, 1)  (0.0)
  gluon               (0, 1)  (0.0)
  17 rows

?- sm.particles.X.charge(Charge), Charge > (1, 3), sm.particles.X.mass(Mass), sm.particles.X.name(Name).

  Name:atom    Charge:vdr         Mass:vdr
  ---------    ----------         --------
  u            (2, 3)  (0.6667)   (216, 100000)  (0.00216)
  c            (2, 3)  (0.6667)   (1275, 1000)  (1.275)
  t            (2, 3)  (0.6667)   (17321, 100)  (173.21)
  W            (1, 1)  (1.0)      (80379, 1000)  (80.379)
  4 rows

?- % Anomaly cancellation: Q_e + 3*Q_u + 3*Q_d must equal 0

?- sm.particles.electron.charge(Qe), sm.particles.u.charge(Qu), sm.particles.d.charge(Qd), Term1 = 3 * Qu, Term2 = 3 * Qd, Total = Qe + Term1 + Term2.

  Qe:vdr        Qu:vdr        Qd:vdr         Term1:vdr     Term2:vdr     Total:vdr
  ------        ------        ------         ---------     ---------     ---------
  (-1, 1)       (2, 3)        (-1, 3)        (2, 1)        (-1, 1)       (0, 1)  (0.0)
  1 rows

?- % Total is exactly (0, 1) — anomaly cancellation verified

?- :import vdr.math.number_theory.harmonic as harmonic

  Imported 'harmonic' from vdr.math.number_theory

?- R = harmonic(10).

  R:vdr
  -----
  (7381, 2520)  (2.9289682539682538)
  1 rows

?- help harmonic

  harmonic — Harmonic Number
  Category: math.number_theory

  Syntax:
    Result = harmonic(N)

  Arguments:
    N : int    Which harmonic number to compute.

  Returns:
    vdr    H_N = 1 + 1/2 + 1/3 + ... + 1/N as exact rational.

  Examples:
    R = harmonic(10)   →  (7381, 2520)  (2.9289...)
    R = harmonic(100)  →  exact, ~85-digit denominator

  See also: help factorial, help binom

?- explain 'sm.particles.X.charge(Charge), Charge > (1, 3), sm.particles.X.mass(Mass)'

  Statement Analysis (3 goals):

  Goal 1: sm.particles.X.charge(Charge)
    Type:     Pattern (enumerate)
    Mount:    sm
    Path:     sm → particles → [X: enumerate 17 keys] → charge
    Binds:    X (column 0), Charge (column 1)
    Width:    17

  Goal 2: Charge > (1, 3)
    Type:     Builtin comparison (gt)
    Requires: Charge (column 1) — bound by Goal 1
    Effect:   Filter — keeps rows where Charge > 1/3
    Width:    1 (filter)

  Goal 3: sm.particles.X.mass(Mass)
    Type:     Pattern (resolve)
    Mount:    sm
    Path:     sm → particles → [X: bound column 0] → mass
    Binds:    Mass (column 2)
    Width:    1 (direct resolve)

  Execution Order (after optimisation):
    1. Goal 1 — enumerate 17 particles
    2. Goal 2 — filter by charge (reduces to ~4)
    3. Goal 3 — resolve mass for remaining

  Columns at completion: X, Charge, Mass

?- heavy(Name, Mass) :- sm.particles.X.name(Name), sm.particles.X.mass(Mass), Mass > (1, 1).

  Rule 'heavy' registered. 1 headed rule, layer 0.
  Saturation: 1 iteration, 5 rows derived.

?- heavy(Name, Mass).

  Name:atom    Mass:vdr
  ---------    --------
  tau          (1777, 1000)  (1.777)
  c            (1275, 1000)  (1.275)
  t            (17321, 100)  (173.21)
  b            (4180, 1000)  (4.18)
  W            (80379, 1000)  (80.379)
  Z            (91188, 1000)  (91.188)
  higgs        (12525, 100)  (125.25)
  7 rows

?- :set pctrm.constants.beta (1, 137)
  Set pctrm.constants.beta = (1, 137)

?- :inspect pctrm.constants.beta
  (1, 137)  (0.0072992700729927)

?- :quit
  Session ended.
```

---

## Appendix G: Error Messages by Category

### G.1 Parse Errors

| Error | Message Format | Example |
|---|---|---|
| Unterminated statement | `Parse error: statement not terminated with '.'` | `?- sm.particles.X.name(Name)` (missing period) |
| Unmatched parenthesis | `Parse error: unmatched '(' at position N` | `?- add(A, B.` |
| Unmatched bracket | `Parse error: unmatched '[' at position N` | `?- X in [1, 2, 3.` |
| Invalid exact literal | `Parse error: exact number requires integer components, got 'abc' at position N` | `(abc, 3)` |
| Zero denominator | `Parse error: denominator must be nonzero in exact number at position N` | `(1, 0)` |
| Unexpected token | `Parse error: unexpected TOKEN at position N, expected EXPECTED` | `?- , sm.particles.X.name(Name).` |
| Invalid directive | `Unknown directive ':xyz'. Type ':help' for available directives.` | `:xyz foo` |
| Invalid operator | `Parse error: unknown operator 'OP' at position N` | `A $$ B` |

### G.2 Analysis Errors

| Error | Message Format | Example |
|---|---|---|
| Mount not found | `Analysis error: mount 'xyz' not registered. Registered mounts: sm, pctrm, vdr_constants` | `xyz.data.X.field(V)` |
| Unplaceable goal | `Analysis error: goal 'add(X, Y, Z)' requires bound columns: X, Y. Currently bound: (none)` | `add(X, Y, Z)` as first goal |
| Stratification cycle | `Analysis error: negation cycle detected. Rule 'a' (layer N) negates 'b', rule 'b' (layer N) negates 'a'.` | `a(X) :- !b(X). b(X) :- !a(X).` |
| Duplicate head projection | `Analysis warning: variable 'X' appears twice in head projection of 'rel'. Second occurrence ignored.` | `rel(X, X) :- ...` |

### G.3 Evaluation Errors

| Error | Message Format | Example |
|---|---|---|
| Path not found | `PathNotFound: 'sm.particles.electron.colour' — resolved 'sm.particles.electron', failed at 'colour'` | Misspelled field name |
| Type mismatch | `Type error in 'add': expected numeric at position 0, got atom "sword"` | `add("sword", 1, R)` |
| Division by zero | (Row dropped silently) | `div(X, 0, R)` — row disappears |
| Import not found | `Import error: module 'nonexistent.module' not found` | `:import nonexistent.module.fn as fn` |
| Import function not found | `Import error: function 'missing_fn' not found in module 'vdr.math.number_theory'` | `:import vdr.math.number_theory.missing_fn as fn` |

### G.4 Mount Errors

| Error | Message Format | Example |
|---|---|---|
| Mount path not found | `Mount error: path 'data/nonexistent' does not exist` | `:mount x "data/nonexistent"` |
| Mount name collision | `Mount error: mount 'sm' already registered. Use ':unmount sm' first.` | `:mount sm "other/data"` |
| Set on read-only mount | `Mount error: mount 'vdr_constants' does not support set_value` | `:set vdr_constants.pi (22, 7)` |
| JSON parse error | `Mount error: failed to parse 'data/bad.json': Expecting value at line 3 column 5` | Malformed JSON file |

---

## Appendix H: PLF File Examples by Domain

### H.1 Physics: Standard Model Exploration

```
% sm_explore.plf — Standard Model particle queries

:mount sm "data/sm"

% All charged leptons
?- sm.particles.X.charge(Q), Q != (0, 1), sm.particles.X.spin(S), S == (1, 2), sm.particles.X.name(Name), sm.particles.X.mass(Mass).

% Anomaly cancellation per generation
?- sm.particles.electron.charge(Qe),
   sm.particles.u.charge(Qu),
   sm.particles.d.charge(Qd),
   Sum = Qe + 3 * Qu + 3 * Qd.

% Beta coefficient signs (asymptotic freedom check)
?- sm.beta_coefficients.b3(B3), B3 < 0.
```

### H.2 Finance: Portfolio Constraint Verification

```
% portfolio_check.plf — Verify portfolio constraints

:mount portfolio "data/portfolio"
:mount limits "data/risk_limits"
:mount market "data/market_data"

% Position values
position_value(Ticker, Value) :-
    portfolio.holdings.X.ticker(Ticker),
    portfolio.holdings.X.shares(Shares),
    market.prices.Ticker.last(Price),
    Value = Shares * Price.

% Total portfolio value
portfolio_total(Total) :-
    sum(position_value, Total).

% Concentration check: no single position > 10% of total
?- position_value(Ticker, Value),
   portfolio_total(Total),
   Pct = Value / Total,
   Pct > (1, 10).
% Rows = positions that violate concentration limit
```

### H.3 DevOps: Dependency Verification

```
% deps.plf — Service dependency checks

:mount services "config/services"
:mount deploy "data/deployments"

% Transitive dependency closure
depends_on(A, B) :-
    services.defs.A.deps.X.name(B).
depends_on(A, C) :-
    depends_on(A, B),
    depends_on(B, C).

% Services with undeployed dependencies
?- depends_on(Service, Dep),
   !deploy.staging.Dep.status("running"),
   services.defs.Service.name(Name).
```

### H.4 Game Design: Entity Queries

```
% game_query.plf — Entity system queries

:mount entities "data/entities"
:mount rules "data/game_rules"

% All hostile entities with low health
?- entities.components.X.faction(F),
   F != "player",
   entities.components.X.health(HP),
   entities.components.X.max_health(MaxHP),
   Ratio = HP / MaxHP,
   Ratio < (1, 4),
   entities.components.X.name(Name).

% Craftable items (all ingredients available)
craftable(Recipe) :-
    rules.recipes.R.name(Recipe),
    rules.recipes.R.ingredients.I.item(Item),
    rules.recipes.R.ingredients.I.count(Need),
    entities.inventory.player.Item.count(Have),
    Have >= Need.
```

### H.5 Education: Mathematical Verification

```
% math_verify.plf — Verify mathematical identities

:mount constants vdr_constants
:import vdr.math.number_theory.harmonic as harmonic
:import vdr.math.combinatorics.binom as binom
:import vdr.math.sequences.fibonacci as fibonacci

% Pascal's rule: C(n,k) = C(n-1,k-1) + C(n-1,k)
?- N = 10, K = 4,
   Left = binom(N, K),
   Right = binom(N - 1, K - 1) + binom(N - 1, K),
   Left == Right.

% Cassini identity: F(n-1)*F(n+1) - F(n)^2 = (-1)^n
?- N = 15,
   Prev = fibonacci(N - 1),
   Curr = fibonacci(N),
   Next = fibonacci(N + 1),
   Left = Prev * Next - Curr ** 2,
   Right = (-1) ** N,
   Left == Right.
```

---

## Appendix I: Web Server API Request/Response Examples

### I.1 Query

Request:
```json
POST /query
Content-Type: application/json

{
  "query": "?- sm.particles.X.charge(Charge), Charge > (1, 3), sm.particles.X.name(Name)."
}
```

Response:
```json
{
  "columns": [
    {"name": "X", "type": "atom"},
    {"name": "Charge", "type": "vdr"},
    {"name": "Name", "type": "atom"}
  ],
  "rows": [
    {"X": "u", "Charge": {"v": 2, "d": 3, "r": 0, "float": 0.6667}, "Name": "u"},
    {"X": "c", "Charge": {"v": 2, "d": 3, "r": 0, "float": 0.6667}, "Name": "c"},
    {"X": "t", "Charge": {"v": 2, "d": 3, "r": 0, "float": 0.6667}, "Name": "t"},
    {"X": "W", "Charge": {"v": 1, "d": 1, "r": 0, "float": 1.0}, "Name": "W"}
  ],
  "row_count": 4
}
```

### I.2 Inspect

Request:
```json
POST /inspect
Content-Type: application/json

{"path": "sm.particles.electron.mass"}
```

Response:
```json
{
  "path": "sm.particles.electron.mass",
  "value": {"v": 511, "d": 1000, "r": 0, "float": 0.511},
  "type": "vdr"
}
```

### I.3 List

Request:
```json
POST /list
Content-Type: application/json

{"path": "sm.particles"}
```

Response:
```json
{
  "path": "sm.particles",
  "children": ["electron", "muon", "tau", "electron_neutrino", "muon_neutrino",
               "tau_neutrino", "u", "d", "c", "s", "t", "b", "W", "Z",
               "higgs", "photon", "gluon"]
}
```

### I.4 Set

Request:
```json
POST /set
Content-Type: application/json

{"path": "pctrm.constants.beta", "value": {"v": 1, "d": 137, "r": 0}}
```

Response:
```json
{"ok": true, "path": "pctrm.constants.beta"}
```

### I.5 Error Response

Request:
```json
POST /inspect
Content-Type: application/json

{"path": "sm.particles.electron.colour"}
```

Response:
```json
{
  "error": "PathNotFound",
  "requested_path": "sm.particles.electron.colour",
  "resolved_depth": 3,
  "resolved_path": "sm.particles.electron",
  "failed_segment": "colour"
}
```

---

## Appendix J: Cross-Reference to HOWL-PRLG-1-2026 Structural Decisions

| PRLG-1 Decision | PLF Component | How PLF Exposes It |
|---|---|---|
| 3.1 Terms are same-sized tagged structs | Exact number literal, list literal, string literal, variable | Each PLF literal type maps to one Term type tag |
| 3.2 Variables are column indices | Data-first variable resolution, `?` marker | Bare identifiers resolved against data; unmatched names become variables with column indices |
| 3.3 Facts and rules are arrays of terms | Query syntax `?-`, rule syntax `:-` | Comma-separated goals become Fact arrays; head + body become Rule |
| 3.4 Data sources implement two functions | `:mount` directive, dotted path notation | Mounts registered by directive; paths walk through mounted data |
| 3.5 Goal evaluation is a waterfall | Pattern goals, builtin goals, operator expressions | Parser classifies goals by syntax; engine dispatches through waterfall |
| 3.6 Backtracking is nested iteration | Query execution, result display | Queries produce row tables; each row is an independent solution |
| 3.7 Saturation is fixed-point iteration | Headed rules, relation queries | Headed rules registered by `:-` syntax; saturation runs automatically |
| 3.8 Flow pipeline provides sequential composition | Multi-rule PLF files, accumulated columns | Rules in a file execute top to bottom; columns accumulate |
| 3.9 Builtins are named function dispatch | Operator table, import mechanism, function call syntax | Operators desugar to predicate names; imports register in same dispatch table |
| 3.10 Goal analysis separates planning from execution | `explain` command, automatic goal ordering | Explain shows analysis output; ordering happens transparently |

---

## Appendix K: Implementation Size Comparison Across Languages

Estimated PLF implementation size for different host languages, based on the reference implementation's component structure.

| Component | Python | Zig | Rust | Java | JavaScript | Haskell |
|---|---|---|---|---|---|---|
| Tokeniser | 150 | 200 | 180 | 220 | 140 | 120 |
| Operator table | 60 | 80 | 70 | 100 | 50 | 40 |
| Parser | 300 | 400 | 350 | 450 | 280 | 250 |
| REPL loop | 200 | 250 | 220 | 280 | 180 | 160 |
| File runner | 80 | 100 | 90 | 120 | 70 | 60 |
| Import mechanism | 80 | 120 | 100 | 150 | 60 | 50 |
| Operator directives | 40 | 50 | 45 | 60 | 35 | 30 |
| Help system | 200 | 250 | 220 | 280 | 180 | 160 |
| Explain system | 180 | 220 | 200 | 260 | 160 | 140 |
| Display formatting | 100 | 130 | 120 | 150 | 90 | 80 |
| Math desugaring | 150 | 180 | 170 | 200 | 130 | 110 |
| Stdlib registration | 80 | 100 | 90 | 120 | 70 | 60 |
| Help data files | 400 | 400 | 400 | 400 | 400 | 400 |
| **PLF total** | **2,020** | **2,480** | **2,255** | **2,790** | **1,845** | **1,660** |
| **Engine (PRLG-1)** | **~3,500** | **~4,200** | **~3,800** | **~5,000** | **~3,200** | **~2,800** |
| **Combined total** | **~5,520** | **~6,680** | **~6,055** | **~7,790** | **~5,045** | **~4,460** |

Python is the reference baseline. Zig and Java are larger due to explicit memory management and type ceremony. JavaScript is smaller due to dynamic typing and built-in JSON handling. Haskell is smallest due to pattern matching and algebraic data types that map directly to the grammar.

Help data files are the same size regardless of language because they contain the same content. They are the largest single component in all implementations.

---

## Appendix L: Migration Path From Existing Systems

For developers currently using other query or rule systems who want to migrate to a prologified system with PLF.

| Current System | Migration Path | What Transfers | What Changes |
|---|---|---|---|
| SQL queries | Mount database tables. Translate SELECT/WHERE to pattern goals and comparison builtins. Translate JOINs to shared variable names. | Data stays in database. Query logic transfers directly. | Syntax. No GROUP BY (use saturation + aggregation). No subqueries (use headed rules). |
| Pandas/DataFrame filtering | Mount data files. Translate boolean indexing to comparison goals. Translate groupby/agg to saturation + aggregation. | Data files stay as-is (mount as JSON/CSV). Filter logic transfers. | No vectorised operations. Row-at-a-time evaluation. |
| Drools/rule engines | Mount fact sources. Translate rules to headed rules. Translate conditions to goal bodies. | Rule structure maps directly. | No conflict resolution priority. Saturation replaces Rete. |
| SWI-Prolog | Mount data files instead of asserting facts. Translate predicates to pattern goals. Translate arithmetic to builtins or VDR operators. | Query logic transfers almost directly. | No cut, no assert/retract, no DCGs. Mount interface replaces fact database. |
| miniKanren | Translate goal combinators to comma-separated PLF goals. Translate `run` to `?-` queries. | Search semantics are identical. | Syntax only. No interleaving (not needed with row-based evaluation). |
| GraphQL | Mount API endpoints. Translate field selections to pattern goals. Translate filters to comparison builtins. | Schema maps to mount paths. | No mutations through query syntax (use `:set` directive). |
| Elasticsearch queries | Mount indices via REST or class mount. Translate bool/must/should to goals, negation, disjunction. | Data stays in Elasticsearch. Query logic transfers. | No relevance scoring. Exact match only. |

