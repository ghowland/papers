# Extending Prologified Systems

**AI Usage Disclosure:** Only the top metadata, figures, MD to PDF conversion formatting, refs and final copyright sections were edited by the author. All paper content was LLM-generated using Anthropic's Claude Opus 4.6.

---

## Abstract

HOWL-PRLG-1 through PRLG-3 specify a complete system: a reasoning engine built from ten structural decisions, a case for why every codebase benefits from it, and a text interface that makes it accessible to developers. The system as specified is a query tool. It reads data from mounted sources, evaluates constraints, derives relations, and displays results. It does not write data, create new data sources, build computation pipelines, or produce persistent artifacts from interactive sessions.

This paper specifies how to extend a prologified system into a domain-specific platform. The extensions are: mount subclassing for domain-specific data sources, write-back through the mount interface for bidirectional operation, an experiment framework that turns data declarations into computation pipelines with automatic dependency resolution and provenance tracking, PLF as a computation language for creating experiments without Python, and persistent artifact creation from interactive REPL sessions.

The key architectural insight is that input and output data from every experiment are both addressable through the same universal dotted path notation, making both chainable into downstream experiments. Experiment inputs are not consumed — they are published. Experiment outputs are not terminal — they are available. The dependency graph is data, queryable and displayable through the same reasoning engine that processes the experiments themselves.

The reference implementation extends prologify.py with an ExperimentMount, a VdrDataMount backed by the vdr-math dataset of ~630 physical constants, and PLF directives for experiment creation, execution, and management. All extensions follow the non-privileged principle: they use the same dispatch, the same path resolution, and the same PLF syntax as the base system.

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
@article{ HOWL-PRLG-4-2026,
  title={ Extending Prologified Systems },
  author={Howland, Geoffrey},
  journal={Zenodo},
  year={2026},
  doi = {10.5281/zenodo.25325447},
  url = {https://zenodo.org/record/25325447},
  note={Howland Archive: HOWL-PRLG-4-2026. Prerequisites: None (foundation paper) }
}
```
---
