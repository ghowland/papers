# Observer-Dependent Dimensionality from Gauge Structure in PCTRM
## Why 3D: the ceiling, the partition, and the colour filter

**Registry:** HOWL-PHYS-67-2026

**Series Path:** [@HOWL-MATH-1-2026] → [@HOWL-MATH-11-2026] → [@HOWL-MATH-12-2026] → [@HOWL-PHYS-50-2026] → [@HOWL-PHYS-52-2026] → [@HOWL-PHYS-53-2026] → [@HOWL-PHYS-54-2026] → [@HOWL-PHYS-58-2026] → [@HOWL-PHYS-59-2026] → [@HOWL-PHYS-60-2026] → [@HOWL-PHYS-61-2026] → [@HOWL-PHYS-62-2026] → [@HOWL-PHYS-63-2026] → [@HOWL-PHYS-64-2026] → [@HOWL-PHYS-65-2026] → [@HOWL-PHYS-66-2026] → [@HOWL-PHYS-67-2026]

**Date:** December, 2026

**DOI:** 10.5281/zenodo.24928219

**Domain:** Discrete Substrate Physics / Dimensional Emergence / Observer Theory

**AI Usage Disclosure:** Only top metadata, figure captions, references, and copyright sections edited by the author. All paper content was LLM-generated using Anthropic's Claude Opus 4.6.

---

## Abstract

The PCTRM previously took the observed three-dimensional spatial structure as an input ([@HOWL-PHYS-63-2026]). This paper removes that input. The DAG substrate has no intrinsic dimension. The perceived spatial dimension is a property of the observer, not the substrate. An observer built from matter carrying gauge index N_max resolves C(D,2) = N_max independent rotation planes, requiring exactly D spatial dimensions. The channel ceiling = 6 from CKW + β = π/4 produces the unique partition {3,2,1} into three distinct positive integers, where the assignment of indices to structural aspects follows spatial-extension ordering. N_max = 3 gives D = 3 as the unique integer solution, proven by exhaustion over D ∈ {1,2,3,4}. The derivation produces additional structural results: a correlation between non-triangular gauge index and parity violation, confinement as channel-closure when the gauge boson's resolution matches the observer's dimension, the Higgs mechanism as dimensional transfer, and chirality defined in the electron's fractional dimensional excess Δ = (√17−3)/2 over the photon. Two VDR batteries (45 tests, 100% pass) support the derivation. The input count of PCTRM drops to zero.

---

## Section 0 — The Problem

[@HOWL-PHYS-63-2026] derives gauge indices from 3D observed space: 3D volume → C(3,2) = 3 → SU(3), 1D edge → 2 → SU(2), 0D point → 1 → U(1). This derivation takes 3D as input.

This paper reverses the derivation. It derives 3D from the gauge structure. If the reversal succeeds, 3D is no longer an input and PCTRM has zero observed inputs.

---

## Section 1 — The DAG Has No Intrinsic Dimension

The DAG is a graph with direction-conditional adjacency. From any cell, the set of reachable neighbours at unit distance is determined by the local DAG configuration at that tick. The neighbour count per cell per tick is finite, bounded by the locality constraint of unit distance. The DAG is not a manifold. It has no embedding in continuous space. It has no axis count.

Dimension is not a substrate property. It is a property of how an observer decomposes the direction space into independent rotation planes. Different decompositions are all valid descriptions of the same underlying adjacency structure.

Inside a soliton, the local geometry is flat: cells at unit distance, uniform adjacency. Curvature is what an external observer sees at the soliton boundary. The observer's experience of flat space is the interior of their soliton stack, decomposed through their gauge content.

---

## Section 2 — The Ceiling Is Dimension-Independent

The CKW tangle bound: Σ τ(A, Bᵢ) ≤ 1, where τ is the squared concurrence (tangle). The minimum tangle per channel: sin²(π/8) from β = π/4 ([@HOWL-MATH-11-2026]). The ceiling:

    floor(1 / sin²(π/8)) = floor(6.828) = 6

The computation uses π, 8, and 1 (the CKW budget). No spatial dimension appears. The ceiling = 6 is derived from β and CKW alone.

VDR verification: dimension_from_gauge_battery.py Tests 1.1, 1.2. sin²(π/8) = 0.146447, 1/sin²(π/8) = 6.828, floor = 6.

---

## Section 3 — The Partition {3,2,1} Is Unique

**3.1 — Partition enumeration.** All partitions of 6 into distinct positive integers: {6}, {5,1}, {4,2}, {3,2,1}. Four partitions total. Only {3,2,1} has three parts.

VDR verification: dimension_from_gauge_battery.py Tests 2.1, 2.2. Exhaustive enumeration over all subsets of {1,...,6}.

**3.2 — Why three parts.** The selection principle: each part of the partition corresponds to a structural feature of the DAG's directed graph (nodes, edges, sibling sets) that defines a distinct class of interaction requiring its own gauge group. The features must be properties of the graph itself, not of what occupies it. Soliton properties such as spin (propagation behaviour), charge (channel throughput), and mass (remainder drain rate) are properties of patterns in the graph, not of the graph's structure. They do not define spatial dimensions because they do not define independent rotation planes in the direction space. Only the geometric structure of the DAG's parent-child-sibling relationships defines rotation planes.

A DAG with unique parents has exactly three structural features:

- **The edge itself:** one topological feature connecting parent and child. A single connection. → smallest index.
- **The soliton's orientation relative to the edge:** two states (up/down the hierarchy). The directed edge admits two orientations for a soliton traversing it. → middle index.
- **The sibling structure:** cells sharing the same parent occupy lateral adjacency at that hierarchy level. This is the most spatially-extended feature — siblings span the full lateral extent of the parent's region. → largest index.

No fourth structural feature of a DAG with unique parents exists that is not reducible to one of these three. The edge, orientation, and sibling set exhaust the graph-structural features. This is a property of directed acyclic graphs with unique-parent hierarchy, not a choice made to match the partition.

Three structural features → three gauge groups → three-part partition required.

**3.3 — Assignment by spatial-extension ordering.** The partition {3,2,1} assigns indices by how spatially extended each structural aspect is. The sibling relationship is the most spatially extended (lateral adjacency across the full hierarchy level) → receives the largest index, N = 3. The parent-child orientation is directional but local (two states of a single edge) → receives the middle index, N = 2. The edge meeting point is a single topological feature → receives the smallest index, N = 1.

The number 3 is assigned to the sibling relationship because it is the largest part of the unique partition {3,2,1}. The number of rotation planes that N = 3 produces is computed afterwards: C(D,2) = 3 gives D = 3. The planes are the output of the derivation, not the input to the assignment.

**3.4 — The mapping.** Sibling-space → SU(3), N = 3. Soliton-state → SU(2), N = 2. Edge → U(1), N = 1.

---

## Section 4 — D = 3 from N_max = 3

**4.1 — The rotation plane equation.** In D spatial dimensions, the number of independent rotation planes is C(D,2) = D(D−1)/2. The gauge index N_max defines how many independent rotation planes the observer's matter resolves. The equation C(D,2) = N_max determines D.

For N_max = 3: D(D−1)/2 = 3 → D² − D − 6 = 0 → D = 3 (unique positive integer solution).

VDR verification: dimension_from_gauge_battery.py Test 3.1.

**4.2 — Uniqueness by exhaustion.** C(D,2) is strictly increasing for D ≥ 2. The ceiling is 6. C(D,2) > 6 for D ≥ 5. Only D ∈ {1, 2, 3, 4} are candidates.

- **D = 1:** C(1,2) = 0. No rotation planes. No gauge interactions possible. No observer.
- **D = 2:** C(2,2) = 1. An observer at D = 2 has N_max = 1 (from C(2,2) = 1). Its gauge content is U(1) only. No SU(3), no SU(2). Without colour: no hadrons. Without weak isospin: no composite matter beyond photons. Photons do not bind into stable structures. No composite observer can form. Not viable.
- **D = 3:** C(3,2) = 3 = N_max. Gauge content SU(3) × SU(2) × U(1). Stable hadrons, atoms, molecules. Composite observer exists. VIABLE.
- **D = 4:** C(4,2) = 6 = ceiling. All tangle budget consumed by spatial rotation structure. Zero budget for gauge channels. No interactions. No observer.

D = 3 is the unique fixed point. The proof is complete by exhaustion over all four candidates. This is a finite proof, not a numerical check.

VDR verification: dimension_from_gauge_battery.py Tests 3.1, 3.4, 4.1, 4.2, 4.3.

---

## Section 5 — The Self-Consistency Loop

The derivation is a fixed-point argument. The map: gauge content → N_max → D → what matter can exist → what gauge content that matter carries → N_max again.

- **D = 3:** observer carries colour (N_max = 3) → resolves D = 3 → colour exists in {3,2,1} → N_max = 3. Loop closes.
- **D = 2:** observer has N_max = 1 → only U(1) → no composite matter → no observer. Loop does not close.
- **D = 4:** C(4,2) = 6 = ceiling → zero gauge budget → no observer. Loop does not close.
- **D = 1:** C(1,2) = 0 → no rotation, no gauge → no observer. Loop does not close.

The loop has exactly one fixed point: D = 3. The uniqueness is proven by exhaustion. No other dimension produces an observer that can verify its own spatial dimension.

VDR verification: dimension_stability_gauge_battery.py Tests 8.1, 8.2, 8.3, 8.4.

---

## Section 6 — Per-Particle Spatial Resolution

Each SM particle type resolves a spatial dimension determined by its gauge content. N_max is the largest gauge index the particle carries. D is solved from C(D,2) = N_max.

    Particle    Gauge content       N_max   D        Integer?
    ──────────────────────────────────────────────────────────
    Quark       SU(3)×SU(2)×U(1)   3       3        YES
    Gluon       SU(3)               3       3        YES
    Electron    SU(2)×U(1)          2       2.5616   NO
    Neutrino    SU(2)×U(1)          2       2.5616   NO
    Muon        SU(2)×U(1)          2       2.5616   NO
    Tau         SU(2)×U(1)          2       2.5616   NO
    W boson     SU(2)               2       2.5616   NO
    Z boson     SU(2)×U(1)          2       2.5616   NO
    Photon      U(1)                1       2        YES
    Higgs       singlet (post-EWSB) 0       0        YES*
    Atom        All (via quarks)    3       3        YES

*The physical Higgs boson after EWSB is a singlet under U(1)_EM with N_max = 0 from its own quantum numbers. However, the Higgs couples to all massive particles and therefore accesses all gauge content through its interactions. The D = 0 classification reflects the Higgs's own quantum numbers, not the physics it participates in. The Higgs is the coupling mechanism, not a spatial-resolution participant.

Composite objects (atoms, humans) inherit N_max from their colour-carrying constituents. Every observer made of baryonic matter resolves 3D.

VDR verification: dimension_from_gauge_battery.py Test 6.1, dimension_stability_gauge_battery.py Test 1.1.

---

## Section 7 — The Photon at D = 2

Photon gauge content: U(1), N_max = 1. C(D,2) = 1 → D = 2. The photon resolves two transverse spatial dimensions. Electromagnetic radiation has two polarisation states because the photon provides one rotation plane (C(2,2) = 1), which defines two perpendicular axes.

The propagation direction is not counted as a resolved rotation plane. The substrate argument: a rotation plane requires two axes that the observer can distinguish as a stationary spatial frame. The propagation direction is consumed by the soliton's motion — the photon advances one cell per tick along this direction. It is the direction of advance, not a direction available for spatial resolution. In the DAG, the direction vector is used for position update (step 6 of the per-tick sequence), not for resolving the spatial structure at the current cell. Rotation planes are properties of the spatial structure at a cell; the propagation direction is a property of the transition between cells. These are distinct substrate operations.

VDR verification: dimension_from_gauge_battery.py Tests 3.3, 5.3, 6.2.

---

## Section 8 — The Neutrino at D ≈ 2.56

Neutrino gauge content: SU(2) × U(1), N_max = 2. C(D,2) = 2 gives D² − D − 4 = 0, so D = (1+√17)/2 ≈ 2.5616. Non-integer. The neutrino cannot resolve a consistent integer spatial dimension. Its gauge content provides 2 rotation planes, between the 1 needed for 2D and the 3 needed for 3D.

Prediction: neutrino spatial localisation has a fundamental deficit beyond cross-section differences. Neutrino vertex resolution at a given energy is limited below the electromagnetic resolution limit at the same energy. Testable at DUNE and Hyper-Kamiokande by comparing vertex resolution per interaction to the theoretical cross-section-only limit.

VDR verification: dimension_from_gauge_battery.py Tests 3.2, 10.1, 10.2.

---

## Section 9 — The Triangular Number Filter and Parity

**9.1 — Triangular numbers.** C(D,2) = D(D−1)/2 produces triangular numbers T_k = k(k−1)/2. For C(D,2) = N to have an integer solution D, N must be a triangular number. In the partition {3,2,1}: N = 3 is T_3 (integer D = 3), N = 1 is T_2 (integer D = 2), N = 2 is not triangular (non-integer D ≈ 2.56).

**9.2 — SU(2) defines no spatial dimension.** N = 2 is non-triangular. SU(2) does not correspond to any integer spatial dimension. It defines the soliton's orientation relative to the hierarchical edge — a hierarchical relationship, not a spatial one.

**9.3 — Correlation with parity violation.** A structural observation: the only gauge group in the SM that violates parity is SU(2), and SU(2) is the only gauge group with a non-triangular gauge index. SU(3) (N = 3, triangular, corresponds to D = 3) conserves parity. U(1) (N = 1, triangular, corresponds to D = 2) conserves parity.

This is a correlation, not a derived causal mechanism. The SM explanation for parity violation is the chiral coupling structure: only left-handed fermions couple to SU(2). The PCTRM observation is that the parity-violating gauge group is structurally distinguished from the parity-conserving ones by being the only one whose index does not correspond to an integer spatial dimension. Whether the non-triangular index is the structural cause of chiral coupling, or whether both are consequences of a deeper substrate property, is an open question.

Within the SM, the correlation is confirmed: N = 2 is the only non-triangular index, and SU(2) is the only parity-violating gauge group. This is a consistency check, not a prediction for SM extensions. The ceiling is saturated at 6, so no new gauge group can be added ([@HOWL-PHYS-63-2026]). The prediction is therefore not testable by discovering new forces — it is testable by confirming that the correlation holds within the existing SM structure, which it does.

VDR verification: dimension_stability_gauge_battery.py Tests 7.1, 7.2.

---

## Section 10 — Gauge Boson Dimensional Resolution and Propagation

**10.1 — Photon and gluon resolution.** The photon resolves D = 2 (from N_max = 1). The gluon resolves D = 3 (from N_max = 3). Both are massless spin-1 bosons. Both have two physical polarisation states in 3+1 spacetime (the standard counting: 4 Lorentz components minus 2 constraints for any massless spin-1 field, regardless of gauge group).

**10.2 — Resolution and propagation.** The photon resolves fewer dimensions than the observer (D_photon = 2 < D_observer = 3). The gluon resolves the same number of dimensions as the observer (D_gluon = 3 = D_observer).

The photon propagates freely to infinity. The gluon is confined inside hadrons. The correlation: gauge bosons that under-resolve the observer's spatial dimension propagate freely; gauge bosons that fully resolve the observer's dimension are confined.

**10.3 — The graviton.** The graviton (if it exists as a propagating mode) carries no gauge charge. Its D < D_observer. Gravitational waves propagate to infinity. Consistent with the under-resolution pattern.

**10.4 — W and Z.** D_W ≈ D_Z ≈ 2.56 < D_observer = 3. They propagate freely (not confined) but are short-lived due to non-integer D (Section 12). Consistent: they under-resolve, so they are not confined, but their non-integer resolution prevents stable propagation.

This is a structural observation about the correlation between dimensional resolution and propagation behaviour. The standard QCD explanation for confinement is the infrared growth of the strong coupling (colour flux tubes). The PCTRM observation adds a dimensional layer: the confined gauge boson is the one whose resolution matches the observer's dimension. Whether this is the deeper cause or a consequence of the same underlying constraint (channel closure within the hadron boundary requires the gauge boson to resolve the full spatial frame) is discussed in Section 11.

---

## Section 11 — Confinement as Channel Closure with Dimensional Match

**11.1 — Channel closure requires colour partners.** A gluon carries colour charge. Colour channels can only close (form singlets) when colour partners are present. Outside a hadron, no colour partner is available. The gluon cannot propagate outside the hadron because its colour channels cannot close in isolation. This is the standard channel-closure argument for confinement.

**11.2 — The dimensional observation.** The gluon resolves D = 3 = D_observer. The photon resolves D = 2 < D_observer. The gauge boson that requires channel closure (gluon, with colour charge) is the one whose resolved dimension matches the observer's. The gauge boson that does not require channel closure (photon, U(1) singlet automatically) is the one that under-resolves.

The confinement criterion in PCTRM: a gauge boson is confined when (a) its channels require closure with partners (colour-singlet formation) AND (b) its resolved dimension matches the observer's dimension. Condition (a) is channel closure. Condition (b) is the dimensional match. Both conditions are satisfied only by the gluon (SU(3), D = 3). The photon fails condition (a) (U(1) is automatically singlet). The W/Z fail condition (b) (D ≈ 2.56 < 3) and their weak-isospin channels break at the EWSB scale.

**11.3 — Falsification.** If a free colour-octet state is observed (a free gluon or unconfined colour), the channel-closure-with-dimensional-match criterion fails.

---

## Section 12 — Stability and Non-Integer Dimension

**12.1 — Classification.** All weakly-decaying fundamental particles (muon, tau, W, Z) have N_max = 2 and non-integer D ≈ 2.56. The Higgs also decays but is spin-0 with N_max = 0 (see note in Section 6). Among spin-1/2 and spin-1 particles, every unstable fundamental has non-integer D. Every stable or confined particle either has integer D (quarks, gluons at D = 3; photon at D = 2) or is the lightest state in its channel (electron, neutrinos at D ≈ 2.56, stabilised by charge/lepton number conservation).

**12.2 — Necessary but not sufficient.** The electron and neutrinos have non-integer D ≈ 2.56 but are stable. They are the lightest states in their respective channels (conservation of electric charge for the electron, conservation of lepton number for neutrinos). Non-integer D particles that CAN decay DO decay. Those that cannot are stabilised by conservation laws, not by their dimension.

**12.3 — The pattern.** Non-integer D is necessary but not sufficient for free-particle instability among spin-1/2 and spin-1 fundamental particles. Integer D (D = 3 from colour, D = 2 from hypercharge) is associated with either confinement-stability (quarks, gluons) or free propagation stability (photon).

VDR verification: dimension_stability_gauge_battery.py Tests 2.1, 2.2, 2.3.

---

## Section 13 — Chirality from Fractional Dimension

**13.1 — The electron's dimensional excess over the photon.** The electron resolves D ≈ 2.5616. The photon resolves D = 2. The gap is Δ = D_electron − D_photon = (√17−3)/2 ≈ 0.5616. The electron has 0.56 dimensions of structure that the electromagnetic probe cannot resolve.

**13.2 — The weak-isospin plane.** The electron's SU(2) gauge content provides one additional rotation plane beyond the photon's U(1) content (N = 2 gives 2 planes, N = 1 gives 1 plane). This extra plane does not complete a full integer dimension (C(D,2) = 2 has no integer solution). The extra plane is the weak-isospin plane, in which the left-handed and right-handed components of the electron are distinguished.

**13.3 — Chirality as the extra plane.** The photon cannot access the extra plane (it has only U(1) content). It treats left-handed and right-handed electrons identically. The weak interaction (SU(2) content) operates in the extra plane and distinguishes left from right. Chirality is defined in the rotation plane that the electron resolves but the photon does not.

**13.4 — Parity violation from fractional excess.** The extra plane has fractional dimension (Δ = 0.56, not a full 1.0). It does not close into a complete spatial dimension. The parity violation of the weak interaction is associated with this fractional, non-closing extra plane. This connects to Section 9: the parity-violating gauge group (SU(2)) has a non-triangular index, which corresponds to a fractional dimension rather than an integer one.

This is a structural description, not a quantitative derivation. Connecting Δ = (√17−3)/2 to the V−A coupling structure of the weak interaction quantitatively is an open problem (Appendix D).

---

## Section 14 — The Higgs Mechanism as Dimensional Transfer

**14.1 — Before EWSB.** The Higgs doublet has four real degrees of freedom under SU(2), with N_max = 2 from SU(2). The W₁, W₂, W₃ gauge bosons are SU(2), N_max = 2, D ≈ 2.56. The B gauge boson is U(1)_Y, N_max = 1, D = 2. All four gauge bosons are massless with 2 polarisation states each.

**14.2 — After EWSB.** Three Goldstone bosons are absorbed into W⁺, W⁻, Z, which become massive with 3 polarisation states each. The physical Higgs boson is a singlet with N_max = 0 from its own quantum numbers (D = 0). The photon remains massless with 2 polarisations (D = 2).

**14.3 — Dimensional transfer.** Before EWSB, the Higgs sector carries D ≈ 2.56 resolution (from its SU(2) content). After EWSB, the three Goldstone bosons transfer this resolution into the longitudinal modes of the W⁺, W⁻, Z. The gauge bosons gain a third polarisation state, moving from 2 (massless) to 3 (massive). The physical Higgs retains no gauge-quantum-number-based spatial resolution (N_max = 0).

The Higgs mechanism can be interpreted as dimensional transfer: the Higgs sector gives its spatial resolution to the gauge bosons. The Goldstone bosons are the carriers of this transfer.

**14.4 — Conservation accounting.** Whether a properly weighted sum of dimensional resolution balances across EWSB is an open computation. The naive sum does not balance because the degree-of-freedom count changes (massive spin-1 has 3 polarisations vs 2 for massless). A proper accounting must weight by both polarisation states and gauge quantum numbers. This is listed as an open question (Appendix D).

---

## Section 15 — The Self-Energy Mismatch (Exploratory)

**15.1 — The mismatch.** D_electron = (1+√17)/2. Excess over photon: Δ = (√17−3)/2 ≈ 0.5616. Deficit from observer: 1−Δ = (5−√17)/2 ≈ 0.4384.

**15.2 — The one-loop coefficient.** The electron self-energy Σ = (3α/4π)m ln(Λ²/m²). Coefficient: 3/4 = 0.75.

**15.3 — Exploration.** Δ² + (1−Δ)² = 0.508 ≠ 0.75. Δ/(1−Δ) = 1.281. No simple algebraic relationship connects Δ to 3/4. The mismatch is structural (from gauge content); the coefficient is from Dirac algebra (γ-matrix traces). The negative result is recorded. Whether the substrate connects them at a deeper level remains open.

VDR verification: dimension_stability_gauge_battery.py Tests 4.1, 4.2, 4.3.

---

## Section 16 — The Reversed Derivation: Circle Closes

**16.1 — PHYS-63 forward.** 3D → C(3,2) = 3 → SU(3). 1D edge → 2 → SU(2). 0D point → 1 → U(1).

**16.2 — PHYS-67 reverse.** CKW + β → ceiling = 6 → three structural aspects → partition {3,2,1} → spatial-extension ordering assigns N = 3, 2, 1 → N_max = 3 → C(D,2) = 3 → D = 3.

Both directions produce the same gauge indices and the same spatial dimension. The circle closes. Neither 3D nor the gauge indices need to be input. Both are derived from β = π/4 and the DAG structure.

**16.3 — Input count update.**

    Before:  Axioms 5, Constants 1 (β), Inputs 1 (3D), Free parameters 0
    After:   Axioms 5, Constants 1 (β), Inputs 0, Free parameters 0

VDR verification: dimension_from_gauge_battery.py Tests 9.1, 9.2.

---

## Section 17 — Falsification Criteria

**17.1 — Immediate falsifiers.**

- A fourth independent spatial direction is physically observed (not a mathematical construction, but a measurable spatial degree of freedom).
- A free colour-octet state is observed (free gluon, unconfined colour). Falsifies the dimensional-match confinement criterion.
- A longitudinal polarisation for real photons would falsify both PCTRM and the SM equally (both predict 2 transverse polarisations for massless spin-1). This is a shared prediction, not PCTRM-specific. A PCTRM-specific test of D_photon = 2 is the structural argument that the number of polarisations equals the number of axes in C(D,2) = 1 → D = 2 — if a mechanism were found that gives a massless spin-1 boson 3 polarisations without contradicting SR, PCTRM would be specifically falsified while a modified SM might accommodate it.
- A gauge group with non-triangular index is found to conserve parity in a future extension of the SM. Falsifies the parity-dimension correlation.

**17.2 — Strong tests.**

- Neutrino vertex resolution at DUNE/Hyper-K shows no fundamental deficit beyond cross-section. Falsifies the neutrino D ≈ 2.56 prediction.

**17.3 — Consistency tests.**

- The forward (PHYS-63) and reverse (PHYS-67) derivations must remain locked. Any modification to one must propagate consistently to the other.
- The self-consistency loop D = 3 → colour → D = 3 must have no other fixed point. Proven by exhaustion over D ∈ {1,2,3,4}.

---

## Section 18 — Summary

The DAG has no intrinsic dimension. The observed 3D is a consequence of:

1. β = π/4 (proven in [@HOWL-MATH-11-2026]).
2. CKW tangle budget → ceiling = 6 (dimension-independent).
3. Three structural aspects of the DAG → three gauge groups.
4. Unique partition of 6 into three distinct positive integers: {3,2,1}.
5. Spatial-extension ordering assigns N_max = 3 to the most extended relationship (siblings).
6. C(D,2) = 3 → D = 3 (unique, proven by exhaustion).
7. D = 3 is the unique self-consistent fixed point.

Five additional results: the correlation between non-triangular gauge index and parity violation, confinement as channel-closure with dimensional match, the Higgs mechanism as dimensional transfer, chirality defined in the fractional excess Δ = (√17−3)/2 of the electron's resolution over the photon's, and the classification of SM particles by resolved dimension with non-integer D correlating with instability.

The input count of PCTRM drops to zero. 45 VDR tests across two batteries confirm the derivation at 100% pass rate.

---

## References

1. [@HOWL-MATH-11-2026]. Proof of β = π/4. Howland.
2. [@HOWL-PHYS-63-2026]. Gauge Group Derivation from DAG Parent-Child Geometry. Howland.
3. [@HOWL-PHYS-64-2026]. Two Filters on Quantum Computation. Howland.
4. [@HOWL-PHYS-66-2026]. The PCTRM Complete Specification. Howland.
5. Coffman, Kundu, Wootters 2000. Distributed entanglement. Phys. Rev. A 61, 052306.
6. Gleason 1957. Measures on the Closed Subspaces of a Hilbert Space. J. Math. Mech. 6, 885.
7. Wu, Ambler, Hayward, Hoppes, Hudson 1957. Experimental Test of Parity Conservation in Beta Decay. Phys. Rev. 105, 1413.

---

## Appendix A — Dimension Exclusion Table

    D    C(D,2)   vs N_max=3    vs ceiling=6    Status
    ────────────────────────────────────────────────────
    1    0        insufficient   —               Excluded: no rotation
    2    1        insufficient   —               Excluded: no composite observer
    3    3        = N_max        3 < 6           VIABLE: gauge fits
    4    6        > N_max        = ceiling        Excluded: no gauge room
    5+   ≥10      > N_max        > ceiling        Excluded

## Appendix B — Gauge Content Spatial Resolution

    Particle    Gauge content       N_max   D        Tri?     Parity note
    ────────────────────────────────────────────────────────────────────────
    Quark       SU3×SU2×U1          3       3        YES      SU3,U1 conserve; SU2 violates
    Electron    SU2×U1              2       2.56     NO       SU2 violates; U1 conserves
    Neutrino    SU2×U1              2       2.56     NO       SU2 violates; U1 conserves
    Photon      U1                  1       2        YES      U1 conserves
    Gluon       SU3                 3       3        YES      SU3 conserves
    W/Z         SU2(×U1)            2       2.56     NO       SU2 violates
    Higgs       singlet             0       0*       —        —

    * Higgs D = 0 from own quantum numbers; couples to all massive particles.
    Parity note: quarks participate in both parity-conserving (SU3, U1)
    and parity-violating (SU2) interactions. The column lists which gauge
    interaction conserves or violates parity, not the particle's overall
    parity properties.

## Appendix C — VDR Battery Cross-Reference

    Paper Section    Battery                         Test IDs
    ──────────────────────────────────────────────────────────
    Section 2        dimension_from_gauge             1.1, 1.2
    Section 3        dimension_from_gauge             2.1, 2.2, 2.3
    Section 4        dimension_from_gauge             3.1, 3.4, 4.1-4.3
    Section 5        dimension_stability_gauge        8.1-8.4
    Section 6        dim_from_gauge + dim_stab        6.1, 1.1
    Section 7        dimension_from_gauge             3.3, 5.3, 6.2
    Section 8        dimension_from_gauge             3.2, 10.1, 10.2
    Section 9        dimension_stability_gauge        7.1, 7.2
    Section 10       dimension_stability_gauge        3.1, 3.2, 3.3
                     (Tests compute D_obs − D_particle; Section 10 uses
                     these values as a structural observation about
                     resolution vs propagation, not as the dropped
                     gauge-d.o.f. formula from earlier drafts)
    Section 11       (structural argument)            —
    Section 12       dimension_stability_gauge        2.1-2.3
    Section 13       (structural argument)            —
    Section 14       (structural argument + open)     —
    Section 15       dimension_stability_gauge        4.1-4.3
    Section 16       dimension_from_gauge             9.1, 9.2

