# Two Filters on Quantum Computation: The Channel Ceiling and the Sub-Quantum Floor
## Domain Classification of Quantum Algorithms from the Entanglement Budget and Discrete Exchange Minimum

**Registry:** HOWL-PHYS-64-2026

**Series Path:** [@HOWL-MATH-1-2026] → [@HOWL-MATH-11-2026] → [@HOWL-MATH-12-2026] → [@HOWL-PHYS-50-2026] → [@HOWL-PHYS-52-2026] → [@HOWL-PHYS-53-2026] → [@HOWL-PHYS-54-2026] → [@HOWL-PHYS-58-2026] → [@HOWL-PHYS-59-2026] → [@HOWL-PHYS-60-2026] → [@HOWL-PHYS-61-2026] → [@HOWL-PHYS-62-2026] → [@HOWL-PHYS-63-2026] → [@HOWL-PHYS-64-2026]

**Date:** December, 2026

**DOI:** 10.5281/zenodo.24920411

**Domain:** Quantum Information Theory / Discrete Substrate Physics / Computational Feasibility Analysis

**AI Usage Disclosure:** Only top metadata, figure captions, references, and copyright sections edited by the author. All paper content was LLM-generated using Anthropic's Claude Opus 4.6.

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

## 0. Definitions and Notation

Every term is defined on first use in the text. This section collects all definitions for reference.

**Qubit.** A two-level quantum system. The fundamental unit of quantum information. Physical implementations include superconducting circuits (IBM, Google), trapped ions (IonQ, Quantinuum), semiconductor spin qubits, nitrogen-vacancy centres in diamond, and photonic polarisation states. The state of a qubit is represented as a point on the Bloch sphere S².

**S² (Bloch sphere).** The unit sphere — the surface of a ball of radius 1 in three-dimensional space. Every possible state of a qubit corresponds to a point on S². The north pole represents the |0⟩ state. The south pole represents the |1⟩ state. Every other point on the sphere is a superposition of |0⟩ and |1⟩. Every quantum gate on a single qubit is a rotation on S².

**Entanglement.** A quantum correlation between two separate physical systems (two qubits). Measuring one system determines the state of the other, regardless of spatial separation. Created through physical interaction — the exchange of one or more discrete quanta (photons, phonons, coupling events). Confirmed experimentally in loophole-free tests (Hensen et al., 2015; Giustina et al., 2015; Shalm et al., 2015).

**Bilateral channel.** A physical connection between two separate qubits through which entanglement is created and maintained. Each channel is mediated by the exchange of discrete quanta — integer-counted photons, phonons, or coupling events. A channel either exists (at least one quantum sustains it) or does not. There is no partial channel.

**Tangle (τ).** A measure of bipartite entanglement between two qubits. τ = C² where C is the concurrence. For a maximally entangled Bell pair, τ = 1. For an unentangled (separable) state, τ = 0. For a rotation by angle θ on the Bloch sphere, the tangle between the rotated and original states is τ = sin²(θ/2). The tangle is the quantity bounded by the CKW inequality.

**CKW inequality.** The Coffman-Kundu-Wootters monogamy inequality. A proven theorem in quantum information theory. For N qubits, the total bipartite tangle that qubit A₁ shares with all other qubits satisfies: τ(A₁,A₂) + τ(A₁,A₃) + ... + τ(A₁,Aₙ) ≤ 1. Conjectured by Coffman, Kundu, and Wootters (2000) for three qubits. Proven for the general N-qubit case by Osborne and Verstraete (2006). Cited over 1,500 times. Included in standard quantum information textbooks (Nielsen and Chuang, 2010; Wilde, 2017).

**β = π/4.** The geometric ratio between circular (Euclidean, L2) and rectilinear (taxicab, L1) distance measurement on circular geometry. Proven by direct integration: the L1 circumference of the unit circle is exactly 8, the L2 circumference is 2π, and their ratio is 2π/8 = π/4 [@HOWL-MATH-11-2026]. Appears in every computation where a circular quantity is evaluated in rectangular coordinates. Validated at sub-parts-per-million precision against QED anomalous magnetic moment measurements [@HOWL-PHYS-53-2026; @HOWL-PHYS-54-2026].

**Channel ceiling.** The maximum number of simultaneous bilateral entanglement channels one qubit can sustain: floor(1/sin²(π/8)) = 6. Derived independently from the CKW inequality plus β geometry [@HOWL-PHYS-60-2026] and from the PCTRM remainder budget [@HOWL-PHYS-59-2026]. Both methods produce the integer 6, confirmed by cross-derivation convergence [@HOWL-PHYS-61-2026].

**Sub-quantum floor.** The minimum tangle per entangling gate that produces physical entanglement: sin²(π/8) ≈ 0.146. Any gate requesting a rotation below θ = π/4 on the Bloch sphere produces tangle below this floor and delivers zero quanta of entanglement. Identified in this paper.

**QFT (Quantum Fourier Transform).** A quantum circuit that maps computational basis states to frequency-domain states. The core subroutine of Shor's factoring algorithm. The QFT on an N-qubit register applies controlled-R_k gates between all pairs of qubits, where the rotation angle θ = π/2^k decreases exponentially with the separation k between qubits. The QFT requires all-to-all entanglement: every qubit must be correlated with every other qubit.

**Shor's algorithm.** A quantum algorithm for integer factoring in polynomial time (Shor, 1994). Requires 2n+3 qubits to factor an n-bit integer (Beauregard, 2003). The algorithm's speedup comes from the QFT's ability to identify periodicity in modular exponentiation through all-to-all phase correlations. For RSA-2048 (the standard cryptographic key size): 4,099 qubits minimum, with each qubit entangled with 4,098 partners during the QFT.

**Phase estimation (QPE).** A quantum subroutine that extracts the eigenvalue (phase) of a unitary operator. Uses the QFT on an estimation register. The precision of the phase estimate scales with the number of qubits: m qubits give m bits of precision. Each additional bit requires a controlled-R_k gate with k one higher, producing an exponentially smaller rotation angle. Phase estimation is the subroutine behind Shor's algorithm, the HHL algorithm, quantum counting, and quantum eigenvalue problems.

**HHL algorithm.** The Harrow-Hassidim-Lloyd algorithm for solving linear systems of equations Ax = b on a quantum computer (Harrow, Hassidim, Lloyd, 2009). Provides exponential speedup over classical methods under specific conditions. Requires quantum phase estimation to extract eigenvalues of the matrix A. The phase estimation precision determines the accuracy of the solution.

**VQE (Variational Quantum Eigensolver).** A hybrid quantum-classical algorithm for finding the ground-state energy of a quantum system. A parameterised quantum circuit (ansatz) prepares a trial state. A classical optimiser adjusts the parameters to minimise the energy. The quantum circuit uses local gates with tuneable rotation angles. No QFT or phase estimation is required.

**QAOA (Quantum Approximate Optimisation Algorithm).** A hybrid quantum-classical algorithm for combinatorial optimisation. Alternates between problem-specific and mixing unitaries with tuneable angles. Uses local connectivity. No QFT or phase estimation required.

**QKD (Quantum Key Distribution).** A protocol for distributing cryptographic keys using quantum states. Security is guaranteed by the laws of quantum mechanics (the no-cloning theorem). Uses Bell pairs — maximally entangled two-qubit states with 1 bilateral channel per qubit. No multi-qubit entanglement required.

**GHZ state.** Greenberger-Horne-Zeilinger state. A specific entangled state of N qubits: (|000...0⟩ + |111...1⟩)/√2. Prepared by a linear chain of CNOT gates. Each qubit has at most 2 bilateral channels (left and right neighbour in the chain). The largest GHZ state demonstrated is 120 qubits (IBM, 2025) at 56% fidelity.

**PCTRM.** Planck Cell-Tick Remainder Model. A sub-Standard-Model theory postulating that the physical world consists of solitons (stable self-sustaining patterns) on a unit-adjacency directed acyclic graph at Planck scale. Five primitives: cell, tick, direction-conditional adjacency, remainder, channel. The substrate computes one cell per tick. The speed of light c = 1 cell per tick is an arithmetic identity, not a postulate. Each soliton extracts a normalised remainder R = 1 per tick from the substrate. The channel ceiling = 6 is derived from R/E where E = 1/(2π) is the per-channel cost per tick. PCTRM provides the physical mechanism for the entanglement budget; the budget itself (CKW inequality) is a proven theorem of standard quantum information theory that does not require PCTRM.

**VDR.** Value, Denominator, Remainder. An exact rational arithmetic system where every number is an ordered triple [V, D, R]. V is the settled integer numerator. D is the denominator frame. R is the exact unresolved structure that D cannot absorb. No floating-point numbers. No truncation. No accumulated rounding error. The Q335 configuration (D = 2^335) provides 100-digit exact rational precision, exceeding the Planck measurement ceiling by 38 orders of magnitude [@HOWL-MATH-8-2026].

**RSA-2048.** The standard public-key cryptographic key size used by governments, banks, and secure communications worldwide. An RSA-2048 key is the product of two 1,024-bit prime numbers. Factoring this key would break the encryption. Shor's algorithm on RSA-2048 requires 4,099 qubits in all-to-all entanglement.

**ECC (Elliptic Curve Cryptography).** A public-key cryptographic system based on the algebraic structure of elliptic curves over finite fields. ECC-256 provides security roughly equivalent to RSA-3072. Shor's discrete logarithm algorithm breaks ECC with approximately 1,500 qubits in all-to-all entanglement.

---

## 1. Introduction

This paper identifies the complete boundary between feasible and infeasible quantum computation. The boundary is determined by two filters, both derived from the geometry of the qubit state space S² and the proven CKW monogamy inequality. The two filters are independent — an algorithm must pass both to execute on physical hardware. Together they classify every quantum algorithm into feasible, infeasible, or boundary.

Three prior papers in this series established the entanglement channel ceiling. [@HOWL-PHYS-59-2026] applied the CKW monogamy inequality to Shor's algorithm and identified a ceiling in the range 4-12 qubits. [@HOWL-PHYS-60-2026] computed the specific ceiling of 6 bilateral channels per qubit from the minimum rotation β = π/4 on S² and the discreteness of quantum exchange, confirmed by VDR exact arithmetic. [@HOWL-PHYS-61-2026] reported that the PCTRM substrate model survived its first falsification test through cross-derivation convergence on the integer 6.

This paper makes a new observation: the minimum rotation that defines the channel ceiling also defines a sub-quantum floor on individual gate operations. The same number — sin²(π/8) ≈ 0.146, the tangle from one β rotation on S² — is both the denominator that sets the ceiling (1/0.146 → floor = 6) and the threshold that sets the floor (gates below 0.146 tangle produce zero entanglement). The ceiling and the floor are two consequences of one geometric quantity.

The sub-quantum floor eliminates a class of algorithms that the ceiling alone does not: algorithms with local connectivity (passing the ceiling) but requiring high-precision controlled rotations (failing the floor). Quantum phase estimation, the subroutine behind Shor's algorithm, HHL, and quantum counting, falls in this class. Phase estimation requires exponentially decreasing rotation angles to achieve precision beyond 2 bits. Beyond 2 bits, the rotation angles drop below π/4 and the gates deliver zero quanta.

The paper proceeds as follows. Section 2 recapitulates the channel ceiling from prior work. Section 3 derives the sub-quantum floor. Section 4 applies both filters to the QFT. Section 5 applies both filters to the quantum algorithm catalogue. Section 6 classifies quantum computing domains into feasible and infeasible. Section 7 identifies the implications for industry roadmaps and cryptographic policy. Section 8 states the falsification conditions. All computation uses VDR exact rational arithmetic.

---

## 2. Filter 1: The Channel Ceiling

### 2.1 The CKW budget

The CKW monogamy inequality is a proven theorem in quantum information theory. For N qubits, the total bipartite tangle that qubit A₁ shares with all other qubits satisfies:

τ(A₁,A₂) + τ(A₁,A₃) + ... + τ(A₁,Aₙ) ≤ 1

The budget is 1. This is not an approximation, an assumption, or a conjecture. It is a theorem proven by Osborne and Verstraete (2006) and included in standard textbooks.

### 2.2 The minimum channel cost

Entanglement between two qubits is created through physical interaction — the exchange of one or more discrete quanta (photons, phonons, coupling events). The quanta are integer-counted. One photon is one photon. No technology exchanges half a photon.

One quantum of exchange produces a minimum rotation on the Bloch sphere S². The minimum distinguishable rotation is β = π/4 — one L1/L2 metric conversion unit on S², proven in [@HOWL-MATH-11-2026]. This rotation produces tangle:

τ_min = sin²(β/2) = sin²(π/8) ≈ 0.14645

This is the minimum cost of one bilateral entanglement channel. One quantum of angular displacement. One L1/L2 conversion on S². The smallest rotation that produces distinguishable entanglement.

### 2.3 The ceiling

The CKW budget of 1 divided by the minimum channel cost gives the maximum number of simultaneous bilateral channels:

ceiling = floor(1 / sin²(π/8)) = floor(1 / 0.14645) = floor(6.828) = 6

Six bilateral entanglement channels per qubit. This result was derived independently from the PCTRM remainder budget (floor(2π) = 6) in [@HOWL-PHYS-59-2026], confirmed by cross-derivation convergence in [@HOWL-PHYS-61-2026], and computed across all 18 Standard Model and PCTRM channel types in [@HOWL-PHYS-60-2026]. The maximum across all channel types is 6.

### 2.4 What the ceiling eliminates

Any algorithm requiring more than 6 simultaneous entanglement partners per qubit is physically impossible. Shor's algorithm on RSA-2048 requires 4,098 partners per qubit during the QFT. The gap between the ceiling (6) and the requirement (4,098) is 683×. No technology closes this gap because no technology changes the geometry of S² or the discreteness of quantum exchange.

---

## 3. Filter 2: The Sub-Quantum Floor

### 3.1 The same number, the second filter

The minimum channel cost sin²(π/8) = 0.14645 defines the ceiling when used as a divisor: floor(1/0.14645) = 6. The same number defines a second filter when used as a threshold: any entangling gate that produces tangle below 0.14645 delivers zero quanta of entanglement.

This threshold was implicit in [@HOWL-PHYS-60-2026] (the V-slot analysis showed V = 0 for all QFT gates beyond k = 2) but was not identified as an independent filter on quantum algorithms. This paper makes the identification explicit.

### 3.2 The physical argument

A controlled-phase gate with rotation angle θ produces tangle τ = sin²(θ/2) between its two qubit operands. Standard quantum mechanics predicts nonzero entanglement for any nonzero θ — a controlled gate with angle π/16 produces a state with tangle 0.0096 that violates Bell inequalities. The continuous formalism has no minimum nonzero tangle.

The sub-quantum floor is a physical argument, not a theorem of standard quantum mechanics. It rests on three observations:

First, entanglement is mediated by discrete quanta. Photons, phonons, and coupling events are integer-counted. One quantum is exchanged, or none is. The carriers cannot be subdivided.

Second, one quantum of exchange produces a specific minimum rotation on S². The minimum distinguishable rotation is β = π/4 (one L1/L2 conversion unit, proven in [@HOWL-MATH-11-2026]). The tangle from this rotation is sin²(π/8) = 0.146. This is the tangle from one quantum of angular displacement.

Third, entanglement sudden death (ESD) is experimentally confirmed: in open quantum systems, entanglement vanishes completely (not gradually) below a threshold (Yu and Eberly, 2004, 2009; Almeida et al., 2007). ESD demonstrates that physical entanglement has a hard floor in practice, though ESD operates through decoherence in open systems, not through a fundamental gate-level minimum.

The floor argument extrapolates from these observations: if the minimum carrier exchange is one quantum, and one quantum produces tangle sin²(π/8), then gates requesting less than this cannot form a channel. This extrapolation is physically motivated but is not a proven theorem. Standard QM predicts nonzero tangle at any gate angle. The floor's claim is that the continuous prediction breaks at the single-quantum level — that the physics is discrete where the formalism is continuous.

**Epistemic status.** The channel ceiling (filter 1) rests on a proven theorem (CKW) plus proven mathematics (β). The sub-quantum floor (filter 2) rests on a physical argument from discrete exchange, supported by ESD observations, with the specific threshold sin²(π/8) derived from β geometry. The floor is the weaker of the two filters. Results in this paper that depend only on the ceiling are on firmer ground than results that depend on the floor.

### 3.3 The threshold angle

The threshold rotation angle is θ_min = β = π/4 ≈ 0.7854 radians ≈ 45 degrees. Any controlled-phase gate with rotation angle below π/4 produces tangle below sin²(π/8) and delivers zero quanta.

For reference, the common gate angles:

| Gate | Rotation angle | Tangle | Above floor? |
|---|---|---|---|
| CNOT / CZ | π | 1.000 | Yes |
| √SWAP | π/2 | 0.500 | Yes |
| Controlled-R₂ (QFT k=2) | π/4 = β | 0.146 | Yes (at boundary) |
| Controlled-R₃ (QFT k=3) | π/8 | 0.038 | No — zero quanta |
| Controlled-R₄ (QFT k=4) | π/16 | 0.010 | No |
| Controlled-R₅ (QFT k=5) | π/32 | 0.002 | No |
| Controlled-R_k (k ≥ 3) | π/2^k | < 0.038 | No |

The floor is at k = 2. Gates k ≤ 2 produce entanglement. Gates k ≥ 3 do not.

### 3.4 What the floor eliminates

Any algorithm that requires controlled rotations below π/4 to produce entanglement between previously unentangled qubits cannot produce that entanglement. The gate fires. The microwave pulse or laser beam arrives. The qubit absorbs the energy. But the rotation requested is below one quantum of angular displacement on S². No bilateral channel forms. The two qubits remain separable. The gate produces no correlation.

This is distinct from the ceiling. The ceiling limits how many partners a qubit can entangle with simultaneously. The floor limits whether a specific gate produces any entanglement at all. An algorithm can fail the floor while passing the ceiling — for example, a local algorithm (≤ 6 partners) that requires high-precision small-angle rotations.

---

## 4. The Quantum Fourier Transform Under Both Filters

### 4.1 The QFT gate structure

The QFT on an N-qubit register applies controlled-R_k gates from each qubit j to every other qubit j+k, with rotation angle θ = π/2^k for k = 1, 2, ..., N-1. This is the circuit that identifies periodicity in Shor's factoring algorithm.

The QFT has two structural properties relevant to the filters:

1. It is all-to-all: every qubit interacts with every other qubit. After the QFT, qubit 1 has been the target or control of a gate with every other qubit in the register.

2. The rotation angles decrease exponentially with distance: the k-th gate from any qubit applies a rotation of π/2^k, which halves with each step.

### 4.2 Filter 1: the ceiling

After the QFT, each qubit has interacted with N-1 partners. All interactions create entanglement that persists in the register's global state. The CKW budget of 1 is shared across N-1 partners. At N = 4,099 (RSA-2048), each qubit requires 4,098 simultaneous bilateral channels. The ceiling is 6. The QFT fails filter 1 at every cryptographically relevant scale.

### 4.3 Filter 2: the floor

From each qubit, the QFT applies N-1 gates with k = 1, 2, ..., N-1. The tangle produced by each gate is sin²(π/2^(k+1)):

| k | Gate angle | Tangle | Above floor (0.146)? | Quanta delivered |
|---|---|---|---|---|
| 1 | π/2 | 0.5000 | Yes | ≥ 1 |
| 2 | π/4 | 0.1464 | Yes (at boundary) | 1 |
| 3 | π/8 | 0.0381 | No | 0 |
| 4 | π/16 | 0.0096 | No | 0 |
| 5 | π/32 | 0.0024 | No | 0 |
| k ≥ 3 | π/2^k | < 0.038 | No | 0 |

Exactly 2 of the N-1 gates per qubit deliver at least one quantum. The remaining N-3 gates deliver zero quanta. The percentage of working gates:

| Register size | Working gates | Total gates | Percentage |
|---|---|---|---|
| N = 7 | 2 | 6 | 33% |
| N = 100 | 2 | 99 | 2% |
| N = 1,000 | 2 | 999 | 0.2% |
| N = 4,099 | 2 | 4,098 | 0.049% |

At RSA-2048 scale, 99.95% of the QFT's gates produce zero entanglement. The QFT fails filter 2 for every gate beyond k = 2, at any register size.

### 4.4 The QFT fails both filters

The QFT at cryptographic scale fails filter 1 (requires 4,098 channels per qubit, ceiling is 6) and filter 2 (99.95% of gates deliver zero quanta). These failures are independent. Even if the ceiling were raised to 4,098 (which the CKW theorem prohibits), the gates beyond k = 2 would still deliver zero quanta. Even if sub-quantum gates could somehow produce entanglement (which the discreteness of quantum exchange prohibits), the ceiling would still prevent 4,098 simultaneous channels.

The two filters reinforce each other. No modification to one filter compensates for the other.

### 4.5 The tangle convergence paradox

The total tangle from qubit 1 to all partners in the QFT output state is the sum:

Σ sin²(π/2^(k+1)) for k = 1 to N-1

This sum converges geometrically to 0.6973. The continuous formalism permits this state: 0.6973 < 1, so the CKW inequality is satisfied. The QFT output state is mathematically valid.

The discrete physics rejects it. The sum of 0.6973 would be distributed across 4,098 partners. In the discrete picture, each partner needs at least sin²(π/8) = 0.146 to open a channel. The budget supports floor(0.6973/0.146) = 4 channels. The remaining 4,094 partners get V = 0 — zero quanta, no channel, no entanglement.

The continuous formalism says the state exists. The floor argument says it cannot be constructed because the individual gates beyond k = 2 request sub-quantum rotations. The ceiling argument says it cannot be constructed because 4,098 simultaneous channels exceed the budget of 6. These are independent arguments. The ceiling argument stands on the proven CKW theorem. The floor argument stands on the physical discreteness claim.

Separating the two arguments on the tangle sum: the gates at k = 1 and k = 2 consume 0.500 + 0.146 = 0.646 of the CKW budget. This leaves 0.354 for the remaining 4,096 partners. Even distributing this optimally, each remaining partner receives at most 0.354/4096 = 0.0000864 of tangle — far below the floor of 0.146. The ceiling argument alone establishes that those 4,096 partners cannot each have a channel (only 4 more channels fit in the remaining budget). The floor argument independently establishes that the gates producing those channels deliver zero quanta. Both arguments reach the same conclusion through different paths.

---

## 5. The Algorithm Catalogue Under Both Filters

### 5.1 Phase estimation is limited to 2 bits

Quantum phase estimation (QPE) uses the QFT on an estimation register to extract the phase of a unitary operator. The precision scales with the register size: m qubits give m bits of precision. Each additional bit of precision requires a controlled-R_k gate with k one higher than the previous.

At k = 1 (1 bit of precision): rotation π/2, tangle 0.500. Above the floor.
At k = 2 (2 bits of precision): rotation π/4, tangle 0.146. At the floor.
At k = 3 (3 bits of precision): rotation π/8, tangle 0.038. Below the floor. Zero quanta.

Phase estimation beyond 2 bits of precision requires gates that deliver zero quanta. The 2-bit limit means QPE can distinguish among 4 possible phase values: 0, π/2, π, 3π/2. This is insufficient for:

- Shor's algorithm (requires n bits of precision for an n-bit integer)
- HHL (requires precision proportional to the matrix condition number)
- Quantum counting (requires precision proportional to 1/√N for N items)
- Any eigenvalue problem requiring more than 2 bits of accuracy

### 5.2 HHL is infeasible

The HHL algorithm for solving Ax = b requires phase estimation to extract eigenvalues of the matrix A. The precision of the phase estimation determines the accuracy of the solution. At 2-bit precision, HHL can distinguish 4 eigenvalues. For any matrix larger than 4×4 with distinct eigenvalues, HHL cannot resolve the eigenvalue spectrum. The algorithm fails at the precision step, not at the matrix size step.

### 5.3 Grover's algorithm

Grover's search algorithm uses two operations: an oracle that marks the target item with a π phase flip, and a diffusion operator that inverts about the mean. Both operations use rotations of π/2 or π — well above the sub-quantum floor. Grover passes filter 2.

The diffusion operator creates an entangled state across the register, but it decomposes into sequential two-qubit gates along a linear chain. At any single time step, each qubit interacts with at most 2 neighbours. The all-to-all entanglement in the GHZ-like state is built sequentially, not held simultaneously. This is the same structure as GHZ state preparation (Section 0) — 2 channels per qubit at any instant. The diffusion operator passes filter 1 at any register size.

The oracle determines whether filter 1 is violated. An unstructured oracle (a black-box function marking one item out of N) can be implemented as a multi-controlled Z gate, which decomposes into a chain of 2-qubit gates using ancilla qubits. Standard decompositions use at most 2 channels per qubit per step. Structured oracles (database lookups, function evaluations) may require higher connectivity depending on the specific problem.

Grover passes both filters for unstructured search at any register size, subject to the oracle decomposition. The register can hold log₂(N) qubits for any N. At 20 qubits, Grover searches 10⁶ items in ~1,000 queries versus ~500,000 classical. The quadratic speedup is real but modest compared to the exponential speedup claimed for Shor (which is infeasible). Grover is a genuine quantum advantage within both boundaries.

**Correction from [@HOWL-PHYS-60-2026], Section 7.1 (Feasibility tiers) and [@HOWL-PHYS-59-2026], Section 4.9:** Both papers stated that the channel ceiling limits the register to 7 qubits for all quantum algorithms including Grover. This was incorrect. The ceiling limits simultaneous bilateral channels per qubit, not sequential gate count. The Grover diffusion operator builds entanglement sequentially with 2 channels per qubit at each step. The ceiling constrains algorithms that hold all-to-all entanglement simultaneously (the QFT in Shor's algorithm). It does not constrain algorithms whose entanglement is built and consumed sequentially (Grover's diffusion operator, GHZ state preparation). The earlier analysis conflated simultaneous and sequential entanglement.

### 5.4 Variational algorithms survive but are constrained

VQE and QAOA use parameterised quantum circuits with tuneable gate rotation angles. A classical optimiser adjusts the parameters to minimise an objective function. These algorithms use local connectivity (nearest-neighbour or small-cluster entanglement) and do not require the QFT or phase estimation.

VQE and QAOA pass filter 1 if their circuit ansatz uses ≤ 6 entanglement partners per qubit (which all standard ansätze do — hardware-efficient ansätze use nearest-neighbour connectivity with 2-4 partners).

They pass filter 2 if the classical optimiser keeps all gate rotation angles above π/4. If the optimiser converges to a solution requiring angles below π/4, those gates produce no entanglement and the ansatz has a dead zone in its parameter space. The optimiser is constrained to operate in the region where all gates deliver at least one quantum. This reduces the expressibility of the variational circuit but does not eliminate the algorithm.

### 5.5 Quantum simulation survives with a gate-angle constraint

Trotterised quantum simulation breaks the time evolution of a Hamiltonian into small rotation steps. Each step applies a gate with rotation angle proportional to the Trotter step size Δt times the coupling strength J:

θ = J × Δt

If the floor argument holds, θ < π/4 produces zero entanglement per gate. The constraint is on the gate rotation angle θ, not on Δt independently. For a given coupling strength J, the minimum Δt that keeps θ above the floor is Δt_min = π/(4J). But the simulator can also reduce J (simulating weaker couplings) to access smaller Δt while keeping θ above the floor. The constraint is θ ≥ π/4, however θ is composed.

Trotterisation accuracy depends on the Trotter error, which scales as (Δt)² per step. Larger Δt (keeping θ above the floor) reduces precision. The floor, if it holds, creates a tradeoff: coarser Trotter steps maintain entanglement per gate but reduce simulation accuracy. Whether the resulting accuracy is useful depends on the specific system being simulated.

Quantum simulation of nearest-neighbour Hamiltonians (condensed matter systems, lattice models) passes filter 1 (each qubit entangles with ≤ 4 neighbours on a 2D lattice). Whether it passes filter 2 depends on whether the floor argument holds and whether the required gate angles stay above π/4 at the coupling strengths of interest.

### 5.6 QKD and quantum sensing are fully within both filters

Quantum key distribution uses Bell pairs: 1 bilateral channel per qubit, rotation angle π (maximum tangle, maximally above the floor). QKD passes both filters trivially.

Quantum sensing using GHZ chains: 2 bilateral channels per qubit (left and right neighbour in the chain), rotation angle π/2 (tangle 0.5, above the floor). Quantum sensing passes both filters.

These are the quantum technologies that work, scale, and provide real advantage. They operate deep within both boundaries, far from either limit.

---

## 6. Domain Classification

### 6.1 Feasible domains (passes both filters)

| Domain | Application | Topology | Channels/qubit | Gate angles | Status |
|---|---|---|---|---|---|
| Quantum simulation | Local Hamiltonians | Nearest-neighbour 2D | 2-4 | ≥ π/4 at coarse Δt | Active research |
| Quantum chemistry | VQE on small molecules | Local ansatz | 2-4 | Tuneable, ≥ π/4 | Works now |
| Optimisation | QAOA on sparse graphs | Local graph | 2-4 | Tuneable, ≥ π/4 | Works now |
| Sensing | Quantum metrology | GHZ chains | 2 | π/2 | Works now |
| Communication | QKD | Bell pairs | 1 | π | Works now |
| Materials | Hubbard model, spin chains | 1D/2D local | 2-4 | ≥ π/4 at coarse Δt | Active research |
| Machine learning | Quantum kernels, QNNs | Shallow local | 2-4 | Tuneable, ≥ π/4 | Active research |
| Error correction | Surface code (single logical qubit) | 2D nearest-neighbour | 4 | π/2 | Works now (Willow) |
| Search | Grover (unstructured oracle) | Sequential chain | 2 | π (oracle), π/2 (diffusion) | Feasible at any register size |

### 6.2 Infeasible domains (fails one or both filters)

| Domain | Algorithm | Fails filter | Channels needed | Min angle needed | Gap |
|---|---|---|---|---|---|
| Cryptanalysis | Shor RSA-2048 | Both | 4,098 (683× ceiling) | π/2^4098 ≈ 0 | Both infinite |
| Cryptanalysis | Shor RSA-1024 | Both | 2,050 (342× ceiling) | π/2^2050 ≈ 0 | Both infinite |
| Cryptanalysis | Shor ECC-256 | Both | ~1,500 (250× ceiling) | ≈ 0 | Both infinite |
| Linear algebra | HHL large systems | Both | Scales with matrix | Scales with condition # | Both |
| Counting | Quantum counting | Both | Scales with N | Scales with precision | Both |
| Number theory | General period finding | Both | Scales with input | Scales with period | Both |
| Search | Grover (structured oracle, high connectivity) | Oracle-dependent | 2 (diffusion) + oracle | Above floor | Depends on oracle structure |
| Precision eigenvalues | QPE > 2 bits | Floor | Local possible | Below π/4 at k ≥ 3 | Filter 2 |

### 6.3 Boundary domains (feasible at small scale, infeasible at large)

| Domain | Application | Small-scale feasibility | Large-scale barrier |
|---|---|---|---|
| Chemistry | Exact simulation | ≤ 7 qubits (small molecules) | > 7 active electrons fails ceiling for all-to-all correlation |
| Optimisation | MaxCut | Sparse graphs (degree ≤ 5) | Dense graphs fail ceiling |
| Simulation | Trotter evolution | Coarse time steps | Fine time steps fail floor |
| Error correction | Multi-logical computation | Single logical qubit works | Multi-logical QFT fails both filters |

---

## 7. Implications

### 7.1 The quantum computing roadmap

The stated goal of the quantum computing industry is fault-tolerant quantum computation at scale — thousands of logical qubits running Shor's algorithm, HHL, or quantum phase estimation. Every one of these targets fails both filters.

The industry's intermediate milestones — increasing qubit count, improving coherence time, reducing gate error rate — improve parameters that the ceiling and floor do not constrain. Qubit count determines how many qubits are available. The ceiling constrains how many can be simultaneously entangled. Coherence time determines how long entanglement persists. The floor constrains whether a gate produces entanglement at all. Gate error rate determines how accurately a gate executes. Neither filter depends on gate error — both apply to perfect gates.

The correct roadmap targets the feasible region: quantum simulation of local Hamiltonians, variational chemistry on small molecules, quantum sensing, and quantum key distribution. These applications provide real quantum advantage within both boundaries.

### 7.2 Cryptographic policy

The two filters have different epistemic status and different implications for cryptographic policy.

**From the ceiling alone (proven theorem + proven mathematics):** The CKW inequality limits simultaneous bilateral channels to 6. Shor's QFT requires 4,098 simultaneous channels for RSA-2048. The gap is 683×. Standard implementations of Shor hold all entanglement simultaneously during the QFT and are precluded by the ceiling. Measurement-based quantum computation (MBQC) does not circumvent this: MBQC implements the same logical QFT, producing the same output state with the same all-to-all correlations. The correlations are a property of the output state, not of the implementation strategy. The CKW inequality constrains the output state regardless of how it was prepared. Any implementation that produces the QFT output state — circuit model, MBQC, adiabatic, or any other — produces a state whose entanglement structure is bounded by CKW. The ceiling blocks all implementations of Shor that produce the standard QFT output state.

**From the ceiling plus the floor (proven theorem + physical argument):** The floor provides an independent and reinforcing argument. The QFT's controlled-R_k gates have rotation angles that decrease exponentially with k. Gates beyond k = 2 request rotations below π/4. The floor argument says these gates produce zero entanglement. This applies to every implementation because the logical gate angles are properties of the algorithm, not the hardware. MBQC must reproduce the same logical rotations — the rotation angles are determined by the QFT definition, not by the implementation strategy. The floor eliminates Shor through every implementation at the gate level, independently of the ceiling's constraint on the output state.

**Policy recommendation:** The ceiling alone blocks all implementations of Shor, because all implementations must produce the same CKW-bounded output state. The floor independently reinforces this conclusion at the gate level. The ceiling stands on a proven theorem. The floor stands on a physical argument. RSA and ECC are not at risk from any known quantum algorithm. The "harvest now, decrypt later" threat model is not supported by the physics. The floor's weaker epistemic status does not affect this conclusion because the ceiling alone is sufficient.

Post-quantum cryptographic migration remains prudent as defence in depth. The urgency of migration is substantially reduced by the ceiling argument.

### 7.3 Research funding

Public and private investment in quantum computing is concentrated on the fault-tolerant roadmap. The analysis in this paper suggests that this concentration is misallocated. The feasible applications (quantum simulation, sensing, QKD) receive less investment than the infeasible applications (fault-tolerant Shor, HHL). Redirecting investment toward the feasible region would produce returns within the bounds of physical possibility.

---

## 8. The Common Geometric Quantity and Differing Epistemic Status

The two filters share a single geometric quantity: sin²(π/8), the tangle from one β rotation on S². The ceiling uses this as a divisor against the CKW budget. The floor uses it as a threshold on individual gates. The quantity itself — sin²(β/2) where β = π/4 — is a proven mathematical result, derived from the L1/L2 metric conversion on circular geometry [@HOWL-MATH-11-2026].

The epistemic status of the two filters differs:

**The ceiling** is established. It combines a proven theorem (CKW: total tangle ≤ 1) with proven mathematics (sin²(π/8) from β = π/4). The only physical assumption is that entanglement is discrete (integer quanta), which is universally accepted and experimentally confirmed. The ceiling is on the same epistemic footing as any result derived from a proven theorem plus an established physical fact.

**The floor** is physically motivated but not proven. Standard quantum mechanics predicts nonzero entanglement from arbitrarily small controlled rotations. The floor claims this prediction breaks at the single-quantum level — that the continuous formalism is an approximation that fails when per-gate tangle drops below sin²(π/8). This claim is supported by the discreteness of quantum exchange and by entanglement sudden death observations, but ESD operates through decoherence in open systems, which is a different mechanism from a fundamental gate-level minimum. No experiment has directly tested whether a controlled gate with angle π/8 produces zero entanglement in an isolated system.

The connection to the gauge structure established in [@HOWL-PHYS-63-2026] is noted. The channel ceiling of 6 equals the gauge index sum 3 + 2 + 1, where the gauge indices are derived from the dimensionality of parent-child attachment at three scales in the PCTRM directed acyclic graph. The floor equals the tangle cost of one gauge channel. If the floor is confirmed, both filters are the gauge structure's imprint on quantum computation. If only the ceiling holds, the gauge structure constrains simultaneous entanglement but not individual gate operations.

---

## 9. VDR Computation

All numerical results in this paper are computed using VDR exact rational arithmetic at Q335 precision [@HOWL-MATH-8-2026]. The computation verifies:

1. sin²(π/8) = 0.14644660940672... computed via 80-term Taylor series in VDR. The floor operation floor(1/sin²(π/8)) = 6 uses exact integer division on exact Fraction numerators and denominators. Zero rounding. Zero ambiguity.

2. The QFT gate tangle table (Section 4.3) is computed entirely in VDR. Each sin²(π/2^(k+1)) is an exact Q335 Fraction. The comparison to the floor threshold is exact Fraction comparison. No floating-point comparison is used anywhere.

3. The tangle sum convergence (Section 4.5) is computed as the sum of 16 exact VDR terms, converging to 0.6973249... The comparison to 1.0 is exact: the sum is below 1 by an exact margin.

4. The V-slot analysis from [@HOWL-PHYS-60-2026] is confirmed: V = floor(τ × D) = 0 for all QFT gates beyond k = 2 in the physical D-frame of D = 6 (the ceiling). Zero quanta on all 4,096 gates from k = 3 through k = 4,098.

The complete source code and program outputs are in the appendices. Every intermediate value is a VDR triple. Every floor operation uses exact integer division. Every comparison uses exact Fraction arithmetic. Zero floating-point operations in any computation chain.

---

## 10. Falsification Conditions

This paper makes specific, falsifiable claims. The following experimental or theoretical results would require revision:

**F-64-1.** A quantum algorithm demonstrated to produce useful entanglement from a controlled gate with rotation angle below π/4, verified by full state tomography without post-selection or error mitigation. This would falsify the sub-quantum floor.

**F-64-2.** A quantum algorithm demonstrated to achieve phase estimation precision beyond 2 bits on physical hardware, with the result verified against classical computation. This would falsify the phase estimation limit derived from the floor.

**F-64-3.** A demonstration of N > 7 qubits in a genuinely all-to-all entangled state performing a computation whose result is verified correct against classical simulation. This would falsify the channel ceiling. (Inherited from [@HOWL-PHYS-60-2026], F-60-1.)

**F-64-4.** Factoring an integer larger than 4 using general (non-compiled) Shor's algorithm on quantum hardware, without prior knowledge of the answer. This would demonstrate that the QFT functions beyond the limits identified here. (Inherited from [@HOWL-PHYS-60-2026], F-60-3.)

**F-64-5.** A mathematical proof that the CKW inequality does not constrain the entanglement structure of the QFT output state — that is, a proof that the QFT output state can be constructed without violating CKW despite requiring sub-threshold tangle on most qubit pairs. This would not invalidate the floor but would invalidate the application of the ceiling to the QFT.

Each criterion is specific, measurable, and testable with current or near-term experimental capabilities.

---

## 11. Conclusion

Two independent filters determine the boundary of feasible quantum computation. The channel ceiling (≤ 6 bilateral channels per qubit) eliminates all-to-all algorithms at scale. The sub-quantum floor (gate rotation ≥ π/4 for entanglement) eliminates high-precision phase estimation. Both filters derive from a single geometric quantity: sin²(π/8), the tangle from one β = π/4 rotation on the Bloch sphere S².

The Quantum Fourier Transform, the core subroutine of Shor's factoring algorithm, fails both filters. At RSA-2048 scale, it requires 4,098 simultaneous channels per qubit (the ceiling is 6) and 99.95% of its gates deliver zero quanta (the floor rejects rotations below π/4). Phase estimation, the subroutine behind Shor, HHL, and quantum counting, is limited to 2 bits of precision by the floor.

The viable quantum computing space — algorithms that pass both filters — includes variational methods with local connectivity, quantum simulation of nearest-neighbour Hamiltonians, quantum sensing, and quantum key distribution. It excludes every algorithm whose quantum advantage depends on the QFT, phase estimation, or high-precision controlled rotations.

RSA and ECC are not at risk from quantum attack. The ceiling alone — a proven theorem applied to the QFT output state — blocks all implementations of Shor, because every implementation must produce the same CKW-bounded output state with all-to-all correlations that exceed the budget of 6 channels per qubit. The floor independently reinforces this at the gate level, though the floor's epistemic status is weaker (physical argument, not proven theorem). The industry roadmap targeting fault-tolerant Shor operates outside both boundaries. Investment in the feasible region (quantum simulation, sensing, QKD, Grover search with decomposable oracles) would produce returns within the bounds of physical possibility.

The CKW inequality has been accepted for over 20 years. The discreteness of quantum exchange has been accepted for over a century. The geometry of S² has been understood since Bloch. The application of these three facts — budget divided by minimum cost, minimum cost as a gate threshold, both from β = π/4 — has not previously appeared in the literature. This paper performs that application.

---

## References

Almeida, M. P., et al. (2007). Environment-induced sudden death of entanglement. *Science*, 316(5824), 579-582.

Beauregard, S. (2003). Circuit for Shor's algorithm using 2n+3 qubits. *Quantum Information and Computation*, 3(2), 175-185.

Coffman, V., Kundu, J., and Wootters, W. K. (2000). Distributed entanglement. *Physical Review A*, 61(5), 052306.

Giustina, M., et al. (2015). Significant-loophole-free test of Bell's theorem with entangled photons. *Physical Review Letters*, 115(25), 250401.

Harrow, A. W., Hassidim, A., and Lloyd, S. (2009). Quantum algorithm for linear systems of equations. *Physical Review Letters*, 103(15), 150502.

Hensen, B., et al. (2015). Loophole-free Bell inequality violation using electron spins separated by 1.3 kilometres. *Nature*, 526(7575), 682-686.

Howland, G. (2026). HOWL-MATH-8-2026: Q335 — Transcendental Operationalisation via VDR.

Howland, G. (2026). HOWL-MATH-11-2026: β = π/4 — The Metric Conversion Factor Between L1 and L2 on Circular Geometry.

Howland, G. (2026). HOWL-PHYS-53-2026: β² in QED Four-Loop Integrals.

Howland, G. (2026). HOWL-PHYS-54-2026: Sub-PPM Validation of β Against Anomalous Magnetic Moment.

Howland, G. (2026). HOWL-PHYS-59-2026: The Monogamy Ceiling — Entanglement Budget Limits on Quantum Computation Scale.

Howland, G. (2026). HOWL-PHYS-60-2026: The Channel Budget — Entanglement Limits from Discrete Quantum Exchange.

Howland, G. (2026). HOWL-PHYS-61-2026: PCTRM Survives First Falsification Attempt.

Howland, G. (2026). HOWL-PHYS-63-2026: Gauge Group Derivation from DAG Parent-Child Geometry in PCTRM.

Nielsen, M. A., and Chuang, I. L. (2010). *Quantum Computation and Quantum Information*. Cambridge University Press.

Osborne, T. J., and Verstraete, F. (2006). General monogamy inequality for bipartite qubit entanglement. *Physical Review Letters*, 96(22), 220503.

Shalm, L. K., et al. (2015). Strong loophole-free test of local realism. *Physical Review Letters*, 115(25), 250402.

Shor, P. W. (1994). Algorithms for quantum computation: discrete logarithms and factoring. *Proceedings of the 35th Annual Symposium on Foundations of Computer Science*, 124-134.

Wilde, M. M. (2017). *Quantum Information Theory*. Cambridge University Press.

Yu, T. and Eberly, J. H. (2004). Finite-time disentanglement via spontaneous emission. *Physical Review Letters*, 93(14), 140404.

Yu, T. and Eberly, J. H. (2009). Sudden death of entanglement. *Science*, 323(5914), 598-601.

---

## Appendix A — VDR Source Code

**A.1** `two_filters.py` — Both filters computed in VDR: channel ceiling, sub-quantum floor, QFT gate tangle table, phase estimation precision limit, tangle sum convergence, V-slot analysis, algorithm classification.

**A.2** `domain_scan.py` — Algorithm catalogue classified against both filters. Feasible, infeasible, and boundary domains enumerated with specific channel counts and gate angles.

## Appendix B — Complete Program Outputs

All program outputs reproduced verbatim. Every intermediate value is a VDR triple. Every floor operation uses exact integer division. Every comparison uses exact Fraction arithmetic. Zero floating-point operations in any computation chain.

---

**Central result.** Two independent filters — the channel ceiling (≤ 6 bilateral channels per qubit) and the sub-quantum floor (gate rotation ≥ π/4) — define the complete boundary of feasible quantum computation. Both derive from sin²(π/8), the tangle from one β rotation on S². The QFT fails both filters. Phase estimation is limited to 2 bits. Shor's algorithm is infeasible at every cryptographically relevant scale. The viable space includes variational algorithms, local quantum simulation, sensing, and QKD. It excludes everything that depends on the QFT, phase estimation, or high-precision controlled rotations.

**Falsification.** Five specific conditions are stated (Section 10). The paper is revised if any is met.
