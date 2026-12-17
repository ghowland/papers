# PLF: A Text Interface Specification for Prologified Systems

**AI Usage Disclosure:** Only the top metadata, figures, MD to PDF conversion formatting, refs and final copyright sections were edited by the author. All paper content was LLM-generated using Anthropic's Claude Opus 4.6.

---

## Abstract

HOWL-PRLG-1-2026 specifies ten structural decisions that reproduce Prolog's reasoning capabilities in any host language using structs, arrays, and loops. HOWL-PRLG-2-2026 presents the case for why every codebase benefits from these capabilities. Neither paper addresses how developers interact with the resulting system.

The JSON program format specified in HOWL-PRLG-1-2026 is complete and machine-friendly. It is not suitable for interactive exploration, rapid iteration, or human authoring. Developers working with a prologified system need a text format they can type, read, and edit.

This paper specifies PLF (Prologify Language Format), a text interface for any prologified system. PLF is not a programming language. It is a human-readable serialisation format that maps one-to-one onto the data structures the engine already consumes, combined with a session management layer for interactive use.

The specification is language-independent. It defines seven structural requirements that any PLF implementation must satisfy, a minimum token set and grammar, an operator mechanism where no built-in operation has syntax that a user-registered function cannot also have, and standard components for help, explanation, and function import. Language-specific guidance covers compiled, dynamic, JVM, and functional language families.

The reference implementation adds PLF to prologify.py in approximately 2,500 lines. Any prologified system in any language can follow the same specification to give its developers an interactive reasoning environment in their own syntax.

---

## Howland Archive Context

This publication is part of the **Howland Archive**, a collection of research spanning information theory, computational architecture, physics, and philosophy. All work unified by axiomatic methodology: derive complex systems from minimal constraint sets with zero free parameters.

### Series Position

**Prerequisites:** None (foundation paper)

---

**Methodology Principles:**

1. **Maximum Constraints:** Start with minimal axioms
2. **Necessary Derivation:** All results follow logically from axioms
3. **Extreme Falsifiability:** Clear failure conditions
4. **Working Implementations:** Build it, don't just theorize
5. **Measured Results:** Empirical validation where possible

---

## Repository Contents

```
zenodo_package/
├── manuscript.md              # Main paper
├── README.md                  # This file
└── zenodo.json                # Zenodo metadata
```


---

## Citation
If you use this work in a pedagogical or research context, please cite:

```bibtex
@article{ HOWL-PRLG-3-2026,
  title={ PLF: A Text Interface Specification for Prologified Systems },
  author={Howland, Geoffrey},
  journal={Zenodo},
  year={2026},
  doi = {10.5281/zenodo.25320385},
  url = {https://zenodo.org/record/25320385},
  note={Howland Archive: HOWL-PRLG-3-2026. Prerequisites: None (foundation paper) }
}
```
---
