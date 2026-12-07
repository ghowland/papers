# Channel Budget Model for Semiconductor Doping Classification

**AI Usage Disclosure:** Only the top metadata, figures, MD to PDF conversion formatting, refs and final copyright sections were edited by the author. All paper content was LLM-generated using Anthropic's Claude Opus 4.6.

---

## Abstract

A zero-parameter classification model for semiconductor doping is presented. The model assigns each element a per-electron channel surplus computed from two integers (atomic number, outer electron count) and one constant (β = π/4, the L1/L2 metric conversion factor). The channel ceiling of 6 bilateral channels per electron, derived from the Coffman-Kundu-Wootters tangle bound and β, determines a screening budget per outer-shell electron. Elements with outer electrons ≤ 5 are classified SURPLUS (channels available beyond screening). Elements with outer electrons ≥ 6 are classified THERMAL (screening demand meets or exceeds the ceiling). Donor/acceptor type is determined by electron count difference relative to the host. Depth (shallow vs deep) correlates with the surplus difference between dopant and host. The model was constructed from first principles without reference to experimental doping data, then tested against published results for Si, Ge, GaAs, GaN, SiC, InP, and diamond. All known shallow donors in Si (P, As, Sb, Bi, N) are correctly classified as Δe = +1 SURPLUS donors. All known shallow acceptors (B, Al, Ga, In) are correctly classified as Δe = −1 SURPLUS acceptors. All known deep-level defects from group-VI elements (O, S, Se in Si) are correctly classified as THERMAL. The N→O boundary (outer electrons 5→6) correctly separates shallow donors from deep-level defects in Si. For compound semiconductors, the model requires site-specific classification (cation site vs anion site) rather than average outer electron count. 86 elements across 7 hosts (602 dopant-host pairs) are classified. The model identifies 51 elements never used in standard doping that have non-zero surplus difference relative to Si. All computations use VDR exact rational arithmetic with zero floating-point operations.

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
@article{ HOWL-0-2026,
  title={ Channel Budget Model for Semiconductor Doping Classification },
  author={Howland, Geoffrey},
  journal={Zenodo},
  year={2026},
  doi = {10.5281/zenodo.24932175},
  url = {https://zenodo.org/record/24932175},
  note={Howland Archive: HOWL-0-2026. Prerequisites: None (foundation paper) }
}
```
---
