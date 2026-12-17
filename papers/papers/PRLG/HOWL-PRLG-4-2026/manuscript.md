# Extending Prologified Systems
## Domain-Specific Mounts, Write-Back, Experiment Pipelines, and the Exploration-to-Production Workflow

**Registry:** [@HOWL-PRLG-4-2026]

**Series Path:** [@HOWL-PRLG-1-2026] → [@HOWL-PRLG-2-2026] → [@HOWL-PRLG-3-2026] → [@HOWL-PRLG-4-2026]

**DOI:** 10.5281/zenodo.25325447

**Date:** December 2026

**Domain:** Software Engineering / Domain-Specific Systems / Computational Pipelines / Data Provenance

**Reference Implementation:** prologify.py (Python 3.8+, PyPI: prologify), vdr-math (PyPI: vdr-math)

**AI Usage Disclosure:** Only the top metadata, figures, refs and final copyright sections were edited by the author. All paper content was LLM-generated using Anthropic's Claude Opus 4.6.

---

## Abstract

HOWL-PRLG-1 through PRLG-3 specify a complete system: a reasoning engine built from ten structural decisions, a case for why every codebase benefits from it, and a text interface that makes it accessible to developers. The system as specified is a query tool. It reads data from mounted sources, evaluates constraints, derives relations, and displays results. It does not write data, create new data sources, build computation pipelines, or produce persistent artifacts from interactive sessions.

This paper specifies how to extend a prologified system into a domain-specific platform. The extensions are: mount subclassing for domain-specific data sources, write-back through the mount interface for bidirectional operation, an experiment framework that turns data declarations into computation pipelines with automatic dependency resolution and provenance tracking, PLF as a computation language for creating experiments without Python, and persistent artifact creation from interactive REPL sessions.

The key architectural insight is that input and output data from every experiment are both addressable through the same universal dotted path notation, making both chainable into downstream experiments. Experiment inputs are not consumed — they are published. Experiment outputs are not terminal — they are available. The dependency graph is data, queryable and displayable through the same reasoning engine that processes the experiments themselves.

The reference implementation extends prologify.py with an ExperimentMount, a VdrDataMount backed by the vdr-math dataset of ~630 physical constants, and PLF directives for experiment creation, execution, and management. All extensions follow the non-privileged principle: they use the same dispatch, the same path resolution, and the same PLF syntax as the base system.

---

## 1. The Transition From Query Tool to Domain Platform

A prologified system as specified in HOWL-PRLG-1 through PRLG-3 answers questions about existing data. It does not produce new data. It does not modify existing data. It does not create reusable computational artifacts. Each session starts clean and ends without trace.

This is sufficient for data exploration and constraint verification. It is not sufficient for scientific computation, engineering analysis, financial modelling, or any domain where the work product is a chain of computations that must be reproduced, extended, and shared.

The gap is not in the reasoning engine. The engine already supports everything needed: pattern matching, variable binding, exact arithmetic, automatic joins, fixed-point derivation, and accumulated columns. The gap is in the data layer. The mounts are read-only. There is no mechanism to write results, create new data sources, or chain one computation's output into another computation's input.

This paper fills the gap with four extensions to the mount system and one extension to the PLF interface. Each extension follows from the existing architecture. None modifies the engine.

---

## 2. Mount Subclassing

### 2.1 The Extension Point

The mount interface specified in HOWL-PRLG-1 Section 3.4 has two functions: `resolve(path)` and `list_children(path)`. Any data source that implements these two functions participates in the reasoning system. This paper adds a third function: `set_value(path, value)`. The third function is optional. Mounts that do not implement it are read-only. Mounts that implement it are bidirectional.

The mount interface is now:

| Function | Required | Purpose |
|---|---|---|
| `resolve(path)` | Yes | Return the value at a path |
| `list_children(path)` | Yes | Return the keys available at a path |
| `set_value(path, value)` | No | Write a value at a path |

### 2.2 How to Create a Domain-Specific Mount

A domain-specific mount translates dotted paths into the domain's native data access. The implementer writes three functions (or two if read-only) and registers the mount with the Prologify mount registry. No engine modification is required.

The pattern for every domain is identical:

1. Define the mount class as a subclass of `DataMount`.
2. Implement `resolve` to translate dotted path segments into the domain's native access operations.
3. Implement `list_children` to enumerate available keys at each level of the path hierarchy.
4. Optionally implement `set_value` to translate dotted path writes into the domain's native write operations.
5. Register an instance with the mount registry.

After registration, the mount is queryable through PLF, joinable with other mounts through shared variables, and participable in saturation and constraint verification. The developer does not write query evaluation code. The engine handles that.

### 2.3 Path Resolution Fallback

When a mount path references a file or directory, the resolution follows a three-step fallback:

1. Resolve relative to the current working directory.
2. Resolve relative to the current working directory with the package prefix.
3. Resolve relative to the installed package directory, located via Python's module import system.

This fallback enables two usage patterns. A developer working from a source checkout finds their local data files. A user who installed the package via pip finds the package's built-in data files. Both use the same mount paths. Local files take precedence over package files, allowing users to override built-in data without modifying the package.

When all three paths fail, the mount reports every path it tried. The error message names each attempted location so the user can determine which one to create or correct.

### 2.4 Mount Merging

When a mount name resolves to data in both the local directory and the package directory, `list_children` returns the union of both locations. For individual entries, the local version takes precedence. This allows the user to extend a package's built-in data by adding local files alongside the package files, and to override specific entries by creating local entries with the same names.

---

## 3. Write-Back

### 3.1 The set_value Function

A mount that implements `set_value(path, value)` allows data modification through the same dotted path notation that reads data. The `:set` directive in PLF calls `set_value` on the mount identified by the first path segment.

```
:set mount.path.to.field value
```

The mount translates the write into whatever its backing store requires:

| Backing Store | Write Translation |
|---|---|
| JSON file | Load file, update nested dict, write file back |
| SQL database | Execute UPDATE or INSERT |
| REST API | Issue PUT or PATCH request |
| In-memory struct | Direct field assignment |
| Redis | HSET or SET |
| Configuration file | Load, modify, save |

### 3.2 What Write-Back Enables

Write-back transforms the system from a query tool into a data management tool. The same session that queries data can modify data, verify that the modification took effect by re-querying, and chain the modified data into subsequent computations.

The query-edit-verify cycle:

1. Query: display current values.
2. Edit: `:set` a value at a dotted path.
3. Verify: re-run the query to confirm the change.

This cycle uses one interface (PLF), one notation (dotted paths), and one engine (the Prologify evaluator). The developer does not switch between a query tool and an editor. The developer does not learn a separate write API.

### 3.3 Creating New Data

Write-back is not limited to modifying existing values. When a `:set` directive targets a path that does not exist, the mount creates the path. This allows new data entries, new records, and new files to be created through the same interface.

```
:set store.items.new_item.name "enchanted sword"
:set store.items.new_item.price (100, 1)
:set store.items.new_item.stock 5
```

If `new_item` does not exist in the store mount, the mount creates it with the specified fields. The creation is a mount concern — the mount decides how to represent a new entry in its backing store.

---

## 4. The VDR Data Mount

### 4.1 Built-In Physical Constants

The vdr-math library ships approximately 630 physical constants across 37 modules, stored as exact VDR rationals with provenance metadata. The VdrDataMount makes these constants available through the universal dotted path notation.

The mount resolves paths at two levels of specificity:

| Path | Resolution |
|---|---|
| `vdr_data.{MODULE}.{CANONICAL}` | Direct: module name then canonical name |
| `vdr_data.{CANONICAL}` | Search: scan all modules for the canonical name |

Both forms return the same VDR value. The two-segment form is faster. The one-segment form is more convenient when the user does not know which module contains a constant.

### 4.2 Metadata Access

Each constant carries metadata accessible through path extensions:

| Path Extension | Returns |
|---|---|
| `.unit` | Physical unit string |
| `.source` | Citation string |
| `.level` | Provenance level (0 = exact, 1 = theoretical, 2 = measured, 3 = derived) |
| `.digits` | Significant digits of the value |
| `.uncertainty` | Uncertainty as VDR, or null |
| `.notes` | Explanatory string, or null |

### 4.3 Integration With Experiments

Experiments import vdr-math constants by canonical name in their input.json import section. The imported value arrives in the experiment's context as a VDR object with full provenance metadata. The experiment does not need to know the numeric value — it references the constant by name, and the system resolves it.

This eliminates hard-coded constants in experiment code. Every constant comes from a named, versioned, citeable source. When CODATA releases updated values, the vdr-math dataset is updated, and every experiment that imports from it uses the updated values on its next run.

---

## 5. The Experiment Framework

### 5.1 Structure

An experiment is a directory containing an input file, a computation module, and an output file:

```
experiments/{name}/
    input.json          Data and import declarations
    experiment.py       Python computation (or)
    experiment.plf      PLF computation
    output.json         Generated by runner
```

Each experiment is self-contained. The input file declares what data the experiment needs. The computation module specifies what to compute. The output file holds the results with provenance. The runner connects them.

### 5.2 Input File

The input file has three sections: metadata, data, and imports.

The **metadata** section carries the experiment's name, description, author, date, and dependency list.

The **data** section contains local constants as VDR values with provenance. Each entry has a value (VDR triple, raw integer, raw float, or decimal string — all parsed to exact VDR on load), a unit, a source citation, significant digits, and optional notes.

The **import** section declares values from two sources: other experiments (by experiment name and key) and vdr-math (by canonical name). Imported values are indistinguishable from local data in the computation context.

### 5.3 Both Inputs and Outputs Are Chainable

This is the central architectural property of the experiment system.

An experiment's input.json is not private to that experiment. It is addressable at `experiment.{NAME}.input.{KEY}` from any PLF query or any other experiment's import section. An experiment that creates carefully curated input data — constants with specific provenance, measurements with specific precision — publishes that curation to the entire system.

An experiment's output.json is not terminal. It is addressable at `experiment.{NAME}.output.{KEY}` from any PLF query or any other experiment's import section. An experiment that computes a derived quantity publishes that quantity to the entire system.

This means the experiment system is a data publishing system. Each experiment both consumes and produces data. Each piece of data — whether input or output — is available to every other experiment. The dependency graph emerges from the import declarations without orchestration code.

**Non-duplication:** A constant that appears in one experiment's input does not need to appear in any other experiment's input. Other experiments import it by reference. The value exists once. The reference is a dotted path. Changes to the value propagate to every experiment that references it.

**Provenance chains:** When experiment B imports a value from experiment A's output, and experiment A's output carries provenance showing it was computed from vdr-math constants and local measurements, experiment B's output carries the full chain: its own inputs plus the transitive provenance from experiment A.

### 5.4 Computation Modules

An experiment uses one of two computation formats.

**Python module (experiment.py):** A class with `run(ctx)` and `report(results)` methods. The `run` method receives all input and imported values as a dict of VDR objects and returns a dict of VDR results. The class may optionally define a `register` method that exposes Python functions as PLF builtins namespaced under the experiment name.

**PLF module (experiment.plf):** A sequence of PLF goals that read from `input.*` paths, compute with VDR operators, and write results with `:output` directives. PLF experiments do not register functions. They use goals and outputs.

Python modules are for complex computations: loops, conditionals, custom algorithms, function registration. PLF modules are for straightforward arithmetic chains: read inputs, compute, name outputs. Both produce the same output.json format with provenance.

### 5.5 PLF Computation and the :output Directive

A PLF experiment reads inputs through the `input` prefix, computes using VDR operators and registered functions, and writes results with `:output`:

```
?- input.mass_a(A), input.mass_b(B),
   Delta = B - A,
   Ratio = B / A.

:output delta Delta
:output ratio Ratio "Mass ratio of B to A"
```

The `:output` directive writes a named VDR value to the experiment's output.json. The optional third argument is a notes string. The directive reads from the accumulated columns of the preceding query — all variables bound by prior goals are available.

If the preceding query produces zero rows (a filter condition failed), the `:output` directive does not execute and that key is absent from the output. This provides conditional output without explicit branching.

### 5.6 Experiment Runner

The runner executes experiments by:

1. Loading and parsing input.json.
2. Resolving imports from vdr-math and other experiments.
3. Merging local data and imports into a flat context.
4. Loading the computation module (Python class or PLF file).
5. Executing the computation.
6. Computing provenance for each output from the input keys accessed.
7. Writing output.json with results, provenance, and metadata.
8. Displaying the report.

The runner resolves dependencies automatically. When given `:experiment runall`, it reads all input.json files, builds the dependency DAG from metadata dependencies and import declarations, topologically sorts, and executes in order. Cycles are detected and reported with the cycle path.

### 5.7 Dependency Graphs

The dependency graph is implicit in the import declarations. It is also queryable as data through the experiment mount.

**Deriving the dependency graph in PLF:**

```
depends_on(A, B) :- experiment.A.metadata.dependencies.I(B).
depends_on(A, B) :- experiment.A.import.Key.experiment(B).
depends_on(A, C) :- depends_on(A, B), depends_on(B, C).

?- depends_on("host_summary", Dep).
```

The first rule captures explicit dependencies from metadata. The second rule captures implicit dependencies from import declarations. The third rule computes the transitive closure. The result is the complete dependency chain for any experiment, computed by the same saturation engine that handles domain data.

The dependency graph can also be extracted for display, validation, or export. A PLF query that enumerates all `depends_on` pairs produces the edge list of the DAG. This edge list can be rendered as a diagram, checked for cycles, or used to plan execution order.

### 5.8 Function Registration

Python experiments can register functions as PLF builtins by defining a `register` method on their class. The method returns a dict mapping function names to descriptors specifying the Python function, input argument types, and output argument types.

Registered functions are namespaced under the experiment name: `{experiment_name}.{function_name}`. This prevents collisions between experiments. The functions are callable from PLF queries, from other experiments, and from the REPL.

Loading an experiment's functions does not require running the experiment:

```
:experiment load ge_doping
```

This loads the module, calls `register()`, and adds the functions to the PLF dispatch table. The functions are available immediately. The experiment's data (inputs and outputs) is available through the mount whether or not the experiment has been run — inputs are always available, outputs are available after running.

---

## 6. Dynamic Experiment Creation

### 6.1 From the REPL

An experiment can be created entirely from the REPL without writing files by hand:

```
:experiment create mass_comparison
```

This creates the directory and template files. The user then populates the input data and writes the computation through PLF directives:

```
:set experiment.mass_comparison.input.m1.value 938.272081
:set experiment.mass_comparison.input.m1.unit "MeV"
:set experiment.mass_comparison.input.m1.source "CODATA 2022"

:set experiment.mass_comparison.input.m2.value 939.565421
:set experiment.mass_comparison.input.m2.unit "MeV"
:set experiment.mass_comparison.input.m2.source "CODATA 2022"

:experiment write-plf mass_comparison <<END
?- input.m1(M1), input.m2(M2),
   Delta = M2 - M1,
   Ratio = M2 / M1.
:output delta Delta "Neutron-proton mass difference"
:output ratio Ratio "Neutron/proton mass ratio"
END

:experiment run mass_comparison
```

Every step is a PLF directive. The directory, the input.json, and the experiment.plf are created on disk. They persist after the REPL session ends. The experiment can be re-run, modified, shared, and version-controlled.

### 6.2 From a PLF Script

The same directives work in a PLF file:

```
% setup_and_run.plf

:experiment create mass_comparison

:set experiment.mass_comparison.input.m1.value 938.272081
:set experiment.mass_comparison.input.m1.unit "MeV"
:set experiment.mass_comparison.input.m1.source "CODATA 2022"

:set experiment.mass_comparison.input.m2.value 939.565421
:set experiment.mass_comparison.input.m2.unit "MeV"
:set experiment.mass_comparison.input.m2.source "CODATA 2022"

:experiment write-plf mass_comparison <<END
?- input.m1(M1), input.m2(M2),
   Delta = M2 - M1,
   Ratio = M2 / M1.
:output delta Delta "Neutron-proton mass difference"
:output ratio Ratio "Neutron/proton mass ratio"
END

:experiment run mass_comparison

?- experiment.mass_comparison.output.delta(D).
?- experiment.mass_comparison.output.ratio(R).
```

Running `prologify run setup_and_run.plf` creates the experiment, populates its data, writes its computation, runs it, and queries the results. The PLF file is a reproducible recipe for the entire workflow.

### 6.3 The Exploration-to-Production Workflow

The REPL is the exploration environment. The user mounts data, writes queries, discovers relationships, and verifies constraints interactively. When a discovery is worth preserving, the user creates an experiment from the REPL using the same PLF syntax they used to explore.

The workflow:

1. **Explore:** Mount data sources. Write queries. Inspect results. Try different computations.
2. **Discover:** Find a computation that produces a meaningful result. Verify it against known values.
3. **Capture:** Create an experiment. Set inputs. Write the PLF computation. Run it.
4. **Verify:** Query the output. Check provenance. Compare with expected values.
5. **Share:** The experiment directory is on disk. It can be committed to version control, shared with collaborators, or published as part of a package.

The transition from step 1 to step 3 is saving work, not rewriting it. The PLF goals from the exploration session become the PLF goals in the experiment file. The `:set` directives that loaded data become the input.json entries. Nothing is rewritten in a different format or language. The interactive session and the persistent artifact use the same syntax.

---

## 7. Provenance Tracking

### 7.1 Automatic Provenance

Every output value in the experiment system carries a provenance chain. The chain records which inputs contributed to the value, where those inputs came from, and the original citation.

The runner computes provenance automatically after the experiment completes. It tracks which context keys were accessed during the `run` call (for Python experiments) or which `input.*` paths were resolved during PLF execution (for PLF experiments). Each accessed key is traced to its source: local data (with its source citation), vdr-math (with its module and canonical name), or another experiment (with its experiment name and output key).

### 7.2 Provenance Chains Across Experiments

When experiment B imports from experiment A's output, the provenance chain extends transitively. Experiment B's output records that it used a value from experiment A, and experiment A's output records where that value came from. The full chain is recoverable by following the provenance links from output to output.

This chain is queryable:

```
?- experiment.ge_doping.output.ea_pred.provenance.I.citation(Citation).
```

Returns every original citation that contributed to the computed value, regardless of how many experiment links are in the chain.

### 7.3 Input Provenance

Inputs are also chainable. When experiment C imports from experiment B's input (not its output), the provenance records that the value came from experiment B's input data section with its stated source citation. This allows an experiment to curate a set of constants and serve as a reference data source for other experiments, without computing anything.

A "codata" experiment that only has input.json and no computation module serves as a central repository of physical constants. Other experiments import from it. The constants exist once, with one citation, at one path. Changes propagate to every downstream experiment.

### 7.4 Staleness Detection

Each output.json records a hash of the input.json that produced it. When the input changes (a value is updated via `:set`, an import source is modified, or the vdr-math dataset is updated), the hash no longer matches. The experiment mount reports the status as "stale" — the output exists but was computed from different inputs than what currently exists.

```
?- experiment.Name.status("stale").
```

This query finds all experiments whose outputs are out of date. The user can re-run them selectively or use `:experiment runall` to recompute everything in dependency order.

---

## 8. Data Extension

### 8.1 Value Format Flexibility

Data values in input.json accept three formats, all parsed to exact VDR on load:

**VDR triple dict:** `{"v": 2, "d": 3, "r": 0}` — the canonical format. Loaded directly.

**Raw integer or float:** `42` or `0.938272081` — the integer becomes `VDR(42, 1, 0)`. The float is stringified and parsed through `parse_decimal`, producing an exact rational with the decimal digits as written.

**Decimal string:** `"-1.912245764926..."` — passed directly to `parse_decimal`. Handles numbers up to approximately 10,000 digits, accommodating the Laporta master integrals at 4926 digits and similar high-precision values.

This flexibility means that the most natural representation for each value is the correct one. Exact fractions use the VDR dict. Measured values use decimal numbers. High-precision computed values use decimal strings. All arrive as exact VDR objects in the computation.

### 8.2 Metadata Fields

Each data entry carries optional metadata:

| Field | Type | Default | Purpose |
|---|---|---|---|
| `unit` | string | `"dimensionless"` | Physical unit |
| `source` | string | `"user"` | Citation or origin |
| `digits` | int or null | null | Significant figures of the input |
| `notes` | string or null | null | Explanatory text, caveats, references |

These fields are queryable through path extensions: `experiment.{NAME}.input.{KEY}.unit`, `.source`, `.digits`, `.notes`. They are carried into the provenance chain of output values. They are displayed by the help and inspect systems.

### 8.3 Growing the Dataset

The system grows through data addition, not code modification.

Adding a constant to an experiment's input.json is adding a key to the data section. Adding a constant to the vdr-math dataset is adding a node to a module. Adding a new data source is registering a mount. Adding a new experiment is creating a directory with two files.

None of these additions modify the engine, the mount interface, the PLF syntax, or any existing experiment. The growth is additive. Existing queries continue to work. New queries can reference the new data alongside existing data through the same dotted path notation.

---

## 9. Function Registration and Domain-Specific Vocabulary

### 9.1 The Non-Privileged Principle

Every function available in PLF — built-in arithmetic, vdr-math transcendentals, experiment-registered computations, user-imported Python functions — is dispatched through the same table. The engine does not distinguish between them. The parser does not have special cases for any of them.

This principle ensures that the PLF vocabulary grows with the domain. A physics group adds `per_electron_surplus` and `boundary_modulus`. A finance team adds `compound_interest` and `amortize`. A game studio adds `raycast` and `spawn`. All register through the same mechanism. All are callable through the same syntax. All participate in the same goal evaluation, the same type promotion, and the same error handling.

### 9.2 Registration Sources

| Source | Mechanism | Namespace |
|---|---|---|
| Built-in | Hardcoded in engine builtin table | No prefix: `add`, `eq`, `gt` |
| Standard library | Python data file loaded at startup | No prefix: `sqrt`, `sin`, `det` |
| User import | `:import module.function as name` | User-chosen name |
| Experiment registration | `register()` method on experiment class | `{experiment}.{function}` |
| External stdlib | `:stdlib extensions.json` | Names from the JSON file |

### 9.3 PLF as Domain-Specific Language

The combination of mount subclassing, function registration, and operator definition means that a team can create a PLF environment where the available paths, functions, and operators reflect their domain. The resulting PLF files read like domain-specific notation, not like generic logic programming.

A physics PLF file reads like physics:

```
?- vdr_data.coupling_alpha_em(Alpha),
   vdr_data.mass_electron(Me),
   Schwinger = Alpha / (2, 1) / vdr_constants.pi(Pi),
   experiment.codata.output.a_e_qed(Ae_qed),
   Ae_qed ~= Schwinger @ (1, 1000000).
```

A financial PLF file reads like finance:

```
?- portfolio.holdings.X.shares(Shares),
   market.prices.X.last(Price),
   Value = Shares * Price,
   Value > (1000000, 1).
```

A game PLF file reads like game logic:

```
?- entities.X.faction(F), F != "player",
   entities.X.health(HP), HP < (25, 1),
   entities.X.position(Pos),
   game.distance_to_player(Pos, Dist),
   Dist < (100, 1).
```

The notation is the same. The vocabulary is different. The vocabulary comes from the mounts and registrations, not from the language definition.

---

## 10. Persistent Artifacts

### 10.1 What a Session Produces

An interactive REPL session can produce several types of persistent artifacts:

| Artifact | Created By | Persists As |
|---|---|---|
| Experiment | `:experiment create` + `:set` + `:experiment write-plf` | Directory with input.json, experiment.plf |
| Experiment output | `:experiment run` | output.json with provenance |
| Data modification | `:set mount.path value` | Modified JSON file (or other backing store) |
| Rule set | Headed rules entered in REPL, then `:save file.plf` | PLF file with rules |
| Query library | Tested queries, then `:save file.plf` | PLF file with queries |
| Constraint suite | Verification queries with expected results | PLF file, runnable as regression test |

### 10.2 The Artifact Lifecycle

Each artifact follows the same lifecycle:

1. **Created interactively** in the REPL through PLF directives.
2. **Persisted to disk** as files (JSON, PLF, or both).
3. **Reusable** in future sessions through `:load`, `:mount`, or `:experiment run`.
4. **Modifiable** through the same `:set` directives that created the original.
5. **Shareable** through version control, file transfer, or package distribution.
6. **Versionable** through the input hash in output.json, which detects when inputs have changed since the last run.

### 10.3 Package Distribution

A collection of experiments, data files, and registered functions can be distributed as a pip-installable Python package. The package contains:

- Experiment directories with input.json and experiment.py or experiment.plf files.
- JSON data files for domain-specific mounts.
- Standard library registration files for domain-specific functions.
- Help data files for domain-specific documentation.

After installation, the path resolution fallback finds the package's files automatically. The user has access to all the experiments, data, and functions in their REPL and PLF files. The user can override or extend any part by creating local files with the same paths.

---

## 11. Self-Documenting Systems

### 11.1 Queryable Metadata

The experiment mount exposes its own structure as data. The available experiments, their inputs, their outputs, their dependencies, their status, their provenance — all are accessible through PLF queries.

```
% What experiments exist?
?- experiment.Name.metadata.description(Desc).

% What are the dependencies of this experiment?
?- experiment.host_summary.metadata.dependencies.I(Dep).

% What inputs does this experiment use?
?- experiment.codata.input.Key.source(Source), experiment.codata.input.Key.unit(Unit).

% Which experiments use CODATA 2022 data?
?- experiment.Name.input.Key.source("CODATA 2022").

% Which outputs have notes?
?- experiment.Name.output.Key.notes(Notes), Notes != null.

% What is stale?
?- experiment.Name.status("stale").
```

The system does not need external documentation for its data model. The data model is the data. Querying it is the documentation.

### 11.2 The Help and Explain Systems

The help system (PRLG-3 Section 7) documents every function, operator, syntax construct, and mount type. The explain system (PRLG-3 Section 8) shows how the engine will execute a query. Both extend naturally to the experiment system:

```
help experiment
help :experiment run
help :output
explain 'experiment.codata.output.alpha_computed(A), A > (1, 138)'
```

Help entries for experiment directives, the `:output` directive, and the experiment mount path structure are included in the help data files shipped with the package.

---

## 12. LLM-Generated Experiments

### 12.1 What Makes LLM Generation Feasible

The experiment system is designed so that an LLM can generate complete experiments from natural language descriptions. Three properties make this feasible:

**Fixed input schema.** The input.json has a fixed structure: metadata, data with VDR values, and imports with canonical names. LLMs generate JSON reliably.

**PLF as computation language.** A PLF experiment is a sequence of goals and `:output` directives — the same format the LLM already generates for Prologify queries. The LLM does not need to generate a Python class, handle method signatures, or manage imports.

**Named vocabulary of constants.** The vdr-math dataset provides ~630 constants by canonical name. The LLM looks up the right name and writes an import declaration. The system resolves the name to an exact value.

### 12.2 The LLM Workflow

1. The human describes the computation in natural language.
2. The LLM identifies which constants are needed and looks up their canonical names.
3. The LLM generates input.json with import declarations for vdr-math constants and VDR values for any additional measurements.
4. The LLM generates experiment.plf with goals that read inputs, compute, and name outputs.
5. The LLM generates a PLF script that creates the experiment, populates it, and runs it.
6. The human reviews the PLF script, runs it, and inspects the output.

The entire output is verifiable. The exact VDR values can be compared against known results. The provenance chain can be inspected. The PLF script can be run by anyone with `pip install prologify` and the same input data. The experiment is reproducible by construction.

### 12.3 Error Surface

The error surface for LLM-generated PLF experiments is smaller than for LLM-generated Python code:

| Error Type | Python Experiment | PLF Experiment |
|---|---|---|
| Syntax error | Full Python syntax to get right | Goals, commas, periods |
| Import error | Module paths, function names | Canonical names from fixed vocabulary |
| Type error | Python type system, VDR coercion | Automatic VDR promotion |
| Logic error | Arbitrary Python logic | Linear goal chain, inspectable with explain |
| Output error | Dict construction, key naming | `:output key variable` |

A malformed PLF experiment fails at parse time with a specific error message. A correct PLF experiment produces exact VDR results with provenance. The LLM can verify its own output by generating a query that checks the results against expected values.

---

## 13. Complete Example: End-to-End PLF Experiment Pipeline

This example demonstrates the full system: data mounting, vdr-math integration, experiment creation, PLF computation, output chaining, dependency resolution, and provenance queries.

```
% pipeline.plf — Complete experiment pipeline

% Mount the experiment system
:experiment mount "experiments"

% === Experiment 1: Fundamental ratios ===

:experiment create fundamental_ratios

% Import from vdr-math (no local data needed)
:set experiment.fundamental_ratios.input.metadata.name "fundamental_ratios"
:set experiment.fundamental_ratios.input.metadata.description "Compute fundamental mass and coupling ratios"
:set experiment.fundamental_ratios.input.metadata.dependencies []
:set experiment.fundamental_ratios.input.import.mass_e.source "vdr"
:set experiment.fundamental_ratios.input.import.mass_e.key "mass_electron"
:set experiment.fundamental_ratios.input.import.mass_p.source "vdr"
:set experiment.fundamental_ratios.input.import.mass_p.key "mass_proton"
:set experiment.fundamental_ratios.input.import.alpha.source "vdr"
:set experiment.fundamental_ratios.input.import.alpha.key "coupling_alpha_em"

:experiment write-plf fundamental_ratios <<END
?- input.mass_p(Mp), input.mass_e(Me), input.alpha(Alpha),
   Ratio = Mp / Me,
   Rydberg_approx = Alpha ** 2 * Me / (2, 1).
:output proton_electron_ratio Ratio "Should be approximately 1836.15"
:output rydberg_approx Rydberg_approx "Approximate Rydberg energy in MeV"
END

:experiment run fundamental_ratios

% === Experiment 2: Anomaly check (depends on nothing, uses exact values) ===

:experiment create anomaly_check

:set experiment.anomaly_check.input.data.q_e.value {"v": -1, "d": 1, "r": 0}
:set experiment.anomaly_check.input.data.q_e.source "exact"
:set experiment.anomaly_check.input.data.q_u.value {"v": 2, "d": 3, "r": 0}
:set experiment.anomaly_check.input.data.q_u.source "exact"
:set experiment.anomaly_check.input.data.q_d.value {"v": -1, "d": 3, "r": 0}
:set experiment.anomaly_check.input.data.q_d.source "exact"
:set experiment.anomaly_check.input.data.n_c.value 3
:set experiment.anomaly_check.input.data.n_c.source "exact"

:experiment write-plf anomaly_check <<END
?- input.q_e(Qe), input.q_u(Qu), input.q_d(Qd), input.n_c(Nc),
   Total = Qe + Nc * Qu + Nc * Qd.
:output total Total "Must be exactly zero"
:output verified Total == (0, 1) "1 if cancellation holds"
END

:experiment run anomaly_check

% === Experiment 3: Combined (chains from both prior experiments) ===

:experiment create combined_analysis

:set experiment.combined_analysis.input.metadata.dependencies ["fundamental_ratios", "anomaly_check"]
:set experiment.combined_analysis.input.import.ratio.experiment "fundamental_ratios"
:set experiment.combined_analysis.input.import.ratio.key "proton_electron_ratio"
:set experiment.combined_analysis.input.import.anomaly_total.experiment "anomaly_check"
:set experiment.combined_analysis.input.import.anomaly_total.key "total"

:experiment write-plf combined_analysis <<END
?- input.ratio(R), input.anomaly_total(T),
   T == (0, 1),
   R > (1836, 1).
:output ratio_confirmed R "Proton/electron ratio confirmed > 1836"
:output anomaly_confirmed T "Anomaly cancellation confirmed = 0"
END

:experiment run combined_analysis

% === Query the full pipeline ===

% What did each experiment produce?
?- experiment.Name.output.Key(Value).

% Full dependency graph
depends_on(A, B) :- experiment.A.metadata.dependencies.I(B).
depends_on(A, B) :- experiment.A.import.Key.experiment(B).
depends_on(A, C) :- depends_on(A, B), depends_on(B, C).
?- depends_on(Name, Dep).

% Provenance: where did the combined analysis get its data?
?- experiment.combined_analysis.output.ratio_confirmed.provenance.I.citation(C).

% All experiments using vdr-math alpha
?- experiment.Name.import.Key.key("coupling_alpha_em").
```

This PLF file creates three experiments from scratch, populates their inputs, writes their computations, runs them in dependency order, and queries the results — all in one file, all using the same PLF syntax, all producing exact VDR results with provenance.

---

## 14. Conclusion

A prologified system extended with mount subclassing, write-back, experiment pipelines, and PLF computation becomes a domain-specific platform. The platform grows through data addition, not code modification. The dependency graph emerges from data declarations, not orchestration code. The interactive REPL produces persistent artifacts that outlive the session. The same dotted path notation reads data, writes data, queries experiments, chains computations, and tracks provenance.

The transition from query tool to domain platform requires no modification to the reasoning engine. Every extension operates through the mount interface, the builtin dispatch table, and the PLF directive system — all of which were specified in HOWL-PRLG-1 through PRLG-3. The engine evaluates goals against whatever mounts are registered. The mounts determine what data is available and whether it is writable. The registered functions determine what operations are available. The experiments determine what computations are reproducible.

The system is self-documenting. The data model is queryable. The provenance is automatic. The dependency graph is derivable by the same saturation engine that processes domain data. The help system covers every function, operator, and directive. The explain system shows how every query will execute.

The system is LLM-accessible. Input files are JSON. Computation files are PLF goals. Constants are referenced by canonical names from a fixed vocabulary. The error surface is small. The output is verifiable. An LLM can generate a complete experiment — input data, computation, and execution script — from a natural language description, and the experiment is reproducible by anyone with `pip install prologify`.

For fifty years, computational science has meant writing code. The experiment framework specified in this paper means declaring data, referencing constants, naming operations, and saving results — all in a text format that a human can read, an LLM can generate, a machine can verify, and a version control system can track. The code is the engine. The science is the data.

---

## References

1. HOWL-PRLG-1-2026. Prologification: Implementing Prolog Reasoning in Any Language Without Prolog.
2. HOWL-PRLG-2-2026. Why Should You Prologify Your Code? A Practical Case for Declarative Reasoning in Every Codebase.
3. HOWL-PRLG-3-2026. PLF: A Text Interface Specification for Prologified Systems.
4. HOWL-VDR-1-2026. VDR Arithmetic: Value, Denominator, Remainder. Exact Finite Arithmetic in Irreducible Triple Form.
5. Warren, D.H.D. (1983). An Abstract Prolog Instruction Set. Technical Note 309, SRI International.
6. Ceri, S., Gottlob, G., and Tanca, L. (1989). What You Always Wanted to Know About Datalog (And Never Dared to Ask). IEEE TKDE 1(1).

---

## Appendix A: Mount Subclass Implementation Reference

### A.1 Required and Optional Methods

| Method | Signature | Required | Purpose |
|---|---|---|---|
| `__init__` | `(self, name, ...)` | Yes | Store mount name and backing store reference |
| `resolve` | `(self, path) → value \| PathNotFound` | Yes | Return the value at the given dotted path |
| `list_children` | `(self, path) → list[str]` | Yes | Return available keys at the given path position |
| `set_value` | `(self, path, value) → bool` | No | Write a value at the given path; return True on success |
| `delete_key` | `(self, path) → bool` | No | Remove a key at the given path |
| `create_entry` | `(self, path, template) → bool` | No | Create a new entry with default fields |
| `invalidate_cache` | `(self, path) → None` | No | Clear cached data for the given path |
| `hash_content` | `(self, path) → str` | No | Return a content hash for staleness detection |

### A.2 Mount Subclass Implementations by Domain

| Subclass | Backing Store | resolve | list_children | set_value | Lines |
|---|---|---|---|---|---|
| `JsonFileMount` | Single JSON file | Dict traversal by key | `dict.keys()` or `range(len())` | Load, modify, save | 180 |
| `JsonDirMount` | Directory of JSON files | File selection by first segment, then dict traversal | File listing + dict keys | Load file, modify, save | 230 |
| `ExperimentMount` | Experiment directory tree | Walk experiment dirs, parse input/output JSON, return VDR | List experiment names, input/output keys | Update input.json fields | 350 |
| `VdrDataMount` | vdr-math dataset API | `v(canonical)` or module + canonical lookup | Module names, canonical names per module | Not implemented (read-only) | 150 |
| `ClassMount` | Python callables | Call resolve function with remaining path | Call list function with path | Call set function if provided | 52 |
| `VdrConstantMount` | Q335 transcendental constants | Constant lookup by name | Constant name listing | Not implemented (read-only) | 79 |
| `MountProxy` | Any mount (Python dotted object access) | `__getattr__` chain calling resolve | `_children()` calling list_children | `_set(value)` calling set_value | 120 |

### A.3 Path Resolution Fallback Decision Table

| Condition | Resolution | Rationale |
|---|---|---|
| Path exists at `{cwd}/{path}` | Use local file | Local development, user overrides |
| Path exists at `{cwd}/prologify/{path}` | Use prefixed local file | Source checkout layout |
| Path exists at `{package_root}/{path}` | Use installed package file | pip install, no local checkout |
| Path not found at any location | Return None + list of tried paths | User needs to know what failed and where |
| Path exists at both local and package | Use local, merge children from both for list_children | Local overrides, package provides defaults |

---

## Appendix B: Input.json Value Format Decision Table

| JSON Value | Python Type After `json.load` | Parsing | VDR Result | Example |
|---|---|---|---|---|
| `{"v": 2, "d": 3, "r": 0}` | dict with v, d, r keys | Direct construction | `VDR(2, 3, 0)` | Exact 2/3 |
| `{"v": 2, "d": 3}` | dict with v, d keys | Direct construction, r defaults to 0 | `VDR(2, 3, 0)` | Exact 2/3, r omitted |
| `42` | int | Integer promotion | `VDR(42, 1, 0)` | Integer count |
| `0.938272081` | float | `parse_decimal(str(value))` | `VDR(938272081, 1000000000, 0)` | Measured mass |
| `"0.938272081"` | str | `parse_decimal(value)` | `VDR(938272081, 1000000000, 0)` | Same, as string |
| `"-1.912245764926..."` | str (long) | `parse_decimal(value)` | `VDR(-1912245..., 10^N, 0)` | High-precision coefficient |
| `"2.998e8"` | str with exponent | `parse_decimal(value)` with sci notation | `VDR(2998, 10) * 10^7` | Scientific notation |
| `1.5e-3` | float with exponent | `parse_decimal(str(value))` | `VDR(15, 10000, 0)` | Small measurement |

The parser checks types in order: dict with `v` key → direct VDR; int → integer promotion; float → stringify then parse_decimal; str → parse_decimal directly. Any other type returns a parse error naming the value and its type.

---

## Appendix C: Experiment Mount Path Resolution Table

### C.1 Read Paths

| Path Pattern | Returns | Type |
|---|---|---|
| `experiment` | List of all experiment directory names | list[str] |
| `experiment.{NAME}` | `["input", "output", "metadata", "status"]` | list[str] |
| `experiment.{NAME}.status` | `"done"`, `"pending"`, or `"stale"` | str |
| `experiment.{NAME}.metadata` | `["name", "description", "author", "date", "dependencies"]` | list[str] |
| `experiment.{NAME}.metadata.name` | Experiment name string | str |
| `experiment.{NAME}.metadata.description` | Description string | str |
| `experiment.{NAME}.metadata.author` | Author string | str |
| `experiment.{NAME}.metadata.date` | Date string | str |
| `experiment.{NAME}.metadata.dependencies` | List of dependency experiment names | list[str] |
| `experiment.{NAME}.metadata.dependencies.{I}` | I-th dependency name | str |
| `experiment.{NAME}.input` | List of data key names | list[str] |
| `experiment.{NAME}.input.{KEY}` | VDR value from data section | VDR |
| `experiment.{NAME}.input.{KEY}.unit` | Unit string | str |
| `experiment.{NAME}.input.{KEY}.source` | Source citation string | str |
| `experiment.{NAME}.input.{KEY}.digits` | Significant digits or null | int or None |
| `experiment.{NAME}.input.{KEY}.notes` | Notes string or null | str or None |
| `experiment.{NAME}.import` | List of import key names | list[str] |
| `experiment.{NAME}.import.{KEY}` | VDR value from resolved import | VDR |
| `experiment.{NAME}.import.{KEY}.experiment` | Source experiment name (if experiment import) | str |
| `experiment.{NAME}.import.{KEY}.source` | `"vdr"` (if vdr-math import) | str |
| `experiment.{NAME}.import.{KEY}.key` | Source key name | str |
| `experiment.{NAME}.output` | List of result key names (empty if not run) | list[str] |
| `experiment.{NAME}.output.{KEY}` | VDR value from results section | VDR |
| `experiment.{NAME}.output.{KEY}.provenance` | List of provenance entries | list |
| `experiment.{NAME}.output.{KEY}.provenance.{I}` | I-th provenance entry | dict |
| `experiment.{NAME}.output.{KEY}.provenance.{I}.key` | Input key name | str |
| `experiment.{NAME}.output.{KEY}.provenance.{I}.source` | Source type and location | str |
| `experiment.{NAME}.output.{KEY}.provenance.{I}.citation` | Original citation | str |
| `experiment.{NAME}.output.{KEY}.notes` | Notes string or null | str or None |

### C.2 Write Paths

| Path Pattern | Write Behaviour | Creates If Missing |
|---|---|---|
| `experiment.{NAME}.input.{KEY}.value` | Update VDR value in input.json | Yes (new data entry with defaults) |
| `experiment.{NAME}.input.{KEY}.unit` | Update unit string | No (key must exist) |
| `experiment.{NAME}.input.{KEY}.source` | Update source string | No (key must exist) |
| `experiment.{NAME}.input.{KEY}.digits` | Update digits | No (key must exist) |
| `experiment.{NAME}.input.{KEY}.notes` | Update notes | No (key must exist) |
| `experiment.{NAME}.input.{NEW_KEY}.value` | Create new data entry | Yes (creates entry with defaults) |
| `experiment.{NAME}.input.metadata.*` | Update metadata fields | No (creates if key missing in metadata) |
| `experiment.{NAME}.input.import.{KEY}.*` | Update import declaration | Yes (creates import entry) |

### C.3 Non-Writable Paths

| Path Pattern | Reason |
|---|---|
| `experiment.{NAME}.output.*` | Outputs are computed by the runner |
| `experiment.{NAME}.status` | Derived from file existence and hash comparison |
| `experiment` (root) | Experiment creation uses `:experiment create` |

---

## Appendix D: VDR Data Mount Path Resolution Table

| Path Pattern | Returns | Example |
|---|---|---|
| `vdr_data` | List of module names | `["si", "q335", "mass_lepton", "coupling", ...]` |
| `vdr_data.{MODULE}` | List of canonical names in module | `["coupling_alpha_em", "coupling_alpha_s_mz", ...]` |
| `vdr_data.{MODULE}.{CANONICAL}` | VDR value | `VDR(1000000000, 137035999177, 0)` |
| `vdr_data.{MODULE}.{CANONICAL}.unit` | Unit string | `"dimensionless"` |
| `vdr_data.{MODULE}.{CANONICAL}.source` | Source string | `"CODATA 2022"` |
| `vdr_data.{MODULE}.{CANONICAL}.level` | Provenance level | `2` |
| `vdr_data.{MODULE}.{CANONICAL}.digits` | Significant digits | `12` |
| `vdr_data.{MODULE}.{CANONICAL}.uncertainty` | Uncertainty VDR or null | `VDR(21, 1000000000000)` |
| `vdr_data.{MODULE}.{CANONICAL}.notes` | Notes string or null | `"Fine structure constant..."` |
| `vdr_data.{CANONICAL}` (shortcut) | VDR value (searches all modules) | Same as above with module auto-detected |

---

## Appendix E: Experiment Status State Machine

| Current State | Trigger | New State | Action |
|---|---|---|---|
| (directory does not exist) | `:experiment create {name}` | pending | Create directory, template input.json, template experiment.py/plf |
| pending | `:experiment run {name}` | done | Execute computation, write output.json |
| pending | `:set experiment.{name}.input...` | pending | Modify input.json (no output exists yet) |
| done | (no changes) | done | Output.json exists and input hash matches |
| done | `:set experiment.{name}.input...` | stale | Input.json modified, hash no longer matches output |
| done | Upstream experiment re-run | stale | Import source changed, output may be outdated |
| stale | `:experiment run {name}` | done | Re-execute with current inputs, write new output.json |
| any | `:experiment delete {name}` | (removed) | Delete directory and all contents |

---

## Appendix F: Provenance Chain Examples

### F.1 Single Experiment, Local Data Only

```
Experiment: mass_diff
Input: mass_a (source: "CODATA 2022"), mass_b (source: "CODATA 2022")
Computation: delta = mass_b - mass_a

Output provenance for "delta":
[
  {"key": "mass_a", "source": "local", "citation": "CODATA 2022"},
  {"key": "mass_b", "source": "local", "citation": "CODATA 2022"}
]
```

### F.2 Experiment Importing From vdr-math

```
Experiment: schwinger
Import: alpha_em (source: vdr, key: coupling_alpha_em)
Import: pi (source: vdr, key: geom_pi)
Computation: schwinger = alpha / (2 * pi)

Output provenance for "schwinger_term":
[
  {"key": "alpha_em", "source": "vdr-math/coupling", "citation": "CODATA 2022"},
  {"key": "pi", "source": "vdr-math/q335", "citation": "exact/definition"}
]
```

### F.3 Chained Experiments

```
Experiment: codata (no dependencies)
  Input: raw constants from CODATA 2022
  Output: alpha_computed, r_budget, e_channel

Experiment: ge_doping (depends on codata)
  Import: r_budget from codata output
  Import: e_channel from codata output
  Input: bandgap (source: "measurement 2026")
  Output: ea_pred

Output provenance for ge_doping "ea_pred":
[
  {"key": "bandgap", "source": "local", "citation": "measurement 2026"},
  {"key": "r_budget", "source": "experiment/codata", "citation": "computed"},
  {"key": "e_channel", "source": "experiment/codata", "citation": "computed"}
]
```

### F.4 Deep Chain (Three Levels)

```
Experiment: host_summary (depends on ge_doping, gaas_doping)
  Import: ea_pred_ge from ge_doping output
  Import: ea_pred_gaas from gaas_doping output
  Computation: average, spread

Output provenance for host_summary "average_ea":
[
  {"key": "ea_pred_ge", "source": "experiment/ge_doping", "citation": "computed"},
  {"key": "ea_pred_gaas", "source": "experiment/gaas_doping", "citation": "computed"}
]

Transitive provenance (following chains):
  ea_pred_ge ← bandgap_ge (measurement) + r_budget (codata) + e_channel (codata)
  ea_pred_gaas ← bandgap_gaas (measurement) + r_budget (codata) + e_channel (codata)
  r_budget ← raw CODATA 2022 constants
  e_channel ← raw CODATA 2022 constants
```

### F.5 Input-to-Input Chaining

```
Experiment: reference_constants (no computation, only curated input data)
  Input: alpha_em (source: "CODATA 2022", notes: "Recommended value...")
  Input: mass_e (source: "CODATA 2022")
  No experiment.py or experiment.plf — data-only experiment

Experiment: calculation (depends on reference_constants)
  Import: alpha from reference_constants input (not output)
    {"experiment": "reference_constants", "key": "alpha_em", "section": "input"}

Output provenance for calculation results:
[
  {"key": "alpha", "source": "experiment/reference_constants/input", "citation": "CODATA 2022"}
]
```

The import section supports both `"input"` and `"output"` section references. When omitted, `"output"` is the default. Specifying `"input"` allows one experiment to serve as a curated data repository for others without computing anything.

---

## Appendix G: Dependency DAG Computation and Queries

### G.1 DAG Edge Sources

| Source | Edge Type | Detection |
|---|---|---|
| `metadata.dependencies` list | Explicit | Direct listing by experiment name |
| `import.{KEY}.experiment` field | Implicit (output) | References another experiment's output |
| `import.{KEY}.experiment` with `section: "input"` | Implicit (input) | References another experiment's input |

The runner collects edges from all three sources when building the DAG.

### G.2 PLF Queries for DAG Analysis

**Direct dependencies:**

```
direct_dep(A, B) :- experiment.A.metadata.dependencies.I(B).
direct_dep(A, B) :- experiment.A.import.Key.experiment(B).
```

**Transitive closure:**

```
depends_on(A, B) :- direct_dep(A, B).
depends_on(A, C) :- depends_on(A, B), depends_on(B, C).
```

**Roots (no dependencies):**

```
?- experiment.Name.status(S), !direct_dep(Name, _).
```

**Leaves (nothing depends on them):**

```
?- experiment.Name.status(S), !direct_dep(_, Name).
```

**Depth of each experiment:**

```
depth(Name, 0) :- experiment.Name.status(_), !direct_dep(Name, _).
depth(Name, D) :- direct_dep(Name, Dep), depth(Dep, DD), D = DD + 1.
?- depth(Name, D).
```

**All experiments at a given depth:**

```
?- depth(Name, (2, 1)).
```

**Experiments affected by re-running a specific experiment:**

```
affected(Name) :- direct_dep(Name, "codata").
affected(Name) :- direct_dep(Name, Mid), affected(Mid).
?- affected(Name).
```

**Stale cascade detection:**

```
stale_cascade(Name) :- experiment.Name.status("stale").
stale_cascade(Name) :- direct_dep(Name, Dep), stale_cascade(Dep).
?- stale_cascade(Name).
```

---

## Appendix H: Experiment Runner Execution Steps

### H.1 Single Experiment Run

| Step | Action | Failure Handling |
|---|---|---|
| 1 | Locate experiment directory (three-step fallback) | Report all paths tried |
| 2 | Load input.json | Report JSON parse errors with line/column |
| 3 | Parse all value fields to VDR | Report unparseable values with key name and raw value |
| 4 | Resolve vdr-math imports | Report unknown canonical names |
| 5 | Resolve experiment imports (output section) | Report if dependency not run, name the dependency |
| 6 | Resolve experiment imports (input section) | Report if dependency not found, name the dependency |
| 7 | Merge local data and imports into flat ctx dict | Report name collisions between local and imported keys |
| 8 | Detect computation module (experiment.py or experiment.plf) | Report if neither found, name both expected paths |
| 9 | Load computation module | Report Python import errors or PLF parse errors |
| 10 | Execute computation | Report runtime errors with context |
| 11 | Register functions if `register()` exists (Python only) | Report registration errors |
| 12 | Parse return values (handle plain VDR and annotated dicts) | Report non-serialisable return values |
| 13 | Compute provenance from accessed context keys | Automatic, no failure mode |
| 14 | Compute input hash | SHA-256 of serialised input.json content |
| 15 | Write output.json | Report file write errors |
| 16 | Generate report (call `report()` or auto-generate from output) | Report formatting errors |
| 17 | Invalidate mount cache for this experiment | Automatic |

### H.2 Runall Execution

| Step | Action |
|---|---|
| 1 | Discover all experiment directories |
| 2 | Load all input.json files |
| 3 | Build dependency DAG from metadata.dependencies and import declarations |
| 4 | Check for cycles; report cycle path if found |
| 5 | Topological sort |
| 6 | Execute each experiment in topological order (steps 1–17 from H.1) |
| 7 | Report summary: experiments run, passed, failed, skipped |

---

## Appendix I: Experiment Directives Reference

| Directive | Arguments | Behaviour | Modifies Session | Modifies Disk |
|---|---|---|---|---|
| `:experiment mount` | `"path"` | Register ExperimentMount at given path | Yes (adds mount) | No |
| `:experiment list` | (none) | Display all experiments with status | No | No |
| `:experiment run` | `{name}` | Execute one experiment | Yes (updates output cache) | Yes (writes output.json) |
| `:experiment runall` | (none) | Execute all in dependency order | Yes | Yes |
| `:experiment program` | `{name}` | Execute experiments listed in program JSON | Yes | Yes |
| `:experiment load` | `{name}` | Load module, register functions (no run) | Yes (adds functions) | No |
| `:experiment loadall` | (none) | Load all modules, register all functions | Yes | No |
| `:experiment create` | `{name}` | Create directory with template files | No | Yes (creates dir + files) |
| `:experiment write-plf` | `{name} <<END...END` | Write experiment.plf from inline or heredoc | No | Yes (writes experiment.plf) |
| `:experiment report` | `{name}` | Display report from saved output | No | No |
| `:experiment info` | `{name} {key}` | Display detailed value with provenance | No | No |
| `:experiment search` | `{query}` | Search across all experiment outputs | No | No |
| `:experiment stale` | (none) | List experiments with stale outputs | No | No |
| `:experiment deps` | `{name}` | Show dependency tree for one experiment | No | No |

---

## Appendix J: PLF Experiment vs Python Experiment Feature Matrix

| Feature | experiment.py | experiment.plf |
|---|---|---|
| Arbitrary Python logic (loops, conditionals) | Yes | No |
| VDR arithmetic | Yes (VDR operators) | Yes (PLF operators) |
| Access to input data | `ctx["key"]` | `input.key(Var)` |
| Access to vdr-math data | `from vdr.data import v; v("name")` | `vdr_data.name(Var)` |
| Access to other mounts | Through mount registry | Through dotted paths |
| Output production | Return dict from `run()` | `:output key Var` |
| Output with notes | Return `{"value": vdr, "notes": str}` | `:output key Var "notes"` |
| Conditional output | Python `if` statement | Query produces zero rows → `:output` skipped |
| Custom report format | `report()` method returns line list | Auto-generated from output.json |
| Function registration | `register()` method returns descriptor dict | Not supported |
| External library access | Any Python import | Only registered PLF functions |
| Dynamic creation from REPL | Requires writing Python to file | `:experiment write-plf` with inline PLF |
| Dynamic creation from PLF script | Write Python string to file (awkward) | `:experiment write-plf` with heredoc |
| LLM generation complexity | Valid Python class with methods | PLF goals and `:output` directives |
| Debugging | Python debugger, print statements | `explain` command, row inspection |
| Minimum code for trivial experiment | ~15 lines (class + run + report) | ~3 lines (query + output) |

---

## Appendix K: Output.json Annotated Return Format

The `run()` method in a Python experiment can return values in two formats. The runner handles both.

### K.1 Plain VDR Return

```python
return {"delta_m": delta_m}
```

Output.json entry:

```json
"delta_m": {
  "value": {"v": 129333109, "d": 100000000, "r": 0},
  "provenance": [...],
  "notes": null
}
```

### K.2 Annotated Dict Return

```python
return {
    "delta_m": {
        "value": delta_m,
        "notes": "Neutron-proton mass difference in MeV"
    }
}
```

Output.json entry:

```json
"delta_m": {
  "value": {"v": 129333109, "d": 100000000, "r": 0},
  "provenance": [...],
  "notes": "Neutron-proton mass difference in MeV"
}
```

### K.3 Detection Logic

```python
def normalize_result(key, raw):
    if isinstance(raw, VDR):
        return {"value": vdr_to_dict(raw), "notes": None}
    if isinstance(raw, dict) and "value" in raw:
        v = raw["value"]
        if isinstance(v, VDR):
            v = vdr_to_dict(v)
        return {"value": v, "notes": raw.get("notes", None)}
    # Non-VDR values (str, int, bool) stored directly
    return {"value": raw, "notes": None}
```

---

## Appendix L: Template Files Generated by :experiment create

### L.1 Template input.json

```json
{
  "metadata": {
    "name": "{experiment_name}",
    "description": "",
    "author": "user",
    "date": "{current_date}",
    "dependencies": []
  },
  "data": {},
  "import": {}
}
```

### L.2 Template experiment.py

```python
"""
{experiment_name} — description.
"""

from vdr import VDR


class {ExperimentClassName}:

    def run(self, ctx):
        results = {}
        # ctx contains all input data and imports as VDR objects
        # results["key"] = computed_vdr_value
        return results

    def report(self, results):
        lines = []
        lines.append("  {experiment_name}")
        # lines.append("  key = %s" % results["key"].bracket())
        return lines
```

### L.3 Template experiment.plf

```
% {experiment_name} — description.

% Read inputs
% ?- input.key(Value).

% Compute
% ?- Result = Value * (2, 1).

% Write outputs
% :output result_key Result "description"
```

The runner generates experiment.plf as the default template. If the user wants experiment.py, they delete the .plf and create a .py using the template as reference.

---

## Appendix M: Staleness Detection and Hash Computation

### M.1 Input Hash Computation

The input hash is computed from the canonical serialisation of input.json:

1. Load input.json.
2. Serialize with `json.dumps(data, sort_keys=True, separators=(',', ':'))`.
3. Compute SHA-256 of the UTF-8 encoded string.
4. Store the hex digest in output.json metadata.

Sorted keys and compact separators ensure the hash is deterministic regardless of JSON formatting or key ordering in the source file.

### M.2 Staleness Conditions

| Condition | Status | Detection |
|---|---|---|
| output.json does not exist | pending | File existence check |
| output.json exists, input hash matches | done | Compare stored hash with computed hash |
| output.json exists, input hash does not match | stale | Hash mismatch |
| output.json exists, upstream experiment was re-run after this output | stale | Compare output timestamps |
| output.json exists, vdr-math dataset version changed | stale | Compare dataset version in output metadata |

### M.3 Cascade Staleness

When experiment A is re-run, every experiment that imports from A's output becomes stale. The runner can detect this:

```
?- experiment.Name.status("stale").
```

Or compute the cascade:

```
stale_cascade(Name) :- experiment.Name.status("stale").
stale_cascade(Name) :- direct_dep(Name, Dep), stale_cascade(Dep).
```

The `:experiment runall` command re-runs stale experiments in dependency order.

---

## Appendix N: Error Messages by Category

### N.1 Experiment Errors

| Condition | Message |
|---|---|
| Experiment not found | `Experiment 'xyz' not found. Tried: {cwd}/experiments/xyz, {cwd}/prologify/experiments/xyz, {package}/experiments/xyz` |
| Neither computation module found | `Experiment 'xyz' has no computation module. Expected: experiments/xyz/experiment.py or experiments/xyz/experiment.plf` |
| Both computation modules found | `Experiment 'xyz' has both experiment.py and experiment.plf. Using experiment.py. Remove one to avoid ambiguity.` |
| Dependency not run | `Import error in 'xyz': experiment 'codata' has not been run. Run it first with ':experiment run codata'.` |
| Import key not found in source | `Import error in 'xyz': key 'missing_key' not found in experiment 'codata' output. Available keys: alpha, beta, gamma` |
| VDR canonical name not found | `Import error in 'xyz': vdr-math canonical name 'nonexistent' not found. Use 'vdr_data.search("partial")' to search.` |
| Input value parse error | `Parse error in 'xyz' input: key 'bad_value' has unparseable value of type list. Expected: VDR dict, int, float, or decimal string.` |
| Cycle in dependency graph | `Dependency cycle detected: A → B → C → A. Break the cycle by removing one import.` |
| Name collision in context | `Warning in 'xyz': local key 'alpha' shadows imported key 'alpha' from experiment 'codata'. Local value used.` |
| Non-serialisable return value | `Output error in 'xyz': key 'bad_result' returned type 'function', which cannot be serialised. Return VDR, int, float, str, bool, list, or dict.` |

### N.2 Path Resolution Errors

| Condition | Message |
|---|---|
| Mount path not found (all three locations) | Full list of tried paths (see Appendix A.3) |
| set_value on read-only mount | `Mount 'vdr_data' does not support set_value. This mount is read-only.` |
| set_value on output path | `Cannot set 'experiment.xyz.output.key'. Outputs are computed by the runner. Modify inputs and re-run.` |

---

## Appendix O: Comparison With data_vdr_1.py (Prior System)

| Property | data_vdr_1.py | Prologify Experiment System |
|---|---|---|
| Input files | Multiple JSON files in `in/` directory, merged | Single input.json per experiment |
| Output files | Single `out/results.json` | Single output.json per experiment |
| Computation | Python class with `run()` and `report()` | Python class or PLF file |
| Data access | `ctx["key"]` from merged inputs | `ctx["key"]` or `input.key(Var)` in PLF |
| Imports | `{"exp": "name", "type": "out/in", "name": "key"}` | `{"experiment": "name", "key": "key"}` or `{"source": "vdr", "key": "canonical"}` |
| vdr-math integration | Manual import in experiment code | Declarative in input.json import section |
| Query system | None — CLI commands only | Full Prologify reasoning engine |
| Path notation | None — file paths only | Universal dotted notation |
| Write-back | None | `:set` directive on input paths |
| Dynamic creation | Manual directory and file creation | `:experiment create` + `:set` + `:experiment write-plf` |
| PLF computation | Not supported | experiment.plf as alternative to experiment.py |
| Dependency resolution | Manual via program JSON | Automatic from import declarations and metadata |
| Provenance | Not tracked | Automatic per output value |
| Staleness detection | Not tracked | Input hash comparison |
| Queryable metadata | CLI `list` and `search` commands | Full PLF queries against experiment mount |
| Cross-experiment queries | Not supported | PLF queries joining data across experiments |
| Function registration | Not supported | `register()` method with namespaced functions |
| Package distribution | Not supported (CWD-only) | Three-step path fallback, pip-installable |
| LLM generation | Not designed for it | PLF experiments designed for LLM generation |
| `lib/` directory | Shared library code (experiment.py, channel.py, report.py, elliptic.py) | Library functions registered as PLF builtins through stdlib |
| `program/` directory | JSON files listing experiment execution order | `:experiment program` or `:experiment runall` with automatic ordering |
| sys.path manipulation | Required in every experiment.py | Not required — runner handles imports |

---

## Appendix P: Cross-Reference to Prior Papers

| Paper | Section/Concept | How This Paper Extends It |
|---|---|---|
| PRLG-1 §3.4 | Data sources implement two functions | Adds `set_value` as optional third function |
| PRLG-1 §3.5 | Goal evaluation is a waterfall | Experiment mount paths dispatched through the same waterfall |
| PRLG-1 §3.7 | Saturation is fixed-point iteration | Dependency graphs queryable and derivable through saturation |
| PRLG-1 §3.8 | Flow pipeline provides sequential composition | Experiment chains are flow pipelines across files |
| PRLG-1 §3.9 | Builtins are named function dispatch | Experiment functions register into the same dispatch table |
| PRLG-1 §3.10 | Goal analysis separates planning from execution | Experiment mount probing uses the same analysis-phase mount probing |
| PRLG-2 §4 | Accumulated column flow | Experiment inputs and outputs are columns in the accumulated flow |
| PRLG-2 §5 | Bug classes eliminated | All 18 bug classes apply to experiment computations |
| PRLG-2 §6 | Universal data addressing | Experiment paths are part of the universal addressing scheme |
| PRLG-2 §7.4 | Fixed-point derivation | Dependency graphs are derivable through the same mechanism |
| PRLG-3 §3.1 | Parser output is engine input | PLF experiment parser produces the same engine structs |
| PRLG-3 §3.2 | Nothing is privileged | Experiment functions register through the same non-privileged mechanism |
| PRLG-3 §3.5 | Numeric literals exact from parse time | Decimal values in input.json parsed to exact VDR |
| PRLG-3 §3.6 | REPL accumulates state | Experiment mounts and registered functions accumulate in session |
| PRLG-3 §3.7 | Directives are not goals | `:experiment` directives are session management, not query goals |
| PRLG-3 §6 | Import mechanism | Experiment function registration extends the same import mechanism |
| PRLG-3 §10 | File runner | PLF experiment files run through the same file runner |
| VDR-1 | Exact rational arithmetic | All experiment computation in exact VDR |
| VDR-1 | Q335 basis | vdr-math constants at 100-digit precision available as imports |

