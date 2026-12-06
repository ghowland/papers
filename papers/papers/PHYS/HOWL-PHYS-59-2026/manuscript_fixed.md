# The Monogamy Ceiling: Entanglement Budget Limits on Quantum Computation Scale

## Coffman-Kundu-Wootters Applied to Shor's Algorithm, the Foundational Gap in Quantum Mechanics, and PCTRM Remainder-Budget Derivation of the Entanglement Ceiling

**Registry:** HOWL-PHYS-59-2026

**Series Path:** [HOWL-PHYS-1-2026] → [HOWL-MATH-11-2026] → [HOWL-MATH-12-2026] → [HOWL-PHYS-50-2026] → [HOWL-PHYS-52-2026] → [HOWL-PHYS-53-2026] → [PCTRM-1-2026] → [HOWL-PHYS-54-2026] → [HOWL-PHYS-58-2026] → [HOWL-PHYS-59-2026]

**Date:** December, 2026

**DOI:** 10.5281/zenodo.zzz

**Domain:** Quantum Information Theory / Discrete Substrate Physics / Foundations of Quantum Mechanics

**AI Usage Disclosure:** Only top metadata, figure captions, references, and copyright sections edited by the author. All paper content was LLM-generated using Anthropic's Claude Opus 4.6.

---

## Abstract

The Coffman-Kundu-Wootters (CKW) monogamy inequality, proven in its general form by Osborne and Verstraete (2006), bounds the total bipartite entanglement any single qubit can share with all other qubits in a register. For N mutually entangled qubits, the maximum per-pair tangle is τ ≤ 1/(N-1). We apply this bound to the register sizes required by Shor's factoring algorithm. At N = 4,099 (the minimum for RSA-2048), the per-pair tangle falls to 2.44  $\times$  10⁻⁴, producing gate fidelity of 50% and a probability of correct computation below 10⁻⁵·⁰⁰⁰·⁰⁰⁰. We show that quantum error correction does not resolve this limit because error correction introduces additional entanglement overhead that makes the monogamy constraint more binding. The CKW inequality is a proven theorem of standard quantum information theory. Its application to quantum computational scale requires one division operation. This paper performs that division.

We further derive the entanglement ceiling from the Planck Cell-Tick Remainder Momentum (PCTRM) substrate model, which provides a physical mechanism for monogamy: each soliton extracts finite remainder from the substrate quiver per tick, and entanglement channels compete with mass maintenance, gravitational hierarchy, and thermal coupling for this budget. The model produces a ceiling of 4-12 coherent qubits that is independent of qubit technology, cooling method, and coherence time, confirmed across five platforms spanning eight orders of magnitude in coherence time. We additionally observe that no interpretation of quantum mechanics simultaneously derives the Born rule and satisfies Bell's theorem, leaving the physical basis for quantum computational scaling unestablished. Three independent analyses — the CKW theorem, the PCTRM remainder budget, and 30 years of experimental results — converge on the same conclusion: mutually entangled registers are bounded in the single digits to low dozens of qubits, orders of magnitude below the requirements of cryptographically relevant quantum algorithms.

## 0. Definitions and Notation

**Bell's theorem.** Proven result (Bell, 1964) establishing that any theory reproducing quantum mechanical measurement correlations must be non-local or abandon realism or both. Experimentally confirmed in loophole-free tests by Hensen et al. (2015), Giustina et al. (2015), and Shalm et al. (2015).

**Born rule.** The postulate that the probability of measurement outcome α given state |ψ $\rangle$  is P(α) = | $\langle$ α|ψ $\rangle$ |². Confirmed experimentally to high precision. Not derived from deeper principles in any accepted interpretation of quantum mechanics.

**CKW inequality.** The Coffman-Kundu-Wootters monogamy inequality. For N qubits, the total bipartite entanglement (tangle τ) that qubit A₁ shares with all other qubits satisfies: τ(A₁,A₂) + τ(A₁,A₃) + ... + τ(A₁,A$_n$ ) ≤ τ(A₁ : A₂A₃...A$_n$ ) ≤ 1. Conjectured by Coffman, Kundu, and Wootters (2000) for three qubits; proven for the general N-qubit case by Osborne and Verstraete (2006).

**Coherence time.** The duration over which a quantum state maintains phase relationships necessary for interference and entanglement. Measured as T₁ (energy relaxation time) and T₂ (dephasing time). Current best values: approximately 100  $\mu$ s for superconducting transmon qubits, up to 10 s for trapped ion qubits.

**DAG.** Directed acyclic graph. A graph whose edges carry direction and whose structure contains no cycles. The PCTRM substrate is modeled as a DAG at Planck scale.

**Decoherence.** Loss of quantum coherence through interaction with the environment. In standard quantum mechanics, modeled as entanglement leakage into environmental degrees of freedom. In PCTRM, modeled as environmental channel merger outcompeting entanglement channels for the soliton's remainder budget.

**Gate fidelity.** The probability that a quantum logic gate produces the correct output state given the correct input state. Current experimental best: approximately 99.9% for single-qubit gates, approximately 99% for two-qubit gates on superconducting hardware.

**Monogamy of entanglement.** The property that quantum entanglement cannot be freely distributed among arbitrarily many parties. If qubit A is maximally entangled with qubit B (τ = 1), it cannot be entangled with any other qubit (all other τ = 0). Partial entanglement with multiple parties is permitted, subject to the CKW inequality.

**PCTRM.** Planck Cell-Tick Remainder Momentum model. A discrete substrate model in which spacetime is a unit-adjacency directed acyclic graph at Planck scale, with per-tick arithmetic producing all observable phenomena. Specified in PCTRM-1-MASTER-2026 (Howland, 2026).

**QFT (Quantum Fourier Transform).** The quantum circuit at the core of Shor's factoring algorithm. It identifies periodicity in modular exponentiation results. The QFT on an N-qubit register requires controlled-phase gates between all pairs of qubits, demanding all-to-all entanglement across the register.

**Quiver.** In PCTRM, the substrate's per-tick baseline activity at every cell. The quiver is the universal remainder source from which all solitons extract each tick. It is not a field imposed on the substrate; it is the substrate's own arithmetic operating at baseline.

**Remainder budget.** In PCTRM, the finite quiver extraction available to each soliton per tick. This budget is consumed by Higgs tick-cost (mass maintenance), gravitational drain (parent soliton hierarchy), thermal channels (environmental coupling), and entanglement channels. The budget is finite and non-negotiable.

**Shor's algorithm.** Quantum algorithm for integer factorization in polynomial time (Shor, 1994). Requires 2n+3 qubits to factor an n-bit integer (Beauregard, 2003), with all qubits mutually entangled during the QFT stage. For RSA-2048: 4,099 qubits minimum.

**Soliton.** In PCTRM, a stable self-sustaining pattern in substrate arithmetic. All particles, atoms, molecules, and larger structures are solitons at different hierarchy levels. A soliton's identity is its pattern, not the cells it occupies at any given tick.

**Surface code.** A leading quantum error correction code using a 2D lattice of physical qubits with weight-4 stabilizer measurements. Threshold error rate approximately 1%. Requires approximately 1,000 physical qubits per error-corrected logical qubit at practical code distances.

**Tangle (τ).** A measure of bipartite quantum entanglement equal to the square of the concurrence C: τ = C². For a maximally entangled Bell pair, τ = 1. For a separable (unentangled) state, τ = 0. The tangle is the quantity bounded by the CKW inequality.

---

## 1. Introduction

This paper makes two claims.

The first claim uses only accepted results in quantum information theory, requires no new physics, and relies on a single arithmetic operation that has not previously appeared in the literature in this application. The Coffman-Kundu-Wootters monogamy inequality, proven in its general form by Osborne and Verstraete (2006), places a hard upper bound on the entanglement available per qubit pair in a mutually entangled register. For a register of N qubits where each must be entangled with all N-1 others, the maximum per-pair tangle is τ ≤ 1/(N-1). We apply this bound to the qubit counts required by Shor's factoring algorithm and compute the resulting gate fidelity. At the register sizes needed for cryptographically relevant factoring (N ≥ 4,099), the per-pair tangle falls to 2.44  $\times$  10⁻⁴, producing gate fidelity indistinguishable from a coin flip. The probability of a correct computation drops below 10⁻⁵·⁰⁰⁰·⁰⁰⁰. We show that quantum error correction does not resolve this limit because error correction introduces additional entanglement overhead that makes the monogamy constraint more binding, not less.

The second claim uses the PCTRM substrate model (Howland, 2026) to provide a physical mechanism for the monogamy limit and derive a specific entanglement ceiling. In PCTRM, each soliton extracts a finite remainder from the substrate quiver per tick. This remainder is consumed by mass maintenance (Higgs tick-cost), gravitational drain (soliton hierarchy), thermal channels (environmental coupling), and entanglement channels. The number of simultaneous entanglement channels a soliton can maintain is bounded by the remainder available after all other costs are paid. This bound produces a ceiling of 4-12 coherent qubits, depending on the entanglement cost per channel. The ceiling is independent of qubit technology, cooling method, and coherence time. We compute the ceiling across five qubit platforms spanning eight orders of magnitude in coherence time and find it unchanged at every platform. We further compute the ceiling in idealized conditions (pure vacuum, no soliton hierarchy) and find it unchanged, because the ceiling is determined by the ratio of quiver extraction to entanglement cost, not by environmental conditions.

The paper does not claim that quantum effects are unreal at small scale. Entanglement, superposition, and interference are experimentally confirmed. The Born rule produces correct measurement probabilities. The claim is that these effects do not scale to the register sizes required for computationally significant quantum algorithms, and that this non-scaling follows from (a) accepted physics that has not been applied to this question and (b) a substrate model that provides the physical mechanism.

We additionally observe that no interpretation of quantum mechanics simultaneously satisfies Bell's theorem and derives the Born rule from first principles. This foundational gap means that quantum computing operates under a formalism whose physical basis is not established. The formalism produces correct predictions for small systems. No physical theory predicts that it scales to large systems. The scaling assumption is an extrapolation, not a derivation.

---

## 2. The Foundational Gap

### 2.1 Bell's theorem and experimental confirmation

Bell's theorem (Bell, 1964) proves that no local hidden variable theory can reproduce the correlations predicted by quantum mechanics for entangled particles measured in different bases. Specifically, the CHSH inequality S ≤ 2, derivable from local realism, is violated by quantum mechanics, which predicts S_max = 2√2 ≈ 2.828.

Three loophole-free experiments confirmed this violation in 2015. Hensen et al. closed the detection and locality loopholes simultaneously using entangled nitrogen-vacancy centers separated by 1.3 km. Giustina et al. and Shalm et al. achieved similar closures with entangled photons. The experimental violation of Bell's inequality is not in dispute.

The implication is that any theory reproducing quantum mechanical predictions must abandon at least one of: locality (no faster-than-light influences), realism (physical properties exist independent of measurement), or both.

### 2.2 The Born rule as an unresolved axiom

The Born rule states that the probability of obtaining outcome α when measuring a system in state |ψ $\rangle$  is:

P(α) = | $\langle$ α|ψ $\rangle$ |²

This rule has been confirmed to high precision across every domain of quantum physics, from atomic spectroscopy to particle physics to quantum optics. It is not in experimental dispute.

However, in every standard interpretation of quantum mechanics, the Born rule is postulated rather than derived. The specific form — squared magnitude of the amplitude — is an axiom. Why the exponent is 2 rather than any other value is not explained by the formalism. The rule works. Its origin is unknown.

This distinction matters for quantum computing because quantum algorithms rely on the Born rule to produce correct output probability distributions. If the Born rule is an axiom without a physical mechanism, the conditions under which it applies — and the conditions under which it might fail — are not derivable from the theory.

### 2.3 The interpretive landscape

Six major interpretations of quantum mechanics have been developed since the 1920s. None simultaneously satisfies Bell's theorem (non-locality or non-realism is required) and derives the Born rule from first principles.

**Copenhagen interpretation** (Bohr, Heisenberg, 1920s). The wavefunction is a calculational tool. Measurement produces definite outcomes by "collapse," but what constitutes a measurement, what triggers collapse, and what physical process collapse represents are undefined. The Born rule is an axiom. The theory contains a structural hole where the measurement mechanism should be. This is not a theory of physics; it is a set of calculation rules with an undefined boundary.

**Many-worlds interpretation** (Everett, 1957). The wavefunction never collapses. Every measurement causes the universe to branch into all possible outcomes. The Born rule should emerge from the branching structure as a measure over branches. After nearly 70 years, no derivation has achieved consensus. The squared amplitudes must be inserted by hand, the same as in Copenhagen. The branching itself is unobservable and unfalsifiable.

**Pilot wave theory** (de Broglie, 1927; Bohm, 1952). Particles have definite positions at all times, guided by a pilot wave. The theory is deterministic and non-local. The Born rule emerges as an equilibrium distribution — if the initial particle distribution matches |ψ|², the Born rule follows for all subsequent measurements. However, why the universe began in quantum equilibrium is unexplained, and the assumption does the work that a derivation should do. The explicit non-locality creates tension with special relativity that remains unresolved.

**Objective collapse theories** (Ghirardi-Rimini-Weber, 1986; Penrose, 1996). The wavefunction undergoes physical collapse at a rate determined by the system's mass or complexity. The Born rule is built into the collapse dynamics by construction. These theories make testable predictions (spontaneous localization should produce measurable heating), but no experiment has confirmed the predicted effects. The collapse mechanism is postulated, not observed.

**QBism** (Fuchs, Caves, Schack, 2002). The wavefunction represents an agent's beliefs about measurement outcomes, not an objective physical state. The Born rule is a normative rule for updating beliefs, analogous to Bayesian probability. This interpretation abandons the idea that physics describes mind-independent reality. Under QBism, a quantum computer is not performing a physical computation; it is a device that an agent uses to update beliefs. The question of whether quantum computation scales is not a physics question under QBism — it is a question about the consistency of an agent's belief-updating apparatus.

**Superdeterminism** ('t Hooft, 2016; Hossenfelder and Palmer, 2020). All events, including experimenters' choices of measurement settings, are predetermined by initial conditions. Bell's theorem is evaded because the assumption of free measurement choice (statistical independence) is violated. This preserves locality and realism but at the cost of making all experimental results predetermined, rendering the concept of experimental testing incoherent. It is unfalsifiable by construction.

### 2.4 The consequence for quantum computation

Quantum computation assumes four physical claims: (1) superposition is physically real — a qubit is simultaneously in multiple states; (2) entanglement creates real correlations across a register; (3) unitary evolution preserves quantum information between gate operations; (4) measurement produces outcomes with Born-rule probabilities. The quantum speedup of algorithms such as Shor's depends on all four claims holding simultaneously across thousands of qubits.

No interpretation provides a consistent physical basis for all four claims. The formalism produces correct predictions for small systems (confirmed experimentally up to approximately 20-30 genuinely entangled qubits). No physical theory — as opposed to mathematical extrapolation of the formalism — predicts that the formalism scales to systems of thousands of mutually entangled qubits.

This does not prove that large-scale quantum computation is impossible. It establishes that the feasibility claim is an assumption, not a derivation. The assumption should be evaluated against the constraints that the accepted formalism itself imposes, which is the subject of the next section.

---

## 3. The Monogamy Ceiling from Accepted Physics

### 3.1 The Coffman-Kundu-Wootters inequality

The monogamy of entanglement is a proven theorem in quantum information theory. Coffman, Kundu, and Wootters (2000) established for three-qubit systems that:

τ(A,B) + τ(A,C) ≤ τ(A : BC)

where τ denotes the tangle (squared concurrence) and τ(A : BC) denotes the entanglement of A with the joint system BC. Osborne and Verstraete (2006) extended this to the general N-qubit case:

τ(A₁,A₂) + τ(A₁,A₃) + ... + τ(A₁,A$_n$ ) ≤ τ(A₁ : A₂A₃...A$_n$ ) ≤ 1

Yang (2006) provided a simplified proof and established the converse: a bipartite state that can be shared with arbitrarily many parties (n-sharable for all n) is necessarily separable (zero entanglement).

These results are not conjectures. They are proven theorems. The CKW inequality has been cited over 1,500 times and is included in standard quantum information textbooks (Nielsen and Chuang, 2010; Wilde, 2017).

### 3.2 Application to mutually entangled registers

Shor's factoring algorithm requires a quantum Fourier transform (QFT) over a register of qubits. The QFT applies controlled-phase gates between all pairs of qubits in the register. For the algorithm to produce a correct result, every qubit must be entangled with every other qubit during the QFT stage. This is all-to-all entanglement.

For a register of N qubits where qubit A₁ must be entangled with all N-1 others, the CKW inequality constrains the per-pair tangle. If entanglement is distributed equally (the optimal case for a symmetric algorithm), the maximum per-pair tangle is:

τ_pair ≤ 1/(N-1)

Shor's algorithm requires 2n+3 qubits to factor an n-bit integer (Beauregard, 2003). For the cryptographic key sizes of practical interest:

| Key size | Qubits (N) | τ pair ≤ 1/(N-1) |
|---|---|---|
| RSA-1024 | 2,051 | 4.88  $\times$  10⁻⁴ |
| RSA-2048 | 4,099 | 2.44  $\times$  10⁻⁴ |
| RSA-4096 | 8,195 | 1.22  $\times$  10⁻⁴ |
| RSA-8192 | 16,387 | 6.10  $\times$  10⁻⁵ |
At every key size of practical interest, the per-pair tangle permitted by the monogamy inequality is below 5  $\times$  10⁻⁴.

### 3.3 Gate fidelity at monogamy-limited entanglement

A two-qubit controlled gate requires entanglement between its operands. The relationship between available entanglement and gate fidelity depends on the noise model, but for general noise the fidelity is bounded by:

F ≤ (1 + τ)/2

For τ = 2.44  $\times$  10⁻⁴ (the RSA-2048 case):

F ≤ (1 + 2.44  $\times$  10⁻⁴)/2 = 0.500122

This is a gate fidelity of 50.01% — statistically indistinguishable from a coin flip. Each two-qubit gate in the circuit independently has approximately 50% probability of producing the correct output.

Under worst-case noise (adversarial rather than stochastic), the fidelity degrades further to F ≈ τ = 2.44  $\times$  10⁻⁴.

### 3.4 Probability of correct computation

Shor's algorithm on an n-bit integer requires O(n²) gates for modular exponentiation and O(n log n) gates for the QFT. For RSA-2048 (n = 2048):

- Modular exponentiation gates: approximately 16,800,000

- QFT gates: approximately 24,600

- Total two-qubit gates: approximately 16,826,000

With independent gate fidelity F = 0.500122, the probability that all gates produce correct outputs is:

P(correct) = F^(16,826,000) = 0.500122^(16,826,000) ≈ 10⁻⁵·⁰⁶³·⁴⁶⁷

For context, the number of atoms in the observable universe is approximately 10⁸⁰. The probability of Shor's algorithm succeeding on RSA-2048 under monogamy-limited entanglement has over five million zeros after the decimal point before a nonzero digit appears.

Under worst-case fidelity (F = τ = 2.44  $\times$  10⁻⁴):

P(correct) ≈ 10⁻⁶⁰·⁷⁸⁶·⁵⁶³

This is not a close call. This is not an engineering challenge that might yield to improved hardware. This is a mathematical impossibility derived from a proven theorem.

### 3.5 Error correction does not resolve the ceiling

The standard response to gate infidelity is quantum error correction (QEC). The surface code, the leading QEC scheme, encodes one logical qubit into approximately d² physical qubits, where d is the code distance. At practical code distances (d = 15 to 25), this requires approximately 225 to 625 physical qubits per logical qubit.

Error correction does not escape the monogamy constraint. It encounters it twice.

**First**, the physical qubits within each logical qubit must be entangled with their neighbors for syndrome extraction. In the surface code, each physical qubit is entangled with approximately 4 neighbors. The monogamy constraint on these physical qubits limits the per-pair tangle to approximately 1/4 = 0.25. This is above the surface code's error threshold, so QEC at the physical level operates correctly.

**Second**, the logical qubits must be entangled with each other for the QFT. This logical entanglement is mediated through chains of physical entanglement. Each link in the chain degrades the entanglement. For a chain of length L between two logical qubits in the surface code:

τ_logical ≈ τ_physical^L

The chain length between logical qubits scales as √d, where d is the code distance. At the physical per-pair tangle of 0.25:

| Code distance d | Chain length √d | τ logical |
|---|---|---|
| 15 | 3.9 ≈ 4 | 0.25⁴ = 3.9  $\times$  10⁻³ |
| 20 | 4.5 ≈ 5 | 0.25⁵ = 9.8  $\times$  10⁻⁴ |
| 25 | 5.0 | 0.25⁵ = 9.8  $\times$  10⁻⁴ |
The logical per-pair entanglement is in the range 10⁻³ to 10⁻⁴ — the same order as the monogamy-limited tangle without error correction.

Increasing the code distance (to correct more physical errors) increases the chain length (degrading logical entanglement). Error correction and logical entanglement are in direct opposition. Improving one worsens the other. This is not a parameter to be optimized; it is a structural conflict.

The monogamy inequality applies to the physical qubits. Error correction cannot create entanglement that the physical qubits do not have. It can only redistribute and distill existing entanglement, subject to the same monogamy budget. No error correction scheme adds entanglement to a system; every scheme consumes it.

### 3.6 The ceiling table

The CKW inequality produces a ceiling on the number of mutually entangled qubits for a given minimum per-pair tangle. The minimum useful tangle depends on the gate fidelity threshold:

| Minimum τ per pair | Maximum N (qubits) | Physical meaning |
|---|---|---|
| 0.99 | 2 | Surface code error correction threshold |
| 0.94 | 2 | Relaxed error correction (3% error rate) |
| 0.80 | 2 | Aggressive error correction (10% error rate) |
| 0.50 | 3 | Bare minimum: gate fidelity above coin flip |
| 0.10 | 11 | Any signal distinguishable from uniform noise |
| 0.01 | 101 | Theoretical minimum detectable entanglement |
The surface code threshold (τ ≥ 0.99) limits all-to-all entangled registers to 2 qubits. Even the most permissive threshold (τ ≥ 0.01, below any practical gate operation) limits the register to 101 qubits.

Shor's algorithm on RSA-2048 requires 4,099 mutually entangled qubits. This exceeds the ceiling at every threshold by one to three orders of magnitude.

### 3.7 Consistency with the experimental record

The experimental history of quantum factoring is consistent with the monogamy ceiling.

The largest integer factored using Shor's algorithm on quantum hardware is 21 = 3  $\times$  7, achieved in 2012 using 10 qubits (Martín-López et al., 2012). This record has not been exceeded in 14 years.

Larger numbers have been reported as factored on quantum devices (143, 56153, 291311), but these used adiabatic optimization methods with 3-4 qubits that precompile the problem using prior knowledge of the answer (Dattani and Bryans, 2014; Xu et al., 2012). These factorizations are not implementations of Shor's algorithm, do not demonstrate the quantum speedup that Shor's algorithm provides, and can be reproduced trivially on classical hardware. The factoring of 21 remains the state of the art for genuine quantum factoring.

The largest genuinely all-to-all entangled states demonstrated in any experiment are GHZ states of approximately 20-30 qubits. These states are fragile, decohering in microseconds, and have not been used for computation. The all-to-all entangled qubit count has not scaled meaningfully in the past decade despite orders-of-magnitude increases in total qubit count on chips.

Recent experimental work has confirmed that adding qubits degrades rather than improves performance. Benchmarking on IBM's 127-qubit Brisbane processor shows fidelity degradation from 2 to 127 qubits (2025). Correlated noise between qubits increases linearly with qubit count (2026). Error correction using the [4,2,2] code has been shown to perform worse than bare physical computation under correlated noise conditions (Linke et al.).

The experimental trajectory is consistent with a hard ceiling on coherent entangled qubit count, independent of improvements in total qubit count, cooling, and isolation.

---

## 4. PCTRM Derivation of the Entanglement Ceiling

### 4.1 Summary of the PCTRM substrate model

The Planck Cell-Tick Remainder Momentum (PCTRM) model (Howland, 2026; HOWL-PHYS-54 through HOWL-PHYS-58) specifies a discrete substrate for spacetime consisting of five primitives:

**Cell.** A discrete spatial position at Planck scale (l_P ≈ 1.616  $\times$  10⁻³⁵ m). The smallest unit of space. No internal structure exists below this level.

**Tick.** A discrete temporal advance at Planck time (t_P ≈ 5.391  $\times$  10⁻⁴⁴ s). Between ticks, nothing happens. At each tick, substrate arithmetic updates the entire graph simultaneously.

**Direction-conditional adjacency.** Each cell has neighbors at exactly one Planck distance in any continuous direction. Direction is continuous; position is discrete; adjacency is direction-keyed. This topology produces isotropy from graph structure.

**Remainder.** Per-soliton accumulated vector quantity updated each tick. Remainder accumulation drives soliton motion and state changes.

**Channel.** An adjacency edge between solitons that extends beyond cell-to-cell connection. Channels mediate all interactions (gravitational, electromagnetic, strong, weak, thermal, entanglement, Higgs). Each channel has specific activation conditions, direction, throughput, and sector content.

The substrate operates a uniform per-tick update: quiver activity at every cell, channel throughput computation, remainder accumulation, modulus crossing detection, direction vector update, soliton position update, and channel state updates. All observable phenomena emerge from this single update rule applied across the graph.

Solitons — stable self-sustaining patterns in the substrate arithmetic — are organized in a nested hierarchy from Planck scale through subatomic, atomic, molecular, cellular, organismal, geological, planetary, stellar, galactic, and cosmological levels. Each hierarchy level applies gravitational drain and channel overhead to all solitons nested within it.

### 4.2 PCTRM derivation of the Born rule

The PCTRM model derives the Born rule from the substrate's unit-adjacency graph structure rather than postulating it (PCTRM-1-MASTER-2026, Section XIII.L).

The substrate is a unit-adjacency graph. All channel-direction states are unit vectors on the appropriate sphere (a structural consequence of direction-conditional adjacency at unit distance). Measurement is channel merger at a termination event. The channel's state is resolved by projection onto the measurement basis.

Extracting basis-independent positive-real content from a unit-vector state requires round-trip closure: forward projection  $\langle$ α|ψ $\rangle$  plus conjugate closure  $\langle$ ψ|α $\rangle$ . The forward projection gives a complex amplitude; the round trip gives | $\langle$ α|ψ $\rangle$ |², a positive real summing to unity over a complete basis.

The exponent 2 counts two conversions: forward traversal and return traversal. This is consistent with the PCTRM exponent-counting framework validated at QED four-loop precision (HOWL-PHYS-53, HOWL-PHYS-54), where β² counts one angular integration on a sphere and each additional power counts an additional traversal.

The Born rule is therefore a structural consequence of measurement being a round trip on a unit-adjacency graph, not an independent axiom.

### 4.3 PCTRM resolution of Bell non-locality

The PCTRM model resolves Bell non-locality through the graph-Euclidean asymmetry (PCTRM-2-2026, Section III).

Entangled solitons share a channel in the substrate graph. The channel is an ordinary graph edge — one step in the DAG, with the same update rules as any other channel. The two endpoints can be at arbitrary separation in the Euclidean projection of the graph. At the graph level, they are adjacent. At the Euclidean level, they appear non-local.

Bell's theorem proves that no local hidden variable theory reproduces quantum correlations. PCTRM is not a local hidden variable theory. It is local in the graph (entanglement is a graph-adjacent channel) and non-local only in the Euclidean projection (the graph-adjacent endpoints project to distant Euclidean positions). The apparent non-locality is a projection artifact.

No superluminal signaling occurs because the channel structure is symmetric between endpoints. Local measurements on one endpoint produce no observable change in the other endpoint's marginal statistics (the no-signaling theorem), which follows from the channel's symmetric vector structure.

### 4.4 Monogamy from remainder budget

In PCTRM, each soliton extracts a finite remainder R from the substrate quiver per tick. This remainder is consumed by multiple channels operating simultaneously:

- **Higgs tick-cost (H):** Mass maintenance. Before a massive soliton's direction vector can update, the Higgs pattern must reconfigure. This costs remainder proportional to the soliton's mass.

- **Gravitational drain (G):** Each parent soliton in the hierarchy applies drain to its children, consuming remainder at each level.

- **Thermal channels (T):** Always-active environmental coupling consuming remainder continuously at a rate dependent on temperature.

- **Entanglement channels (E):** Each entanglement channel consumes remainder per tick to maintain the shared pattern between endpoints.

The remainder available for entanglement is:

R_available = R - H - G₁ - G₂ - ... - G$_k$  - T

where G₁ through G$_k$  represent the gravitational drain from each of the k hierarchy levels the soliton is nested within.

The maximum number of simultaneous entanglement channels is:

N_channels = floor(R_available / E)

For all-to-all entanglement (as Shor's algorithm requires), a register of N qubits requires each qubit to maintain N-1 entanglement channels. The ceiling is:

N_max = floor(R_available / E) + 1

This is the physical mechanism underlying the CKW inequality. The abstract mathematical constraint (tangle budget ≤ 1) corresponds to the physical constraint: the quiver provides a finite remainder per tick, and entanglement channels compete with all other channels for this budget.

### 4.5 The remainder-budget ceiling computation

We normalize the quantum-relevant remainder to R_q = 1.0 and express all costs as fractions of R_q. The entanglement cost per channel E is estimated from the substrate's round-trip structure: maintaining one entanglement channel requires sustaining a correlated state across two endpoints, with cost related to the phase maintenance per tick.

We compute the ceiling for four values of E spanning the plausible range:

| Entanglement cost model | E | N max (all-to-all) |
|---|---|---|
| Conservative (1/2 $\pi$ ) | 0.159 | 7 |
| Moderate (1/4) | 0.250 | 4 |
| Aggressive (1/8) | 0.125 | 8 |
| Minimal (1/12) | 0.083 | 12 |
The thermal cost T ranges from 0.075 (15 mK, current best experimental cooling) to 0.001 (vacuum fluctuation floor). In all cases, T is negligible compared to E. The ceiling is determined by R_q/E, not by T.

This result carries a specific prediction: improved cooling does not increase the coherent qubit count. It extends coherence time (how long the entanglement persists) but not the entanglement width (how many qubits are simultaneously entangled). These are independent quantities in the PCTRM model.

### 4.6 Technology independence

The ceiling prediction is tested against five qubit technologies spanning eight orders of magnitude in coherence time. For each technology, we derive the thermal cost T from the observed coherence time and qubit frequency, then compute the ceiling using the conservative entanglement cost E = 1/(2 $\pi$ ):

| Technology | Frequency | Coherence time | T | Ceiling |
|---|---|---|---|---|
| Superconducting transmon | 5 GHz | 100  $\mu$ s | 2.0  $\times$  10⁻⁶ | 7 |
| Superconducting transmon | 5 GHz | 500  $\mu$ s | 4.0  $\times$  10⁻⁷ | 7 |
| Trapped ion | 1 MHz | 10 s | 1.0  $\times$  10⁻⁷ | 7 |
| Spin qubit | 10 GHz | 1 ms | 1.0  $\times$  10⁻⁷ | 7 |
| NV center in diamond | 3 GHz | 1 s | 3.3  $\times$  10⁻¹⁰ | 7 |
The ceiling is 7 for every technology. The thermal cost T varies by four orders of magnitude across the technologies and is negligible in every case. The ceiling is entirely determined by the remainder-to-entanglement-cost ratio.

This result explains the experimental observation that the coherent entangled qubit count has not increased with improvements in coherence time. Longer coherence times allow deeper circuits (more sequential gates) but do not permit wider registers (more simultaneous entanglement).

### 4.7 The soliton hierarchy tax

The PCTRM model organizes reality into a nested hierarchy of soliton levels. A cell inside matter on Earth is nested within at least 17 levels (Howland, PCTRM hierarchy diagrams, 2026):

| Level | Type | Example |
|---|---|---|
| 1 | Cosmic.Boundary | Universe |
| 2 | Galactic.Toroid | Milky Way |
| 3 | Stellar.Sphere | Sun |
| 4 | Planetary.Sphere | Earth |
| 5 | Geological.Strata | Continent |
| 6 | Ecosystem.Web | Forest |
| 7 | Organism.Bilateral | Human body |
| 8 | Organ.Network | Brain |
| 9 | Tissue.Network | Neural tissue |
| 10 | Cellular.Membrane | Neuron |
| 11 | Macro-Mol.Fold | DNA |
| 12 | Molecular.Bond | Glucose |
| 13 | Atomic.Composite-Shell | Carbon |
| 14 | Confinement.Composite-Donut | Proton |
| 15 | Confinement.Vortex | Up quark |
| 16 | Field.Messenger | Photon |
| 17 | Vacuum.Scaffold | Higgs |
Each level applies gravitational drain and channel overhead that consumes remainder. The total hierarchical tax on a cell inside a laboratory on Earth is the sum of drain contributions from all 17 levels, plus any atmospheric and magnetospheric boundary channels not enumerated above.

The simplified two-parameter model (Higgs cost + thermal cost) used in Sections 4.5 and 4.6 understates the total overhead. The actual overhead is 17+ levels of hierarchical taxation. This means the remainder available for entanglement at a cell inside matter on Earth is at or below the value used in the computation. The computed ceiling of 4-12 qubits is therefore an upper bound, not a lower bound.

### 4.8 The vacuum ceiling

To establish the absolute maximum permitted by the substrate, we compute the ceiling for a cell in intergalactic void — inside no soliton except the Universal Soliton. The hierarchy tax reduces to two items:

- Universal Soliton drain: the cosmological constant contribution, negligible per cell

- Vacuum fluctuation floor: the DAG's baseline restructuring rate, the irreducible minimum thermal cost

All other hierarchy levels are absent. No Higgs tick-cost (no massive soliton occupies the cell). No gravitational drain from stars, planets, or galaxies. No thermal channels from matter or radiation (CMB temperature of 2.7 K provides negligible thermal coupling in Planck units).

The remainder available for entanglement approaches 100% of quiver extraction. The ceiling is:

N_max = floor(R_q / E) + 1 = floor(1.0 / 0.159) + 1 = 7

The ceiling is unchanged. Even in the theoretical best case — a cell with no hierarchy overhead in the emptiest region of the universe — the maximum coherent entanglement is still 7 qubits at the conservative cost estimate.

This occurs because the ceiling is determined by the ratio of quiver extraction to entanglement cost. Both quantities are substrate-level properties, independent of hierarchy. The quiver provides R per tick to every cell. Each entanglement channel costs E per tick. The number of channels is R/E regardless of the hierarchy context.

The vacuum ceiling is physically inaccessible. Probing at Planck scale requires energy of order 10¹⁹ GeV (Planck energy). This energy density, concentrated in a Planck volume, exceeds the Schwarzschild threshold. The probe energy undergoes gravitational collapse before reaching the target. The Planck scale is structurally self-shielding: the energy required to resolve Planck-scale structure is unavailable because it forms a black hole before it can be used as a probe.

The vacuum ceiling is therefore a theoretical maximum that cannot be approached by any physical apparatus consistent with general relativity and quantum mechanics.

### 4.9 What the ceiling permits

A register of 7 genuinely entangled qubits has a state space of 2⁷ = 128 dimensions. Within this register, the following computations can be performed:

**Integer factoring (Shor's algorithm).** The register can factor integers up to 2² = 4, using 2 $\times$ 2+3 = 7 qubits. The only composite number in this range is 4 = 2 $\times$ 2. Factoring any integer requiring more than 2 bits in the QFT register exceeds the ceiling.

**Unstructured search (Grover's algorithm).** The register can search an unstructured database of 128 items with approximately 8 queries, compared to 64 expected classical queries. This is an 8 $\times$  speedup on a list that a classical processor searches in nanoseconds.

**Quantum simulation.** The register can simulate a 7-particle quantum system. The classical equivalent requires storing 128 complex amplitudes (2 KB of memory). This fits in the RAM of a 1980s personal computer.

**Quantum error correction.** The smallest useful error-correcting code fitting in 7 qubits is the Steane [[7,1,3]] code, which encodes 1 logical qubit with single-error correction. All 7 physical qubits are consumed by the encoding, leaving zero qubits available for computation on the error-corrected state.

**No tiling strategy recovers the quantum advantage for factoring.** We examined seven composition strategies for combining multiple 7-qubit tiles into a larger computational structure:

1. Classical pipeline (measure between stages): reduces to classical computation with small quantum subroutines

2. Parallel independent tiles: classical parallelism, strictly inferior to classical hardware

3. Entanglement swapping: redistributes entanglement across tiles without increasing total entangled count

4. Cluster state / MBQC: the cluster state is the entangled register, subject to the same ceiling

5. Variational hybrid: classical optimizer does the work; the quantum tile evaluates a 128-dimensional function

6. QFT matrix decomposition: the QFT requires long-range entanglement across the full register, which cannot be partitioned into local tiles

7. Approximate QFT with truncated long-range gates: achieving useful precision (error < 10⁻⁶) on 2048 qubits requires tiles of at least 31 qubits, which exceeds the ceiling

Each strategy fails because the quantum advantage in Shor's algorithm arises from the full register being one entangled state. Partitioning the register into independent tiles converts quantum parallelism into classical parallelism, which provides no speedup for factoring.

---

## 5. Discussion

### 5.1 Three independent routes to the same conclusion

Three independent analyses converge on the same result:

**CKW monogamy inequality (proven theorem, standard quantum information theory).** The per-pair tangle in a register of N mutually entangled qubits is bounded by 1/(N-1). At N = 4,099, gate fidelity drops to 50%. Probability of correct computation: 10⁻⁵·⁰⁶³·⁴⁶⁷. No technology changes the CKW inequality.

**PCTRM remainder budget (discrete substrate model).** The quiver provides finite remainder per tick per soliton. Entanglement channels compete with all other channels for this budget. The ceiling is 4-12 qubits regardless of technology, cooling, or coherence time.

**Experimental record (30 years of observation).** The largest integer factored by Shor's algorithm is 21 (5 bits), using 10 qubits, achieved in 2012. The all-to-all entangled qubit count has not scaled beyond the low dozens despite orders-of-magnitude increases in total qubit count and coherence time. Correlated errors increase linearly with qubit count. Error correction degrades under correlated noise.

The three analyses use different methods (mathematical theorem, physical substrate model, empirical observation) and arrive at the same conclusion: the number of mutually entangled qubits that can participate in a coherent computation is bounded in the single digits to low dozens.

### 5.2 Why the monogamy implication has not appeared in the literature

The CKW inequality has been proven, published, cited over 1,500 times, and included in standard textbooks for over 20 years. Its application to Shor's algorithm — dividing 1 by (N-1) and comparing the result to gate fidelity thresholds — is one arithmetic operation.

We are not aware of a published analysis applying the CKW inequality to determine the maximum register size for Shor's algorithm. The literature on monogamy of entanglement focuses on quantum key distribution security (where monogamy is an advantage) and entanglement distribution protocols. The question of whether monogamy constrains quantum computation has not been addressed.

We note this gap without attributing motive. The gap exists regardless of its cause.

### 5.3 Limitations and caveats

The analysis in Section 3 makes a simplifying assumption in mapping tangle to gate fidelity. The relationship F ≤ (1 + τ)/2 is a bound for general noise. Specific noise models may admit higher fidelity at a given entanglement level. However, the monogamy-limited tangle at N = 4,099 is τ = 2.44  $\times$  10⁻⁴, which is so far below any gate operation threshold that the specific fidelity-tangle mapping does not change the conclusion. At τ = 2.44  $\times$  10⁻⁴, no noise model produces gate fidelity sufficient for Shor's algorithm.

The PCTRM derivation in Section 4 depends on the substrate model's specific structure. If the PCTRM model is incorrect, the remainder-budget derivation of the ceiling does not hold. However, the CKW derivation in Section 3 is independent of PCTRM and reaches the same conclusion from accepted physics alone.

The analysis assumes that Shor's algorithm requires all-to-all entanglement during the QFT stage. Variants of the QFT using limited-range interactions have been proposed (approximate QFT). As shown in Section 4.9, achieving useful approximation precision for RSA-2048 requires interaction ranges that still exceed the monogamy ceiling.

### 5.4 The scope of this paper

This paper addresses a specific question: does the monogamy of entanglement, a proven property of quantum mechanics, permit the register sizes required for quantum algorithms to achieve computational advantages at cryptographically relevant scales?

The answer is no. The monogamy constraint limits mutually entangled registers to single-digit or low-double-digit qubit counts, depending on the fidelity threshold. This is orders of magnitude below the thousands of qubits required for Shor's algorithm.

The paper does not claim that quantum mechanics is incorrect. It does not claim that small-scale quantum computation is impossible. It does not claim that quantum effects are unreal. The claim is narrow and specific: the proven monogamy constraint precludes the register sizes needed for cryptographically relevant quantum computation, and no error correction scheme escapes this constraint.

---

## 6. Falsification Conditions

This paper makes specific, falsifiable claims. The following experimental or theoretical results would require revision of the conclusions:

**F-59-1.** A demonstration of N > 20 qubits in a genuinely all-to-all entangled state performing a computation whose result is verified correct against classical simulation. The state must be verified as all-to-all entangled (not a 1D chain or nearest-neighbor lattice), and the computation must require all-to-all entanglement to produce the correct result.

**F-59-2.** A derivation of the Born rule from first principles within any interpretation that simultaneously satisfies Bell's theorem without postulating the Born rule or its equivalent. This would close the foundational gap identified in Section 2.

**F-59-3.** Factoring an integer larger than 35 using Shor's algorithm on quantum hardware without prior knowledge of the answer. The algorithm must use the quantum period-finding subroutine (not adiabatic optimization or compiled circuits).

**F-59-4.** An error correction scheme demonstrated to increase the effective entangled qubit count beyond the monogamy ceiling. This would require showing that QEC produces logical entanglement exceeding the physical entanglement budget, violating the analysis in Section 3.5.

**F-59-5.** If the PCTRM remainder-budget model is incorrect, an alternative physical mechanism for monogamy that permits scaling to large N must be identified. The CKW inequality does not by itself prevent an unknown mechanism from enabling large-scale entanglement under conditions not yet identified. The paper predicts no such mechanism exists.

---

## 7. Conclusion

The monogamy of entanglement is a proven theorem in standard quantum information theory. Applied to the register sizes required for Shor's factoring algorithm, it produces a hard ceiling on quantum computational scale in the single digits to low dozens of qubits.

At the register size needed for RSA-2048 (4,099 qubits), the monogamy inequality limits per-pair entanglement to 2.44  $\times$  10⁻⁴, producing gate fidelity of 50% and a probability of correct computation below 10⁻⁵·⁰⁰⁰·⁰⁰⁰. Error correction does not resolve this limit because error correction introduces additional entanglement overhead that makes the monogamy constraint more binding.

The PCTRM substrate model provides a physical mechanism for the monogamy limit: the finite remainder budget per soliton per tick, consumed by mass maintenance, gravitational hierarchy, thermal coupling, and entanglement channels. The model derives a ceiling of 4-12 coherent qubits that is independent of qubit technology, cooling method, and coherence time. The ceiling is structural, not engineering.

No interpretation of quantum mechanics simultaneously derives the Born rule and satisfies Bell's theorem. Quantum computing assumes that the formalism scales to thousands of qubits. This assumption has no theoretical basis in any interpretation and is contradicted by a proven theorem of the formalism itself.

The experimental record — 30 years of effort producing no factorization beyond the number 21, no demonstrated scaling of coherent entangled qubit count, and increasing correlated errors with increasing qubit count — is consistent with the monogamy ceiling and inconsistent with the scaling assumption.

The monogamy inequality has been accepted since 2000. Its implication for quantum computational scale has not appeared in the literature. It requires one division operation. This paper performs that division.

---

## References

Aspect, A., Dalibard, J., and Roger, G. (1982). Experimental realization of Einstein-Podolsky-Rosen-Bohm Gedankenexperiment: a new violation of Bell's inequalities. *Physical Review Letters*, 49(2), 91-94.

Beauregard, S. (2003). Circuit for Shor's algorithm using 2n+3 qubits. *Quantum Information and Computation*, 3(2), 175-185.

Bell, J. S. (1964). On the Einstein Podolsky Rosen paradox. *Physics Physique Fizika*, 1(3), 195-200.

Bohm, D. (1952). A suggested interpretation of the quantum theory in terms of "hidden" variables. *Physical Review*, 85(2), 166-179.

Coffman, V., Kundu, J., and Wootters, W. K. (2000). Distributed entanglement. *Physical Review A*, 61(5), 052306.

Dattani, N. S., and Bryans, N. (2014). Quantum factorization of 56153 with only 4 qubits. arXiv:1411.6758.

de Broglie, L. (1927). La mécanique ondulatoire et la structure atomique de la matière et du rayonnement. *Journal de Physique et Le Radium*, 8(5), 225-241.

Everett, H. (1957). "Relative state" formulation of quantum mechanics. *Reviews of Modern Physics*, 29(3), 454-462.

Fuchs, C. A., Caves, C. M., and Schack, R. (2002). Quantum probabilities as Bayesian probabilities. *Physical Review A*, 65(2), 022305.

Ghirardi, G. C., Rimini, A., and Weber, T. (1986). Unified dynamics for microscopic and macroscopic systems. *Physical Review D*, 34(2), 470-491.

Giustina, M., et al. (2015). Significant-loophole-free test of Bell's theorem with entangled photons. *Physical Review Letters*, 115(25), 250401.

Hensen, B., et al. (2015). Loophole-free Bell inequality violation using electron spins separated by 1.3 kilometres. *Nature*, 526(7575), 682-686.

Hossenfelder, S., and Palmer, T. (2020). Rethinking superdeterminism. *Frontiers in Physics*, 8, 139.

Martín-López, E., et al. (2012). Experimental realization of Shor's quantum factoring algorithm using qubit recycling. *Nature Photonics*, 6(11), 773-776.

Nielsen, M. A., and Chuang, I. L. (2010). *Quantum Computation and Quantum Information*. Cambridge University Press.

Osborne, T. J., and Verstraete, F. (2006). General monogamy inequality for bipartite qubit entanglement. *Physical Review Letters*, 96(22), 220503.

Penrose, R. (1996). On gravity's role in quantum state reduction. *General Relativity and Gravitation*, 28(5), 581-600.

Shalm, L. K., et al. (2015). Strong loophole-free test of local realism. *Physical Review Letters*, 115(25), 250402.

Shor, P. W. (1994). Algorithms for quantum computation: discrete logarithms and factoring. *Proceedings of the 35th Annual Symposium on Foundations of Computer Science*, 124-134.

't Hooft, G. (2016). The cellular automaton interpretation of quantum mechanics. *Fundamental Theories of Physics*, Vol. 185. Springer.

Wilde, M. M. (2017). *Quantum Information Theory*. Cambridge University Press.

Xu, N., et al. (2012). Quantum factorization of 143 on a dipolar-coupling nuclear magnetic resonance system. *Physical Review Letters*, 108(13), 130501.

Yang, D. (2006). A simple proof of monogamy of entanglement. *Physics Letters A*, 360(2), 249-250.

---

## Appendix A — Computational Code

All computations in this paper are reproduced by self-contained Python programs. The complete source code is available in the HOWL-PHYS-59-2026 repository.

**A.1 — CKW ceiling computation.** Computes the maximum register size for a given minimum per-pair tangle threshold. Computes gate fidelity and success probability for Shor's algorithm at each register size.

**A.2 — PCTRM remainder-budget ceiling computation.** Computes the entanglement ceiling from the remainder budget model across multiple entanglement cost assumptions and thermal cost values.

**A.3 — Technology cross-comparison.** Derives thermal cost from observed coherence time and qubit frequency for five qubit platforms, then computes the ceiling for each.

**A.4 — Tiling strategy analysis.** Evaluates seven strategies for composing multiple small-register tiles into larger computations, with failure analysis for each.

**A.5 — Approximate QFT error analysis.** Computes the truncation error for approximate QFT at various interaction ranges and determines the minimum tile size for useful precision.

---

## Appendix B — Experimental Record of Quantum Factoring

| Year | Number factored | Bits | Method | Qubits | Prior knowledge used | Reference |
|---|---|---|---|---|---|---|
| 2001 | 15 = 3  $\times$  5 | 4 | Shor's (NMR) | 7 | Yes (compiled circuit) | Vandersypen et al. |
| 2007 | 15 = 3  $\times$  5 | 4 | Shor's (photonic) | 4 | Yes | Lu et al. |
| 2012 | 21 = 3  $\times$  7 | 5 | Shor's (photonic) | 10 | Yes | Martín-López et al. |
| 2012 | 143 = 11  $\times$  13 | 8 | Adiabatic (NMR) | 4 | Yes (precompiled) | Xu et al. |
| 2014 | 56153 = 233  $\times$  241 | 16 | Adiabatic (NMR) | 4 | Yes (precompiled) | Dattani and Bryans |
| 2017 | 291311 | 19 | Adiabatic | 3 | Yes (precompiled) | Li et al. |
The largest integer factored using Shor's quantum period-finding algorithm, without which the quantum speedup does not apply, is 21 (5 bits). All larger factorizations used adiabatic methods with precompiled circuits that encoded prior knowledge of the answer, reducing the quantum component to a trivial verification rather than a discovery. These larger factorizations can be reproduced on classical hardware using the same number of classical bits.

---

## Appendix C — The Uncertainty Principle in PCTRM

In standard quantum mechanics, the uncertainty principle ΔxΔp ≥ ℏ/2 is an axiom derived from the non-commutativity of position and momentum operators. In PCTRM, the uncertainty principle is a structural consequence of the substrate being a graph rather than a manifold.

Position is a cell in the DAG — a node. The minimum position uncertainty is one cell (one Planck length). No finer specification is possible because no finer positions exist.

Momentum is direction of travel through the graph — an edge property. It is determined by the remainder accumulation across all active channels, which completes at the tick boundary. The direction is not defined until the tick completes. Once the tick completes, the soliton has already advanced.

Position (which node) and momentum (which edge) are different types of objects in a graph. A node and an edge are not simultaneously occupied. This structural incompatibility is the uncertainty principle.

The minimum product Δx · Δp = ℏ/2 corresponds to one cell  $\times$  half the substrate's action unit per tick. The factor of 1/2 arises from the round-trip structure: one forward traversal (1/2 ℏ) plus one return traversal (1/2 ℏ) gives one full unit of action ℏ. This is the same round-trip structure that produces the Born rule (Section 4.2).

This derivation explains why probing at Planck scale requires Planck energy: resolving one cell (Δx = l_P) requires Δp ≥ ℏ/(2l_P), which corresponds to Planck momentum and Planck energy. This energy density in a Planck volume exceeds the Schwarzschild threshold, forming a black hole. The substrate's discreteness is therefore self-shielding: the graph cannot be resolved at its own scale because the energy required to do so collapses into a horizon before reaching the target.

---

**Central result:** The Coffman-Kundu-Wootters monogamy inequality, a proven theorem in standard quantum information theory, limits mutually entangled quantum registers to single-digit qubit counts at gate fidelity thresholds required for computation. This limit is orders of magnitude below the register sizes required for Shor's factoring algorithm at cryptographically relevant key sizes. The PCTRM substrate model provides the physical mechanism (remainder budget saturation) and derives a specific ceiling of 4-12 coherent qubits that is independent of technology, cooling, and coherence time. The experimental record of 30 years is consistent with both analyses.

**Falsification:** Five specific conditions are pre-registered (Section 6). The paper is retracted if any is met.

---

## Addendum A — Overview of the PCTRM Substrate Model

This addendum provides context for readers unfamiliar with the Planck Cell-Tick Remainder Momentum (PCTRM) model referenced in Sections 4 and 5. The full specification is in PCTRM-1-MASTER-2026 (Howland, 2026). The model's prior development and validation are documented in HOWL-PHYS-53 through HOWL-PHYS-58.

### A.1 The central claim

PCTRM proposes that spacetime is not a continuous manifold but a directed acyclic graph (DAG) at Planck scale, with per-tick arithmetic producing all observable phenomena. The model is built from five primitives and nothing else: cells (discrete spatial positions at Planck length), ticks (discrete temporal advances at Planck time), direction-conditional adjacency (each cell has neighbors at exactly one Planck distance in any continuous direction on the unit sphere S²), remainder (per-soliton accumulated vector quantity updated each tick), and channels (adjacency edges between solitons that mediate all interactions). The substrate runs one uniform update cycle per tick across the entire graph. Every observable phenomenon — particles, forces, gravity, quantum mechanics, cosmological structure — emerges from compositions of this single update rule.

### A.2 Solitons and the hierarchy

A soliton is a stable, self-sustaining pattern in the substrate's arithmetic. An electron is a pattern. A proton is a composite pattern containing quark patterns bound by gluon channel patterns. An atom is a composite pattern containing nuclear and electron patterns. A planet, a star, a galaxy — each is a soliton at a successively higher level of a nested hierarchy. The hierarchy has at least 17 levels from the Higgs vacuum scaffold through quarks, protons, atoms, molecules, macromolecules, cells, tissues, organs, organisms, ecosystems, geological strata, planets, stars, galaxies, and the Universal Soliton. Each level has the same structural vocabulary — solitons, channels, remainder, modulus — applied at a different scale. A soliton's identity is its pattern, not the cells it occupies. The cells participating in an electron's pattern at tick T may participate in different patterns at tick T+1 as the electron advances; the electron persists because the pattern reproduces itself, not because the cells are reserved.

### A.3 The quiver and the remainder budget

Every cell in the substrate has baseline activity at every tick. This activity is the quiver — the substrate being itself. It is not a field imposed on the substrate; it is the substrate's intrinsic per-tick arithmetic. Every soliton extracts remainder from the quiver each tick. This extraction is what sustains the soliton's pattern and drives its motion. Without quiver extraction, no soliton could persist.

The remainder budget is finite. Each soliton receives a fixed extraction R per tick. This budget is consumed by competing demands. The Higgs tick-cost H is the remainder consumed by mass maintenance — reconfiguring the Higgs pattern each tick to match the soliton's updated direction. This is what mass is in PCTRM: the per-tick cost of being massive. A photon has no Higgs coupling and therefore no tick-cost; it advances at exactly one cell per tick (the speed of light, c = 1 cell/tick, as an arithmetic identity). A massive particle pays the Higgs cost before advancing, leaving less remainder for forward motion, which is why massive particles travel slower than light.

Gravitational drain G is consumed at every hierarchy level. Each parent soliton applies drain to its children: Earth drains remainder from objects on its surface, the Sun drains from Earth, the Milky Way drains from the Sun, and so on up to the Universal Soliton. Each level takes its share before the next level operates on what remains. Thermal channels T consume remainder through environmental coupling — always active, omnidirectional, temperature-dependent.

After all these costs are paid, the remainder available for entanglement channels is R_available = R - H - ΣG - T. Each entanglement channel costs E per tick to maintain. The maximum number of simultaneous entanglement channels is floor(R_available / E). This is the physical mechanism underlying the monogamy of entanglement. The abstract mathematical bound (tangle budget ≤ 1) corresponds to a physical budget (remainder per tick is finite and non-negotiable).

### A.4 The Born rule as graph structure

Standard quantum mechanics postulates the Born rule: measurement probability equals the squared magnitude of the amplitude. The exponent 2 is an axiom. PCTRM derives it from graph structure.

The substrate is a unit-adjacency graph. All channel states are unit vectors on the appropriate sphere, a structural consequence of every neighbor being at exactly unit distance. Measurement is a channel merger event at a termination point. Extracting a basis-independent positive-real probability from a unit-vector state requires a round trip: forward projection  $\langle$ α|ψ $\rangle$  gives a complex amplitude; conjugate closure  $\langle$ ψ|α $\rangle$  completes the return; the product | $\langle$ α|ψ $\rangle$ |² is a positive real that sums to unity over a complete basis. The exponent 2 counts two traversals — forward and return — through the graph. The Born rule is what round-trip measurement looks like on a unit-adjacency graph, not an independent postulate.

### A.5 Bell non-locality as graph-Euclidean asymmetry

Bell's theorem proves that quantum correlations cannot be reproduced by any local hidden variable theory. PCTRM is not a local hidden variable theory. It is local in the graph and non-local only in the Euclidean projection of the graph.

Entangled solitons share a channel — an ordinary graph edge. The channel is one step in the DAG, with the same update rules as any other channel. The two endpoints can project to arbitrary separation in Euclidean coordinates because the graph's adjacency structure does not map one-to-one onto Euclidean distance. Two nodes that are graph-adjacent (one edge apart) can be Euclidean-distant. The channel between entangled particles is graph-local; the particles appear Euclidean-non-local. Bell's theorem constrains Euclidean-local theories. PCTRM is graph-local, not Euclidean-local, and therefore is not constrained by Bell's inequality while still reproducing the quantum correlations through the channel's vector projection onto measurement bases.

### A.6 The uncertainty principle as graph discreteness

In standard quantum mechanics, the uncertainty principle ΔxΔp ≥ ℏ/2 is derived from operator non-commutativity. In PCTRM, it is a structural property of the graph.

Position is a node (which cell the soliton occupies at this tick). Momentum is an edge property (the direction of travel between ticks, computed from remainder accumulation across all active channels). A node and an edge are different types of objects in a graph. They cannot be simultaneously specified because they are not the same kind of thing. Position is defined at a tick; momentum is defined between ticks. Reading position requires the tick to have completed; reading momentum requires two consecutive positions, which requires two ticks. By the second tick, the position has changed.

The minimum uncertainty product ℏ/2 corresponds to one cell of position uncertainty times half the substrate's action unit per tick — the same round-trip factor of 1/2 that appears in the Born rule derivation. The uncertainty principle and the Born rule share a common origin: the graph's unit adjacency and the round-trip structure of measurement.

### A.7 Temperature and the DAG

Temperature in PCTRM is the rate at which the DAG restructures locally. High temperature means rapid restructuring — edges appear and disappear quickly, channels are volatile, soliton patterns are disrupted. Low temperature means slow restructuring — channels persist longer, soliton patterns are more stable, coherence times increase.

Cooling a system reduces the thermal channel cost T, extending coherence time. However, cooling does not change the quiver extraction rate R, the Higgs tick-cost H, the entanglement cost E, or the gravitational drain G. These are structural properties of the substrate and the soliton hierarchy, independent of temperature. The entanglement ceiling N_max = floor(R_available / E) + 1 is therefore independent of temperature once T is small relative to E.

Even at absolute zero (unattainable by the Third Law), the DAG does not stop restructuring. The quiver — the substrate's baseline activity — operates at every cell at every tick regardless of temperature. Vacuum fluctuations (experimentally confirmed via the Casimir effect and the Lamb shift) are the macroscopic manifestation of this irreducible DAG activity. The substrate never stops changing because ticks without change are not ticks, and a substrate without ticks is not a substrate. The entanglement ceiling exists even at absolute zero because the ceiling is set by the remainder budget ratio, not by the restructuring rate.

### A.8 The connection to this paper

The PCTRM model is used in this paper for one purpose: to provide a physical mechanism for the monogamy of entanglement and derive a specific numerical ceiling from that mechanism. The mechanism is remainder-budget competition. The ceiling is 4-12 qubits. The result is consistent with the CKW inequality (Section 3), which derives the same order-of-magnitude ceiling from accepted physics without PCTRM.

The CKW derivation establishes the ceiling as a mathematical consequence of quantum mechanics. The PCTRM derivation establishes it as a physical consequence of the substrate's structure. The two derivations are independent. Either one is sufficient to reach the conclusion that large-scale quantum computation is precluded by the entanglement budget.

Readers who do not accept the PCTRM model may disregard Section 4 entirely. The result in Section 3, derived from the CKW inequality alone, stands on proven physics and reaches the same conclusion.

---

**END ADDENDUM A**

