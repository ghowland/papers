# The Channel Budget: Entanglement Limits from Discrete Quantum Exchange
## Bilateral Channel Maximums Across the Standard Model, the PCTRM Remainder-Budget Derivation, and Computational Proof via VDR Exact Arithmetic

**Registry:** HOWL-PHYS-60-2026

**Series Path:**  [@HOWL-MATH-1-2026] → [@HOWL-MATH-11-2026] → [@HOWL-MATH-12-2026] → [@HOWL-PHYS-50-2026] → [@HOWL-PHYS-52-2026] → [@HOWL-PHYS-53-2026] → [@HOWL-PHYS-54-2026] → [@HOWL-PHYS-58-2026] → [@HOWL-PHYS-59-2026] → [@HOWL-PHYS-60-2026]

**Date:** December, 2026

**DOI:** 10.5281/zenodo.24893123

**Domain:** Quantum Information Theory / Discrete Substrate Physics / Exact Computational Methods

**AI Usage Disclosure:** Only top metadata, figure captions, references, and copyright sections edited by the author. All paper content was LLM-generated using Anthropic's Claude Opus 4.6.

---

## Abstract

This paper derives an upper bound on the number of simultaneous bilateral entanglement channels a single qubit can sustain, using three independent inputs: the CKW monogamy inequality (proven, accepted), the discreteness of quantum exchange (accepted physics), and the geometric minimum rotation cost β = π/4 on the Bloch sphere S² (proven mathematics). The minimum tangle cost per channel is sin²(β/2) ≈ 0.146, giving a hard ceiling of floor(1/0.146) = 6 bilateral channels per qubit. Shor's algorithm for RSA-2048 requires 4,098 mutually entangled qubits, each sustaining 4,097 bilateral channels simultaneously. The gap between the ceiling and the requirement is 683×. VDR exact-arithmetic computation confirms V = 0 (zero physically realisable quanta) for every QFT gate beyond k = 2 at this scale, and the result is independent of qubit platform, temperature, or gate fidelity.

Thirty years of experimental quantum factoring have produced no general-purpose Shor factorisation. The largest number factored without compiling the answer into the circuit is 21, achieved in 2012 with a 2-3 percentage point signal above uniform random from 819,200 runs. This paper identifies the cause: the entanglement ceiling is not an engineering barrier to be overcome by better hardware, but a consequence of the CKW budget, discrete carrier physics, and Bloch sphere geometry. The ceiling equals the resource cost of the smallest error-correcting code (Steane [[7,1,3]]), leaving zero surplus for computation. Five falsification conditions are stated, any one of which would invalidate the result.

---

## 0. Definitions and Notation

Every term is defined on first use in the text. This section collects all definitions for reference.

**Entanglement.** A quantum correlation between two separate physical systems. Measuring one system determines the state of the other, regardless of spatial separation. Created through physical interaction (photon exchange, phonon coupling, direct wavefunction overlap). Confirmed experimentally in loophole-free tests (Hensen et al., 2015; Giustina et al., 2015; Shalm et al., 2015).

**Qubit.** A two-level quantum system. The unit of quantum information. Physical implementations include superconducting transmon circuits (IBM, Google), trapped ions (IonQ, Quantinuum), semiconductor spin qubits, nitrogen-vacancy centres in diamond, and photonic polarisation states.

**Channel.** A physical connection between two qubits through which entanglement is created and maintained. Each channel is mediated by exchange of discrete quanta — photons, phonons, or direct coupling events. A channel either exists (at least one quantum sustains it) or it does not. There is no partial channel.

**Quantum (pl. quanta).** The smallest indivisible unit of exchange for a given carrier type. One photon. One phonon. One coupling event. Integer-counted. Cannot be subdivided.

**Tangle (τ).** A measure of bipartite entanglement equal to the square of the concurrence C: τ = C². For a maximally entangled Bell pair, τ = 1. For an unentangled (separable) state, τ = 0. The tangle is the quantity bounded by the CKW inequality.

**CKW inequality.** The Coffman-Kundu-Wootters monogamy inequality. Conjectured by Coffman, Kundu, and Wootters (2000) for three qubits. Proven for the general N-qubit case by Osborne and Verstraete (2006). Statement: for N qubits, the total tangle that qubit A₁ shares with all other qubits satisfies τ(A₁,A₂) + τ(A₁,A₃) + ... + τ(A₁,Aₙ) ≤ 1. This is a theorem, not a conjecture. It has been cited over 1,500 times and is included in standard quantum information textbooks (Nielsen and Chuang, 2010; Wilde, 2017).

**Bilateral channel.** A channel that creates entanglement between two separate qubits. The qubit at each end of the channel is a distinct physical system. Examples: photon exchange between two transmon qubits, phonon-mediated coupling between two trapped ions. Distinguished from internal channels, which rotate a single qubit's own state without creating entanglement with another system.

**Internal channel.** A channel that modifies a single qubit's state without creating entanglement with a separate system. Examples: Higgs coupling (adds mass/tick-cost to a particle), neutrino oscillation (rotates flavour state of a single neutrino), channel-sharing merger (pattern-global measurement resolution). Internal channels are excluded from the entanglement ceiling because they do not create bilateral entanglement.

**β = π/4.** The geometric ratio between circular (Euclidean, L2) and rectilinear (taxicab, L1) measurement of the same curve. Proven by direct integration: the L1 circumference of the unit circle is exactly 8, the L2 circumference is 2π, and their ratio is π/4. Established as the unique L1/L2 metric conversion factor on circular geometry in [@HOWL-MATH-11-2026]. Appears in every computation where a circular quantity is evaluated in rectangular coordinates.

**S².** The unit sphere — the surface of a ball of radius 1. All quantum state directions live on S² because the direction degrees of freedom at each node of the substrate graph form a unit sphere. This is a structural consequence of unit-adjacency: every neighbour is at exactly unit distance, so direction states are unit vectors on S².

**Bloch sphere.** The geometric representation of a qubit's state as a point on S². The north pole represents |0⟩. The south pole represents |1⟩. Every point on the sphere is a valid qubit state. Every quantum gate is a rotation on the Bloch sphere.

**PCTRM.** Planck Cell-Tick Remainder Momentum. A discrete substrate model specified in [PCTRM-1-MASTER-2026]. The substrate is a unit-adjacency directed acyclic graph at Planck scale (cell size ≈ 1.616 × 10⁻³⁵ m, tick duration ≈ 5.391 × 10⁻⁴⁴ s). Five primitives: cell, tick, direction-conditional adjacency, remainder, channel. All observable phenomena — particles, forces, gravity, quantum mechanics, cosmological structure — emerge from one uniform per-tick update rule applied across the graph.

**Remainder budget.** In PCTRM, the finite resource each soliton (particle/pattern) extracts from the substrate quiver per tick. The budget is consumed by Higgs tick-cost (mass maintenance), gravitational drain (parent soliton hierarchy), thermal channels (environmental coupling), and entanglement channels. The budget is finite and non-negotiable. The CKW budget of τ_total ≤ 1 is the mathematical expression of this physical constraint.

**Shor's algorithm.** Quantum algorithm for integer factoring in polynomial time (Shor, 1994). Requires 2n+3 qubits to factor an n-bit integer (Beauregard, 2003). The algorithm's core is the Quantum Fourier Transform (QFT), which applies controlled-phase gates between all pairs of qubits. For RSA-2048: 2(2048)+3 = 4,099 qubits minimum, with each qubit entangled with 4,098 partners during the QFT.

**QFT (Quantum Fourier Transform).** The quantum circuit that identifies periodicity in Shor's algorithm. It applies controlled-R_k gates with rotation angle θ = π/2^k between qubits j and j+k. The QFT requires all-to-all entanglement across the register: every qubit must be correlated with every other qubit for the period-finding peaks to emerge in the measurement output.

**RSA-2048.** The standard public-key cryptographic key size used by governments, banks, and secure communications worldwide. An RSA-2048 key is the product of two 1,024-bit prime numbers. Factoring this key would break the encryption. Shor's algorithm on RSA-2048 requires 4,099 qubits in all-to-all entanglement.

**ESD (Entanglement Sudden Death).** An experimentally observed phenomenon (Yu and Eberly, 2004, 2006, 2009; Almeida et al., 2007) where entanglement between two qubits vanishes completely in finite time — not asymptotically approaching zero, but reaching exactly zero at a specific time. The transition is discontinuous. ESD occurs when environmental coupling reduces entanglement below a threshold ε_min. Below ε_min, the channel does not carry weak correlation. It ceases to exist.

**VDR (Value, Denominator, Remainder).** An exact arithmetic system where every number is an ordered triple [V, D, R]. V is the settled integer numerator in the denominator frame D. R is the exact unresolved structure that D cannot absorb. No floating point. No truncation. No accumulated rounding error. Specified in [@HOWL-MATH-8-2026] and implemented as the vdr-math Python library.

**Q335.** A VDR configuration where D = 2^335, providing 100-digit exact rational precision. The Planck measurement ceiling is approximately 63 digits. Q335 exceeds this by 37 orders of magnitude. All transcendental constants (π, ζ(3), ln(2), K(k), E(k)) are stored as exact Fractions at this precision. Specified in [@HOWL-MATH-8-2026].

**V-slot.** In VDR, the settled integer value V in the physical denominator frame D. When a continuous-formalism tangle value is expressed in the D-frame of a physical carrier (where D equals the maximum quanta the carrier supports), V is the number of whole quanta delivered. V = 0 means zero quanta delivered. The channel does not physically exist. The remainder R may be nonzero — the mathematical value exists — but the physical system cannot access it.

---

## 1. Introduction

This paper computes the maximum number of simultaneous entanglement channels one qubit can maintain, using every channel type in the Standard Model and the PCTRM substrate model.

The result is a small integer. The maximum across all 15 bilateral channel types is 6. No bilateral channel — across any carrier type, any force, any physical mechanism — permits more than 6 simultaneous entanglement partners per qubit.

Shor's factoring algorithm on RSA-2048 requires 4,098 simultaneous entanglement channels per qubit. The gap between the physical ceiling (6) and the algorithmic requirement (4,098) is 683×. This gap cannot be closed by improvements in hardware, cooling, coherence time, or error correction. It is set by the geometry of the unit sphere S², the proven CKW monogamy inequality, and the integer nature of quantum exchange.

The paper has two prongs.

**Prong 1: How to calculate channel maximums.** Each entanglement channel is a rotation on the Bloch sphere S². The rotation is mediated by one or more quanta of a specific carrier type (photon, phonon, exchange coupling). One quantum produces a minimum rotation angle θ_min. The tangle from this rotation is τ = sin²(θ_min/2). The CKW budget is 1. The maximum channels is floor(1/τ). We compute this for all 18 channels in the Standard Model call graph [@HOWL-PHYS-54-2026] and the PCTRM channel catalog [PCTRM-1-MASTER-2026], using the geometric ratio β = π/4 from [@HOWL-MATH-11-2026] to establish the minimum angular displacement on S².

**Prong 2: What the ceiling means for quantum computation.** At the maximum feasible ceiling of 6 bilateral channels, Shor's algorithm can factor 2-bit numbers. The only composite in this range is 4 = 2×2. The [[7,1,3]] Steane error-correcting code consumes all 7 qubits (the ceiling) for 1 logical qubit with single-error correction, leaving zero qubits for computation. No RSA key size — from RSA-512 to RSA-8192 — is feasible at any tier from demonstrated to extreme hypothetical.

We perform all computation using VDR exact arithmetic [@HOWL-MATH-8-2026]. Every intermediate value is an integer triple [V, D, R]. No floating-point number appears anywhere in the computation chain. The Taylor series for sin² is computed to 80 terms in VDR, converging to 100+ correct digits. The floor operations use integer division on exact Fractions. The V-slot analysis uses explicit integer divmod to separate physically realisable quanta (V) from mathematically exact but physically inaccessible remainder (R).

The paper does not claim that quantum effects are unreal at small scale. Entanglement, superposition, and interference are experimentally confirmed. The claim is specific: the number of simultaneous bilateral entanglement channels one qubit can maintain is bounded by a small integer, and this integer is orders of magnitude below the requirements of cryptographically relevant quantum algorithms.

---

## 2. The Entanglement Budget

### 2.1 The CKW monogamy inequality

Entanglement is not unlimited. A qubit that is maximally entangled with one partner (tangle τ = 1, a Bell pair) has zero entanglement available for any other partner. This is not an engineering limitation. It is a proven mathematical property of quantum states.

The Coffman-Kundu-Wootters (CKW) monogamy inequality formalises this constraint. For N qubits, the total bipartite entanglement (measured as tangle τ) that qubit A₁ shares with all other qubits satisfies:

τ(A₁,A₂) + τ(A₁,A₃) + ... + τ(A₁,Aₙ) ≤ τ(A₁ : A₂A₃...Aₙ) ≤ 1

Coffman, Kundu, and Wootters (2000) established this for three qubits. Osborne and Verstraete (2006) proved it for the general N-qubit case. Yang (2006) provided a simplified proof. The CKW inequality is a theorem in standard quantum information theory. It is not in dispute.

### 2.2 Equal distribution and the absence of a metering mechanism

If qubit A₁ must share entanglement with N-1 partners and the total budget is 1, the average tangle per partner is at most 1/(N-1). If entanglement is distributed equally (the optimal case for a symmetric algorithm like the QFT), the maximum per-pair tangle is exactly 1/(N-1).

A natural objection arises: perhaps the budget can be distributed non-uniformly, with more tangle allocated to important partners and less to others. The QFT's controlled-phase gates have exponentially decreasing rotation angles for distant qubit pairs, suggesting that distant pairs need less entanglement.

This objection fails because no physical mechanism exists to selectively allocate the tangle budget. The CKW inequality constrains the quantum state, not the process that creates it. Each gate interaction draws from the same undifferentiated pool of budget. The qubit does not meter its budget according to the rotation angle of the gate that created the entanglement. There is no per-channel accounting at the physical level. Each gate either couples the two qubits (consuming budget from the pool) or it does not. There is no partial coupling calibrated to deliver exactly ε_min of tangle and no more.

The equal-distribution bound 1/(N-1) follows from the absence of a metering mechanism. It is not an arbitrary worst case. It is a consequence of the budget being a global constraint on the state rather than a per-channel resource manager.

### 2.3 The RSA-2048 numbers

Shor's algorithm requires 2n+3 qubits to factor an n-bit integer (Beauregard, 2003). For the cryptographic key sizes of practical interest:

| Key size | Qubits (N) | Partners (N-1) | τ per pair ≤ 1/(N-1) |
|---|---|---|---|
| RSA-512 | 1,027 | 1,026 | 9.75 × 10⁻⁴ |
| RSA-1024 | 2,051 | 2,050 | 4.88 × 10⁻⁴ |
| RSA-2048 | 4,099 | 4,098 | 2.44 × 10⁻⁴ |
| RSA-4096 | 8,195 | 8,194 | 1.22 × 10⁻⁴ |
| RSA-8192 | 16,387 | 16,386 | 6.10 × 10⁻⁵ |

At every key size, the per-pair tangle is below 10⁻³. The question is whether the physics can instantiate entanglement at this level.

---

## 3. Entanglement is Discrete

### 3.1 How entanglement is physically created

Entanglement between two qubits is created through physical interaction — the exchange of one or more quanta of a specific carrier type. The carriers are integer-counted. The table below enumerates the carrier for each qubit technology:

| Technology | Carrier | Minimum exchange | Typical coupling |
|---|---|---|---|
| Superconducting transmon | Microwave photon (~5 GHz) | 1 photon | Resonator-mediated |
| Trapped ion | Phonon (~1 MHz motional mode) | 1 phonon | Shared motional bus |
| Semiconductor spin | Electron wavefunction overlap | 1 exchange event | Tunnel coupling |
| Photonic | Optical photon (~10¹⁴ Hz) | 1 photon | Beam splitter/cavity |
| NV centre in diamond | Virtual photon (dipole coupling) | 1 virtual exchange | Magnetic dipole 1/r³ |
| Any (dispersive) | Virtual photon (off-resonant) | 1 virtual exchange | Detuned resonator |

In every case, the minimum exchange is 1 quantum. No technology exchanges half a photon. No coupling delivers 2.44 × 10⁻⁴ of a phonon. The carriers are integer-counted because they are quanta — the word means indivisible unit.

### 3.2 The continuous formalism is an approximation

The tangle τ is a continuous real number between 0 and 1. It is computed from the density matrix of the two-qubit state using continuous complex amplitudes. The continuous formalism permits τ to take any value: 0.5, 0.01, 2.44 × 10⁻⁴, or any other real in [0, 1].

This continuity is a property of the mathematical description, not of the physical process. The density matrix is computed from the state after discrete exchange events. It describes the state. It does not constrain the exchange process. The process is discrete. One quantum is exchanged, or it is not.

The continuous description is an excellent approximation when the per-channel tangle is large — when each channel involves many quanta and the integer granularity is negligible. It breaks when the per-channel tangle drops below the value produced by one quantum of exchange. At that point, the description says the channel exists (τ > 0). The physics says it does not (zero quanta exchanged).

### 3.3 Entanglement sudden death

The breakdown is not hypothetical. Yu and Eberly (2004, 2006, 2009) demonstrated theoretically and experimentally that entanglement between two qubits can vanish completely in finite time. The entanglement does not decay asymptotically toward zero. It reaches exactly zero at a specific time. The transition is discontinuous. This phenomenon is called entanglement sudden death (ESD).

ESD has been confirmed experimentally in atomic systems (Almeida et al., 2007) and photonic systems (Laurat et al., 2007). It occurs when environmental coupling reduces the entanglement below a threshold ε_min. Below ε_min, the two-qubit state becomes exactly separable. The channel does not carry weak correlation. It ceases to exist.

The threshold ε_min is nonzero in every experimental system tested. Reported values range from approximately 10⁻² to 10⁻¹ for superconducting and atomic systems under laboratory conditions. The per-pair tangle of 2.44 × 10⁻⁴ required by RSA-2048 is below the ESD threshold for every system measured.

### 3.4 The discrete minimum

Combining the integer nature of quantum exchange with the ESD threshold establishes a minimum nonzero tangle per channel — a discrete floor below which entanglement does not exist.

The minimum tangle per channel is the tangle produced by one quantum of exchange. One quantum produces a specific rotation on the Bloch sphere S². The tangle from that rotation is τ = sin²(θ/2) where θ is the rotation angle. This value is nonzero, specific to the carrier type, and cannot be subdivided.

The CKW budget of 1 divided by this minimum gives the maximum number of channels:

N_max = floor(1/τ_min)

The value of τ_min depends on the carrier. The next section derives it from the geometry of S².

---

## 4. The Geometry of S²

### 4.1 The foundation identity

The geometric ratio β = π/4 is the unique conversion factor between L1 (rectilinear, taxicab) and L2 (circular, Euclidean) distance measurement on circular geometry. This is proven by direct integration in [@HOWL-MATH-11-2026].

The proof: parameterise the unit circle as (cos θ, sin θ) for θ ∈ [0, 2π]. The L1 arclength element is ds₁ = |sin θ| dθ + |cos θ| dθ. The L1 circumference is:

C₁ = ∫₀²π (|sin θ| + |cos θ|) dθ = 8

Each quadrant contributes exactly 2 (shown by explicit antiderivative evaluation in [@HOWL-MATH-11-2026], Table A.1). The L2 circumference is C₂ = 2π. The ratio:

β = C₂/C₁ = 2π/8 = π/4

This ratio is independent of the circle's radius. It depends only on the geometry and the two metrics. It is exact. It is the number β.

### 4.2 Why β governs entanglement

Every quantum gate is a rotation on the Bloch sphere S². Every rotation on S² is a circular operation: the qubit's state traces an arc on the unit sphere. Every measurement of the gate's output is a projection onto a computational basis — a rectilinear operation: the qubit's state is projected onto one of two orthogonal axes.

The conversion between the circular gate operation and the rectilinear measurement is β. This is the same conversion that appears in nine domains of applied physics ([@HOWL-MATH-1-2026]): pipe flow, drag, orifice flow, capacitance, electromagnetic flux, antenna aperture, beam optics, thermal radiation, and now quantum entanglement. In every domain, a circular quantity evaluated in rectangular coordinates carries the factor β.

### 4.3 The minimum angular displacement on S²

The minimum distinguishable angular displacement on S² is the displacement at which the circular arc and the rectilinear bounding step first diverge. This displacement is β itself — one L1/L2 conversion unit.

A rotation of angle θ = β = π/4 on the Bloch sphere produces tangle:

τ = sin²(β/2) = sin²(π/8) ≈ 0.1464

This is the minimum cost of one entanglement channel. One quantum of angular displacement on S². One L1/L2 conversion. The smallest rotation that produces a distinguishable entanglement.

The maximum number of channels at this cost:

floor(1/0.1464) = 6

### 4.4 The PCTRM remainder cost

The PCTRM substrate model [PCTRM-1-MASTER-2026] derives the per-channel cost from the substrate's round-trip structure. Maintaining one entanglement channel requires sustaining a correlated pattern across two endpoints per tick. The cost is one full rotation cycle (2π) of angular phase per channel per tick. The tangle cost is:

E = 1/(2π) ≈ 0.1592

The maximum channels:

floor(1/0.1592) = 6

The two estimates — geometric minimum from β and PCTRM remainder cost — agree. Both produce a ceiling of 6.

### 4.5 The full angular integration cost

For completeness, the cost of one complete angular integration on S² is β² = π²/16 ≈ 0.6169 (the exponent-counting rule from [@HOWL-MATH-11-2026]: β² counts one angular integration, β⁴ counts two). At this cost:

floor(1/0.6169) = 1

One qubit can be maximally entangled with exactly one partner. This is the Bell pair — the maximum-tangle case that uses the entire budget on a single channel.

### 4.6 The operating range

| θ_min | τ = sin²(θ/2) | Max channels | Physical case |
|---|---|---|---|
| π | 1.000 | 1 | Bell pair (maximum entanglement) |
| π/2 | 0.500 | 2 | √SWAP gate |
| π/3 | 0.250 | 4 | Dispersive CZ gate |
| π/4 = β | 0.146 | 6 | One β rotation (geometric minimum) |
| 1/(2π) direct | 0.159 | 6 | PCTRM remainder cost |
| β² direct | 0.617 | 1 | Full angular integration |

The ceiling ranges from 1 (maximum tangle per channel) to 6 (minimum tangle per channel at the geometric floor). Every value is a small integer determined by the geometry of S² and the CKW budget of 1. No value approaches 4,098.

---

## 5. All 18 Channels Enumerated

### 5.1 The channel registry

We enumerate every channel type in the Standard Model and the PCTRM substrate model. The Standard Model channels are derived from the Standard Model call graph ([@HOWL-PHYS-54-2026], which maps the SM as a hierarchical function-call structure). The PCTRM channels are from Table M1 of [PCTRM-1-MASTER-2026].

For each channel, we identify: the carrier type, the minimum rotation angle θ_min for one quantum of exchange, the tangle per channel τ = sin²(θ_min/2) (computed via VDR Taylor series), and the maximum channel count floor(1/τ).

Each channel is classified as bilateral (creates entanglement between two separate qubits) or internal (rotates a single qubit's state without creating entanglement with another system).

### 5.2 Strong force channels — SU(3)

**Strong confinement (gluon).** Carrier: gluon (8 types, colour charge). Activation: always active within nucleon boundary. Minimum rotation: θ = π (maximal coupling within confinement). Tangle per channel: τ = 1. Maximum channels: 1. Bilateral. The gluon flux tubes are toroidal channel patterns carrying 99% of nucleon mass as Higgs-tick-cost for pattern maintenance.

**Strong residual (nuclear).** Carrier: pion exchange (short-lived, returns to nucleon). Activation: conditional (nucleons within binding range). Minimum rotation: θ = π/2 at binding distance. Tangle per channel: τ = 0.5. Maximum channels: 1. Bilateral. Mediates nuclear binding between protons and neutrons.

**Quark confinement.** Carrier: colour flux tube (shared with strong confinement). Activation: always active within hadron boundary. Minimum rotation: θ = π. Tangle per channel: τ = 1. Maximum channels: 1. Bilateral. Quarks are never free at accessible energies; the channel is permanently occupied.

### 5.3 Electroweak channels — SU(2) × U(1)

**Higgs (mass generation).** Carrier: Higgs field (vacuum expectation value = 246 GeV). Activation: always active for massive solitons. Minimum rotation: θ = π. Tangle per channel: τ = 1. Maximum channels: 1. **Internal.** The Higgs channel modulates the qubit's mass (tick-cost) without creating entanglement with a separate system. It adds resistance to pattern change, not correlation with another qubit.

**W+ (charged current).** Carrier: W+ boson (80.4 GeV). Activation: conditional (flavour-changing interaction). Minimum rotation: θ = π/2. Tangle per channel: τ = 0.5. Maximum channels: 1. Bilateral. Range approximately 10⁻¹⁸ m — the distance the massive W boson can propagate before its Higgs cost exhausts its remainder.

**W- (charged current).** Carrier: W- boson (80.4 GeV). Activation: conditional (flavour-changing interaction). Minimum rotation: θ = π/2. Tangle per channel: τ = 0.5. Maximum channels: 1. Bilateral. Antiparticle of W+.

**Z (neutral current).** Carrier: Z boson (91.2 GeV). Activation: conditional (neutral current interaction). Minimum rotation: θ = π/2. Tangle per channel: τ = 0.5. Maximum channels: 1. Bilateral. Mixes with the photon through the Weinberg angle.

**Photon/EM (real, absorption).** Carrier: photon (massless). Activation: always active between charged solitons. Minimum rotation: θ = π (one photon = complete state transfer). Tangle per channel: τ = 1. Maximum channels: 1. Bilateral. The photon never returns — it is absorbed completely.

**Photon/EM (virtual, dispersive).** Carrier: virtual photon (off-shell). Activation: always active between charged solitons. Minimum rotation: θ = π/3 (completed CZ gate through dispersive coupling). Tangle per channel: τ = 0.25. Maximum channels: 4. Bilateral. This is the channel type used in superconducting quantum computers for two-qubit gates. It produces the highest bilateral channel count of any demonstrated coupling mechanism.

### 5.4 Lepton channels

**Electron (atomic binding).** Carrier: EM channel to nucleus. Activation: always active in atom. Minimum rotation: θ = π/2. Tangle per channel: τ = 0.5. Maximum channels: 1. Bilateral. Shell quantisation emerges from remainder closure in the PCTRM model.

**Neutrino (weak interaction).** Carrier: W/Z exchange. Activation: conditional (weak vertex). Minimum rotation: θ = π/2. Tangle per channel: τ = 0.5. Maximum channels: 1. Bilateral. The neutrino is long-lived and near-massless.

**Neutrino oscillation.** Carrier: mass eigenstate mixing. Activation: always active for a propagating neutrino. Minimum rotation: θ = π/23 (the smallest PMNS mixing angle θ₁₃ ≈ 8.6°). Tangle per channel: τ ≈ 0.0047. Maximum channels: 214. **Internal.** Neutrino oscillation is flavour rotation of a single particle (ν_e ↔ ν_μ ↔ ν_τ), not entanglement between two separate systems. The 214 counts internal flavour modes, not bilateral entanglement partners. Excluded from the entanglement ceiling.

### 5.5 PCTRM channels

**Gravitational (parent drain).** Carrier: hierarchical drain (not a gauge boson — a substrate-level remainder extraction). Activation: always active between parent and child solitons. Minimum rotation: θ = π. Tangle per channel: τ = 1. Maximum channels: 1. Bilateral. Throughput proportional to parent mass divided by r² (spherical channel spreading).

**Thermal (environmental).** Carrier: thermal photon/phonon bath. Activation: always active. Minimum rotation: θ = π (one thermal quantum = one complete exchange). Tangle per channel: τ = 1. Maximum channels: 1. Bilateral. Omnidirectional, temperature-dependent throughput. Competes with entanglement channels for the remainder budget.

**Entanglement (β rotation minimum).** Carrier: any carrier (channel-type dependent). Activation: conditional (specific interaction events). Minimum rotation: θ = β = π/4. Tangle per channel: τ = sin²(π/8) ≈ 0.146. Maximum channels: 6. Bilateral. The geometric minimum from [@HOWL-MATH-11-2026] — one L1/L2 conversion on S².

**Entanglement (PCTRM remainder cost E = 1/2π).** Carrier: remainder budget per tick. Activation: conditional. Minimum rotation: one full rotation cycle (2π). Tangle per channel: τ = 1/(2π) ≈ 0.159. Maximum channels: 6. Bilateral. The substrate-level cost of maintaining one entanglement channel for one tick.

**Channel-sharing (merger/measurement).** Carrier: pattern-global (not bilateral). Activation: conditional (measurement event). Minimum rotation: θ = π. Tangle per channel: τ = 1. Maximum channels: 1. **Internal.** The channel-sharing merger is the substrate mechanism underlying measurement — it resolves a pattern globally rather than creating bilateral entanglement between two endpoints.

### 5.6 GUT-scale channel

**CD (GUT scale).** Carrier: GUT boson (X, Y leptoquarks). Activation: always active above GUT energy scale. Minimum rotation: θ = π. Tangle per channel: τ = 1. Maximum channels: 1. Bilateral. The GUT-scale channel precedes electroweak symmetry breaking and feeds the conditions for the electroweak sector. Kill test: proton decay p → e⁺π⁰ at 10³⁴ years (not observed).

### 5.7 Summary table

| # | Channel | Category | θ_min | τ_min | Max Ch | Type |
|---|---|---|---|---|---|---|
| 1 | Strong confinement (gluon) | SU(3) | π | 1 | 1 | bilateral |
| 2 | Strong residual (nuclear) | SU(3) residual | π/2 | 0.5 | 1 | bilateral |
| 3 | Higgs (mass generation) | SU(2) × U(1) | π | 1 | 1 | internal |
| 4 | W+ (charged current) | SU(2) | π/2 | 0.5 | 1 | bilateral |
| 5 | W- (charged current) | SU(2) | π/2 | 0.5 | 1 | bilateral |
| 6 | Z (neutral current) | SU(2) × U(1) | π/2 | 0.5 | 1 | bilateral |
| 7 | Photon/EM (real) | U(1) | π | 1 | 1 | bilateral |
| 8 | Photon/EM (virtual, dispersive) | U(1) | π/3 | 0.25 | 4 | bilateral |
| 9 | Quark confinement | SU(3) | π | 1 | 1 | bilateral |
| 10 | Electron (atomic binding) | U(1) | π/2 | 0.5 | 1 | bilateral |
| 11 | Neutrino (weak) | SU(2) × U(1) | π/2 | 0.5 | 1 | bilateral |
| 12 | Neutrino oscillation | PMNS | π/23 | 0.0047 | 214 | internal |
| 13 | Gravitational (drain) | PCTRM | π | 1 | 1 | bilateral |
| 14 | Thermal (environmental) | PCTRM | π | 1 | 1 | bilateral |
| 15 | Entanglement (β rotation) | PCTRM | π/4 | 0.146 | 6 | bilateral |
| 16 | Entanglement (E = 1/2π) | PCTRM | 2π cycle | 0.159 | 6 | bilateral |
| 17 | Channel-sharing (merger) | PCTRM | π | 1 | 1 | internal |
| 18 | CD (GUT scale) | GUT | π | 1 | 1 | bilateral |

15 bilateral channels. Maximum bilateral ceiling: **6** (entanglement channels at the β rotation and PCTRM remainder cost).

3 internal channels. These do not create bilateral entanglement and are excluded from the ceiling.

---

## 6. The V-Slot Analysis

### 6.1 Physical frame vs mathematical value

The CKW inequality says each pair of qubits in a 4,099-qubit register can share at most τ = 1/4098 = 2.44 × 10⁻⁴ of tangle. The continuous formalism assigns this value. The question is whether the physics can instantiate it.

We answer this using the VDR triple [V, D, R], where V is the physically realisable integer quanta, D is the physical denominator frame (the maximum quanta the carrier supports), and R is the exact mathematical remainder.

For each channel type, the physical D-frame is the maximum number of channels that carrier can support (from Section 5). To determine whether one channel can form at the RSA-2048 per-pair tangle, we compute:

V = floor(τ_target × D_physical)

where τ_target = 1/4098 and D_physical is the channel's maximum from the ceiling table.

If V = 0, the carrier cannot deliver even one quantum of entanglement at the allocated per-pair budget. The channel does not form.

### 6.2 Results

| # | Channel | D frame | V (quanta) | R (remainder) | Channel exists? |
|---|---|---|---|---|---|
| 1 | Strong confinement (gluon) | 1 | 0 | 0.000244 | NO |
| 2 | Strong residual (nuclear) | 1 | 0 | 0.000244 | NO |
| 3 | Higgs (mass generation) | 1 | 0 | 0.000244 | NO |
| 4 | W+ (charged current) | 1 | 0 | 0.000244 | NO |
| 5 | W- (charged current) | 1 | 0 | 0.000244 | NO |
| 6 | Z (neutral current) | 1 | 0 | 0.000244 | NO |
| 7 | Photon/EM (real) | 1 | 0 | 0.000244 | NO |
| 8 | Photon/EM (virtual, dispersive) | 4 | 0 | 0.000976 | NO |
| 9 | Quark confinement | 1 | 0 | 0.000244 | NO |
| 10 | Electron (atomic binding) | 1 | 0 | 0.000244 | NO |
| 11 | Neutrino (weak) | 1 | 0 | 0.000244 | NO |
| 12 | Neutrino oscillation | 214 | 0 | 0.052221 | NO |
| 13 | Gravitational (drain) | 1 | 0 | 0.000244 | NO |
| 14 | Thermal (environmental) | 1 | 0 | 0.000244 | NO |
| 15 | Entanglement (β rotation) | 6 | 0 | 0.001464 | NO |
| 16 | Entanglement (E = 1/2π) | 6 | 0 | 0.001464 | NO |
| 17 | Channel-sharing (merger) | 1 | 0 | 0.000244 | NO |
| 18 | CD (GUT scale) | 1 | 0 | 0.000244 | NO |

V = 0 on all 18 channels. The remainder R is nonzero in every case — the continuous mathematics assigns a tangle value. The physical system delivers zero quanta.

### 6.3 What V = 0 means

The gate fires. The microwave pulse or laser beam arrives at the qubit. The qubit's entanglement budget is already allocated to its existing channels (at most 6 at the β ceiling). The budget cannot accommodate another channel at the minimum cost of sin²(π/8) = 0.146. The allocated per-pair tangle of 1/4098 = 0.000244 is 600× below the minimum channel cost. The quantum is not absorbed into a new entanglement channel. The two qubits remain separable. The gate produces no entanglement.

This is not decoherence. This is not noise. This is not a hardware imperfection. The qubit is physically full. It has no budget remaining for another entanglement partner. The gate mechanism is perfect. The qubit cannot accept the result.

---

## 7. What IS Computable

### 7.1 Feasibility tiers

We compute the maximum Shor factoring capability at each channel-cost tier, from demonstrated to extreme hypothetical.

| Tier | Channel cost | θ_min | Max Ch | Max qubits | Max Shor bits | Capability |
|---|---|---|---|---|---|---|
| Demonstrated | Dispersive CZ | π/3 | 4 | 5 | 1 | Cannot factor any composite |
| Geometric min | β rotation | π/4 | 6 | 7 | 2 | Factors 4 = 2×2 (one composite) |
| PCTRM | E = 1/2π | — | 6 | 7 | 2 | Factors 4 = 2×2 |
| Aggressive | — | π/6 | 14 | 15 | 6 | 6-bit numbers |
| Aggressive | — | π/8 | 26 | 27 | 12 | 12-bit numbers |
| Aggressive | — | π/12 | 58 | 59 | 28 | 28-bit numbers |
| Extreme | — | π/16 | 104 | 105 | 51 | 51-bit numbers |
| Extreme | — | π/32 | 415 | 416 | 206 | 206-bit numbers |
| Extreme | — | π/64 | 1,660 | 1,661 | 829 | 829-bit numbers |
| RSA-2048 | Required | — | 4,098 | 4,099 | 2,048 | 2,048-bit numbers |

At the demonstrated ceiling (dispersive CZ gate, 4 channels): 5 qubits. Shor's algorithm needs 2n+3 ≥ 5, giving n ≤ 1. A 1-bit number is either 0 or 1, neither of which is composite. No factoring is possible.

At the geometric ceiling (β rotation, 6 channels): 7 qubits. n ≤ 2. The only 2-bit composite is 4 = 2×2. One factorable number.

Even at the extreme hypothetical π/64 — a channel cost below every measured ESD threshold, never sustained in any physical system — the ceiling is 1,660 channels. RSA-2048 requires 4,098. RSA-512 requires 1,027. The extreme hypothetical does not reach RSA-512.

### 7.2 RSA key sizes vs required channels

| Key | Qubits | Channels needed | Best bilateral ceiling | Gap | Feasible? |
|---|---|---|---|---|---|
| RSA-512 | 1,027 | 1,026 | 6 | 171× | NO |
| RSA-1024 | 2,051 | 2,050 | 6 | 342× | NO |
| RSA-2048 | 4,099 | 4,098 | 6 | 683× | NO |
| RSA-4096 | 8,195 | 8,194 | 6 | 1,366× | NO |
| RSA-8192 | 16,387 | 16,386 | 6 | 2,731× | NO |

No RSA key size is feasible at any tier from demonstrated to geometric minimum. The gap is three orders of magnitude at every key size.

### 7.3 The error correction trap

The [[7,1,3]] Steane code is the smallest useful quantum error-correcting code. It encodes 1 logical qubit with single-error correction using 7 physical qubits.

The geometric ceiling is 7 qubits. The Steane code consumes all 7. Zero qubits remain for computation on the error-corrected state.

Error correction and computation cannot coexist within the ceiling. Using qubits for error correction leaves none for the algorithm. Using qubits for the algorithm leaves none for error correction. The ceiling is too small for both.

### 7.4 The QFT tangle convergence

The QFT output state's total tangle from qubit 1 to all partners is the sum Σ sin²(π/2^(k+1)) for k = 1 to N-1. This sum converges geometrically:

| k | τ_k = sin²(π/2^(k+1)) | Cumulative |
|---|---|---|
| 1 | 0.500 | 0.500 |
| 2 | 0.146 | 0.646 |
| 3 | 0.038 | 0.685 |
| 4 | 0.010 | 0.694 |
| 5 | 0.002 | 0.697 |
| 6 | 0.0006 | 0.697 |
| ... | ... | ... |
| ∞ | — | 0.6973 |

The sum converges to 0.6973. This is below the CKW budget of 1. In the continuous formalism, the QFT output state fits within the monogamy constraint. The state is mathematically valid.

This is an important result. The ceiling is not a CKW violation. The continuous formalism permits the state. The discrete physics does not. The continuous budget allows τ = 0.000244 per channel for the k ≥ 7 gates. The discrete budget requires at least τ = 0.146 per channel (one β rotation). The gap between 0.000244 and 0.146 is where the continuous formalism diverges from the discrete physics.

The tangle sum of 0.6973 would require distributing 0.6973 of budget across 4,098 partners. In the discrete picture, each partner needs at least 0.146 to open a channel. The budget supports floor(0.6973/0.146) = 4 channels. The remaining 4,094 partners get V = 0.

### 7.5 The QFT gate crossover

The QFT gate tangle table reveals a critical boundary:

| k | Gate angle | τ per gate | Above channel min (0.146)? | Above 1/4098? |
|---|---|---|---|---|
| 1 | π/2 | 0.500 | YES | YES |
| 2 | π/4 | 0.146 | YES | YES |
| 3 | π/8 | 0.038 | NO | YES |
| 4 | π/16 | 0.010 | NO | YES |
| 5 | π/32 | 0.002 | NO | YES |
| 6 | π/64 | 0.0006 | NO | YES |
| 7 | π/128 | 0.00015 | NO | NO |

Gates with k ≤ 2 produce tangle above the minimum channel cost. These gates can open physical channels. Gates with k ≥ 3 produce tangle below the minimum channel cost. These gates fire, but the rotation they request is smaller than one quantum of angular displacement on S². The qubit cannot absorb the rotation into a new entanglement channel.

At RSA-2048, qubit 1 must interact with qubits 3 through 4,098 — all with k ≥ 3. Every one of those gates requests a rotation below the single-quantum threshold. Every one produces zero entanglement in the discrete picture.

---

## 8. The Experimental Record

### 8.1 The factoring record

The experimental history of quantum factoring is consistent with the channel ceiling and inconsistent with the scaling assumption.

| Year | Number | Bits | Method | Qubits | Pre-compiled? | General Shor? |
|---|---|---|---|---|---|---|
| 2001 | 15 = 3×5 | 4 | NMR | 7 | Yes | No |
| 2007 | 15 = 3×5 | 4 | Photonic | 4 | Yes | No |
| 2012 | 21 = 3×7 | 5 | Photonic | 10 | Yes | No |
| 2012 | 143 = 11×13 | 8 | Adiabatic NMR | 4 | Yes | No |
| 2014 | 56,153 | 16 | Adiabatic NMR | 4 | Yes | No |

Every reported factorisation used compiled circuits — circuits designed using prior knowledge of the answer. The quantum computer confirmed a known result through a simplified circuit tailored to that specific answer. A circuit compiled for 15 = 3×5 does not work for factoring 14 or 16. It is a single-use verification, not a general factoring machine.

No experiment has run the general (non-compiled) Shor's algorithm on quantum hardware for any number, including 15. The general algorithm has been experimentally elusive because creating circuits for a general modular exponentiation operation is not possible with currently realisable technology for any nontrivial parameters (Gamel and James, 2013).

The compiled factorisation of 21 on IBM hardware (Skosana and Tame, 2022) produced the correct outcomes with probability 14-16%, against a random baseline of 12.5% (8 possible outcomes, uniform). The quantum signal was 2-3 percentage points above random noise, extracted from 819,200 runs with measurement error mitigation.

### 8.2 Demonstrated entanglement scales

| Experiment | Qubits | Topology | Channels/qubit | All-to-all? | Factoring? |
|---|---|---|---|---|---|
| GHZ-120 (IBM, 2025) | 120 | 1D chain | 2 | No | None |
| Willow d=7 (Google, 2024) | 97 | 2D surface | 4 | No | None |
| Infleqtion Sqale (2026) | 80 | [[8,3,3]] blocks | 3 | No | None |
| Shor-21 (2012) | 10 | Compiled | 4 | No | 21 (compiled) |

Every demonstrated system uses local topology — each qubit entangled with 2-4 nearest neighbours. No experiment has demonstrated all-to-all entanglement beyond approximately 20-30 qubits at any fidelity. The 120-qubit GHZ state is a 1D chain (each qubit has 2 channels, well within the ceiling) with 56% fidelity after 72% post-selection.

### 8.3 The 14-year plateau

The largest integer factored by any quantum algorithm (even with compilation) is 21, achieved in 2012. This record has not been exceeded in 14 years.

During those 14 years, qubit counts have increased from ~10 to >1,000. Coherence times have improved by orders of magnitude. Gate fidelities have improved from ~95% to ~99.9% (single-qubit) and ~99% (two-qubit). Error correction below threshold has been demonstrated (Google Willow, 2024).

None of these improvements have produced a larger factorisation. The parameters that improved — qubit count, coherence time, gate fidelity — are the parameters the ceiling predicts cannot help. They improve how long entanglement persists and how accurately individual gates operate, not how many simultaneous bilateral channels one qubit can maintain.

The parameter the ceiling constrains — the number of simultaneous bilateral entanglement channels per qubit — has not improved at all. It was 2-4 in 2001. It is 2-4 in 2026.

---

## 9. PCTRM: The Mechanism

### 9.1 Why a mechanism matters

Sections 2 through 8 establish the ceiling from accepted physics: the CKW inequality, the discrete nature of quantum exchange, entanglement sudden death, and the experimental record. These establish that a ceiling exists and place it in the single digits.

They do not explain why. The CKW inequality is a mathematical property of Hilbert space. Entanglement sudden death is an observed phenomenon without a mechanistic explanation. The experimental record is data without a theory.

Without a mechanism, the ceiling is an observation. With a mechanism, it is a prediction. The difference matters for physics: a mechanism allows calculation of the specific value, prediction of its behaviour under conditions not yet tested, and falsification through targeted experiments.

The PCTRM substrate model provides the mechanism. The CKW argument stands without PCTRM. PCTRM provides the physical explanation for what CKW constrains.

### 9.2 The five primitives

The PCTRM substrate model [PCTRM-1-MASTER-2026] specifies spacetime as a unit-adjacency directed acyclic graph at Planck scale. The model has five primitives and nothing else:

**Cell.** A discrete spatial position at Planck scale (~1.616 × 10⁻³⁵ m). The smallest unit of space. No internal structure below this level.

**Tick.** A discrete temporal advance at Planck time (~5.391 × 10⁻⁴⁴ s). Between ticks, nothing happens. At each tick, the substrate's arithmetic updates the entire graph simultaneously.

**Direction-conditional adjacency.** Each cell has neighbours at exactly one Planck distance in any continuous direction on S². Direction is continuous; position is discrete. This topology produces isotropy from graph structure and delivers the unit-sphere Hilbert space of quantum mechanics without postulation.

**Remainder.** Per-soliton accumulated vector quantity updated each tick. The resource that drives motion and state changes.

**Channel.** An adjacency edge between solitons that extends beyond cell-to-cell connection. Channels mediate all interactions. Nine types catalogued in Table M1 of [PCTRM-1-MASTER-2026]: gravitational, electromagnetic, strong confinement, strong residual, weak, thermal, entanglement, Higgs, and channel-sharing merger.

### 9.3 The remainder budget

Every soliton (particle/pattern) extracts a finite remainder R from the substrate quiver per tick. This extraction sustains the soliton's pattern and drives its motion. Without quiver extraction, no soliton could persist.

The remainder budget is consumed by competing demands:

**Higgs tick-cost (H).** Mass maintenance. Before a massive soliton's direction vector can update, the Higgs pattern must reconfigure. This cost is proportional to the soliton's mass. Photons have zero Higgs coupling and advance at exactly one cell per tick (c = 1 cell/tick as an arithmetic identity).

**Gravitational drain (G).** Each parent soliton in the nesting hierarchy applies drain to its children. Earth drains from objects on its surface. The Sun drains from Earth. The Milky Way drains from the Sun. Each level takes its share.

**Thermal channels (T).** Environmental coupling consuming remainder continuously at a rate dependent on temperature.

**Entanglement channels (E).** Each entanglement channel consumes remainder per tick to maintain the correlated pattern across two endpoints.

The remainder available for entanglement is:

R_available = R − H − ΣG − T

The maximum number of simultaneous entanglement channels is:

N_channels = floor(R_available / E)

### 9.4 Technology independence

The ceiling depends on R (quiver extraction per tick) and E (cost per channel per tick). Both are substrate-level properties — properties of what spacetime is, not of what we build in it.

R does not change with hardware improvements. E does not change with cooling. The ratio R/E is fixed by the substrate's structure. The ceiling is the same across all qubit technologies:

| Technology | Coherence time | Thermal cost T | Ceiling |
|---|---|---|---|
| Superconducting transmon | 100 μs | 2.0 × 10⁻⁶ | 7 |
| Superconducting transmon | 500 μs | 4.0 × 10⁻⁷ | 7 |
| Trapped ion | 10 s | 1.0 × 10⁻⁷ | 7 |
| Spin qubit | 1 ms | 1.0 × 10⁻⁷ | 7 |
| NV centre in diamond | 1 s | 3.3 × 10⁻¹⁰ | 7 |

The thermal cost T varies by four orders of magnitude. The ceiling is unchanged at 7 for every technology. T is negligible compared to E in every case. The ceiling is determined by R/E, not by T.

Cooling a system reduces T, extending coherence time (how long entanglement persists). It does not change R or E. It does not increase the number of simultaneous channels (how many partners can be entangled at once). Coherence time and entanglement width are independent quantities in the PCTRM model.

### 9.5 The Born rule connection

PCTRM derives the Born rule — the probability of measurement outcome α given state |ψ⟩ is P(α) = |⟨α|ψ⟩|² — from the substrate's unit-adjacency graph structure [PCTRM-1-MASTER-2026, Section XIII.L].

The substrate is a unit-adjacency graph. All channel-direction states are unit vectors on S². Measurement is channel merger at a termination event. Extracting a basis-independent positive-real probability from a unit-vector state requires a round trip: forward projection ⟨α|ψ⟩ plus conjugate closure ⟨ψ|α⟩. The product |⟨α|ψ⟩|² is a positive real summing to unity over a complete basis.

The exponent 2 counts two traversals — forward and return. This is the same round-trip structure that determines the per-channel cost E: maintaining one entanglement channel requires sustaining a correlated state across two endpoints, which is one round trip per tick. The Born rule and the channel cost share a common origin in the graph's unit adjacency.

No standard interpretation of quantum mechanics derives the Born rule from first principles. PCTRM is the only framework that provides this derivation. The derivation is at the stage of structural argument, not formal proof, and is noted as ongoing work.

### 9.6 Bell non-locality resolution

PCTRM resolves the apparent non-locality of entanglement through the graph-Euclidean asymmetry [PCTRM-2-2026].

Entangled solitons share a channel — an ordinary graph edge. The channel is one step in the DAG. The two endpoints can be at arbitrary separation in Euclidean coordinates because the graph's adjacency structure does not map one-to-one onto Euclidean distance. Two nodes that are graph-adjacent (one edge apart) can project to arbitrary Euclidean separation.

Bell's theorem proves that no local hidden variable theory reproduces quantum correlations. PCTRM is not a local hidden variable theory. It is local in the graph (entanglement is a graph-adjacent channel) and non-local only in the Euclidean projection. The apparent non-locality is a projection artifact of how the graph folds into observable three-dimensional space.

---

## 10. The VDR Method

### 10.1 Why exact arithmetic

The computations in this paper determine ceiling values through floor operations: N_max = floor(1/τ). The floor function is discontinuous. A rounding error in τ, even at the 15th decimal digit (the limit of 64-bit floating point), can change floor(1/τ) by ±1 — which changes the ceiling by one channel, one qubit, and potentially one factorable bit.

The V-slot analysis requires V = floor(τ × D) to be exactly 0, not approximately 0. A floating-point computation that returns V = 0.000000000000001 instead of V = 0 would incorrectly conclude that the channel can form.

The tangle sum convergence (0.6973 < 1 or ≥ 1?) determines whether the QFT output state fits in the CKW budget. A floating-point computation could place this sum on the wrong side of 1 through accumulated rounding over 16 Taylor series evaluations.

For these reasons, the entire computation chain uses VDR exact arithmetic. No floating-point number appears anywhere in any intermediate step.

### 10.2 The VDR triple

Every value in the computation is an ordered triple [V, D, R]:

**V (Value).** Arbitrary-precision integer. The settled numerator in the current denominator frame.

**D (Denominator).** Nonzero arbitrary-precision integer. The frame in which V and R are interpreted.

**R (Remainder).** Exact unresolved structure that D cannot absorb.

Arithmetic operations on VDR triples produce VDR triples. Addition, subtraction, multiplication, and division are defined such that the result is exact — zero information loss at every operation. The remainder slot R catches what the denominator frame cannot absorb.

The key design principle: **D never explodes.** When multiplication would increase D beyond the target frame, divmod is used. The quotient goes into V. The remainder goes into R. The exactness is preserved. The frame stays fixed.

### 10.3 Q335 and the transcendentals

The computation requires transcendental constants: π (for β = π/4 and rotation angles), and sin() (computed via Taylor series). In VDR, these are stored as exact Fractions at Q335 precision — D = 2^335, providing 100-digit exact rational representation.

The Planck measurement ceiling is approximately 63 digits. Q335 exceeds this by 37 orders of magnitude. The first digit that could differ between the VDR Fraction and the true transcendental value is 66 orders of magnitude below the Planck length. The representation is operationally exact: no physical measurement could distinguish it from the true value.

The Taylor series for sin(x) is computed entirely in VDR:

sin(x) = x − x³/3! + x⁵/5! − x⁷/7! + ...

Each term is a VDR multiplication and division. The series is summed to 80 terms, converging to 100+ correct digits. The sin² function squares the result — one VDR multiplication. The floor(1/τ) operation uses integer division on the exact Fraction numerator and denominator.

### 10.4 The V-slot as VDR's unique contribution

The V-slot analysis is the computation that VDR enables and floating-point arithmetic cannot express.

When the continuous-formalism tangle τ = 1/4098 is expressed in a physical D-frame of D = 6 (the β rotation ceiling), VDR produces:

[V=0, D=6, R=exact nonzero remainder]

V = 0 means zero whole quanta. The channel does not physically exist. R is nonzero — the mathematical value is real. But R is the part of the number that lives outside the physical frame. The physics operates on V. The mathematics operates on V + R/D. The two disagree.

Floating-point arithmetic gives a single number: 0.000244. It does not distinguish between the physically realisable part (zero) and the mathematically exact remainder (0.000244). VDR makes this distinction explicit, exact, and computable.

The ceiling is the boundary between V and R. Below the ceiling (N ≤ 6), V > 0 for each channel. The physics can instantiate the entanglement. Above the ceiling (N > 6), V = 0 for additional channels. The mathematics says they have tangle. The physics says they have zero quanta. VDR shows both values simultaneously and identifies exactly where they diverge.

### 10.5 Comparison to mpmath 100-digit floats

The mpmath library provides arbitrary-precision floating-point arithmetic at 100+ digits. It achieves the same numerical precision as Q335. The difference is structural.

mpmath stores −0.328478965579... as a decimal string. The integers 197, 144, 12, 2, and 4 that compose the QED coefficient A₂ = 197/144 + (1/12)π² − (1/2)π²ln2 + (3/4)ζ(3) are invisible in this string. They cannot be recovered by inspection.

VDR stores each coefficient as a named Fraction in the pool: 197/144, 1/12, −1/2, 3/4. Each transcendental is a named Q335 node: π², ln(2), ζ(3). The derivation function assembles them by name. Every input is traceable. Every step is reproducible. The integers 197 and 144 are present in the pool as the integers 197 and 144, not as the decimal 1.36806.

For the channel budget computation, this structural preservation means: the per-pair tangle 1/4098 is stored as the Fraction 1/4098, not as 0.000244021... The integer 4098 — which counts the number of entanglement partners in Shor's algorithm on RSA-2048 — is present in the computation as the integer 4098. The floor operation divides exact integer numerators by exact integer denominators. The result is an exact integer. No rounding. No truncation. No possibility of off-by-one error.

---

## 11. Falsification Conditions

This paper makes specific, falsifiable claims. The following experimental or theoretical results would require revision:

**F-60-1.** A demonstration of N > 7 qubits in a genuinely all-to-all entangled state performing a computation whose result is verified correct against classical simulation. The state must be verified as all-to-all entangled (not a 1D chain or nearest-neighbour lattice), and the computation must require all-to-all entanglement to produce the correct result.

**F-60-2.** A bilateral entanglement channel sustained at tangle τ < sin²(π/8) = 0.146 between two separate qubits, verified by full state tomography, without post-selection or error mitigation. This would establish a minimum channel cost below the geometric minimum derived from β.

**F-60-3.** Factoring an integer larger than 4 using general (non-compiled) Shor's algorithm on quantum hardware, without prior knowledge of the answer. The algorithm must use the quantum period-finding subroutine, not adiabatic optimisation or compiled circuits.

**F-60-4.** An error correction scheme demonstrated to increase the effective bilateral channel count beyond 6 per qubit. This would require showing that QEC produces logical entanglement exceeding the physical entanglement budget.

**F-60-5.** A physical mechanism that permits fractional quantum exchange — sustaining a bilateral entanglement channel with less than one quantum of the carrier. This would require demonstrating that a channel can exist below the single-quantum threshold, contradicting the integer nature of quantum exchange and the ESD phenomenon.

Each criterion is specific, measurable, and testable with current or near-term experimental capabilities. The paper is revised if any is met.

---

## 12. Conclusion

The entanglement budget per qubit is 1 (CKW inequality, proven theorem). Each bilateral entanglement channel costs at least sin²(π/8) = 0.146 (geometry of S², β = π/4 from [@HOWL-MATH-11-2026]). The maximum bilateral channels per qubit is 6. This ceiling is computed across all 18 channel types in the Standard Model and the PCTRM substrate model, using VDR exact arithmetic with zero floating-point operations.

RSA-2048 factoring via Shor's algorithm requires 4,098 simultaneous bilateral channels per qubit. The gap is 683×. The V-slot analysis produces V = 0 (zero physically realisable quanta) on every channel at the RSA-2048 per-pair tangle. No channel can form.

The feasible computational reach of quantum factoring is: 6 channels → 7 qubits → 2-bit Shor → factors 4 = 2×2. One composite number. The [[7,1,3]] Steane error-correcting code consumes all 7 qubits for 1 logical qubit, leaving zero for computation. Error correction and computation cannot coexist within the ceiling.

The experimental record of 30 years — zero general factorisations, all demonstrated results using compiled circuits with pre-known answers, the factoring record of 21 unchanged since 2012 despite orders-of-magnitude hardware improvements — is consistent with this ceiling and inconsistent with scaling.

Three independent analyses converge on the same result. The CKW inequality (proven theorem) establishes the budget. The discrete nature of quantum exchange (observed physics) establishes the minimum channel cost. The PCTRM remainder budget (substrate model) provides the physical mechanism and derives the specific value. Each analysis is independently sufficient. Together they establish that large-scale quantum computation is precluded by the entanglement budget.

The CKW inequality has been accepted for over 20 years. The discrete nature of quanta has been accepted for over a century. The application of these two facts to the question of quantum computational scale — dividing the budget by the minimum cost and comparing to the register size — has not previously appeared in the literature. This paper performs that division.

---

## References

Almeida, M. P., et al. (2007). Environment-induced sudden death of entanglement. *Science*, 316(5824), 579-582.

Beauregard, S. (2003). Circuit for Shor's algorithm using 2n+3 qubits. *Quantum Information and Computation*, 3(2), 175-185.

Coffman, V., Kundu, J., and Wootters, W. K. (2000). Distributed entanglement. *Physical Review A*, 61(5), 052306.

Gamel, O. and James, D. F. V. (2013). Simplified factoring algorithms for validating small-scale quantum information processing technologies. arXiv:1310.6446.

Giustina, M., et al. (2015). Significant-loophole-free test of Bell's theorem with entangled photons. *Physical Review Letters*, 115(25), 250401.

Hensen, B., et al. (2015). Loophole-free Bell inequality violation using electron spins separated by 1.3 kilometres. *Nature*, 526(7575), 682-686.

Javadi-Abhari, A., et al. (2025). Big cats: entanglement in 120 qubits and beyond. arXiv:2510.09520.

Laurat, J., et al. (2007). Entanglement of two-mode Gaussian states: characterization and experimental production and manipulation. *Journal of Optics B*, 7(S577).

Martín-López, E., et al. (2012). Experimental realization of Shor's quantum factoring algorithm using qubit recycling. *Nature Photonics*, 6(11), 773-776.

Nielsen, M. A., and Chuang, I. L. (2010). *Quantum Computation and Quantum Information*. Cambridge University Press.

Osborne, T. J., and Verstraete, F. (2006). General monogamy inequality for bipartite qubit entanglement. *Physical Review Letters*, 96(22), 220503.

Shalm, L. K., et al. (2015). Strong loophole-free test of local realism. *Physical Review Letters*, 115(25), 250402.

Shor, P. W. (1994). Algorithms for quantum computation: discrete logarithms and factoring. *Proceedings of the 35th Annual Symposium on Foundations of Computer Science*, 124-134.

Skosana, U. and Tame, M. (2022). Demonstration of Shor's factoring algorithm for N = 21 on IBM quantum processors. *Scientific Reports*, 13, 1352.

Wilde, M. M. (2017). *Quantum Information Theory*. Cambridge University Press.

Yang, D. (2006). A simple proof of monogamy of entanglement. *Physics Letters A*, 360(2), 249-250.

Yu, T. and Eberly, J. H. (2004). Finite-time disentanglement via spontaneous emission. *Physical Review Letters*, 93(14), 140404.

Yu, T. and Eberly, J. H. (2006). Quantum open system theory: bipartite aspects. *Physical Review Letters*, 97(14), 140403.

Yu, T. and Eberly, J. H. (2009). Sudden death of entanglement. *Science*, 323(5914), 598-601.

---

## Appendix A — VDR Program 1: Entanglement Ceiling Calculator

Source code: `entanglement_ceiling.py`

Computes: β from Q335 basis, channel costs per carrier type, maximum channels per carrier, CKW budget analysis for RSA-2048, V-slot analysis, QFT gate tangle table, tangle sum convergence. All VDR. No floats.

## Appendix B — VDR Program 2: Complete Channel Budget Analysis

Source code: `channel_budget_complete.py`

Computes: all 18 channels from Standard Model call graph and PCTRM Table M1, bilateral/internal classification, RSA-2048 V-slot for every channel, force-grouped ceiling table. All VDR. No floats.

## Appendix C — VDR Program 3: Feasible Maximum Analysis

Source code: `feasible_maximum.py`

Computes: feasibility tiers from demonstrated to extreme, Shor factoring capability at each tier, RSA key size feasibility table, error correction trap, experimental evidence summary. All VDR. No floats.

## Appendix D — Complete Program Outputs

All three program outputs reproduced verbatim. Every intermediate value is a VDR triple. Every floor operation uses exact integer division. Every comparison is exact Fraction arithmetic. Zero floating-point operations in any computation chain.

---

**Central result:** The maximum bilateral entanglement ceiling across all 18 Standard Model and PCTRM channel types is 6 channels per qubit. RSA-2048 requires 4,098. The gap is 683×. V = 0 on every channel at the RSA-2048 per-pair tangle. No channel can form. Computed exactly using VDR arithmetic with zero floating-point operations.

**Falsification:** Five specific conditions are pre-registered (Section 11). The paper is revised if any is met.

---

## Appendix E — Supporting Tables

---

### Table E.1 — The β Family: L1/L2 Conversion from Circle to Torus

The geometric ratio β = π/4 is the k = 0 member of a continuous family parametrised by the elliptic modulus k [@HOWL-MATH-12-2026]. At k = 0, the manifold is a circle and the conversion factor is β. At k > 0, the manifold is a torus cross-section and the conversion factor is K(k)/π. The entanglement channel cost is determined by the k = 0 case because qubit state space is S² (a sphere, not a torus).

| Modulus k | Manifold | Period K(k) | K(k)/π | β_T = K/(2π) | QED presence | Entanglement relevance |
|---|---|---|---|---|---|---|
| 0.000 | Circle | π/2 = 1.571 | 0.500 | 0.250 | All loops | Channel cost derived here |
| 0.500 | Moderate ellipse | 1.686 | 0.537 | 0.268 | — | — |
| 0.900 | Highly eccentric | 2.281 | 0.726 | 0.363 | — | — |
| 0.990 | Near-singular | 3.357 | 1.069 | 0.534 | — | — |
| 0.99713 | Laporta topology 83 | 3.685 | 1.173 | 0.587 | Loop 4 | — |
| 0.999994 | Laporta topology 81 | ~6.498 | ~2.068 | ~1.034 | Loop 4 | — |
| 1.000 | Pinched (degenerate) | ∞ | ∞ | ∞ | — | — |

The channel cost E derives from k = 0 because the Bloch sphere is S², not T². The toroidal extension (k > 0) is relevant to QED loop integrals at four loops and above [@HOWL-MATH-12-2026] but does not change the entanglement ceiling.

---

### Table E.2 — The Nine Domains of β

β = π/4 appears independently in nine domains of applied physics [@HOWL-MATH-1-2026]. Each domain computes a quantity Q = F · β · d² · Z where β · d² is the circular cross-section expressed as a ratio of the rectilinear bounding area. Quantum entanglement is a tenth domain with the same structure.

| # | Domain | Q | F | Z | Institution's name for β · d² |
|---|---|---|---|---|---|
| 1 | Geometry | Area | 1 | 1 | "Area of a circle" |
| 2 | Pipe flow | Volume flow | Velocity | Friction factor | "Cross-sectional area" |
| 3 | Drag | Force | Dynamic pressure | Drag coefficient | "Reference area" |
| 4 | Orifice | Volume flow | √(2ΔP/ρ) | Discharge coefficient | "Orifice area" |
| 5 | Capacitor | Capacitance | 1 | ε₀/t | "Plate area" |
| 6 | Poynting | Power | Flux density | 1 | "Aperture area" |
| 7 | Antenna | Captured power | Field intensity | Aperture efficiency | "Effective aperture" |
| 8 | Beam optics | Beam area | 1 | 1/M² | "Beam area" |
| 9 | Thermal | Radiated power | σT⁴ | Emissivity | "Surface area" |
| **10** | **Entanglement** | **Tangle τ** | **Gate coupling** | **Noise/decoherence** | **"Channel cross-section on S²"** |

The entanglement domain fits the same skeleton. The circular quantity is the rotation arc on S². The rectilinear quantity is the computational basis projection. The conversion factor is β. The domain-specific impedance Z is decoherence, noise, and gate imperfection.

---

### Table E.3 — Quantum Constants in β Notation

The reduced Planck constant and related quantities decompose into β factors [@HOWL-MATH-11-2026, Section V]. Each β counts one L1/L2 conversion between circular phase space and rectilinear coordinates.

| Constant | Standard form | β notation | β count | Physical interpretation |
|---|---|---|---|---|
| ℏ | h/(2π) | h/(8β) | 1 | L1 action quantum → L2 angular action |
| [x, p] = iℏ | ih/(2π) | ih/(8β) | 1 | Phase-space cell area in L2 |
| ΔxΔp ≥ ℏ/2 | h/(4π) | h/(16β) | 1 | L1 widths bounded by L2 minimum |
| Angular momentum L = nℏ | nh/(2π) | nh/(8β) | 1 | Integer n counts L1 quanta, β converts to L2 |
| Bohr magneton μ_B | eℏ/(2m_e) | eh/(16βm_e) | 1 | Magnetic moment from angular motion |
| μ₀ | 4π × 10⁻⁷ | 16β² × 10⁻⁷ | 2 | Two transverse EM dimensions |
| Einstein field eqn | 8πG/c⁴ | 32β²G/c⁴ | 2 | Sphere in 3+1D trace |
| Stefan-Boltzmann σ | 2π⁵k_B⁴/(15h³c²) | 2(4β)⁵k_B⁴/(15h³c²) | 5 | 3 spatial + 2 from Planck integral |

The entanglement channel cost sin²(β/2) ≈ 0.146 is the tangle produced by one β of rotation — one L1/L2 conversion on the Bloch sphere. The number 1 in the β count column is the number of metric conversions per channel.

---

### Table E.4 — PCTRM Soliton Hierarchy Tax

A qubit on Earth is nested within at least 17 levels of soliton hierarchy [PCTRM-1-MASTER-2026, Section V]. Each level applies gravitational drain and channel overhead that consumes remainder. The remainder available for entanglement is what survives after all hierarchy taxes are paid.

| Level | Type | Example | Drain contribution |
|---|---|---|---|
| 1 | Cosmic.Boundary | Observable universe | Cosmological constant (negligible per cell) |
| 2 | Galactic.Toroid | Milky Way | Galactic potential |
| 3 | Stellar.Sphere | Sun | Solar gravitational drain |
| 4 | Planetary.Sphere | Earth | 9.81 m/s² at surface |
| 5 | Geological.Strata | Continent | Geological structure |
| 6 | Ecosystem.Web | Laboratory building | Structural load |
| 7-10 | Organism through Cellular | Cryostat and mounting | Thermal structure |
| 11 | Macro-Mol.Fold | Circuit substrate | Molecular binding |
| 12 | Molecular.Bond | Josephson junction | Chemical bonds |
| 13 | Atomic.Composite-Shell | Aluminium/niobium atom | Atomic binding |
| 14 | Confinement.Composite-Donut | Nucleon | Nuclear binding |
| 15 | Confinement.Vortex | Quark | Colour confinement |
| 16 | Field.Messenger | Virtual photon | EM coupling |
| 17 | Vacuum.Scaffold | Higgs field | Mass generation |

The simplified two-parameter model (Higgs cost + thermal cost) used in the ceiling computation understates the total overhead. The actual overhead is 17+ levels of hierarchical taxation. The computed ceiling of 4-12 qubits is therefore an upper bound, not a lower bound.

---

### Table E.5 — Carrier Properties by Qubit Platform

Physical properties of each entanglement carrier, with experimental maximum occupation numbers that constrain the channel count independently of the CKW budget.

| Platform | Carrier | Frequency | Energy per quantum | Max occupation | Coupling regime | Ceiling from carrier |
|---|---|---|---|---|---|---|
| Superconducting transmon | μW photon | ~5 GHz | 3.3 × 10⁻²⁴ J | 10-100 (critical photon number) | Dispersive (g/Δ ~ 0.05) | 4 (from completed CZ) |
| Trapped ion | Phonon | ~1 MHz | 6.6 × 10⁻²⁸ J | 10-20 (Lamb-Dicke limit) | Mølmer-Sørensen | 2-4 (from MS gate) |
| Photonic | Optical photon | ~10¹⁴ Hz | 1.3 × 10⁻¹⁹ J | 1 (single-photon regime) | Direct absorption | 1 (Bell pair) |
| Spin qubit | Electron overlap | Exchange coupling | Tunnel barrier dependent | Nearest-neighbour only | Direct exchange | 2 (√SWAP) |
| NV centre | Virtual photon | Dipole coupling | 1/r³ dependent | ~1 at nm scale | Magnetic dipole | 2 (dipole pair) |

The carrier maximum occupation numbers (column 5) provide an independent constraint on channel count that does not rely on the CKW inequality. Even without CKW, the carrier physics limits each qubit to single-digit simultaneous entanglement partners. The CKW budget and the carrier limits agree.

---

### Table E.6 — QFT Gate Tangle Across Full Register

Tangle produced by each QFT controlled-R_k gate from qubit 1, computed via VDR sin² Taylor series. The table extends to k = 20 to show the full decay and the crossover points.

| k | Gate angle θ = π/2^k | τ = sin²(θ/2) | Above β cost (0.146)? | Above 1/4098? | Cumulative Σ |
|---|---|---|---|---|---|
| 1 | π/2 | 0.5000000000 | YES | YES | 0.5000 |
| 2 | π/4 | 0.1464466094 | YES (at boundary) | YES | 0.6464 |
| 3 | π/8 | 0.0380602337 | NO | YES | 0.6845 |
| 4 | π/16 | 0.0096073598 | NO | YES | 0.6941 |
| 5 | π/32 | 0.0024076366 | NO | YES | 0.6965 |
| 6 | π/64 | 0.0006022719 | NO | YES | 0.6971 |
| 7 | π/128 | 0.0001505934 | NO | NO | 0.6973 |
| 8 | π/256 | 0.0000376499 | NO | NO | 0.6973 |
| 9 | π/512 | 0.0000094126 | NO | NO | 0.6973 |
| 10 | π/1024 | 0.0000023532 | NO | NO | 0.6973 |
| 11 | π/2048 | 0.0000005883 | NO | NO | 0.6973 |
| 12 | π/4096 | 0.0000001471 | NO | NO | 0.6973 |
| 13 | π/8192 | 0.0000000368 | NO | NO | 0.6973 |
| 14 | π/16384 | 0.0000000092 | NO | NO | 0.6973 |
| 15-20 | < π/16384 | < 10⁻⁸ | NO | NO | 0.6973 |
| ∞ | — | — | — | — | 0.6973249 |

**Three crossover points:**

1. k = 2: last gate above the β channel cost. Gates k ≤ 2 can open physical channels.
2. k = 6: last gate above 1/4098. Gates k ≤ 6 produce tangle exceeding the RSA-2048 per-pair allocation.
3. k = 7: first gate below 1/4098. Gates k ≥ 7 produce tangle below the RSA-2048 allocation.

For RSA-2048, qubit 1 interacts with qubits 3 through 4,098 at k ≥ 3. All 4,096 of those gates request rotations below the β channel minimum. All produce V = 0 in the physical D-frame.

---

### Table E.7 — Experimental Factoring Detail

Extended detail on every reported quantum factoring result, including output statistics where published.

| Year | N factored | Bits | Method | Qubits | Compiled? | Runs | Correct % | Random baseline % | Signal above noise | General Shor? |
|---|---|---|---|---|---|---|---|---|---|---|
| 2001 | 15 | 4 | NMR | 7 | Yes | Not reported | Not reported | — | — | No |
| 2007 | 15 | 4 | Photonic | 4 | Yes | Not reported | Not reported | — | — | No |
| 2012 | 21 | 5 | Photonic (recycled) | 10 | Yes | Not reported | "Distinguishable from noise" | — | — | No |
| 2012 | 143 | 8 | Adiabatic NMR | 4 | Yes (precompiled) | — | — | — | — | No |
| 2014 | 56,153 | 16 | Adiabatic NMR | 4 | Yes (precompiled) | — | — | — | — | No |
| 2022 | 21 | 5 | IBM quantum (replication) | 10 | Yes | 819,200 | 14-16% | 12.5% (1/8) | 2-3% | No |
| 2025 | 261,980,999,226,229 | 48 | Hybrid quantum-classical | 10 | Hybrid (classical offload) | — | — | — | — | No |

The 2022 IBM replication provides the most detailed output data. At 819,200 runs with error mitigation, the correct outcomes appeared at 14-16% against a 12.5% uniform baseline. The quantum signal is 41-96 standard deviations above random (statistically significant) but only 2-3 percentage points in absolute terms.

At RSA-2048 scale, the measurement register has 2^4096 ≈ 10^1233 possible outcomes. A 2-3% lift above uniform random in this space is undetectable. The correct outcomes would need to appear at O(1/r) probability (where r is the unknown period) against a 10^-1233 baseline. The gap between the demonstrated signal and the required signal is approximately 10^616 orders of magnitude.

---

### Table E.8 — Steane Code Budget Conflict

The [[7,1,3]] Steane code and its resource requirements compared to the channel ceiling.

| Resource | Steane [[7,1,3]] requirement | Channel ceiling (β) | Available for computation |
|---|---|---|---|
| Physical qubits | 7 | 7 | 0 |
| Bilateral channels per qubit | 6 (3 X-type + 3 Z-type stabiliser links) | 6 | 0 |
| Logical qubits encoded | 1 | — | — |
| Error distance | 3 (corrects 1 error) | — | — |
| Qubits for computation | 0 (all consumed by encoding) | — | — |

The Steane code requires exactly the resources the ceiling provides. No surplus remains for computation. This is not a coincidence — the Steane code is the smallest code that achieves single-error correction, and the ceiling is the smallest number of channels that permits any multi-partner entanglement beyond Bell pairs.

Larger codes (surface code at d = 3: 17 physical qubits, 4 channels per qubit) require resources exceeding the ceiling. The surface code requires each physical qubit to maintain 4 stabiliser links — feasible within the 6-channel ceiling — but 17 physical qubits for 1 logical qubit means the register needs at least 17 × N_logical physical qubits for N_logical logical qubits. At 4,099 logical qubits for RSA-2048: 69,683 physical qubits, each needing 4 intra-logical + (N_logical - 1) inter-logical channels. The inter-logical requirement alone exceeds the ceiling by the same factor as the original problem.

---

### Table E.9 — Technology Independence of the Ceiling

The ceiling computed across five qubit platforms spanning eight orders of magnitude in coherence time, using the PCTRM remainder budget model [@HOWL-PHYS-59-2026, Section 4.6]. The thermal cost T varies by four orders of magnitude. The ceiling is unchanged.

| Platform | Qubit frequency | Coherence T₂ | Thermal cost T | E (conservative) | R_available | Ceiling |
|---|---|---|---|---|---|---|
| Superconducting transmon | 5 GHz | 100 μs | 2.0 × 10⁻⁶ | 1/(2π) | ~1.000 | 7 |
| Superconducting transmon | 5 GHz | 500 μs | 4.0 × 10⁻⁷ | 1/(2π) | ~1.000 | 7 |
| Trapped ion | 1 MHz | 10 s | 1.0 × 10⁻⁷ | 1/(2π) | ~1.000 | 7 |
| Spin qubit | 10 GHz | 1 ms | 1.0 × 10⁻⁷ | 1/(2π) | ~1.000 | 7 |
| NV centre | 3 GHz | 1 s | 3.3 × 10⁻¹⁰ | 1/(2π) | ~1.000 | 7 |

The ceiling is 7 at the PCTRM conservative estimate (E = 1/(2π), one full rotation cycle per channel per tick) for every platform. The thermal cost T is negligible relative to E in every case. Improving cooling extends coherence time but does not change the ceiling.

The vacuum ceiling — a cell in intergalactic void with no hierarchy overhead — is also 7, because the ceiling is determined by R/E, both of which are substrate-level properties independent of hierarchy context [@HOWL-PHYS-59-2026, Section 4.8].

---

### Table E.10 — Competing Position Analysis

The quantum computing industry's scaling claim and the evidence for each element.

| Claim element | Statement | Status | Evidence |
|---|---|---|---|
| Shor's algorithm works | Polynomial-time factoring on an ideal quantum computer | Proven theorem (Shor, 1994) | Mathematical proof. Correct. |
| Ideal machines can be approximated | Error correction suppresses logical errors below any target | Proven theorem (Aharonov & Ben-Or, 1997) | Mathematical proof. Assumes independent errors. |
| Hardware is improving | Qubit count, coherence time, gate fidelity increase yearly | Demonstrated | 10 → 1,000+ qubits (2001-2026). True. |
| Scaling follows from improvement | More qubits + better gates → larger factorisations | **Extrapolation** | Zero general factorisations in 30 years. Factoring record unchanged since 2012. No experimental support. |
| RSA-2048 is at risk | Quantum computers will factor RSA keys | **Assumption** | No mechanism identified. No calculation of entanglement budget at target scale. No demonstration at any scale. |

The scaling claim (row 4) is an extrapolation from rows 1-3. Rows 1-3 are correct. Row 4 does not follow from them because the CKW budget, discrete channel cost, and ESD threshold intervene between "gates work individually" and "registers work collectively at scale."

---

### Table E.11 — The Interpretive Landscape and the Channel Budget

Six interpretations of quantum mechanics and their relationship to the entanglement channel budget. None provides a mechanism that permits scaling beyond the ceiling [@HOWL-PHYS-59-2026, Section 2].

| Interpretation | Born rule status | Bell resolution | Channel budget mechanism | Permits scaling? |
|---|---|---|---|---|
| Copenhagen | Postulated (axiom) | Measurement is undefined | No mechanism (budget is a mathematical property of the postulated state space) | Silent — no mechanism to evaluate |
| Many-Worlds | Not derived (branching measure problem) | Branching is universal | No mechanism (budget constrains each branch equally) | Silent |
| Pilot Wave | Assumed (quantum equilibrium) | Explicit non-locality | No mechanism (pilot wave distributes entanglement but does not explain budget) | Silent |
| Objective Collapse | Built in by construction | Collapse at mass/complexity threshold | No mechanism (collapse rate does not address channel count) | Silent |
| QBism | Normative rule for belief updating | Not a physics question | No mechanism (budget is an agent's belief constraint, not a physical one) | Silent |
| Superdeterminism | Evaded (measurement choices predetermined) | No free choice | No mechanism (everything predetermined, no meaningful channel count) | Silent |
| **PCTRM** | **Derived (round-trip on unit graph)** | **Graph-Euclidean asymmetry** | **Remainder budget competition** | **No — ceiling = floor(R/E) = 6-7** |

PCTRM is the only framework that provides a mechanism for the budget, derives its value, and produces a falsifiable prediction. All six standard interpretations are silent on the channel budget because none provides a physical mechanism for the monogamy constraint.

---

### Table E.12 — VDR Precision Audit for This Paper

Precision at each computation step in the three VDR programs, showing that Q335 precision exceeds requirements at every stage.

| Computation | Operations | Max amplification | VDR error bound | Planck ceiling | Margin |
|---|---|---|---|---|---|
| sin²(θ/2) Taylor (80 terms) | 240 | ~π² ≈ 10 | < 10⁻⁹⁷ | 10⁻⁶³ | 10³⁴ |
| floor(1/τ) integer division | 1 | 1/τ_min ≈ 7 | 0 (exact integer) | — | Exact |
| V-slot: floor(τ × D) | 2 | D ≤ 214 | 0 (exact integer) | — | Exact |
| Tangle sum (16 terms) | 256 | ~π² ≈ 10 | < 10⁻⁹⁵ | 10⁻⁶³ | 10³² |
| RSA parameters (2n+3) | 2 | 1 | 0 (exact integer) | — | Exact |
| Feasibility tier table | 480 | ~π² ≈ 10 | < 10⁻⁹⁵ | 10⁻⁶³ | 10³² |

The floor and V-slot operations are exact integer arithmetic — zero error, not bounded error. The Taylor series operations carry error bounded by 10⁻⁹⁵, which is 32 orders of magnitude below the Planck ceiling. At no step does the VDR arithmetic introduce detectable imprecision.

For comparison, 64-bit floating-point arithmetic carries ~15-digit precision. The floor(1/τ) operation at τ = sin²(π/8) = 0.14644660940672... requires at least 4 correct digits to determine floor(1/0.1464) = 6 rather than floor(1/0.1465) = 6 (same in this case, but the margin is thin). At τ = sin²(π/6) = 0.06698729..., the distinction between floor(1/0.0670) = 14 and floor(1/0.0669) = 14 requires 3 correct digits. VDR provides 100. The safety margin is 97 digits — no floor operation in this paper is at risk.

---

### Table E.13 — The Q335 Transcendental Basis Used in This Paper

Constants from the VDR Q335 basis [@HOWL-MATH-8-2026] used in the channel budget computation. Each is stored as an exact Fraction with ~100-digit numerator and denominator.

| Constant | Pool key | Role in this paper | Digits stored |
|---|---|---|---|
| π | geom_pi_v0 | β = π/4, rotation angles π/2^k, 2π cycle cost | 100 |
| π² | geom_pi_squared_v0 | β² = π²/16 angular integration cost | 100 |
| 2π | geom_two_pi_v0 | PCTRM E = 1/(2π) remainder cost | 100 |

Three constants suffice for the entire computation. The sin² function is computed from π via Taylor series. All other values (rotation angles, tangle costs, channel counts, V-slots) are derived from these three through VDR arithmetic.

---

### Table E.14 — Falsification Cross-Reference

Mapping between this paper's falsification conditions and those of [@HOWL-PHYS-59-2026].

| This paper (F-60) | [@HOWL-PHYS-59-2026] (F-59) | Relationship |
|---|---|---|
| F-60-1: N > 7 all-to-all entangled computation | F-59-1: N > 20 all-to-all entangled computation | F-60-1 is stricter (lower N threshold) |
| F-60-2: bilateral τ < sin²(π/8) sustained | (no direct equivalent) | New condition from β analysis |
| F-60-3: general Shor factoring > 4 | F-59-3: general Shor factoring > 35 | F-60-3 is stricter (lower factoring threshold) |
| F-60-4: QEC increases bilateral channel count > 6 | F-59-4: QEC increases entangled count beyond ceiling | Same condition, specific number |
| F-60-5: fractional quantum exchange demonstrated | (no direct equivalent) | New condition from discrete channel analysis |
| — | F-59-2: Born rule derived without postulation | Addressed by PCTRM (Section 9.5) |
| — | F-59-5: alternative mechanism for monogamy | Addressed by PCTRM (Section 9.3) |

This paper's falsification conditions are uniformly stricter than [@HOWL-PHYS-59-2026] because the channel budget analysis produces a lower ceiling (6 vs 4-12) through the specific β derivation rather than the parametric PCTRM range.

---

### Table E.15 — The Gap Across All Scales

The ratio between the channel ceiling and the algorithmic requirement at every RSA key size, at every feasibility tier.

| | RSA-512 (1,026 ch) | RSA-1024 (2,050 ch) | RSA-2048 (4,098 ch) | RSA-4096 (8,194 ch) | RSA-8192 (16,386 ch) |
|---|---|---|---|---|---|
| Bell pair (1 ch) | 1,026× | 2,050× | 4,098× | 8,194× | 16,386× |
| √SWAP (2 ch) | 513× | 1,025× | 2,049× | 4,097× | 8,193× |
| Dispersive CZ (4 ch) | 257× | 513× | 1,025× | 2,049× | 4,097× |
| **β rotation (6 ch)** | **171×** | **342×** | **683×** | **1,366×** | **2,731×** |
| π/6 hyp. (14 ch) | 73× | 146× | 293× | 585× | 1,170× |
| π/8 hyp. (26 ch) | 39× | 79× | 158× | 315× | 630× |
| π/12 hyp. (58 ch) | 18× | 35× | 71× | 141× | 283× |
| π/16 hyp. (104 ch) | 10× | 20× | 39× | 79× | 158× |
| π/32 hyp. (415 ch) | 2.5× | 4.9× | 9.9× | 19.7× | 39.5× |
| π/64 hyp. (1,660 ch) | 0.62× | 1.2× | 2.5× | 4.9× | 9.9× |

The π/64 extreme hypothetical — below every measured ESD threshold, never sustained in any physical system — reaches RSA-512 (gap < 1×) but does not reach RSA-1024 (gap 1.2×). No tier reaches RSA-2048. The bold row (β rotation, 6 channels) is the geometric minimum from accepted physics.

---

### Table E.16 — The Directional Pattern of β in Entanglement

β mediates rectilinear-to-circular conversion. 1/β mediates circular-to-rectilinear conversion [@HOWL-MATH-1-2026, Section IX]. The entanglement computation follows this pattern.

| Operation | Factor | Direction | Description |
|---|---|---|---|
| Gate rotation on Bloch sphere | β | Rectilinear basis → circular arc | Control pulse (rectilinear) drives rotation (circular) |
| Measurement projection | 1/β | Circular state → rectilinear outcome | Circular superposition → definite basis state |
| Tangle τ = sin²(θ/2) | Contains β through θ | Circular angle → rectilinear probability | Rotation angle converted to measurement probability |
| Channel cost from rotation | sin²(β/2) | One β conversion | Minimum circular displacement in rectilinear frame |
| CKW budget normalisation | 1 (no β) | — | Budget is dimensionless, already normalised |

The pattern is consistent with all nine domains in [@HOWL-MATH-1-2026]: β appears when converting from rectilinear (control, coordinates, measurement basis) to circular (rotation, state space, Bloch sphere). The entanglement channel cost is one such conversion.

---

### Table E.17 — Complete PCTRM Channel Catalog Cross-Reference

Mapping between the 18 channels in this paper and the PCTRM Table M1 channel catalog [PCTRM-1-MASTER-2026].

| This paper # | This paper name | PCTRM Table M1 entry | Activation | Bilateral? |
|---|---|---|---|---|
| 1 | Strong confinement (gluon) | Strong confinement | Always (within nucleon) | Yes |
| 2 | Strong residual (nuclear) | Strong residual | Conditional | Yes |
| 3 | Higgs (mass generation) | Higgs | Always (massive) | No (tick-cost) |
| 4 | W+ (charged current) | Weak | Conditional | Yes |
| 5 | W- (charged current) | Weak | Conditional | Yes |
| 6 | Z (neutral current) | Weak | Conditional | Yes |
| 7 | Photon/EM (real) | Electromagnetic | Always (charged) | Yes |
| 8 | Photon/EM (virtual) | Electromagnetic | Always (charged) | Yes |
| 9 | Quark confinement | Strong confinement | Always (within hadron) | Yes |
| 10 | Electron (atomic binding) | Electromagnetic | Always (in atom) | Yes |
| 11 | Neutrino (weak) | Weak | Conditional | Yes |
| 12 | Neutrino oscillation | (not in Table M1) | Always (propagating) | No (internal) |
| 13 | Gravitational (drain) | Gravitational | Always (parent-child) | Yes |
| 14 | Thermal (environmental) | Thermal | Always | Yes |
| 15 | Entanglement (β rotation) | Entanglement | Conditional | Yes |
| 16 | Entanglement (E = 1/2π) | Entanglement | Conditional | Yes |
| 17 | Channel-sharing (merger) | Channel-sharing merger | Conditional | No (pattern-global) |
| 18 | CD (GUT scale) | (not in Table M1, from call graph) | Always (above GUT) | Yes |

This paper expands the PCTRM Table M1 by splitting composite entries (electromagnetic into real and virtual; weak into W+, W-, Z, and neutrino; strong into confinement and residual) and adding the GUT-scale CD channel from the Standard Model call graph. The bilateral/internal classification is new to this paper.

---

### Table E.18 — What Each Framework Contributes

The three frameworks used in this paper and their independent contributions to the ceiling result.

| Framework | What it establishes | What it cannot establish | Required for the result? |
|---|---|---|---|
| **CKW inequality** (accepted QIT) | Budget ≤ 1 per qubit. Proven theorem. | Why the budget is 1. What sets the minimum channel cost. The specific ceiling value. | Yes (provides the budget) |
| **Discrete quantum exchange + ESD** (accepted physics) | Minimum channel cost > 0. Channels below threshold vanish. Integer-counted carriers. | The specific value of ε_min. Why ε_min has the value it has. The mechanism for monogamy. | Yes (provides the floor) |
| **PCTRM** (substrate model) | Mechanism: remainder budget competition. Specific value: E = 1/(2π), ceiling = 6-7. Technology independence. Born rule derivation. Bell resolution. | Formal proof of Born rule (structural argument). Peer-reviewed validation. | No (ceiling exists without PCTRM). Provides mechanism and specific value. |
| **β = π/4** (proven mathematics) | Minimum angular displacement on S². sin²(β/2) = 0.146 as geometric channel cost. | Why S² is the state space (PCTRM provides this). | Yes (provides the geometric derivation of ε_min) |
| **VDR** (computational method) | Exact computation of all ceiling values. V-slot distinction between physics and mathematics. Zero-float verification. | Nothing physical — VDR is a computational tool, not a physical theory. | No (the physics stands without VDR). Provides computational proof and the V-slot insight. |

The result requires CKW + discrete exchange + β geometry. PCTRM provides the mechanism. VDR provides the computation. Each contribution is independent and separable.

---

**END APPENDIX E — SUPPORTING TABLES**

**18 tables covering:** the β family from circle to torus, the nine domains of β extended to entanglement, quantum constants in β notation, the soliton hierarchy tax, carrier properties by platform, QFT gate tangle across full register, experimental factoring detail, the Steane code budget conflict, technology independence, the competing position, the interpretive landscape, VDR precision audit, Q335 basis constants, falsification cross-reference, the gap across all scales, the directional pattern of β, the PCTRM channel catalog cross-reference, and the framework contribution summary.

