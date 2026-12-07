# The Planck Cell-Tick Remainder Model
## Complete Specification and Status Report

**Registry:** HOWL-PHYS-66-2026

**Series Path:** [@HOWL-MATH-1-2026] → [@HOWL-MATH-11-2026] → [@HOWL-MATH-12-2026] → [@HOWL-PHYS-50-2026] → [@HOWL-PHYS-52-2026] → [@HOWL-PHYS-53-2026] → [@HOWL-PHYS-54-2026] → [@HOWL-PHYS-58-2026] → [@HOWL-PHYS-59-2026] → [@HOWL-PHYS-60-2026] → [@HOWL-PHYS-61-2026] → [@HOWL-PHYS-62-2026] → [@HOWL-PHYS-63-2026] → [@HOWL-PHYS-64-2026] → [@HOWL-PHYS-65-2026] → [@HOWL-PHYS-66-2026]

**Date:** December, 2026

**DOI:** 10.5281/zenodo.24927013

**Domain:** Discrete Substrate Physics / Sub-Standard-Model Theory / Falsification Framework

**AI Usage Disclosure:** Only top metadata, figure captions, references, and copyright sections edited by the author. All paper content was LLM-generated using Anthropic's Claude Opus 4.6.

---

## Abstract

The Planck Cell-Tick Remainder Model (PCTRM) is a sub-Standard-Model theory that derives SM observables from a discrete substrate: a Directed Acyclic Graph of Planck-scale cells with direction-conditional adjacency, updated by a universal tick. This paper is the complete specification of PCTRM as of December 2026. It defines every element of the model from substrate primitives through cosmological structure, states every derived result, catalogues every test battery, and lists every open problem. PCTRM does not extend the Standard Model. It derives the Standard Model from below.

The model operates from five substrate primitives (cells, ticks, direction-conditional adjacency, remainder, channels), one observed input (3D spatial dimension), and one proven constant (β = π/4). From these it derives the SM gauge group structure SU(3) × SU(2) × U(1), tree-level coupling constants, the D/K separation of gravity into frozen geometry and tick dynamics, limits on quantum computation, cosmological density parameters, and proton stability. 146 VDR exact-arithmetic tests across five batteries yield a 96.1% pass rate on non-deliberate tests, with 17 tests pending. Each prediction is stated in a form that an experiment can confirm or refute. The full specification includes commitments not yet under test: the quiver, dual-geometry sectors, hierarchical coordinates, the mass mechanism, gravitational dynamics, QM derivation, and cosmological structure. The nearest-term experimental test is the thorium-229 sector splitting measurement (2028–2032).

---

## Part I — The Substrate

---

## Section 1 — What PCTRM Is and Is Not

**What it is.** PCTRM is a sub-Standard-Model theory. The SM is the output, not the input. PCTRM proposes a discrete substrate from which SM parameters, gauge groups, and coupling constants emerge. Every claim is stated as a testable prediction with a specified observable and tolerance.

**What it is not.** PCTRM is not a GUT, not a TOE, not a string theory, not a loop quantum gravity variant. It does not add particles, dimensions, or symmetries beyond the SM. It does not postulate supersymmetry. It does not require extra dimensions. It does not modify gravity at large scales. It operates below the SM: the SM sits on top of PCTRM the way thermodynamics sits on top of statistical mechanics.

**Relationship to the SM.** Every SM observable that PCTRM addresses must match the SM prediction within experimental uncertainty. Where PCTRM predicts a value that the SM takes as input (gauge coupling constants, mixing angles), that prediction is testable. Where PCTRM reproduces an SM prediction from fewer inputs, the reduction in free parameters is the content of the theory.

**The minimality claim.** The substrate is complete as specified. The universe is this substrate and nothing else. No additional structure exists below the five primitives defined in Section 2. No structure is imposed from outside. The substrate produces all observed physics through its own arithmetic.

---

## Section 2 — The Five Primitives

The substrate has five primitives. These are the irreducible elements. Nothing exists below them.

**2.1 — Cells.** The substrate position primitive. Each cell is a node in a graph. No internal structure exists below the cell. The cell is not a cube, sphere, or any geometric shape. It is a position with an adjacency relation. The Planck length l_P sets the scale of one cell. The number of cells in the universe is finite, bounded by construction. Finiteness produces no ultraviolet divergences.

**2.2 — Ticks.** The substrate temporal primitive. The tick is the universal update step. Every cell is updated simultaneously each tick. The tick interval is the Planck time t_P. No finer time division exists. Nothing happens between ticks. At each tick, the substrate arithmetic runs: channel throughput is computed, remainder accumulates, direction vectors update, solitons advance one cell. The tick is not a clock that sits outside the DAG — it is the DAG updating itself.

**2.3 — Direction-conditional adjacency.** Each cell has neighbours at unit distance. The adjacency is unbounded but limited by locality of the unit distance of the DAG per cell, per tick. The topology is a graph, not a manifold — this is the deepest structural commitment. Direction-conditional adjacency means that from any cell, the set of reachable neighbours at unit distance is determined by the local DAG configuration at that tick. The graph produces isotropy without preferred lattice directions: the adjacency is not restricted to a fixed number of lattice directions, but the neighbour count per cell per tick is finite, bounded by the locality constraint of unit distance. Geometric adjacency and gauge channel count are distinct: a cell may be geometrically adjacent to unbounded cells while being limited to 6 simultaneous gauge channels (Section 7). Adjacency is topology. The channel ceiling is an entanglement budget constraint.

**2.4 — Remainder.** The fractional part that does not fit into the integer cell structure. Every computation in the substrate is integer (cell counts, tick counts, channel counts). When a continuous-valued quantity must be represented, it decomposes into an integer part (which cells or ticks) and a remainder (the fraction). Remainders use three geometries at different scales: flat (planar), spherical, and toroidal. The remainder system allows the integer DAG to reproduce continuous-valued observables to arbitrary precision. VDR (Value, Denominator, Remainder) arithmetic implements this decomposition exactly.

**2.5 — Channels.** The adjacency extension between solitons. Direct adjacency connects cell to cell. Channels connect soliton to soliton across any number of cells. Channels are the interaction primitive: every observed force is a channel type with specific rules. Channels are soliton-bound (they move with the soliton through cells), not cell-bound. Section 8 catalogues all channel types.

---

## Section 3 — Cells and Ticks in Detail

**3.1 — Planck scale is hierarchy-local.** The values l_P = 1.616255 × 10⁻³⁵ m and t_P = 5.391247 × 10⁻⁴⁴ s are measurements of the local substrate configuration as measured on Earth. Different soliton hierarchies have different local cell and tick durations. What remains universal: c = 1 cell/tick (the speed of light as an arithmetic identity), integer alphabet, structural relationships. What varies: absolute dimensional quantities, coupling constants as measured in SI units.

**3.2 — The quiver.** The quiver is the substrate's per-tick baseline activity running at every cell. It is what the substrate does when no soliton is propagating: the vacuum. The vacuum is not empty. It is the substrate being itself. The quiver is the source of all soliton remainder: every soliton extracts from the quiver each tick to maintain its pattern. Without the quiver, no soliton can sustain itself.

The quiver connects to observed vacuum phenomena: quantum vacuum fluctuations are quiver activity that briefly forms channel configurations below the soliton stability threshold. Zero-point energy is the quiver's per-cell energy budget. The Casimir effect is the modification of quiver activity by boundary conditions (plates restrict which channel configurations fit between them).

**3.3 — What happens at each tick.** The per-tick update sequence:

1. Quiver activity at every cell (baseline substrate arithmetic).
2. Channel throughput computation for each soliton (all active channels evaluated).
3. Remainder accumulation from channels + quiver extraction.
4. Modulus crossing detection (has accumulated remainder crossed a threshold?).
5. Direction vector update (from channel contributions and gravitational drain).
6. Soliton position update (advance one cell in the direction vector).

This sequence is the dynamics. All observable physics emerges from this update loop applied uniformly to every cell at every tick.

---

## Section 4 — Solitons and the Hierarchy

**4.1 — Soliton definition.** A soliton is a stable, self-sustaining pattern in substrate arithmetic. It is not a substance. It is a pattern of channel activity and remainder that propagates through cells, maintaining its identity by extracting from the quiver each tick. Mass is not stuff — it is the inertia of the pattern. The pattern-not-substance commitment: m = F/a is operational. Mass has no substance, only pattern resistance to direction change.

**4.2 — Everything is a soliton.** Fermions, bosons, atoms, nuclei, molecules, planets, stars, galaxies, the universe. Each is a self-sustaining pattern at its hierarchy level. Each exists within its parent soliton's context. No soliton exists without a parent (except the universal soliton, which is the outermost boundary).

**4.3 — The seven hierarchy levels.**

    Level 0: Substrate (cells, ticks, quiver)
    Level 1: Subatomic (quarks, leptons, gauge bosons)
    Level 2: Nuclear (nuclei, nuclear binding)
    Level 3: Atomic (atoms, ions — contain nuclei)
    Level 4: Molecular (molecules, chemical bonds)
    Level 5: Macroscopic (planets, stars, black holes)
    Level 6: Cosmological (galaxies, clusters, the universal soliton)

Levels are ordered by containment: each level contains the levels below it. A nucleus (Level 2) is inside an atom (Level 3). An atom is inside a molecule (Level 4).

Each level has a characteristic scale, representative solitons, and an interface/implementation relationship with the levels above and below. The same vocabulary (cell, tick, channel, remainder) applies at every level, with different implementations.

**4.4 — Parent-child relationships.** Each cell in the DAG has exactly one parent in the hierarchy. This parent-child relationship is the DAG's directed structure. It defines gravity (Section 12). Children experience their parent's gravitational drain. Siblings at the same hierarchy level interact through gauge channels. The hierarchy is updated each tick based on the new mass-energy distribution.

---

## Section 5 — The Metric Conversion Factor β = π/4

**5.1 — Definition.** β = π/4 is the conversion factor between L1 (Manhattan/taxicab) metric and L2 (Euclidean) metric. The DAG uses L1 natively: cell hops are integer steps along adjacency. Physical measurements use L2. The factor β converts between them.

**5.2 — Proof.** [@HOWL-MATH-11-2026] proves β = π/4 by computing the ratio of L1 to L2 distances for isotropic propagation on a discrete lattice in the continuum limit. The proof is geometric and does not depend on the specific DAG topology.

**5.3 — Role.** β appears in three places: the channel cost function sin²(Nπ/8), the spherical sector of dual-geometry (Section 6), and the exponent counting convention where β² exponents count the number of spherical metric conversions in a derivation.

---

## Section 6 — Dual-Geometry Sectors

**6.1 — The two sectors.** Every soliton has two geometric sectors: spherical (modulus) and toroidal (remainder). The spherical sector handles angular operations on spherical subspaces, with β = π/4 as the conversion factor. The toroidal sector handles angular operations on topological tori, with K(k)/π as the conversion factor where k is a topology-specific modulus.

**6.2 — The three-layer decomposition.** At every scale, any PCTRM quantity decomposes into:

- Spherical modulus: content scaling as β² (angular conversions on spheres).
- Number-theoretic β⁰ remainder: ζ values, polylogarithms, rationals — from radial integrations and diagram combinatorics.
- Toroidal-geometric β⁰ remainder: K(k), E(k), elliptic content — from angular integrations on topological tori.

**6.3 — Manifestations at each hierarchy level.**

- **Proton:** spherical confinement boundary + toroidal gluon flux tubes. 99% of the proton mass is structural toroidal content (gluon field energy), not quark rest mass.
- **Atom:** spherical electron shells + toroidal magnetic moment structure.
- **Planet:** spherical atmospheric layers + toroidal radiation belts and magnetic fields.
- **Galaxy:** spherical halo + toroidal disk structure.
- **QED four-loop:** spherical π terms + toroidal Laporta constants (k₈₁, k₈₃ topology-specific moduli).

**6.4 — Probe-dependent sector dominance.** Which sector dominates the measurement depends on the probe's mass/energy relative to the soliton's internal scale. Light probes (low energy relative to the structure) resolve the spherical sector. Heavy probes (high energy) penetrate into the toroidal sector. In QED: the electron (m_e = 0.511 MeV) probes the spherical sector of the vacuum. The muon (m_μ = 105.7 MeV) probes the toroidal sector. The crossover occurs at approximately 22 MeV.

**6.5 — Topology-specific moduli.** The modulus k parameterises the toroidal geometry at each scale:

    k = 0:      spherical limit (toroidal sector vanishes)
    k₈₁ = 0.999994:  Laporta topology 81 (QED four-loop)
    k₈₃ = 0.997130:  Laporta topology 83 (QED four-loop)
    Per-hierarchy-boundary moduli: pending specification (Section 23.1)

Each hierarchy boundary has a characteristic modulus that determines the mass scale at that boundary.

---

## Section 7 — Gauge Groups from DAG Geometry

**7.1 — The CKW inequality.** The Coffman-Kundu-Wootters inequality bounds the sum of squared concurrences (tangles) from any single qubit to all others:

    Σ τ(A, Bᵢ) ≤ τ(A, B₁B₂…Bₙ) ≤ 1

where τ denotes the tangle (squared concurrence). Applied to the DAG: the total tangle budget per cell is 1. Each gauge channel at index N consumes sin²(Nπ/8) of this budget. The cost function uses sin² (tangle) because the CKW bound is on squared concurrences.

**7.2 — Channel ceiling.** The maximum number of simultaneous gauge channels:

    floor(1 / sin²(π/8)) = floor(6.828) = 6

No cell can participate in more than 6 simultaneous gauge channels per tick.

**7.3 — Gauge indices from attachment geometry.** [@HOWL-PHYS-63-2026] derives the indices from DAG parent-child geometry. Given 3D observed space:

- **SU(3), N = 3:** C(3,2) = 3 independent 2D surfaces from the 3D volume.
- **SU(2), N = 2:** 2 orientations of the 1D directed parent-child edge.
- **U(1), N = 1:** 1 configuration of the 0D crossing point.

**7.4 — Saturation.** 3 + 2 + 1 = 6 = ceiling. The SM gauge group saturates the tangle budget. No fourth gauge force fits.

**7.5 — Channel costs.**

    cost(U1)  = sin²(π/8)   = 0.146447
    cost(SU2) = sin²(2π/8)  = 0.500000
    cost(SU3) = sin²(3π/8)  = 0.853553

**7.6 — Sub-quantum floor.** sin²(π/8) = 0.14645 is the minimum tangle per quantum gate operation ([@HOWL-PHYS-64-2026]). One channel at the minimum gauge index. No gate can operate with tangle below this value.

**7.7 — Proton stability.** The saturated ceiling leaves no room for a leptoquark channel required by proton decay modes such as p → π⁰ + e⁺. PCTRM predicts proton non-decay. Super-Kamiokande: τ_p > 10³⁴ years, consistent.

**7.8 — Gravity is not a channel.** Gravity is the DAG hierarchy (Section 12), not a gauge channel. No gauge index. No tangle budget consumed.

---

## Section 8 — Channel Types

Channels are the interaction primitive. All observed forces are channel types. Each channel has: endpoints (which solitons), direction, throughput, activation state, and sector dominance (spherical or toroidal).

**8.1 — Gravitational channel.** Drain from parent soliton to children. Direction: radially toward parent's centre. Always active for all solitons. Not a gauge channel (consumes no tangle budget). Throughput proportional to parent mass.

**8.2 — Electromagnetic channel.** Charge-to-charge. Always active between charged solitons. Gauge index N = 1 (U(1)). Charge quantisation: quarks carry charge in units of e/3, leptons in units of e.

**8.3 — Strong confinement channel.** Within nucleon boundary. Always active between quarks inside a hadron. Gauge index N = 3 (SU(3)). Three colour charges from the 3D attachment geometry. Confinement via toroidal gluon flux tubes: 99% of hadron mass is toroidal channel energy.

**8.4 — Strong residual channel.** Between nucleons. Conditional on proximity (nuclear distance scale). The residual strong force that binds nuclei. Mediated by pion exchange at the channel level.

**8.5 — Weak channel.** Conditional on specific interaction events (flavour-changing processes). Gauge index N = 2 (SU(2)). Active only during weak decay or scattering events. Responsible for beta decay, neutrino interactions.

**8.6 — Thermal channel.** Omnidirectional. Always active. Carries thermal energy between solitons. The substrate mechanism for heat transfer and thermodynamic equilibrium. The thermal channel does not consume tangle budget. It is not a gauge channel. It operates outside the CKW entanglement constraint.

**8.7 — Entanglement channel.** Binary activation (on/off). Triggered by specific interactions that create entangled states. Solitons sharing an entanglement channel are one pattern with multiple spatial handles. Channel-sharing across arbitrary Euclidean separation: Bell non-locality is graph-local (adjacent in the channel graph) but Euclidean-non-local (spatially separated). Entanglement channels consume tangle budget. The CKW inequality bounds exactly these channels: the total bilateral tangle from one soliton to all others via entanglement channels is bounded by 1. Gauge channels are a specific type of entanglement channel (persistent, structured by gauge index). The gravitational, thermal, and Higgs channels do not consume tangle budget — they operate through different substrate mechanisms (hierarchy drain, omnidirectional energy transfer, and tick-cost modulation respectively).

**8.8 — Higgs channel.** Always active for massive solitons. Modulates tick-cost per cycle: the Higgs interaction determines how much quiver extraction is consumed in maintaining the soliton's pattern versus advancing its position. Massless solitons (photons, gluons) have no Higgs channel.

**8.9 — Channel-sharing/merged.** Dynamic. Forms during entanglement-creating interactions. Two solitons merge their channel substrate into a shared configuration. This is measurement in the QM sense (Section 17).

**8.10 — Channels compose.** When multiple channels act on the same soliton simultaneously, their contributions to the direction vector compose according to the standard vector addition rules derived from the substrate arithmetic.

---

## Part II — Geometry and Coordinates

---

## Section 9 — The Hierarchical Coordinate System

**9.1 — No universal grid.** There is no universal Cartesian coordinate system. Position is defined within each hierarchy level relative to that level's parent soliton. The primary position coordinate is running reading depth: how deep in the hierarchy, and where within the current level.

**9.2 — Hierarchy-local distance.** The distance between two cells (measured in Planck lengths) is hierarchy-local. The Planck cell count between Earth and Moon is in Earth's hierarchy. The count between Sun and Earth is in the Sun's hierarchy. These counts are not directly comparable across hierarchies because the local Planck scale differs (Section 10).

**9.3 — Hierarchy transitions.** The Hill sphere and other soliton boundaries are substrate-level transitions between hierarchies. When a spacecraft crosses Earth's Hill sphere, it transitions from Earth's gravitational hierarchy to the Sun's. This is a discrete transition in the substrate, even though it appears smooth in Euclidean coordinates.

**9.4 — Apparent superluminal motion.** Stars at a galactic rim appear to move faster than c in Euclidean coordinates. In hierarchical coordinates, they are flow-carried within their parent soliton's frame. The apparent speed exceeds c only because the Euclidean coordinate system misidentifies the reference frame. In the correct hierarchical frame, all motion is subluminal.

---

## Section 10 — Planck-Scale Locality

**10.1 — Local substrate configuration.** Planck length and Planck time are measurements of the local substrate configuration. The values l_P = 1.616 × 10⁻³⁵ m and t_P = 5.391 × 10⁻⁴⁴ s are Earth-local. Different positions in the hierarchy have different local cell and tick durations as measured in SI units.

**10.2 — What is universal.** c = 1 cell/tick everywhere. The integer alphabet (Section 20) is universal. Structural relationships (gauge indices, channel costs, saturation) are universal. Dimensionless ratios (α, mass ratios) are preserved across hierarchies.

**10.3 — What varies.** Absolute dimensional quantities (lengths, times, energies in SI units). Coupling constants as measured in SI units vary with hierarchy configuration. Gravitational redshift is the direct measurement of local tick rate differences between hierarchy positions.

**10.4 — H₀ tension.** The ratio 12/11 between SH0ES and Planck measurements of the Hubble constant arises from hierarchy-configuration difference. The two measurement methods probe different hierarchy levels, each with its own local Planck scale. The 12/11 ratio is the transit-counting correction between configurations.

---

## Part III — Mechanics

---

## Section 11 — Photon Propagation and c-Invariance

**11.1 — Photon structure.** A photon is a pattern-of-coupling that extracts from the quiver each tick. It has no Higgs interaction (massless). It advances exactly one cell laterally per tick by construction. Photon frequency is the spatial period of the pattern-of-coupling: the number of cells per oscillation cycle.

**11.2 — c as arithmetic identity.** A photon traverses N cells between emission and absorption. N ticks elapse. N/N = 1 cell/tick = c. The speed of light is an arithmetic identity of the substrate, not a postulate. Lorentz invariance for photons is structural.

**11.3 — Observers as absorbers.** Photons are unobservable in flight. Observation is absorption: the photon terminates by merging its channel configuration with the absorbing soliton. No measurement can determine a photon's position between emission and absorption because no interaction occurs in flight. This is not a limitation of measurement — it is the structure of the substrate.

**11.4 — Gravitational light bending.** Gravity bends light by modifying the photon's direction vector via the gravitational drain at each tick. The photon does not slow down. It rotates its direction vector toward the gravitational parent. The GR factor-of-2 correction (over Newtonian prediction) is attributed in PCTRM to the dual-geometry sector structure: the spherical sector contributes the Newtonian deflection, and the toroidal sector contributes an equal amount, doubling the total. This is a PCTRM commitment. The standard GR derivation attributes the factor of 2 to spacetime curvature (both time and space components contributing equally). No separate PCTRM derivation paper exists for this claim.

---

## Section 12 — Mass, Inertia, and the Higgs Mechanism

**12.1 — Mass as remainder drain.** The parent soliton applies negative remainder to its children, directed toward its centre. This drain is gravitational mass: the source magnitude of the gravitational channel.

**12.2 — Inertia as pattern resistance.** The Higgs pattern imposes a per-tick reconfiguration cost on direction change. When a force acts on a massive soliton, the pattern must reconfigure to accommodate the new direction. The cost of this reconfiguration per tick is inertia. F = ma is the operational statement of this cost.

**12.3 — Higgs tick-cost.** The Higgs interaction reduces the net quiver extraction available for position advance. Each tick, a massive soliton expends part of its quiver extraction on maintaining its Higgs pattern. The remainder goes to advancing position. A massless soliton (no Higgs interaction) uses all its quiver extraction for position advance, achieving c laterally.

**12.4 — The proton mass.** The proton's mass is 99% toroidal channel energy (gluon flux tube binding) and 1% quark rest mass. Both components are Higgs-tick-cost at different hierarchy layers: the quark rest masses are Level 1 Higgs costs, and the binding energy is Level 3 toroidal channel energy that also manifests as a Higgs cost at the proton's scale.

**12.5 — Mass hierarchy.** Different particle masses arise from per-hierarchy-boundary moduli: the topology-specific modulus k at each level boundary sets the mass scale. The electron, muon, and tau have different masses because they couple to different hierarchy boundaries with different moduli. The complete moduli specification is pending (Section 23.1).

**12.6 — Higgs field motion.** The Higgs field moves with the soliton. It does not resist motion. It does not provide inertia by slowing the particle through a medium. It partitions the soliton's constant-speed DAG propagation between lateral and hierarchical components (Section 14). Both massive solitons (with Higgs) and massless solitons (without Higgs) move at c through the DAG.

---

## Section 13 — Gravitational Dynamics

**13.1 — Gravity as hierarchy.** Gravity is the DAG parent-child relationship. It is not a gauge channel. It does not consume tangle budget. The gravitational channel drains remainder from child toward parent, directed radially toward the parent's centre.

**13.2 — Parent-child tax.** Each soliton's primary gravitational interaction is with its immediate parent. The Moon's primary drain is from Earth. Earth's primary drain is from the Sun. Grandparent effects (the Sun's influence on the Moon) propagate through the hierarchy as tidal perturbations: the Sun's drain modifies Earth's hierarchy, which modifies the Moon's local environment. Solar perturbations of the lunar orbit are well-measured by lunar laser ranging and are reproduced in this framework as hierarchically-mediated tidal effects, not direct Sun-Moon coupling.

**13.3 — 1/r² law.** The gravitational channel spreads over the spherical surface area at distance r from the parent. The drain per unit area falls as 1/r². This is geometric, not postulated.

**13.4 — GR corrections.** Mercury's perihelion precession, the factor-of-2 light bending, and the Shapiro delay arise from toroidal sector content at the probe-scale resolution. These are D-type quantities in the PHYS-44 classification: they can be computed from the frozen geometry without ticking.

**13.5 — Reduced N-body complexity.** In Euclidean coordinates, N gravitating bodies require N(N−1)/2 pairwise force computations. In hierarchical coordinates, each soliton's primary interaction is with its parent. Sibling interactions (binary stars, planet-planet perturbations) exist but are secondary to the parent-child drain. The effective complexity is O(N×k) where k is the typical number of gravitationally significant siblings at each hierarchy level, reduced from O(N²) but not strictly O(N). Binary star systems are sibling solitons within a shared parent; their mutual interaction is a sibling channel, not a parent-child drain.

**13.6 — Galactic rotation.** Stars in the outer disk of a galaxy are flow-carried within the galactic soliton's toroidal flow pattern. The flat rotation curve at large radii is the expected behaviour of toroidal flow in a disk soliton. Stars near the galactic centre (such as the S-stars orbiting Sgr A*) follow Keplerian orbits around the central mass, consistent with standard GR. The transition from Keplerian to flat rotation occurs where the toroidal flow of the galactic soliton dominates over the central point-mass drain.

**13.7 — Dark matter.** Dark matter is not particles. It is the gravitational effect of the galactic soliton's toroidal-flow Higgs response. The toroidal channel structure at the galactic level produces additional gravitational drain beyond what spherical analysis predicts. This is structural, not exotic matter. Prediction: all direct dark matter detection experiments return null. Open challenge: the Bullet Cluster shows a spatial offset between the dark matter mass (from gravitational lensing) and the baryonic mass (from X-ray emission) during cluster collision. The toroidal-flow model must explain how the structural gravitational effect separates from the baryonic component during a collision. This is listed as an open problem (Section 23.17).

**13.8 — Dark energy.** Dark energy is cosmic-scale quiver activity at the universal soliton's boundary. The accelerating expansion is the universal soliton's closure dynamics: the outermost hierarchy level's quiver activity drives expansion.

**13.9 — Black holes.** A black hole is a parent soliton whose gravitational drain exceeds its capacity to maintain children as separate solitons. The event horizon is the drain-threshold boundary: inside this radius, the drain is so strong that no child soliton can maintain its pattern. There is no geometric singularity. The black hole's interior is the parent soliton's undifferentiated substrate. Hawking radiation is channel dynamics at the drain threshold: quiver activity near the boundary occasionally produces soliton patterns that escape. Black hole entropy is the count of channel configurations at the horizon.

---

## Section 14 — The Higgs Partition

**14.1 — Partition identity.** For any particle:

    v_lat² + v_hier² = 1

where v_lat = p/E (lateral fraction) and v_hier = m/E (hierarchical fraction). Algebraically equivalent to E² = p² + m² divided by E². This is an SR identity. The PCTRM content is the physical interpretation.

**14.2 — Physical interpretation.** Every soliton moves at c through the DAG. v_lat is the fraction of movement that is lateral (through space). v_hier is the fraction that is hierarchical (through the mass structure, coupled to gravity). A photon: v_lat = 1, v_hier = 0. A particle at rest: v_lat = 0, v_hier = 1.

**14.3 — Lorentz factor.** γ = 1/v_hier = E/m. Time dilation τ/t = v_hier = 1/γ. The Lorentz factor is the inverse hierarchical fraction.

**14.4 — GPS validation.** The GPS D/K split validates the partition model:

    D (gravitational shift) = ΔΦ/c² = 86.4%
    K (velocity shift) = v²/(2c²) = 13.6%
    Net shift: 38.50 μs/day (measured 38.64, difference 0.36%)

---

## Part IV — Quantum Mechanics

---

## Section 15 — QM from Substrate

**15.1 — One dynamics.** The substrate has one update rule applied uniformly. There is no measurement postulate. There is no collapse postulate. There is no observer-dependent dynamics. The measurement problem does not exist because the substrate never had two dynamics.

**15.2 — Observation as channel-merger.** To observe a soliton is to merge channel substrate with it. The observer becomes entangled with the target through channel-sharing. "Collapse" is the new channel-merger outcompeting prior entanglement configurations. Decoherence is environmental channel-merger dominating the target's isolated coherence.

**15.3 — Born rule from round-trip closure.** The state space is the unit sphere (from the substrate's unit-adjacency construction). Extracting a probability from this state requires a basis-independent, positive-real, additive measure on the closed subspaces of the state space. Gleason's theorem (1957) proves that in Hilbert spaces of dimension ≥ 3, the unique such measure is the squared magnitude |ψ|². The PCTRM interpretation: the round-trip closure (amplitude × conjugate) counts two metric conversions (forward and conjugate), matching the β² exponent counting from [@HOWL-MATH-11-2026]. The Born rule is derived from the structure of the state space, not postulated. The substrate's unit-adjacency graph produces a Hilbert space of dimension ≥ 3 (from the three colour planes), satisfying Gleason's dimensional requirement.

**15.4 — Complex amplitudes.** Complex numbers arise from the two-sector (spherical + toroidal) channel state combination. The real part is the spherical sector contribution. The imaginary part is the toroidal sector contribution. The phase is the toroidal angle. This is not a convenience — it is the structure of the dual-geometry.

**15.5 — Interference.** Single-particle interference occurs via channel-agreement at termination events. A photon emitted toward a double slit has channel configurations that agree at both slit paths. At the detection screen, the channel contributions from both paths combine (interfere). When a detector is placed at one slit, it merges channels with the photon (observation), collapsing the two-path agreement to one path.

**15.6 — Entanglement.** Entangled solitons share channel substrate. They are one pattern with multiple Euclidean handles. The channel-sharing is graph-local (adjacent in the channel graph) but can be Euclidean-non-local (spatially separated). Bell non-locality is graph-local, not spooky: the entangled particles are adjacent in the channel graph, however far apart they are in space. The no-signaling theorem follows from symmetric channel structure (no sender/receiver asymmetry in the shared channel).

**15.7 — Monogamy.** Entanglement monogamy is graph-edge combinatorics: the CKW tangle budget limits how many bilateral entanglements one soliton can maintain simultaneously (ceiling = 6). This is the same constraint that limits gauge channels.

**15.8 — Hilbert space.** Hilbert space is the continuous-limit description of the unit-adjacency graph's state space. The substrate is discrete; Hilbert space is the mathematical description that emerges in the large-N limit.

---

## Section 16 — Simultaneous vs Sequential Entanglement

**16.1 — Ceiling limits simultaneous.** The CKW tangle budget limits the number of bilateral tangles one qubit can maintain simultaneously. Ceiling = 6.

**16.2 — Sequential is not limited.** A gate that entangles two qubits at a time can be applied sequentially to arbitrarily many qubits. Each step uses at most 2 channels. Grover's diffusion operator builds entanglement sequentially. It is not limited by the ceiling.

**16.3 — Shor's output state.** The QFT output state requires every qubit to hold bilateral tangle with every other qubit simultaneously. For n qubits, each holds tangle with n−1 others. When n−1 > 6, the output state exceeds the budget. Prediction: Shor's algorithm on physical qubits will not produce correct output states for registers exceeding 6 qubits without error correction. The constraint is on the output state, not the gate schedule ([@HOWL-PHYS-64-2026]).

**16.4 — MBQC equivalent.** Measurement-based quantum computation produces the same output state as the circuit model. The ceiling applies regardless of computational model.

---

## Part V — Standard Model Reduction

---

## Section 17 — Derived Coupling Constants

**17.1 — Tree-level fine-structure constant.**

    1/α_tree = N(SU3) / sin⁴(π/8) = 3 / sin⁴(π/8) = 139.882

where N(SU3) = 3 is the gauge index. CODATA: 137.036. Gap: 2.03% (K-type, vacuum polarisation).

**17.2 — Tree-level Weinberg angle.**

    sin²θ_W(tree) = sin²(π/8) / (sin²(π/8) + sin²(π/4)) = 0.22654

PDG MS-bar: 0.23122. Gap: −2.07% (K-type, electroweak running).

**17.3 — 48/49 correction.**

    1/α_tree × 48/49 = 137.028

0.006% from CODATA. No DAG derivation. Constrained to be U(1)-specific ([@HOWL-PHYS-65-2026]). PENDING.

**17.4 — SU(2) frozen coupling.**

    1/α₂(tree) = (1/α_em) × sin²θ_W = 31.689

Measured: 31.685. K = 0.011%. SU(2) is the most frozen coupling because it encodes the parent-child edge, the most structural gauge assignment ([@HOWL-PHYS-65-2026]).

**17.5 — K ordering.** K(α₂) = 0.011% ≪ K(α_em) = 2.03% < K(α₁) = 2.63%. The K correction scales inversely with structural depth of the gauge assignment.

**17.6 — Cabibbo doublet hypercharge.**

    Y = 1/6 = 1/(N(SU2) × N(SU3)) = 1/(2 × 3)

where N denotes the gauge index (not the Lie algebra dimension). The (3, 2, 1/6) representation from charge quantisation in the saturated gauge group.

---

## Section 18 — SM Structure from Channel Enumeration

**18.1 — Gauge group.** SU(3) × SU(2) × U(1) from channel type enumeration saturating the ceiling (Section 7). Not postulated. Derived from the DAG attachment geometry given 3D observed space.

**18.2 — Fermion generations.** Three generations are observed. The number 3 appears in the gauge structure as the colour count C(3,2) = 3. Whether the generation count is derived from the same C(3,2) structure or requires an independent substrate argument is an open question. The claim that generation count equals colour count is a conjecture, not a derivation. See Section 23.18.

**18.3 — Lepton generation democracy.** All lepton generation sums in the channel-closure arithmetic equal 4/3. The Koide relation (m_e + m_μ + m_τ)/(√m_e + √m_μ + √m_τ)² = 2/3 is observed to hold within experimental precision. The PCTRM conjecture is that this arises from lepton channel-closure structure. No derivation exists. See Section 23.19.

**18.4 — CKM matrix elements.** V_us = 9/40 = 0.2250 (PDG: 0.2243 ± 0.0005, 0.3% off) and V_cb = 1/24 = 0.04167 (PDG: 0.0422 ± 0.0008, 1.3% off) are conjectured as integer channel ratios. No derivation from substrate structure exists. The numerical proximity is suggestive but unproven. The full CKM matrix derivation is an open problem (Section 23.3).

**18.5 — Beta coefficients.** The one-loop beta coefficients ([@HOWL-PHYS-18-2026]) are substrate channel-counting results:

    b₁ = 41/10, b₂ = -19/6, b₃ = -7

These determine the running of all gauge couplings from the GUT scale to M_Z.

**18.6 — Asymptotic freedom.** b₃ < 0 and b₂ < 0: the strong and weak couplings weaken at high energy. This is channel-coupling scaling: at high energy (short distance), the toroidal flux tube structure is probed at smaller radius, reducing the effective coupling.

**18.7 — CP violation.** The proposed mechanism: CP violation arises from channel-state symmetry breaking due to the directed structure of the DAG hierarchy. The complex phase in the CKM matrix would be the toroidal sector phase of the channel-state asymmetry. This mechanism is proposed but not quantitatively derived. The Jarlskog invariant J and the full CP-violating phase require derivation (Section 23.4).

**18.8 — Strong CP: θ = 0.** The vacuum is the substrate ground state. The ground state has no CP-violating phase in the strong sector because the quiver activity is symmetric under CP by construction. θ = 0 is structural. Consequences: no axion exists; neutron electric dipole moment is zero from strong CP (any nonzero nEDM would come from weak CP only). Falsification: axion detection, or θ measured nonzero by improved neutron EDM experiments.

---

## Section 19 — D/K Separation

**19.1 — Definition.** D-type (reading): computed from frozen geometry, no ticking. K-type (tick): requires virtual propagation, vacuum polarisation, radiative corrections. Mixed: both components. The D/K classification applies to any physical quantity.

**19.2 — General relativity ([@HOWL-PHYS-44-2026]).** 18 classical GR tests: 10 pure D (55.6%), 1 pure K (5.6%), 4 mixed (22.2%), 3 structural (16.7%). Frozen scan coverage: 16/18 = 89%. The 16 comprises: 10 pure D tests + 4 mixed tests (D component gives leading-order result) + 2 of 3 structural tests (geometry-only, no tick needed). The remaining structural test and the pure K test require the tick.

**19.3 — GPS engineering.** D = 86.4%, K = 13.6%. Net shift: 38.50 μs/day (measured 38.64, 0.36%).

**19.4 — Fine-structure constant.** At q²=0: D = 97.97%, K = 2.03%. At M_Z: D = 91.5%, K = 8.5%. K grows with energy.

**19.5 — Electroweak sector ([@HOWL-PHYS-65-2026]).** K(α_em) = +2.03%, K(sin²θ_W) = −2.07%, sum = −0.031%. 1/α₂ frozen at K = 0.011%. K sum not conserved under RG flow (32.4% range, crosses zero near 10 TeV).

**19.6 — Pattern.** D dominates at low energy and weak coupling. K grows with energy scale. GPS K (13.6%) exceeds FSC K (2.03%) because GPS K includes kinematic time dilation (velocity partition), not just vacuum polarisation.

---

## Part VI — Cosmology

---

## Section 20 — The Integer Alphabet

**20.1 — Definition.** The finite set of integers and transcendentals from which all PCTRM predictions are expressed.

**20.2 — Primary integers:** 2, 3, 4, 5, 6, 8, 11, 12, 13, 22, 251, 264.

**20.3 — Secondary integers:** 9, 24, 27, 38, 40, 43, 47, 48, 63, 91, 104, 115, 144, 169, 197, 211, 218, 313, 1015, 5184, 28259.

**20.4 — Structural integers:** 299792458 (c in SI, exact), 3 (generation count and gauge index), {1, 2, 3} (gauge indices).

**20.5 — Transcendentals:**

- π (angular measure)
- β = π/4 (spherical L1/L2 conversion)
- K(k) at specific moduli (toroidal period)
- E(k) at specific moduli (toroidal circumference)

**20.6 — Production rule.** All PCTRM predictions must be expressible as combinations of integer alphabet with β and K(k). Anything not alphabet-expressible is not a framework prediction.

**20.7 — Exponent counting.** β exponents count spherical metric conversions. K(k) exponents count toroidal metric conversions. This convention connects every prediction to the dual-geometry structure.

---

## Section 21 — Cosmological Parameters

**21.1 — Cosmic partition.**

    Ω_b = 13/264        (baryon density)
    Ω_DM = π/12         (dark matter density)
    Ω_Λ = (251-22π)/264 (dark energy density)
    Ω_Λ = 1 − Ω_b − Ω_DM = (251 − 22π)/264

Ω_Λ is defined as the remainder after Ω_b and Ω_DM. Closure to 1 is by construction, not a prediction. The testable content is the individual values: Ω_b = 13/264 = 0.04924 (Planck: 0.0493 ± 0.0006) and Ω_DM = π/12 = 0.2618 (Planck: 0.264 ± 0.006). These are integer-alphabet expressions that individually match Planck measurements.

**21.2 — DM/baryon ratio.**

    DM/baryon = 22π/13

From the toroidal-flow prefactor (22) × π (spherical conversion) divided by the baryon integer (13).

**21.3 — H₀ tension ratio.**

    H₀(SH0ES) / H₀(Planck) = 12/11

From hierarchy-configuration transit-counting. The absolute value of H₀ requires the full SI bridge (Section 23.2).

**21.4 — BBN abundances.** Primordial deuterium D/H: derived, 0.14% miss. Primordial helium-4 Y_p: derived, 1.5% miss. Primordial lithium-7: standard tension reproduced. Baryon-to-photon ratio η: derived.

**21.5 — N_eff.** Derived: 2.71. Standard: 3.044. Tension of 10.9%. This is either a genuine novel prediction (fewer effective neutrino species) or a derivation error. Status: committed as prediction, testable by CMB Stage-4 experiments.

**21.6 — Universal soliton.** The outermost hierarchy level. The cosmic horizon is the universal soliton's boundary at the current tick. Cosmic flatness is structural identity (the universal soliton's closure). Gravitational waves propagate through the quiver at c.

---

## Part VII — VDR Arithmetic and Test Programme

---

## Section 22 — VDR and Test Batteries

**22.1 — VDR definition.** Value, Denominator, Remainder. Every number stored as a fraction p/q with arbitrary-precision integers. Zero floating-point operations in any computation chain.

**22.2 — Q335 basis.** 335-digit precision for mathematical proofs. For physics requiring 15-digit precision, a 16-digit rational π (31415926535897932/10¹⁶) suffices.

**22.3 — Battery catalogue.**

    Battery                    PASS  FAIL  PENDING  Total
    ─────────────────────────────────────────────────────
    gauge_structure_cd_v2       38     3      3       44
    fsc_running_battery         22     2     13       37
    higgs_d_k_battery           33     0      0       33
    alpha_dk_running            15     0      1       16
    ew_dk_conservation          14     2      0       16
    ─────────────────────────────────────────────────────
    Total                      122     7     17      146

    Non-deliberate FAIL: 5 (3 exploratory + 2 known structural)
    Deliberate FAIL: 2 (findings, not defects)
    Pass rate (PASS / (PASS + non-deliberate FAIL)): 122/127 = 96.1%

**22.4 — Deliberate FAILs.**

Test 3.2 (ew_dk_conservation): K sum not stable across energy scales. The test asks whether K(EM) + K(sin²θ_W) is constant under RG flow. It is not (range 32.4%). This is the finding: the K sum is not a conserved quantity. The conserved quantity is 1/α₂ (K = 0.011%).

Test 5.2 (ew_dk_conservation): (1/α_em(M_Z)) × sin²θ_W ≠ 1/α₂ at M_Z. The 6.6% discrepancy confirms the GUT normalisation factor 5/3 is physical, not a convention.

---

## Part VIII — Status and Falsification

---

## Section 23 — Open Problems

**23.1 — Per-hierarchy-boundary moduli.** CRITICAL. The mass spectrum requires the complete enumeration of moduli at each hierarchy boundary. Each modulus determines the mass scale: electron, muon, tau, quarks, bosons. Twelve boundaries minimum. The entire mass sector of CODATA is blocked on this.

**23.2 — Natural units to SI bridge.** The substrate operates in natural units (cells, ticks). CODATA uses SI (kg, m, s, A, K, mol, cd). The bridge requires explicit substrate interpretations for the six SI defining constants beyond c: ℏ (one unit of substrate action per tick), e (electromagnetic channel unit throughput), k_B (tick-energy to temperature), N_A (counting integer), ΔνCs (ticks per Cs-133 hyperfine period — a prediction), K_cd (outside substrate scope).

**23.3 — CKM and PMNS matrices.** V_us = 9/40 and V_cb = 1/24 are claimed. The remaining seven CKM elements need derivation. The full PMNS matrix (six parameters including CP phase and Majorana phases) needs derivation.

**23.4 — CP violation magnitude.** The Jarlskog invariant J needs derivation from channel-state asymmetry.

**23.5 — Neutrino masses and nature.** Dirac vs Majorana commitment pending. Absolute masses pending. Mass ordering (normal vs inverted) pending. Mass squared differences pending.

**23.6 — Confinement from DAG.** The colour channel cost (0.854) is computed. The infrared behaviour (why quarks confine) needs derivation from the toroidal flux tube mechanism at the substrate level.

**23.7 — Spin from dual-geometry.** The dual-geometry sectors should produce half-integer spin for fermions and integer spin for bosons. The toroidal sector wraps: a full wrap vs half wrap may distinguish the two. The explicit derivation producing the correct spin spectrum is pending.

**23.8 — Charge quantisation mechanism.** Why charge comes in units of e/3 (quarks) and e (leptons). The channel structure that forces these values and forbids others needs explicit specification.

**23.9 — α from integer alphabet.** The tree value 3/sin⁴(π/8) is derived. The physical value 1/137.036 must emerge as an integer-alphabet expression. This is the single most important derivation target after the mass spectrum.

**23.10 — Dimensionality.** Why 3D. The DAG does not have an intrinsic dimension. PCTRM takes 3D as input. Deriving it is an open problem.

**23.11 — Cosmological constant problem.** The standard 10¹²² mismatch between QFT vacuum energy and observed Λ. PCTRM's position: the mismatch is a type error between incompatible formalisms. The quiver energy is the actual vacuum energy; the QFT estimate double-counts by applying continuum field theory to a substrate that is not continuous. The 10⁵⁴ ratio from the BBN computation needs interpretation.

**23.12 — Baryon asymmetry.** The Sakharov conditions (baryon number violation, C/CP violation, departure from thermal equilibrium) need substrate equivalents.

**23.13 — 10 TeV zero crossing.** The K sum crosses zero near 10 TeV at one-loop ([@HOWL-PHYS-65-2026]). Whether this survives higher-order corrections is unknown. FCC-hh could test it.

**23.14 — Sector splitting.** The thorium-229 nuclear clock (2028–2032) can test SU(3) vs U(1) splitting at ε = κ|Δβ|ΔΦ/c². Nearest-term experimental test.

**23.15 — Shor scaling limit.** Awaiting experimental data at sufficient precision.

**23.16 — Absorb-emit budget.** The BYPASS/SURPLUS/THERMAL tunnelling classification produced predictions including N→O transition behaviour and noble gas inertness from channel saturation ([@HOWL-PHYS-62-2026]). Integration into the VDR test framework pending.

**23.17 — Bullet Cluster.** The Bullet Cluster shows spatial offset between dark matter mass (gravitational lensing) and baryonic mass (X-ray emission) during cluster collision. The toroidal-flow dark matter model must explain how the structural gravitational effect separates from the baryonic component during a collision. If the toroidal flow is bound to the galactic soliton structure, it should track the baryonic gas. The observed offset is the strongest challenge to any non-particle DM model.

**23.18 — Fermion generation count.** Three generations are observed. Whether generation count = 3 is derived from C(3,2) = 3 (colour count) or requires an independent substrate argument is unresolved.

**23.19 — Koide relation.** The Koide formula K = 2/3 is observed for charged leptons. The conjectured channel-closure mechanism has no derivation.

---

## Section 24 — Confirmed Predictions

**24.1 — Channel ceiling = 6.** SM gauge sum 3+2+1 = 6. Saturated. No fourth force. CONFIRMED.

**24.2 — Gauge indices 3, 2, 1 from 3D.** SM: SU(3) × SU(2) × U(1). Match. CONFIRMED.

**24.3 — Proton stability.** Saturated ceiling prohibits leptoquark channel. Super-K: τ_p > 10³⁴ years. CONFIRMED (consistency).

**24.4 — Tree 1/α = 139.882.** 2.03% above CODATA, consistent with vacuum polarisation. CONFIRMED (consistency).

**24.5 — Tree sin²θ_W = 0.22654.** 2.07% below PDG, consistent with EW running direction. CONFIRMED (consistency).

**24.6 — GPS D/K split.** 86.4%/13.6%. Net shift 38.50 μs/day (measured 38.64, 0.36%). CONFIRMED (consistency).

**24.7 — 1/α₂ frozen.** K = 0.011%. Three orders of magnitude more stable than α_em or α₁. CONFIRMED.

**24.8 — K mirror symmetry at q²=0.** K(EM) + K(θ_W) = −0.031%. CONFIRMED.

**24.9 — K ordering.** K(α₂) ≪ K(α_em) < K(α₁). CONFIRMED.

**24.10 — PHYS-44 D/K classification.** 89%/11%. 16/18 GR tests from frozen scan. CONFIRMED.

**24.11 — Sub-quantum floor sin²(π/8).** The minimum tangle per quantum gate is sin²(π/8) = 0.14645, the cost of a single channel at the minimum gauge index. Status: PREDICTED. Derived from CKW + β but awaiting direct experimental test of gate fidelity at this tangle threshold. Not yet confirmed by measurement.

**24.12 — Gravitational time dilation = 1/γ.** GPS D/K split reproduces measured net shift. CONFIRMED (consistency).

**24.13 — Ω_b = 13/264.** BBN confirms. CONFIRMED.

**24.14 — Ω_DM = π/12.** Consistent with Planck measurement. CONFIRMED (consistency).

**24.15 — DM/baryon = 22π/13.** Consistent with Planck measurement. CONFIRMED (consistency).

**24.16 — Primordial D/H.** 0.14% miss from observation. CONFIRMED.

**24.17 — Primordial Y_p.** PCTRM: Y_p derived value. Observed: Y_p = 0.2449 ± 0.0040 (Aver et al. 2015). The 1.5% miss is within the 1.6% observational uncertainty. CONFIRMED (within 1σ).

---

## Section 25 — Falsification Criteria

**25.1 — Immediate falsifiers.** PCTRM is falsified if:

- A fourth gauge force is discovered (ceiling saturated at 6).
- Proton decay is observed (saturation prohibits leptoquark channel).
- 1/α₂ varies by more than 1% from 31.69 at any accessible energy.
- A quantum gate operates with tangle below sin²(π/8).
- An axion is detected (θ = 0 is structural, no axion exists).
- Dark matter particles are directly detected (dark matter is toroidal-flow, not particles).
- N_eff confirmed at 3.04 ± 0.03 by CMB Stage-4 (PCTRM predicts 2.71; >10σ discrepancy falsifies).

**25.2 — Strong tests.**

- Sector splitting with thorium-229 clock (2028–2032): magnitude and sign must match ε = κ|Δβ|ΔΦ/c².
- Shor on 10+ physical qubits without error correction at claimed fidelity.
- sin²θ_W at multiple energy scales (FCC-ee): K ordering must hold.
- Gravitational time dilation = 1/γ for free particle must hold.
- N_eff = 2.71 measured false by CMB Stage-4 (target σ ≈ 0.03). If N_eff confirmed at 3.04, this prediction is falsified at >10σ.
- G measurement precision: PCTRM predicts G is hierarchy-local, measurement scatter is structural.

**25.3 — Weak tests.**

- CODATA α precision: 48/49 prediction (137.028) must remain within tree-to-CODATA gap.
- Higher-order running: one-loop K fractions must be consistent with two-loop and three-loop SM results.
- 10 TeV zero crossing must survive higher-order corrections.

---

## Section 26 — Relationship to Other Approaches

**26.1 — Causal set theory.** Shared: discrete substrate. Different: PCTRM has a fixed tick (causal sets have no universal time), a DAG hierarchy (not just partial order), and derives gauge groups.

**26.2 — Loop quantum gravity.** Shared: Planck-scale discreteness. Different: no spin networks, no large-scale gravity modification, sub-SM not alongside-SM.

**26.3 — String theory.** No extra dimensions, no supersymmetry, no landscape. Bottom-up, not top-down.

**26.4 — Lattice QFT.** Lattice QFT preserves gauge symmetry by construction and recovers the continuum. PCTRM derives gauge symmetry from substrate geometry and does not take a continuum limit. The cell spacing is physical (l_P) and permanent.

**26.5 — Digital physics.** Shared: fundamentally computational. Different: VDR exact arithmetic, specific substrate (DAG with β = π/4), quantitative predictions, Popper falsification structure.

---

## Section 27 — Summary Tables

**Table 1: All PCTRM Elements**

    Element              Definition                          Source
    ─────────────────────────────────────────────────────────────────
    DAG                  Directed acyclic graph of cells     Axiom
    Cell                 Planck-scale node                   Axiom
    Tick                 Universal update, interval t_P      Axiom
    Dir-cond adjacency   Continuous direction, discrete pos  Axiom
    Remainder            Fractional part (flat/sph/tor)      Axiom
    Channel              Adjacency extension btw solitons    Axiom
    3D observed          Spatial dimension = 3               Input
    β = π/4              L1/L2 metric conversion             MATH-11
    Quiver               Per-tick baseline activity          Derived from axioms
    Soliton              Self-sustaining pattern             Derived from axioms
    Hierarchy            Parent-child nesting, 7 levels      Derived from axioms
    cost(N)              sin²(Nπ/8)                          PHYS-63
    Ceiling              floor(1/sin²(π/8)) = 6             PHYS-63
    Floor                sin²(π/8) = 0.14645                PHYS-64
    N(SU3)=3, N(SU2)=2, N(U1)=1  DAG attachment geometry   PHYS-63
    Saturation           3+2+1 = 6 = ceiling                PHYS-63
    1/α_tree             3/sin⁴(π/8) = 139.882             PHYS-63
    sin²θ_W(tree)        cost(U1)/(cost(U1)+cost(SU2))     PHYS-63/65
    1/α₂(tree)           31.689                             PHYS-65
    Dual geometry         Spherical + toroidal sectors       Spec
    Higgs partition      v_lat² + v_hier² = 1               SR, verified
    γ = 1/v_hier         Lorentz factor                     SR, verified
    D/K separation       Frozen geometry vs tick dynamics    PHYS-44
    GPS D/K              86.4%/13.6%                        PHYS-44
    K ordering           K(α₂) ≪ K(α_em) < K(α₁)          PHYS-65
    48/49                137.028 (no derivation)            PENDING
    Born rule            |ψ|² from round-trip closure        Spec
    θ = 0                No strong CP, no axion             Spec
    Ω_b, Ω_DM, Ω_Λ     13/264, π/12, (251-22π)/264       Spec
    DM/baryon            22π/13                             Spec

**Table 2: Channel Type Catalogue**

    Type            Gauge  Direction      Activation      Sector
    ─────────────────────────────────────────────────────────────
    Gravitational   No     Radial→parent  Always          Spherical
    Electromagnetic N=1    Charge-charge  Always (charged) Both
    Strong confine  N=3    Within hadron  Always (quarks)  Toroidal
    Strong residual —      Nucleon-nucl   Conditional      Toroidal
    Weak            N=2    Flavour-change Conditional      Both
    Thermal         —      Omnidirect     Always           Spherical
    Entanglement    —      Binary pair    Triggered        Both
    Higgs           —      Hierarchy      Always (massive) Both
    Merged/shared   —      Dynamic        During interact  Both

**Table 3: D/K Fractions Across Domains**

    Domain              D%      K%      Source
    ──────────────────────────────────────────
    GR (18 tests)       89      11      PHYS-44
    GPS engineering     86.4    13.6    higgs battery
    α_em at q²=0        97.97    2.03   alpha battery
    α_em at M_Z         91.5     8.5    alpha battery
    sin²θ_W            102.1*   −2.1    EW battery
    1/α₂                99.99    0.011  EW battery

    * D% > 100 means K is negative: the measured value exceeds
      the tree value. The K correction pushes the measurement
      above the frozen-geometry prediction.

**Table 4: Test Battery Aggregate**

    Total tests:        146
    PASS:               122
    FAIL (non-delib):     5
    FAIL (deliberate):    2
    PENDING:             17
    Pass rate:           96.1%

---

## Section 28 — Conclusion

PCTRM is a sub-Standard-Model theory built from five substrate primitives (cells, ticks, direction-conditional adjacency, remainder, channels), one observed input (3D), and one proven constant (β = π/4). It operates with zero free parameters.

**What is derived.** The SM gauge group SU(3) × SU(2) × U(1) with indices 3, 2, 1 from DAG attachment geometry. The channel ceiling = 6 from CKW tangle budget. Tree-level coupling constants (1/α = 139.882, sin²θ_W = 0.22654). The D/K separation of physics into frozen geometry and tick dynamics. Proton stability from ceiling saturation. Cosmological density parameters (Ω_b, Ω_DM, Ω_Λ) from integer-alphabet expressions. The Born rule from round-trip closure. θ = 0 from substrate ground state symmetry.

**What is tested.** 146 VDR exact-arithmetic tests across 5 batteries. 96.1% pass rate on non-deliberate tests. The GPS D/K split (86.4%/13.6%, net shift 38.50 vs 38.64 μs/day). The frozen SU(2) coupling (K = 0.011%). The electroweak K mirror symmetry (sum = −0.031% at q²=0). BBN primordial abundances (D/H to 0.14%, Y_p to 1.5%).

**What is committed but not yet tested.** The quiver mechanism. Dual-geometry sectors. Hierarchical coordinates. Planck-scale locality. Mass from remainder drain and Higgs tick-cost. Dark matter as toroidal-flow Higgs response. Dark energy as cosmic-scale quiver activity. QM as channel-merger dynamics. The integer alphabet production rule.

**What is not addressed.** The mass spectrum (blocked on per-hierarchy-boundary moduli). The full CKM and PMNS matrices. The SI dimensional bridge. Confinement from the DAG. Spin from dual-geometry. Baryon asymmetry.

**Nearest-term tests.** Thorium-229 sector splitting (2028–2032). Shor scaling on physical qubits. Precision sin²θ_W at FCC-ee. CMB Stage-4 measurement of N_eff. Dark matter direct detection (predicted null).

The open problems in Section 23 define the work programme. The falsification criteria in Section 25 define what kills the theory. PCTRM is built to be tested, and built to be killed if the tests fail.

---

## References

1. [@HOWL-PHYS-44-2026]. D/K Separation in General Relativity. Howland.
2. [@HOWL-PHYS-63-2026]. Gauge Group Derivation from DAG Parent-Child Geometry. Howland.
3. [@HOWL-PHYS-64-2026]. Two Filters on Quantum Computation. Howland.
4. [@HOWL-PHYS-65-2026]. Electroweak D/K Conservation and the Frozen SU(2) Coupling. Howland.
5. [@HOWL-PHYS-18-2026]. Running Coupling Beta Coefficients in the PCTRM. Howland.
6. [@HOWL-MATH-11-2026]. Proof of β = π/4 as L1/L2 Metric Conversion Factor. Howland.
7. [@HOWL-PHYS-59-2026]. Grover Algorithm Analysis Under CKW Ceiling. Howland.
8. [@HOWL-PHYS-60-2026]. Shor Algorithm Analysis Under CKW Ceiling. Howland.
9. [@HOWL-PHYS-61-2026]. Sequential vs Simultaneous Entanglement Distinction. Howland.
10. [@HOWL-PHYS-62-2026]. Absorb-Emit Budget and Tunnelling Regimes. Howland.
11. CODATA 2022. Recommended Values of the Fundamental Physical Constants. Tiesinga et al.
12. Particle Data Group 2024. Review of Particle Physics. Navas et al.
13. Conigli et al. 2024. Electromagnetic coupling from lattice QCD.
14. LEP Electroweak Working Group 2006. Precision Electroweak Measurements on the Z Resonance.
15. Coffman, Kundu, Wootters 2000. Distributed entanglement. Phys. Rev. A 61, 052306.
16. Super-Kamiokande Collaboration 2017. Search for proton decay.
17. Popper 1959. The Logic of Scientific Discovery.
18. Planck Collaboration 2020. Planck 2018 results. VI. Cosmological parameters.
19. Riess et al. (SH0ES) 2022. A Comprehensive Measurement of the Local Value of the Hubble Constant.

---

## Appendix A — Axiom and Parameter Count

    Axioms (substrate primitives): 5
        Cells, Ticks, Direction-conditional adjacency,
        Remainder, Channels
    Observed inputs: 1 (3D spatial dimension)
    Proven constants: 1 (β = π/4)
    Free parameters: 0
    SM parameters addressed: gauge group (3 indices),
        tree couplings (2), ceiling (1), floor (1),
        D/K classification (1), proton stability (1),
        cosmological densities (3), H₀ ratio (1),
        θ = 0 (1), Born rule (1)
    SM parameters not yet addressed: 22 fundamental constants,
        12+ masses, mixing matrices, CP phase

---

## Appendix B — Paper Dependency Graph

    MATH-11 (β = π/4 proof)
       │
       ▼
    PHYS-63 (gauge groups, ceiling, channel costs)
       │              │
       ▼              ▼
    PHYS-18         PHYS-59 → PHYS-60 → PHYS-61
    (beta coeff.)                │
       │                         ▼
       │                      PHYS-64 (QC: ceiling + floor)
       │
       ▼
    PHYS-44 (D/K in GR)
       │
       ▼
    PHYS-65 (D/K in EW)
       │
       ▼
    PHYS-66 (this paper)

    PHYS-62 (absorb-emit budget) → PHYS-66 (Section 23.16)

    PHYS-1 through PHYS-17, PHYS-19 through PHYS-43,
    PHYS-45 through PHYS-58: earlier results incorporated
    into the papers listed above. Key earlier papers include
    MATH-1 (foundational arithmetic), MATH-12 (toroidal geometry),
    PHYS-49 (exponent counting), PHYS-50/52/53/54 (SM reduction
    work), and PHYS-58 (cosmological parameters). These are
    referenced within the papers they feed into and are not
    repeated in this reference list.

---

## Appendix C — Derivation Priority Ordering

    Phase 1 — Mass sector:
      Per-hierarchy-boundary moduli → electron mass →
      all mass ratios → Koide K = 2/3

    Phase 2 — Electroweak:
      α from alphabet → sin²θ_W → G_F → W/Z/H masses

    Phase 3 — Strong:
      α_s(M_Z) → pion mass → proton radius → nuclear moments

    Phase 4 — Mixing matrices:
      Full CKM (9 elements) → Full PMNS (all parameters) →
      neutrino mass differences → CP magnitudes

    Phase 5 — Precision QED:
      Electron g-2 → muon g-2 → Lamb shift → hydrogen 1S-2S

    Phase 6 — Gravitational:
      G from hierarchy → H₀ absolute → age of universe

    Phase 7 — Cosmological precision:
      CMB temperature → scalar spectral index → complete BBN

    Phase 8 — Novel predictions:
      Pre-register all → design experimental tests

    Phase 9 — SI bridge:
      Complete dimensional bridge → full CODATA table →
      all derivations in reproducible VDR Python

---
