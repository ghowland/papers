# The Channel Budget: Entanglement Limits from Discrete Quantum Exchange

**AI Usage Disclosure:** Only the top metadata, figures, MD to PDF conversion formatting, refs and final copyright sections were edited by the author. All paper content was LLM-generated using Anthropic's Claude Opus 4.6.

---

## Abstract

This paper derives an upper bound on the number of simultaneous bilateral entanglement channels a single qubit can sustain, using three independent inputs: the CKW monogamy inequality (proven, accepted), the discreteness of quantum exchange (accepted physics), and the geometric minimum rotation cost β = π/4 on the Bloch sphere S² (proven mathematics). The minimum tangle cost per channel is sin²(β/2) ≈ 0.146, giving a hard ceiling of floor(1/0.146) = 6 bilateral channels per qubit. Shor's algorithm for RSA-2048 requires 4,098 mutually entangled qubits, each sustaining 4,097 bilateral channels simultaneously. The gap between the ceiling and the requirement is 683×. VDR exact-arithmetic computation confirms V = 0 (zero physically realisable quanta) for every QFT gate beyond k = 2 at this scale, and the result is independent of qubit platform, temperature, or gate fidelity.

Thirty years of experimental quantum factoring have produced no general-purpose Shor factorisation. The largest number factored without compiling the answer into the circuit is 21, achieved in 2012 with a 2-3 percentage point signal above uniform random from 819,200 runs. This paper identifies the cause: the entanglement ceiling is not an engineering barrier to be overcome by better hardware, but a consequence of the CKW budget, discrete carrier physics, and Bloch sphere geometry. The ceiling equals the resource cost of the smallest error-correcting code (Steane [[7,1,3]]), leaving zero surplus for computation. Five falsification conditions are stated, any one of which would invalidate the result.

---

## Howland Archive Context

This publication is part of the **Howland Archive**, a collection of research spanning information theory, computational architecture, physics, and philosophy. All work unified by axiomatic methodology: derive complex systems from minimal constraint sets with zero free parameters.

### Series Position

**Prerequisites:** [HOWL-MATH-1-2026], [HOWL-MATH-11-2026], [HOWL-MATH-12-2026], [HOWL-MATH-8-2026], [HOWL-PHYS-50-2026], [HOWL-PHYS-52-2026], [HOWL-PHYS-53-2026], [HOWL-PHYS-54-2026], [HOWL-PHYS-58-2026], [HOWL-PHYS-59-2026], [HOWL-PHYS-60-2026]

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
  title={ The Channel Budget: Entanglement Limits from Discrete Quantum Exchange },
  author={Howland, Geoffrey},
  journal={Zenodo},
  year={2026},
  doi = {10.5281/zenodo.24893123},
  url = {https://zenodo.org/record/24893123},
  note={Howland Archive: HOWL-0-2026. Prerequisites: [HOWL-MATH-1-2026], [HOWL-MATH-11-2026], [HOWL-MATH-12-2026], [HOWL-MATH-8-2026], [HOWL-PHYS-50-2026], [HOWL-PHYS-52-2026], [HOWL-PHYS-53-2026], [HOWL-PHYS-54-2026], [HOWL-PHYS-58-2026], [HOWL-PHYS-59-2026], [HOWL-PHYS-60-2026] }
}
```
---
