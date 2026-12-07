
**Registry:** HOWL-PHYS-67-2026

**Series Path:** [@HOWL-MATH-1-2026] → [@HOWL-MATH-11-2026] → [@HOWL-MATH-12-2026] → [@HOWL-PHYS-50-2026] → [@HOWL-PHYS-52-2026] → [@HOWL-PHYS-53-2026] → [@HOWL-PHYS-54-2026] → [@HOWL-PHYS-58-2026] → [@HOWL-PHYS-59-2026] → [@HOWL-PHYS-60-2026] → [@HOWL-PHYS-61-2026] → [@HOWL-PHYS-62-2026] → [@HOWL-PHYS-63-2026] → [@HOWL-PHYS-64-2026] → [@HOWL-PHYS-65-2026] → [@HOWL-PHYS-66-2026] → [@HOWL-PHYS-67-2026]

**Date:** December, 2026

**DOI:** 10.5281/zenodo.zzz

**Domain:** Discrete Substrate Physics / Sub-Standard-Model Theory / Falsification Framework

**AI Usage Disclosure:** Only top metadata, figure captions, references, and copyright sections edited by the author. All paper content was LLM-generated using Anthropic's Claude Opus 4.6.

---

# HOWL-PHYS-67-2026: Observer-Dependent Dimensionality from Gauge Structure

**Subtitle:** Why 3D: the ceiling, the partition, and the colour filter

**Domain:** Discrete Substrate Physics / Dimensional Emergence / Observer Theory

**Abstract (draft):**

The PCTRM takes the observed three-dimensional spatial structure as an input ([@HOWL-PHYS-63-2026], [@HOWL-PHYS-66-2026]). This paper removes that input. The DAG substrate has no intrinsic dimension. It has cells with direction-conditional adjacency: from any cell, one neighbour in each continuous direction on the unit sphere. The perceived spatial dimension is a property of the observer, not the substrate. An observer built from matter carrying gauge index N_max resolves C(D,2) = N_max independent rotation planes, which requires exactly D spatial dimensions. The channel ceiling = 6 from CKW + β = π/4 produces the unique partition 3+2+1 into three distinct positive integers. The largest index N_max = 3 gives C(D,2) = 3, which has the unique solution D = 3. Three-dimensional space is derived from β = π/4, the CKW tangle bound, and the fact that the observer is made of coloured matter. The input count of PCTRM drops from one (3D observed) to zero.

---

## Section 0 — The Problem

[@HOWL-PHYS-63-2026] derives the gauge indices 3, 2, 1 from the DAG parent-child attachment geometry given 3D observed space. The derivation is: 3D volume has C(3,2) = 3 independent 2D surfaces → N(SU3) = 3. The 1D directed edge has 2 orientations → N(SU2) = 2. The 0D crossing point has 1 state → N(U1) = 1.

This derivation takes 3D as given and produces the gauge indices. The question: can the derivation be reversed? Can the gauge indices be derived without 3D, and then 3D derived from the gauge indices?

If yes, 3D is no longer an input. PCTRM has zero observed inputs.

---

## Section 1 — The DAG Has No Intrinsic Dimension

State the structural fact: the DAG is a graph with direction-conditional adjacency. From any cell, there is exactly one neighbour at unit distance in each continuous direction. The set of all directions from a cell forms a unit sphere of directions. The DAG provides this adjacency structure without specifying how many independent axes the direction sphere has. The direction sphere is the full set of continuous directions; it is not pre-partitioned into x, y, z or any other basis.

Dimension is not a substrate property. It is a property of how an observer decomposes the direction sphere into independent axes. Different decompositions (different numbers of independent axes) are all valid descriptions of the same underlying adjacency structure.

Contrast with manifold-based approaches: in a manifold, dimension is intrinsic (defined by the number of coordinates needed to specify a point). In the DAG, there are no coordinates. There are cells and adjacency. The number of "coordinates" depends on the observer's decomposition, not on the substrate.

---

## Section 2 — The Ceiling and the Partition (Dimension-Independent)

The channel ceiling is derived from β = π/4 and the CKW tangle bound without reference to spatial dimension.

The CKW inequality bounds the total tangle (sum of squared concurrences) from one qubit to all others: Σ τ(A, Bᵢ) ≤ 1.

The minimum tangle per channel is sin²(π/8) (the floor, from β = π/4). The ceiling is floor(1/sin²(π/8)) = floor(6.828) = 6.

Neither π/8 nor the CKW bound depends on spatial dimension. π is the ratio of circumference to diameter on the unit sphere of directions, which exists in the direction-conditional adjacency structure regardless of how many independent axes the observer resolves. The CKW bound is a property of bipartite entanglement in quantum information theory, independent of spatial dimension.

The ceiling = 6 is dimension-independent.

The saturation condition requires the gauge index sum to equal the ceiling. The unique partition of 6 into three distinct positive integers is 3+2+1. State the proof of uniqueness: the partitions of 6 into distinct positive integers are {6}, {5,1}, {4,2}, {3,2,1}. Only {3,2,1} has three parts. The requirement for exactly three parts is justified in Section 3.

---

## Section 3 — Why Three Gauge Groups

The DAG hierarchy has three structural relationship types:

1. **Parent-child (downward):** A cell and its parent. Directed, asymmetric. The gravity channel.
2. **Child-parent (upward):** The reverse of parent-child. The hierarchical response.
3. **Sibling-sibling (lateral):** Cells sharing the same parent. Symmetric, undirected relative to the hierarchy.

Each relationship type requires its own gauge group to mediate the interaction. The parent-child relationship is directed and asymmetric: it has two orientations (N = 2, SU(2)). The sibling relationship is lateral and symmetric: it involves the full spatial structure at that hierarchy level. The crossing relationship (the meeting point of parent and child) is a single point: N = 1, U(1).

The partition 3+2+1 maps to these relationships: the largest index (3) goes to the sibling relationship (which involves the most spatial structure), the middle index (2) goes to the parent-child relationship (directed, two orientations), and the smallest index (1) goes to the crossing point.

This gives three gauge groups from three structural relationships, independent of spatial dimension. The DAG hierarchy produces three relationship types by its structure as a directed acyclic graph with parent-child and sibling relations.

---

## Section 4 — Rotation Planes and Spatial Dimension

Define the relationship between independent rotation planes and spatial dimension.

In D spatial dimensions, the number of independent rotation planes is C(D,2) = D(D−1)/2. Each rotation plane is a 2D subspace in which a rotation can occur.

    D = 1: C(1,2) = 0 rotation planes (no rotation in 1D)
    D = 2: C(2,2) = 1 rotation plane
    D = 3: C(3,2) = 3 rotation planes
    D = 4: C(4,2) = 6 rotation planes
    D = 5: C(5,2) = 10 rotation planes

The function C(D,2) is strictly increasing for D ≥ 2 and takes each positive integer value at most once. For any target number of rotation planes R, the equation C(D,2) = R has at most one integer solution D.

For R = 3: C(D,2) = 3 → D(D−1)/2 = 3 → D² − D − 6 = 0 → D = 3 (taking the positive root). Unique solution.

For R = 2: D² − D − 4 = 0 → D = (1+√17)/2 ≈ 2.56. No integer solution.

For R = 6: C(D,2) = 6 → D = 4.

---

## Section 5 — The Colour Filter

A soliton built from matter carrying colour charge (N = 3 gauge index) has three independent colour rotation planes in its internal structure. These three planes define the soliton's spatial resolution: the number of independent directions the soliton can distinguish.

State the argument:

1. The largest gauge index in the partition is N_max = 3 (colour, SU(3)).
2. Colour charge defines N_max = 3 independent rotation planes for any soliton containing colour-carrying constituents.
3. These rotation planes are the soliton's basis for decomposing the DAG's direction sphere into independent axes.
4. The number of independent axes = the number of independent rotation planes = 3.
5. C(D,2) = 3 has the unique solution D = 3.
6. The observer perceives 3D space.

The 3D is not a fact about the DAG. It is a fact about the filter that the observer's gauge content applies to the DAG's direction sphere. The DAG provides adjacency in all directions. The observer's colour structure resolves three independent planes. The observer calls these three spatial dimensions.

---

## Section 6 — Why Not 4D: The Ceiling Lock

Address the question: why cannot an observer resolve 4D?

4D requires C(4,2) = 6 independent rotation planes. The ceiling is 6. If 6 rotation planes were resolved, they would consume the entire tangle budget as geometric structure, leaving zero budget for gauge content. The observer could perceive 4D but could not interact via any gauge force, because all 6 channels are used for spatial resolution. No electromagnetic, strong, or weak interaction. No chemistry, no atoms, no observer.

This is the ceiling lock: 4D is excluded because it saturates the ceiling with geometry, leaving no room for physics. 3D uses 3 rotation planes, leaving 3 channels of budget for gauge content (which are occupied by the gauge groups themselves).

Formally: in D spatial dimensions, the rotation planes consume C(D,2) of the observer's resolution capacity. The gauge channels consume N(SU3) + N(SU2) + N(U1) = 6 of the tangle budget. For the observer to exist and interact:

    C(D,2) must be achievable with the gauge content
    The gauge content cannot exceed the ceiling

In 3D: C(3,2) = 3 = N(SU3). The colour gauge index provides exactly the rotation planes needed. The other gauge groups (SU(2) with N=2, U(1) with N=1) provide hierarchical and crossing structure but do not add independent spatial rotation planes.

In 4D: C(4,2) = 6 = ceiling. All budget consumed. No gauge content possible. No observer.

In 2D: C(2,2) = 1. Only one rotation plane. This is less than N(SU3) = 3. The colour structure cannot be fully expressed. SU(3) confinement cannot operate in 2D (insufficient spatial structure for three independent flux tube orientations). No stable hadrons, no stable matter, no observer.

The only viable dimension is D = 3.

---

## Section 7 — Inside vs Outside: Flatness and Curvature

Inside a soliton, the local geometry is flat. The cells are at unit distance. The adjacency is uniform. The observer at any hierarchy level experiences flat space locally because the internal structure of their soliton is uniform at the cell scale.

Outside the soliton, looking at it, the boundary is curved. The curvature is a property of the boundary between hierarchy levels, not of the interior.

The observer's experience of flat 3D space is the interior of their soliton stack, filtered through N = 3 colour planes. The curvature of spacetime (general relativity) is what the observer measures at the boundary of a gravitational soliton (a massive body) from outside.

The 3D perception is therefore the flat interior experience filtered through the colour gauge structure. The DAG itself has no concept of flat or curved — these are observer-frame properties.

---

## Section 8 — The Neutrino Prediction

Neutrinos carry no colour charge. They interact only via SU(2) (weak, N = 2) and U(1) (hypercharge, N = 1). Their gauge content provides N_max = 2 for spatial resolution.

C(D,2) = 2 has no integer solution: D² − D − 4 = 0 gives D ≈ 2.56.

A pure-weak observer (a hypothetical detector using only neutrino interactions) cannot resolve a consistent integer spatial dimension. The spatial resolution is fractional, between 2D and 3D.

Observable consequence: neutrinos are notoriously difficult to localise spatially. Neutrino detectors have poor spatial resolution compared to electromagnetic or hadronic detectors. The standard explanation is the small cross-section. The PCTRM prediction adds a structural reason: the neutrino's gauge content does not support 3D spatial resolution. The neutrino does not "see" three independent spatial directions. Its interaction resolves a spatial structure between 2D and 3D.

Testable prediction: the spatial localisation precision of neutrino interactions (vertex resolution in neutrino detectors) has a fundamental limit below the electromagnetic resolution limit at the same energy, beyond what cross-section differences account for. This is measurable at DUNE and Hyper-Kamiokande by comparing vertex resolution per interaction to the theoretical limit from cross-section alone.

---

## Section 9 — Photon Spatial Resolution

Photons carry U(1) charge only (N = 1). C(D,2) = 1 gives D² − D − 2 = 0, so D = 2.

A photon resolves 2D. This is consistent with the observed properties of electromagnetic radiation: a photon's polarisation is described by a 2D vector (the polarisation plane transverse to propagation). The photon "sees" two transverse dimensions but not the longitudinal dimension. The longitudinal direction is the propagation direction (v_lat = 1), which is not a spatial dimension the photon resolves — it is the direction the photon moves through. The photon resolves a 2D transverse plane, consistent with C(2,2) = 1 → D = 2.

This connects to the well-known result that electromagnetic fields in 3D have two transverse polarisation states, not three. The photon carries one rotation plane (from N = 1) and resolves two transverse spatial directions.

---

## Section 10 — The Graviton Question

Gravity has no gauge index. It is the hierarchy itself ([@HOWL-PHYS-66-2026] Section 7.8). If a gravitational wave is a propagating disturbance in the hierarchy, its spatial resolution comes from... what?

The graviton (if it exists as a propagating mode) carries no gauge charge. N_max = 0. C(D,2) = 0 gives D = 0 or D = 1.

A gravitational wave does not resolve spatial dimensions in the gauge sense. It distorts the hierarchy. The two polarisation states of gravitational waves (+ and ×) are distortions of the two independent planes that the observer's colour structure resolves. The graviton does not need its own spatial resolution because it propagates through the hierarchy, which is not a spatial structure — it is the structure that spatial observation is built on top of.

This is consistent with the spin-2 nature of gravitational waves: two polarisation states, acting on the observer's resolved spatial planes, not on the graviton's own spatial structure.

---

## Section 11 — The Reversed Derivation

PHYS-63 derives gauge indices from 3D:

    3D → C(3,2) = 3 → N(SU3) = 3
    1D edge → 2 orientations → N(SU2) = 2
    0D point → 1 state → N(U1) = 1

This paper derives 3D from gauge indices:

    CKW + β → ceiling = 6 (dimension-independent)
    Three DAG relationships → three gauge groups (dimension-independent)
    Unique partition: 3+2+1
    N_max = 3
    Observer built from N_max matter → 3 rotation planes
    C(D,2) = 3 → D = 3

The two derivations are consistent. PHYS-63 shows that given 3D, the attachment geometry produces 3,2,1. This paper shows that given the ceiling and the DAG structure, the partition must be 3,2,1 and the observer must perceive 3D. The circle closes. Neither 3D nor the gauge indices need to be input — both are derived from β = π/4 and the DAG structure.

State explicitly: the PHYS-63 derivation remains valid. The attachment geometry argument (3D volume → C(3,2) = 3 surfaces → SU(3)) is correct. This paper provides the prior step: why 3D in the first place. The combined chain is:

    β = π/4 (proven, MATH-11)
    → sin²(π/8) = minimum tangle per channel (from β)
    → ceiling = floor(1/sin²(π/8)) = 6 (from CKW)
    → three DAG relationships → three gauge groups
    → unique partition 3+2+1 (from ceiling = 6, three groups)
    → N_max = 3 (colour)
    → observer resolves C(D,2) = 3 planes → D = 3
    → attachment geometry confirms: C(3,2) = 3, 2 orientations, 1 point
    → gauge indices 3, 2, 1 confirmed from both directions

---

## Section 12 — PCTRM Input Count Update

Before this paper:

    Axioms: 5 (cells, ticks, dir-cond adjacency, remainder, channels)
    Proven constants: 1 (β = π/4)
    Observed inputs: 1 (3D)
    Free parameters: 0

After this paper:

    Axioms: 5
    Proven constants: 1 (β = π/4)
    Observed inputs: 0
    Free parameters: 0

The theory has zero external inputs beyond its own axioms and the proven constant. Everything else — gauge groups, coupling constants, spatial dimension, D/K structure — is derived.

---

## Section 13 — Falsification Criteria

**13.1 — Immediate falsifier.** If a physical measurement demonstrates a fourth independent spatial direction (not a mathematical construction like Kaluza-Klein, but an observable spatial degree of freedom), the colour-filter argument is falsified.

**13.2 — Strong test: neutrino spatial resolution.** If neutrino vertex resolution at DUNE or Hyper-Kamiokande matches the electromagnetic resolution limit at the same energy (after correcting for cross-section), the structural resolution-limit prediction fails. The prediction: neutrino spatial resolution has a fundamental deficit beyond the cross-section penalty.

**13.3 — Strong test: photon polarisation completeness.** The prediction that photons resolve 2D is consistent with two transverse polarisation states. If a third (longitudinal) polarisation is observed for real photons (not virtual), the photon resolution argument fails.

**13.4 — Consistency test.** The reversed derivation must remain consistent with PHYS-63. Any modification to the PHYS-63 attachment geometry that changes the gauge indices must also change the dimensional prediction, and vice versa. The two derivations must stay locked.

---

## Section 14 — Summary

The DAG has no intrinsic dimension. The observed 3D is a consequence of:

1. β = π/4 (proven in [@HOWL-MATH-11-2026]).
2. CKW tangle budget → ceiling = 6 (dimension-independent).
3. Three structural relationships in the DAG → three gauge groups.
4. Unique partition of 6 into three distinct positive integers: 3+2+1.
5. The largest index N_max = 3 provides 3 independent rotation planes to any observer built from colour-carrying matter.
6. C(D,2) = 3 has the unique solution D = 3.
7. The ceiling lock excludes D = 4 (requires 6 rotation planes = entire budget, no gauge content).
8. D = 2 is excluded (insufficient structure for SU(3) confinement).

Three-dimensional space is derived. The input count of PCTRM drops to zero.

---

## References

1. [@HOWL-MATH-11-2026]. Proof of β = π/4. Howland.
2. [@HOWL-PHYS-63-2026]. Gauge Group Derivation from DAG Parent-Child Geometry. Howland.
3. [@HOWL-PHYS-64-2026]. Two Filters on Quantum Computation. Howland.
4. [@HOWL-PHYS-66-2026]. The PCTRM Complete Specification. Howland.
5. Coffman, Kundu, Wootters 2000. Distributed entanglement. Phys. Rev. A 61, 052306.

---

## Appendix A — Dimension Exclusion Table

    D    C(D,2)   Rotation planes   vs N_max=3    vs ceiling=6    Status
    ──────────────────────────────────────────────────────────────────────
    1    0        0                  insufficient   —               Excluded
    2    1        1                  insufficient   —               Excluded: no SU(3)
    3    3        3                  = N_max        3 < 6           VIABLE: gauge fits
    4    6        6                  > N_max        = ceiling       Excluded: no gauge room
    5    10       10                 > N_max        > ceiling       Excluded
    6+   >10      >10               > N_max        > ceiling       Excluded

Only D = 3 is viable.

## Appendix B — Gauge Content Spatial Resolution per Particle Type

    Particle    Gauge content       N_max   C(D,2)=N_max   D        Observation
    ──────────────────────────────────────────────────────────────────────────────
    Quark       SU(3)×SU(2)×U(1)   3       3               3       Confined, inferred
    Electron    SU(2)×U(1)         2       2               ~2.56   Localised via EM
    Neutrino    SU(2)×U(1)         2       2               ~2.56   Poor localisation
    Photon      U(1)               1       1               2       2 polarisations
    Gluon       SU(3)              3       3               3       Confined
    Graviton    None               0       0               0-1     2 polarisations (from observer)
    Atom        All (via quarks)    3       3               3       Full 3D resolution
    Human       All (via quarks)    3       3               3       We observe 3D
    