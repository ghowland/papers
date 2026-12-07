# Two Filters on Quantum Computation: The Channel Ceiling and the Sub-Quantum Floor

**AI Usage Disclosure:** Only the top metadata, figures, MD to PDF conversion formatting, refs and final copyright sections were edited by the author. All paper content was LLM-generated using Anthropic's Claude Opus 4.6.

---

## Abstract

This paper identifies two independent filters that determine which quantum algorithms can execute on physical hardware and which cannot. Both filters derive from a single geometric fact: qubit states live on the two-sphere S², and the minimum distinguishable rotation on S² is β = π/4, the proven L1/L2 metric conversion factor on circular geometry.

**Filter 1 (Channel Ceiling).** Each qubit can sustain at most 6 simultaneous bilateral entanglement channels. This follows from the Coffman-Kundu-Wootters (CKW) monogamy inequality (total bipartite tangle per qubit ≤ 1) divided by the minimum tangle per channel (sin²(π/8) ≈ 0.146). Any algorithm requiring more than 6 simultaneous entanglement partners per qubit is physically impossible. This eliminates all-to-all algorithms at scale, including Shor's factoring algorithm at every cryptographically relevant key size.

**Filter 2 (Sub-Quantum Floor).** Each entangling gate must deliver at least one quantum of angular displacement on S², which requires a rotation angle θ ≥ π/4. Any gate requesting a smaller rotation produces zero entanglement — the rotation is below the minimum distinguishable displacement on the Bloch sphere, the physical system delivers zero quanta, and the gate produces no correlation between its operands. This eliminates high-precision quantum phase estimation and all algorithms that depend on it.

The two filters share a common geometric quantity: sin²(π/8) ≈ 0.146, the tangle from one β rotation on S². The ceiling uses this quantity as a divisor: floor(1/sin²(π/8)) = 6. The floor uses it as a threshold. The ceiling rests on a proven theorem (CKW) and proven mathematics (β). The floor rests on a physical argument from discrete exchange. Their epistemic status differs: the ceiling is established; the floor is physically motivated but not proven.

Applied to the quantum algorithm catalogue, the two filters classify every algorithm into feasible (passes both filters), infeasible (fails one or both), or boundary (feasible at small scale, infeasible at large scale). The Quantum Fourier Transform (QFT), the core subroutine of Shor's factoring algorithm, fails both filters: it requires all-to-all entanglement (fails the ceiling) and uses exponentially decreasing rotation angles (fails the floor beyond k = 2). At any register size, only 2 of the QFT's N-1 controlled gates per qubit deliver at least one quantum of entanglement. The remaining N-3 gates produce zero entanglement.

Quantum phase estimation — the subroutine behind Shor's algorithm, the Harrow-Hassidim-Lloyd (HHL) algorithm for quantum linear algebra, and quantum counting — is limited to 2 bits of precision by the sub-quantum floor. This is insufficient for any cryptographic, eigenvalue, or linear-algebra application.

The viable quantum computing space is defined by both boundaries simultaneously: ≤ 6 entanglement partners per qubit AND gate rotation angle ≥ π/4 per entangling gate. This space includes variational algorithms with local connectivity and coarse rotations, quantum simulation with nearest-neighbour Hamiltonians, quantum sensing, and quantum key distribution. It excludes every algorithm whose quantum advantage depends on the QFT, phase estimation, or high-precision controlled rotations.

All computation uses VDR (Value, Denominator, Remainder) exact rational arithmetic at Q335 precision (100 digits, 38 orders of magnitude beyond the Planck precision floor). Zero floating-point operations in any computation chain. Five falsification conditions are stated.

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
  title={ Two Filters on Quantum Computation: The Channel Ceiling and the Sub-Quantum Floor },
  author={Howland, Geoffrey},
  journal={Zenodo},
  year={2026},
  doi = {10.5281/zenodo.24920411},
  url = {https://zenodo.org/record/24920411},
  note={Howland Archive: HOWL-0-2026. Prerequisites: None (foundation paper) }
}
```
---
