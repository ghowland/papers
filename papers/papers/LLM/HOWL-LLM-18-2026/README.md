# The Enterprise Decomposition Cycle

**AI Usage Disclosure:** Only the top metadata, figures, MD to PDF conversion formatting, refs and final copyright sections were edited by the author. All paper content was LLM-generated using Anthropic's Claude Opus 4.6.

---

## Abstract

This paper identifies LLM code generation as the second iteration of a recurring cycle in which a new technology accelerates the mechanical part of software production, management eliminates the mid-level engineers who understood the systems as a cost centre, and the resulting codebases ossify within years — working for what they were built to do, unable to change, constraining every business goal that follows. The first iteration was the enterprise decomposition model of 1995–2010, in which architects drew UML diagrams and offshore teams typed the implementation. That model shipped real software that ran real businesses. The codebases it produced are now the legacy systems that banks, insurers, and government agencies cannot modify, cannot replace, and cannot escape — with nearly half of banking applications still running on Java 8 and 55% of banks citing legacy systems as their primary transformation barrier.

The LLM iteration repeats the cycle with a faster typist and a structural worsening: the mid-level correction layer — the developers who caught diagram errors during implementation and pushed back with execution reality — is not merely eliminated but prevented from forming, because the work that would have trained those engineers is performed by the LLM. Two years of production data confirm the trajectory: 41% of new production code is now AI-generated, unresolved technical debt has grown from hundreds to over 100,000 issues in one year, and 94% of leaders rate AI code quality as high while 82% report production trouble. The paper defines the spec-implementation gap as the theoretical mechanism — zero gap when the programmer writes the code, managed gap under enterprise decomposition, hidden gap under LLM generation — and shows that each widening of the gap increases production speed while decreasing the probability that the output matches the goal, producing codebases that ship faster, ossify sooner, and will be harder to recover than their predecessors because no human ever held the knowledge of how they work.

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
@article{ HOWL-LLM-17-2026,
  title={ The Enterprise Decomposition Cycle },
  author={Howland, Geoffrey},
  journal={Zenodo},
  year={2026},
  doi = {10.5281/zenodo.25673202},
  url = {https://zenodo.org/record/25673202},
  note={Howland Archive: HOWL-LLM-17-2026. Prerequisites: None (foundation paper) }
}
```
---
