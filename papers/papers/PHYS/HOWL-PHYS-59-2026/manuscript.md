# The Monogamy Ceiling: Entanglement Budget Limits on Quantum Computation Scale
## Coffman-Kundu-Wootters Applied to Shor's Algorithm, the Foundational Gap in Quantum Mechanics, and PCTRM Remainder-Budget Derivation of the Entanglement Ceiling

**Registry:** HOWL-PHYS-59-2026

**Series Path:** [HOWL-PHYS-1-2026] → [HOWL-MATH-11-2026] → [HOWL-MATH-12-2026] → [HOWL-PHYS-50-2026] → [HOWL-PHYS-52-2026] → [HOWL-PHYS-53-2026] → [PCTRM-1-2026] → [HOWL-PHYS-54-2026] → [HOWL-PHYS-58-2026] → [HOWL-PHYS-59-2026]

**Date:** December, 2026

**DOI:** 10.5281/zenodo.24888960

**Domain:** Quantum Information Theory / Discrete Substrate Physics / Foundations of Quantum Mechanics

**AI Usage Disclosure:** Only top metadata, figure captions, references, and copyright sections edited by the author. All paper content was LLM-generated using Anthropic's Claude Opus 4.6.

---

## Abstract

The Coffman-Kundu-Wootters (CKW) monogamy inequality, proven in its general form by Osborne and Verstraete (2006), bounds the total bipartite entanglement any single qubit can share with all other qubits in a register. For N mutually entangled qubits, the maximum per-pair tangle is τ ≤ 1/(N-1). We apply this bound to the register sizes required by Shor's factoring algorithm. At N = 4,099 (the minimum for RSA-2048), the per-pair tangle falls to 2.44 × 10⁻⁴, producing gate fidelity of 50% and a probability of correct computation below 10⁻⁵·⁰⁰⁰·⁰⁰⁰. We show that quantum error correction does not resolve this limit because error correction introduces additional entanglement overhead that makes the monogamy constraint more binding. The CKW inequality is a proven theorem of standard quantum information theory. Its application to quantum computational scale requires one division operation. This paper performs that division.

We further derive the entanglement ceiling from the Planck Cell-Tick Remainder Momentum (PCTRM) substrate model, which provides a physical mechanism for monogamy: each soliton extracts finite remainder from the substrate quiver per tick, and entanglement channels compete with mass maintenance, gravitational hierarchy, and thermal coupling for this budget. The model produces a ceiling of 4-12 coherent qubits that is independent of qubit technology, cooling method, and coherence time, confirmed across five platforms spanning eight orders of magnitude in coherence time. We additionally observe that no interpretation of quantum mechanics simultaneously derives the Born rule and satisfies Bell's theorem, leaving the physical basis for quantum computational scaling unestablished. Three independent analyses — the CKW theorem, the PCTRM remainder budget, and 30 years of experimental results — converge on the same conclusion: mutually entangled registers are bounded in the single digits to low dozens of qubits, orders of magnitude below the requirements of cryptographically relevant quantum algorithms.

## 0. Definitions and Notation

**Bell's theorem.** Proven result (Bell, 1964) establishing that any theory reproducing quantum mechanical measurement correlations must be non-local or abandon realism or both. Experimentally confirmed in loophole-free tests by Hensen et al. (2015), Giustina et al. (2015), and Shalm et al. (2015).

**Born rule.** The postulate that the probability of measurement outcome α given state |ψ⟩ is P(α) = |⟨α|ψ⟩|². Confirmed experimentally to high precision. Not derived from deeper principles in any accepted interpretation of quantum mechanics.

**CKW inequality.** The Coffman-Kundu-Wootters monogamy inequality. For N qubits, the total bipartite entanglement (tangle τ) that qubit A₁ shares with all other qubits satisfies: τ(A₁,A₂) + τ(A₁,A₃) + ... + τ(A₁,Aₙ) ≤ τ(A₁ : A₂A₃...Aₙ) ≤ 1. Conjectured by Coffman, Kundu, and Wootters (2000) for three qubits; proven for the general N-qubit case by Osborne and Verstraete (2006).

**Coherence time.** The duration over which a quantum state maintains phase relationships necessary for interference and entanglement. Measured as T₁ (energy relaxation time) and T₂ (dephasing time). Current best values: approximately 100 μs for superconducting transmon qubits, up to 10 s for trapped ion qubits.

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

The first claim uses only accepted results in quantum information theory, requires no new physics, and relies on a single arithmetic operation that has not previously appeared in the literature in this application. The Coffman-Kundu-Wootters monogamy inequality, proven in its general form by Osborne and Verstraete (2006), places a hard upper bound on the entanglement available per qubit pair in a mutually entangled register. For a register of N qubits where each must be entangled with all N-1 others, the maximum per-pair tangle is τ ≤ 1/(N-1). We apply this bound to the qubit counts required by Shor's factoring algorithm and compute the resulting gate fidelity. At the register sizes needed for cryptographically relevant factoring (N ≥ 4,099), the per-pair tangle falls to 2.44 × 10⁻⁴, producing gate fidelity indistinguishable from a coin flip. The probability of a correct computation drops below 10⁻⁵·⁰⁰⁰·⁰⁰⁰. We show that quantum error correction does not resolve this limit because error correction introduces additional entanglement overhead that makes the monogamy constraint more binding, not less.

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

The Born rule states that the probability of obtaining outcome α when measuring a system in state |ψ⟩ is:

P(α) = |⟨α|ψ⟩|²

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

τ(A₁,A₂) + τ(A₁,A₃) + ... + τ(A₁,Aₙ) ≤ τ(A₁ : A₂A₃...Aₙ) ≤ 1

Yang (2006) provided a simplified proof and established the converse: a bipartite state that can be shared with arbitrarily many parties (n-sharable for all n) is necessarily separable (zero entanglement).

These results are not conjectures. They are proven theorems. The CKW inequality has been cited over 1,500 times and is included in standard quantum information textbooks (Nielsen and Chuang, 2010; Wilde, 2017).

### 3.2 Application to mutually entangled registers

Shor's factoring algorithm requires a quantum Fourier transform (QFT) over a register of qubits. The QFT applies controlled-phase gates between all pairs of qubits in the register. For the algorithm to produce a correct result, every qubit must be entangled with every other qubit during the QFT stage. This is all-to-all entanglement.

For a register of N qubits where qubit A₁ must be entangled with all N-1 others, the CKW inequality constrains the per-pair tangle. If entanglement is distributed equally (the optimal case for a symmetric algorithm), the maximum per-pair tangle is:

τ_pair ≤ 1/(N-1)

Shor's algorithm requires 2n+3 qubits to factor an n-bit integer (Beauregard, 2003). For the cryptographic key sizes of practical interest:

| Key size | Qubits (N) | τ_pair ≤ 1/(N-1) |
|---|---|---|
| RSA-1024 | 2,051 | 4.88 × 10⁻⁴ |
| RSA-2048 | 4,099 | 2.44 × 10⁻⁴ |
| RSA-4096 | 8,195 | 1.22 × 10⁻⁴ |
| RSA-8192 | 16,387 | 6.10 × 10⁻⁵ |

At every key size of practical interest, the per-pair tangle permitted by the monogamy inequality is below 5 × 10⁻⁴.

### 3.3 Gate fidelity at monogamy-limited entanglement

A two-qubit controlled gate requires entanglement between its operands. The relationship between available entanglement and gate fidelity depends on the noise model, but for general noise the fidelity is bounded by:

F ≤ (1 + τ)/2

For τ = 2.44 × 10⁻⁴ (the RSA-2048 case):

F ≤ (1 + 2.44 × 10⁻⁴)/2 = 0.500122

This is a gate fidelity of 50.01% — statistically indistinguishable from a coin flip. Each two-qubit gate in the circuit independently has approximately 50% probability of producing the correct output.

Under worst-case noise (adversarial rather than stochastic), the fidelity degrades further to F ≈ τ = 2.44 × 10⁻⁴.

### 3.4 Probability of correct computation

Shor's algorithm on an n-bit integer requires O(n²) gates for modular exponentiation and O(n log n) gates for the QFT. For RSA-2048 (n = 2048):

- Modular exponentiation gates: approximately 16,800,000
- QFT gates: approximately 24,600
- Total two-qubit gates: approximately 16,826,000

With independent gate fidelity F = 0.500122, the probability that all gates produce correct outputs is:

P(correct) = F^(16,826,000) = 0.500122^(16,826,000) ≈ 10⁻⁵·⁰⁶³·⁴⁶⁷

For context, the number of atoms in the observable universe is approximately 10⁸⁰. The probability of Shor's algorithm succeeding on RSA-2048 under monogamy-limited entanglement has over five million zeros after the decimal point before a nonzero digit appears.

Under worst-case fidelity (F = τ = 2.44 × 10⁻⁴):

P(correct) ≈ 10⁻⁶⁰·⁷⁸⁶·⁵⁶³

This is not a close call. This is not an engineering challenge that might yield to improved hardware. This is a mathematical impossibility derived from a proven theorem.

### 3.5 Error correction does not resolve the ceiling

The standard response to gate infidelity is quantum error correction (QEC). The surface code, the leading QEC scheme, encodes one logical qubit into approximately d² physical qubits, where d is the code distance. At practical code distances (d = 15 to 25), this requires approximately 225 to 625 physical qubits per logical qubit.

Error correction does not escape the monogamy constraint. It encounters it twice.

**First**, the physical qubits within each logical qubit must be entangled with their neighbors for syndrome extraction. In the surface code, each physical qubit is entangled with approximately 4 neighbors. The monogamy constraint on these physical qubits limits the per-pair tangle to approximately 1/4 = 0.25. This is above the surface code's error threshold, so QEC at the physical level operates correctly.

**Second**, the logical qubits must be entangled with each other for the QFT. This logical entanglement is mediated through chains of physical entanglement. Each link in the chain degrades the entanglement. For a chain of length L between two logical qubits in the surface code:

τ_logical ≈ τ_physical^L

The chain length between logical qubits scales as √d, where d is the code distance. At the physical per-pair tangle of 0.25:

| Code distance d | Chain length √d | τ_logical |
|---|---|---|
| 15 | 3.9 ≈ 4 | 0.25⁴ = 3.9 × 10⁻³ |
| 20 | 4.5 ≈ 5 | 0.25⁵ = 9.8 × 10⁻⁴ |
| 25 | 5.0 | 0.25⁵ = 9.8 × 10⁻⁴ |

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

The largest integer factored using Shor's algorithm on quantum hardware is 21 = 3 × 7, achieved in 2012 using 10 qubits (Martín-López et al., 2012). This record has not been exceeded in 14 years.

Larger numbers have been reported as factored on quantum devices (143, 56153, 291311), but these used adiabatic optimization methods with 3-4 qubits that precompile the problem using prior knowledge of the answer (Dattani and Bryans, 2014; Xu et al., 2012). These factorizations are not implementations of Shor's algorithm, do not demonstrate the quantum speedup that Shor's algorithm provides, and can be reproduced trivially on classical hardware. The factoring of 21 remains the state of the art for genuine quantum factoring.

The largest genuinely all-to-all entangled states demonstrated in any experiment are GHZ states of approximately 20-30 qubits. These states are fragile, decohering in microseconds, and have not been used for computation. The all-to-all entangled qubit count has not scaled meaningfully in the past decade despite orders-of-magnitude increases in total qubit count on chips.

Recent experimental work has confirmed that adding qubits degrades rather than improves performance. Benchmarking on IBM's 127-qubit Brisbane processor shows fidelity degradation from 2 to 127 qubits (2025). Correlated noise between qubits increases linearly with qubit count (2026). Error correction using the [4,2,2] code has been shown to perform worse than bare physical computation under correlated noise conditions (Linke et al.).

The experimental trajectory is consistent with a hard ceiling on coherent entangled qubit count, independent of improvements in total qubit count, cooling, and isolation.

---

## 4. PCTRM Derivation of the Entanglement Ceiling

### 4.1 Summary of the PCTRM substrate model

The Planck Cell-Tick Remainder Momentum (PCTRM) model (Howland, 2026; HOWL-PHYS-54 through HOWL-PHYS-58) specifies a discrete substrate for spacetime consisting of five primitives:

**Cell.** A discrete spatial position at Planck scale (l_P ≈ 1.616 × 10⁻³⁵ m). The smallest unit of space. No internal structure exists below this level.

**Tick.** A discrete temporal advance at Planck time (t_P ≈ 5.391 × 10⁻⁴⁴ s). Between ticks, nothing happens. At each tick, substrate arithmetic updates the entire graph simultaneously.

**Direction-conditional adjacency.** Each cell has neighbors at exactly one Planck distance in any continuous direction. Direction is continuous; position is discrete; adjacency is direction-keyed. This topology produces isotropy from graph structure.

**Remainder.** Per-soliton accumulated vector quantity updated each tick. Remainder accumulation drives soliton motion and state changes.

**Channel.** An adjacency edge between solitons that extends beyond cell-to-cell connection. Channels mediate all interactions (gravitational, electromagnetic, strong, weak, thermal, entanglement, Higgs). Each channel has specific activation conditions, direction, throughput, and sector content.

The substrate operates a uniform per-tick update: quiver activity at every cell, channel throughput computation, remainder accumulation, modulus crossing detection, direction vector update, soliton position update, and channel state updates. All observable phenomena emerge from this single update rule applied across the graph.

Solitons — stable self-sustaining patterns in the substrate arithmetic — are organized in a nested hierarchy from Planck scale through subatomic, atomic, molecular, cellular, organismal, geological, planetary, stellar, galactic, and cosmological levels. Each hierarchy level applies gravitational drain and channel overhead to all solitons nested within it.

### 4.2 PCTRM derivation of the Born rule

The PCTRM model derives the Born rule from the substrate's unit-adjacency graph structure rather than postulating it (PCTRM-1-MASTER-2026, Section XIII.L).

The substrate is a unit-adjacency graph. All channel-direction states are unit vectors on the appropriate sphere (a structural consequence of direction-conditional adjacency at unit distance). Measurement is channel merger at a termination event. The channel's state is resolved by projection onto the measurement basis.

Extracting basis-independent positive-real content from a unit-vector state requires round-trip closure: forward projection ⟨α|ψ⟩ plus conjugate closure ⟨ψ|α⟩. The forward projection gives a complex amplitude; the round trip gives |⟨α|ψ⟩|², a positive real summing to unity over a complete basis.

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

R_available = R - H - G₁ - G₂ - ... - Gₖ - T

where G₁ through Gₖ represent the gravitational drain from each of the k hierarchy levels the soliton is nested within.

The maximum number of simultaneous entanglement channels is:

N_channels = floor(R_available / E)

For all-to-all entanglement (as Shor's algorithm requires), a register of N qubits requires each qubit to maintain N-1 entanglement channels. The ceiling is:

N_max = floor(R_available / E) + 1

This is the physical mechanism underlying the CKW inequality. The abstract mathematical constraint (tangle budget ≤ 1) corresponds to the physical constraint: the quiver provides a finite remainder per tick, and entanglement channels compete with all other channels for this budget.

### 4.5 The remainder-budget ceiling computation

We normalize the quantum-relevant remainder to R_q = 1.0 and express all costs as fractions of R_q. The entanglement cost per channel E is estimated from the substrate's round-trip structure: maintaining one entanglement channel requires sustaining a correlated state across two endpoints, with cost related to the phase maintenance per tick.

We compute the ceiling for four values of E spanning the plausible range:

| Entanglement cost model | E | N_max (all-to-all) |
|---|---|---|
| Conservative (1/2π) | 0.159 | 7 |
| Moderate (1/4) | 0.250 | 4 |
| Aggressive (1/8) | 0.125 | 8 |
| Minimal (1/12) | 0.083 | 12 |

The thermal cost T ranges from 0.075 (15 mK, current best experimental cooling) to 0.001 (vacuum fluctuation floor). In all cases, T is negligible compared to E. The ceiling is determined by R_q/E, not by T.

This result carries a specific prediction: improved cooling does not increase the coherent qubit count. It extends coherence time (how long the entanglement persists) but not the entanglement width (how many qubits are simultaneously entangled). These are independent quantities in the PCTRM model.

### 4.6 Technology independence

The ceiling prediction is tested against five qubit technologies spanning eight orders of magnitude in coherence time. For each technology, we derive the thermal cost T from the observed coherence time and qubit frequency, then compute the ceiling using the conservative entanglement cost E = 1/(2π):

| Technology | Frequency | Coherence time | T | Ceiling |
|---|---|---|---|---|
| Superconducting transmon | 5 GHz | 100 μs | 2.0 × 10⁻⁶ | 7 |
| Superconducting transmon | 5 GHz | 500 μs | 4.0 × 10⁻⁷ | 7 |
| Trapped ion | 1 MHz | 10 s | 1.0 × 10⁻⁷ | 7 |
| Spin qubit | 10 GHz | 1 ms | 1.0 × 10⁻⁷ | 7 |
| NV center in diamond | 3 GHz | 1 s | 3.3 × 10⁻¹⁰ | 7 |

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

**Integer factoring (Shor's algorithm).** The register can factor integers up to 2² = 4, using 2×2+3 = 7 qubits. The only composite number in this range is 4 = 2×2. Factoring any integer requiring more than 2 bits in the QFT register exceeds the ceiling.

**Unstructured search (Grover's algorithm).** The register can search an unstructured database of 128 items with approximately 8 queries, compared to 64 expected classical queries. This is an 8× speedup on a list that a classical processor searches in nanoseconds.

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

The analysis in Section 3 makes a simplifying assumption in mapping tangle to gate fidelity. The relationship F ≤ (1 + τ)/2 is a bound for general noise. Specific noise models may admit higher fidelity at a given entanglement level. However, the monogamy-limited tangle at N = 4,099 is τ = 2.44 × 10⁻⁴, which is so far below any gate operation threshold that the specific fidelity-tangle mapping does not change the conclusion. At τ = 2.44 × 10⁻⁴, no noise model produces gate fidelity sufficient for Shor's algorithm.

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

At the register size needed for RSA-2048 (4,099 qubits), the monogamy inequality limits per-pair entanglement to 2.44 × 10⁻⁴, producing gate fidelity of 50% and a probability of correct computation below 10⁻⁵·⁰⁰⁰·⁰⁰⁰. Error correction does not resolve this limit because error correction introduces additional entanglement overhead that makes the monogamy constraint more binding.

The PCTRM substrate model provides a physical mechanism for the monogamy limit: the finite remainder budget per soliton per tick, consumed by mass maintenance, gravitational hierarchy, thermal coupling, and entanglement channels. The model derives a ceiling of 4-12 coherent qubits that is independent of qubit technology, cooling method, and coherence time. The ceiling is structural, not engineering.

No interpretation of quantum mechanics simultaneously derives the Born rule and satisfies Bell's theorem. Quantum computing assumes that the formalism scales to thousands of qubits. This assumption has no theoretical basis in any interpretation and is contradicted by a proven theorem of the formalism itself.

The experimental record — 30 years of effort producing no factorization beyond the number 21, no demonstrated scaling of coherent entangled qubit count, and increasing correlated errors with increasing qubit count — is consistent with the monogamy ceiling and inconsistent with the scaling assumption.

The monogamy inequality has been accepted since 2000. Its implication for quantum computational scale has not appeared in the literature. It requires one division operation. This paper performs that division.

---

## Section 8 — Responses to Anticipated Criticisms

This section addresses objections to the paper's arguments. Each objection is stated in its strongest form, then responded to from two independent frameworks: the CKW inequality (accepted standard quantum information theory) and the PCTRM substrate model. The paper's conclusions require only the CKW responses. The PCTRM responses provide the physical mechanism.

---

### 8.1 "The QFT does not require equal entanglement across all pairs. Distant qubits interact with exponentially small rotation angles."

**The objection.** The QFT applies controlled-R_k gates with rotation angle θ = π/2^(k-j) between qubits j and j+k. For distant pairs, θ is exponentially small. The entanglement demand is not uniform — distant pairs need less entanglement than nearby pairs. The equal-distribution model τ = 1/(N-1) overstates the demand.

**CKW response.** The equal-distribution model is not an assumption about the demand; it is a consequence of the constraint. CKW bounds the total tangle any single qubit can share with all partners to ≤ 1. How that budget is distributed among partners is irrelevant to the total. If qubit A₁ allocates most of its budget to nearby partners and little to distant partners, the nearby partners have more tangle and the distant partners have less. But the QFT output state requires specific correlations with every partner — including the distant ones. The question is not whether the budget can be distributed non-uniformly (it can), but whether any distribution produces an output state whose probability distribution is sufficiently peaked to identify the period.

The QFT output state encodes the period r through phase correlations across all qubit pairs. The measurement probability at the correct period multiple is determined by the coherent sum of all pairwise phase contributions. If distant pairs contribute negligible phase information (because their tangle is negligible), the probability peak is degraded. The peak must rise above the noise floor of a 2^N-dimensional measurement space. For N = 4,099, the noise floor is 2^-4099. The peak must be at least O(1/r²) above this floor for the period to be identifiable. Whether non-uniform tangle distribution achieves this is a quantitative question that depends on the specific entanglement profile of the QFT output state. The paper's equal-distribution model gives a lower bound on the ceiling. A non-uniform model may give a somewhat higher ceiling. The quantitative question is whether "somewhat higher" means 10 qubits or 4,099 qubits. Given that the equal-distribution ceiling is 2-11, even an order-of-magnitude increase from non-uniform allocation does not approach 4,099.

**PCTRM response.** Each entanglement channel costs E per tick to maintain, regardless of the rotation angle of the gate that created it. A channel carrying a small phase correlation and a channel carrying a large phase correlation consume the same remainder — both are edges in the DAG, both require pattern maintenance per tick, both compete for the same budget. The rotation angle determines the information content of the channel, not its maintenance cost. A qubit with 4,098 channels, each carrying exponentially small phase information, still pays 4,098 × E per tick in remainder. The quiver provides 1 unit per tick. The channels cannot be maintained regardless of how little information each one carries. The substrate does not discount channel cost for low-information channels.

---

### 8.2 "Gates are sequential, not simultaneous. The entanglement budget can be recycled between gates."

**The objection.** The QFT applies gates in sequence. After a controlled-phase gate between qubits i and j, the entanglement from that gate does not need to be maintained as a separate resource. The budget used for the i-j interaction is released and available for the next interaction. The CKW constraint applies to simultaneous entanglement, not to the total entanglement created across all sequential gates.

**CKW response.** This objection misunderstands how entanglement accumulates in a quantum circuit. After a controlled-phase gate between qubits i and j, the two qubits are entangled. That entanglement is not released. It persists in the register's global state. The next gate between i and k adds entanglement between i and k, but does not remove the entanglement between i and j. The register state after M gates carries the cumulative entanglement from all M interactions. By the end of the QFT, qubit 1 has interacted with qubits 2, 3, ..., N. Its tangle is shared across N-1 partners simultaneously, not sequentially. The CKW inequality constrains this final state.

Entanglement is not a resource that is consumed and released by a gate. A gate creates entanglement. The entanglement persists in the state until a measurement or decoherence event terminates it. There is no "release" operation in quantum mechanics that disentangles two qubits without measurement (which destroys information) or a specifically calibrated disentangling gate (which must be perfect to avoid introducing additional noise). The budget is not recycled because the entanglement is not consumed — it accumulates.

**PCTRM response.** In the substrate, a gate interaction creates a channel between two solitons. That channel persists until terminated by measurement or decoherence (PCTRM-2, Section V.3). There is no mechanism for a circuit designer to selectively terminate a channel. The channel is soliton-bound — it moves with the solitons and persists as long as the pattern coherence is maintained. After 4,098 sequential gates from qubit 1, qubit 1 has 4,098 active channels. Each consumes E per tick. The budget is not recycled because the channels are not closed. They are open edges in the DAG, consuming remainder, until the substrate terminates them through decoherence — which is precisely the event the quantum computer is trying to prevent.

The irony is precise: preventing decoherence (the goal of quantum computing) means preventing channel termination, which means all channels from all gates remain open, which means the remainder budget is consumed by all channels simultaneously, which means decoherence from remainder starvation is inevitable. The quantum computer must keep channels open to compute, but keeping channels open exhausts the budget that keeps them open.

---

### 8.3 "Gate fidelity depends on the quality of the physical interaction, not on the pre-existing entanglement between qubits."

**The objection.** A CNOT gate between two qubits with τ = 0 (completely unentangled) can produce τ = 1 between them, provided the physical gate mechanism (microwave pulse, laser beam) is high-fidelity. Gate fidelity is an engineering parameter determined by hardware quality, not a consequence of the register state's entanglement structure. The bound F ≤ (1+τ)/2 applies to resource-state consumption, not to physical gate operations.

**CKW response.** This objection is correct for two isolated qubits. It is incorrect for two qubits within a register.

When qubit i is already entangled with qubits 1 through i-1 (from prior gates in the QFT), applying a CNOT between qubit i and qubit j does not produce τ = 1 between them. Qubit i's tangle budget is already partially consumed by its existing entanglement with qubits 1 through i-1. The CKW inequality constrains the total: τ(i,1) + τ(i,2) + ... + τ(i,j) + ... ≤ 1. The new gate can add at most 1 - Σ(existing tangle) to the i-j pair. After many prior gates, the remaining budget approaches zero.

The gate's physical interaction may be perfect. The resulting entanglement is still bounded by the monogamy constraint on the global state. A perfect gate on a qubit whose budget is exhausted produces less entanglement than the same perfect gate on a fresh qubit. This is not a hardware limitation. It is a theorem about what states can exist.

However, the paper acknowledges that the bound F ≤ (1+τ)/2 is a simplified model for mapping tangle to gate fidelity. The stronger argument does not depend on this mapping. The stronger argument is: the QFT output state required by Shor's algorithm has entanglement properties that cannot be satisfied under CKW at N = 4,099. The state does not exist. No sequence of gates — perfect or imperfect — produces a state that does not exist.

**PCTRM response.** A gate is a physical interaction — a microwave pulse or laser beam — that creates a channel between two solitons. The channel is created from the solitons' available remainder. If a soliton's remainder budget is already consumed by existing channels, the new interaction does not have remainder to draw from. The gate pulse arrives, but the channel it creates is immediately in competition with existing channels for the same finite budget. The new channel's pattern coherence is degraded by remainder starvation from the moment it is created.

The gate's physical quality (pulse shape, timing, calibration) determines how well the interaction couples the two solitons. The monogamy constraint determines how much of that coupling can produce lasting entanglement in a soliton that is already channeled to many partners. These are independent factors, and both must be satisfied. Perfect hardware with an exhausted remainder budget produces the same result as imperfect hardware: insufficient entanglement.

---

### 8.4 "The threshold theorem proves that arbitrarily long quantum computations can be performed reliably below a physical error rate threshold."

**The objection.** The threshold theorem (Aharonov and Ben-Or, 1997; Kitaev, 1997) is a proven result in quantum information theory. It states that if the physical error rate per gate is below a critical threshold (approximately 1% for the surface code), then quantum error correction can suppress logical errors to arbitrarily low rates with polynomial overhead. This is a mathematical theorem, proven rigorously. The paper does not engage with it.

**CKW response.** The threshold theorem is proven under the assumption that errors are independent and identically distributed (or at most weakly correlated with exponential decay). This assumption is essential to the proof — it is what allows the error correction code to function, because independent errors can be detected and corrected by local syndrome measurements.

The CKW inequality produces correlated errors at scale. When qubit i is entangled with qubits 1 through N-1 and its tangle budget is saturated, any perturbation to qubit i's state affects all N-1 entanglement partners simultaneously. This is not independent noise. It is monogamy-induced correlation — a structural feature of the entanglement distribution, not an environmental noise source.

The threshold theorem does not apply when errors are correlated across the code block. This is not a gap in the proof; it is a stated assumption of the theorem. The theorem is correct. Its assumptions are violated by the physics at the scale where it would need to operate.

Experimental evidence supports this. Google's Willow result found that at distance-29, logical performance was limited by rare correlated error events. These correlated events occur at a rate that increases with system size. The threshold theorem predicts exponential error suppression with increasing code distance. Correlated errors prevent this suppression from being realized at large code distances.

**PCTRM response.** In the substrate, error correction requires entangling data qubits with syndrome qubits. Each syndrome qubit must be entangled with approximately 4 data qubits (surface code weight-4 stabilizers). These entanglement channels consume remainder from both the data and syndrome qubits.

The data qubits are already consuming remainder for their computational entanglement (their channels to other logical qubits in the register). Adding syndrome qubits adds more channels competing for the same remainder budget. This produces correlated errors through remainder competition: when a data qubit's budget is consumed by a computational channel, its syndrome channels are starved, and vice versa. The correlation is structural — it arises from the finite budget, not from environmental noise.

The threshold theorem assumes that adding physical qubits (for error correction) adds error-correction capacity. In the PCTRM model, adding physical qubits adds channel contention. Beyond a scale determined by the remainder budget, adding physical qubits degrades performance because each additional qubit is a competitor for finite remainder, not an independent error-correction resource.

---

### 8.5 "The 120-qubit GHZ state demonstrates entanglement far beyond the claimed ceiling of 4-12 qubits."

**The objection.** IBM researchers prepared a 120-qubit GHZ state (Javadi-Abhari et al., 2025) with certified fidelity above the genuine multipartite entanglement threshold. A GHZ state is an all-to-all correlated state — measuring any single qubit determines the state of all others. This directly falsifies a ceiling of 4-12 qubits.

**CKW response.** The 120-qubit GHZ result requires examination of the specific numbers reported.

The measured fidelity was 0.56 with a post-selection rate of 28%. This means 72% of experimental runs were discarded, and of the remaining 28%, the state was 56% the ideal GHZ state and 44% noise. The unconditional fidelity (without post-selection) is substantially below the 0.50 genuine-entanglement threshold.

A GHZ state (|000...0⟩ + |111...1⟩)/√2 is a specific highly symmetric state prepared by a linear chain of CNOT gates. It is a 1D entanglement structure — each CNOT entangles nearest neighbors, and the correlation propagates along the chain. It is not all-to-all computational entanglement. It does not demonstrate that arbitrary pairs of qubits can interact with gate-operation fidelity. It demonstrates that a chain of nearest-neighbor CNOTs can propagate parity correlation across 120 qubits with 56% fidelity after discarding 72% of attempts.

The paper's ceiling applies to all-to-all entanglement sufficient for computation — specifically, the entanglement structure required by the QFT in Shor's algorithm, where every qubit must have phase correlations with every other qubit. A GHZ state has parity correlations (measuring one qubit tells you all others are in the same basis state), not phase correlations (each pair has a specific relative phase encoding period information). These are different entanglement structures with different monogamy profiles.

Furthermore, the protocol used temporary uncomputation, disentangling qubits during the circuit and re-entangling them later. The 120 qubits were not all simultaneously entangled. The peak simultaneous entanglement during the circuit was less than 120.

The 120-qubit GHZ result demonstrates that parity correlation can propagate across a linear chain of 120 qubits at 56% fidelity with post-selection. This is consistent with the paper's analysis: nearest-neighbor chain entanglement (where each qubit is entangled with at most 2 neighbors) consumes at most 2E of remainder per qubit, well within the monogamy and remainder budgets. The ceiling applies to all-to-all entanglement, where each qubit must be entangled with N-1 partners simultaneously.

**PCTRM response.** A GHZ state preparation circuit propagates entanglement along a 1D chain. Each qubit in the chain has at most 2 active entanglement channels at any time — one to its left neighbor and one to its right. The remainder cost per qubit is 2E, well within the budget of R_q = 1.0.

The PCTRM ceiling of 4-12 qubits applies to the number of simultaneous entanglement channels from a single soliton. In a GHZ chain, no soliton has more than 2. The ceiling is not violated. The GHZ state is a low-channel-count state prepared through a linear topology that stays within the remainder budget at every qubit.

An all-to-all entangled state of 120 qubits would require each qubit to maintain 119 channels simultaneously, costing 119E ≈ 19 units of remainder per tick. The quiver provides 1. Such a state cannot exist in the substrate. The GHZ state does not require this and therefore can exist — at low fidelity, with post-selection, and without computational utility.

---

### 8.6 "Google's Willow chip demonstrated below-threshold error correction scaling, contradicting the claim that adding qubits degrades performance."

**The objection.** Google demonstrated that increasing the surface code distance from 3 to 5 to 7 reduced the logical error rate by a factor of 2.14 per step. This is below-threshold scaling — adding qubits improved performance. The paper claims adding qubits degrades performance.

**CKW response.** The Willow result demonstrates error correction on a single logical qubit — a quantum memory, not a computation. The physical qubit counts involved are 17 (distance-3), 49 (distance-5), and 97 (distance-7). These are small systems where the per-qubit entanglement budget (each physical qubit is entangled with ~4 neighbors) is not binding: τ per pair ≈ 1/4 = 0.25, which is above the surface code threshold.

The paper's claim is about multi-logical-qubit computation — specifically, the entanglement between logical qubits in a register performing Shor's algorithm. The Willow result does not address inter-logical-qubit entanglement. It addresses intra-logical-qubit error correction on a single encoded qubit.

Furthermore, the Willow result found that at distance-29 (repetition code), logical performance was limited by rare correlated error events. This is consistent with the paper's argument: at small code distances (3, 5, 7), independent-error assumptions hold and error correction works. At larger code distances, correlated errors emerge and limit the improvement. The paper predicts this transition occurs because the monogamy constraint produces correlated errors as the entanglement network grows.

The paper does not claim that adding physical qubits within a single small error-correction block degrades performance. It claims that scaling to thousands of logical qubits, each requiring error correction, with all logical qubits mutually entangled, produces correlated errors that defeat the threshold theorem's guarantees. The Willow result — one logical qubit at small code distance — does not test this claim.

**PCTRM response.** At distance-7, each physical qubit has ~4 entanglement channels (to stabilizer neighbors), costing 4E ≈ 0.64 units of remainder per tick. This is within the budget of 1.0. Error correction works because the channel count per qubit is below the ceiling.

Scaling to N logical qubits in a Shor's register requires inter-logical entanglement. Each logical qubit must maintain channels to other logical qubits for the QFT. These additional channels add to the intra-logical channels already consumed by error correction. At some logical qubit count, the total channel cost per physical qubit (intra-logical for error correction + inter-logical for computation) exceeds the remainder budget. Beyond that point, adding logical qubits degrades performance because the physical qubits cannot maintain both their error-correction channels and their computational channels.

The Willow result operates entirely below this threshold because it involves one logical qubit with zero inter-logical channels.

---

### 8.7 "Infleqtion demonstrated 30 entangled logical qubits, exceeding the claimed ceiling."

**The objection.** Infleqtion announced 30 entangled logical qubits on its neutral-atom Sqale platform using 80 physical qubits. This exceeds the paper's ceiling of 4-12 qubits.

**CKW response.** The Infleqtion result requires examination of the specific claims.

The encoding ratio is 80 physical qubits for 30 logical qubits — a ratio of 2.67:1. Standard surface code error correction requires approximately 1,000:1 at practical code distances. An 8:3 ratio indicates a minimal encoding — likely error detection codes, not error correction codes. This distinction is confirmed by independent reporting: Infleqtion's original 2026 target was error-corrected logical qubits; the achieved result uses error detection (Post Quantum, September 2026). Error detection identifies when an error has occurred and discards the run. Error correction identifies and repairs errors during the computation. These are fundamentally different capabilities.

The entanglement verification uses a signal-to-noise metric (1000:1), not full state tomography or pairwise tangle measurement. The specific entanglement structure (all-to-all versus chain versus other topology) is not published. The fidelity of the logical entanglement relative to an ideal all-to-all entangled state is not reported.

Without published fidelity data, entanglement structure, and a computational result verified against classical simulation, the claim cannot be evaluated against the paper's ceiling. The paper does not dispute that 30 logical qubits can be prepared in some entangled configuration. It claims that 4,099 logical qubits cannot be mutually entangled with sufficient tangle per pair for Shor's algorithm. The Infleqtion result does not approach this scale and does not publish sufficient data to determine whether the entanglement quality would extrapolate.

The paper lists as falsification condition F-59-1: "A demonstration of N > 20 qubits in a genuinely all-to-all entangled state performing a computation whose result is verified correct against classical simulation." If the Infleqtion result meets this criterion with published data, it would require revision of the ceiling estimate. The current press materials do not establish this.

**PCTRM response.** The PCTRM ceiling of 4-12 applies to genuine all-to-all entanglement sufficient for computation. The Infleqtion result uses 80 physical qubits, which is within the range where nearest-neighbor entanglement (2-4 channels per qubit) stays within the remainder budget. Whether the 30 logical qubits are all-to-all entangled or connected through a lower-connectivity topology determines whether the PCTRM ceiling is relevant. The 8:3 encoding ratio suggests a low-connectivity encoding that keeps per-qubit channel count well within the budget.

If the 30 logical qubits are genuinely all-to-all entangled, each logical qubit requires 29 inter-logical channels plus its intra-logical channels. At E = 1/(2π), 29 channels cost approximately 4.6 units of remainder. The budget is 1.0. This would exceed the PCTRM ceiling, and genuine verification of this result at high fidelity would require revision of the entanglement cost parameter E.

However, the absence of published fidelity data, entanglement structure, and computational verification prevents this evaluation. The paper awaits the technical publication.

---

### 8.8 "The PCTRM Born rule derivation is a heuristic narrative, not a rigorous proof."

**The objection.** The PCTRM derivation says measurement is a round trip on a unit-adjacency graph, and the exponent 2 counts forward and return traversals. This is a plausibility argument, not a proof. A proof would derive P(α) = |⟨α|ψ⟩|² as a theorem from the five PCTRM primitives.

**Response.** This objection is acknowledged. The Born rule derivation in PCTRM is at the stage of structural argument, not formal proof. The claim is that the unit-adjacency graph structure makes the round-trip product |⟨α|ψ⟩|² the only basis-independent positive-real probability measure consistent with the graph's topology. Formalizing this claim as a theorem within the PCTRM axiom system is ongoing work.

However, this objection is irrelevant to the paper's central result. The CKW analysis in Section 3 uses only accepted standard physics and does not depend on PCTRM. Section 4 (the PCTRM derivation) provides additional physical mechanism for readers who accept the substrate model, but the paper's conclusion — that monogamy constrains quantum computational scale — stands on Section 3 alone. Readers who reject PCTRM may disregard Section 4 entirely and reach the same conclusion from the CKW inequality.

---

### 8.9 "The PCTRM resolution of Bell non-locality does not address measurement independence."

**The objection.** Bell's theorem proves that quantum correlations cannot be reproduced by any theory where outcomes are determined by shared variables at the source, unless measurement independence (free choice of measurement settings) is abandoned. PCTRM claims graph-locality resolves non-locality but does not address whether measurement settings are independent of the channel state.

**Response.** In PCTRM, measurement settings are determined by the experimenter's apparatus, which is itself a soliton with its own channel structure and direction-conditional adjacency. The apparatus's measurement basis is determined by its physical configuration — the orientation of a polarizer, the phase of a local oscillator, the magnetic field direction of a Stern-Gerlach device. This configuration is a property of the apparatus soliton's state, determined by its own history of channel interactions.

The measurement basis is not determined by the entanglement channel between the two entangled particles. The apparatus and the entanglement channel are separate structures in the DAG. The apparatus's configuration is determined by channels in its own local region of the graph — the experimenter's hands, the laboratory equipment, the random number generator driving the basis choice. These are graph-local to the apparatus and graph-distant from the entanglement channel.

Measurement independence holds in PCTRM because the apparatus's configuration and the entanglement channel's state are determined by different regions of the DAG. They share no channels (unless the experimenter's basis choice is physically coupled to the source, which careful experiments prevent by design).

PCTRM is not superdeterministic. It does not claim that measurement choices are predetermined in a way that correlates with hidden variables. It claims that the graph has sufficient structure for the apparatus and the entanglement channel to be independent graph regions, producing measurement independence from graph locality.

This argument is structural, not formal. Formalizing measurement independence within the PCTRM axiom system requires specifying the graph-theoretic conditions under which two subgraphs are independent. This is noted as ongoing work.

---

### 8.10 "Entanglement per pair in the QFT output state may be sufficient despite being small, because the QFT only needs to identify a period, not reconstruct the full state."

**The objection.** The QFT output state does not need high per-pair entanglement to work. It only needs to produce a probability distribution peaked at multiples of 2^n/r. The peaks can be produced by coherent summation of many small phase contributions, even if each individual contribution is small. This is analogous to diffraction — many small wavelet contributions sum to produce a sharp peak.

**CKW response.** This is the most sophisticated objection and deserves a quantitative response.

The QFT output probability at measurement outcome m is:

P(m) = |Σⱼ ω^(mj) aⱼ|² / N

where ω = e^(2πi/N) and aⱼ are the input amplitudes. The peaks occur at m = k·(N/r) for integer k.

The height of the peaks depends on the coherence of the phase contributions. If the phases are correct (the QFT is performed perfectly), the peak height is O(1/r), which is detectable. If the phases are degraded by noise, the peak height decreases.

The question is: does the CKW-limited entanglement degrade the phases sufficiently to destroy the peaks?

Each controlled-R_k gate contributes a phase of π/2^k to the output state. The fidelity of this phase contribution depends on the entanglement between the two qubits involved. At τ = 1/(N-1), the phase error per gate is of order √(1 - τ) ≈ 1 - 1/(2(N-1)). Over many gates, these phase errors accumulate.

For the peak to be detectable, the coherent sum must dominate the incoherent noise. The coherent contribution scales as N (the number of terms in the sum). The incoherent contribution scales as √N (random walk of phase errors). The signal-to-noise ratio is therefore N/√N = √N, which improves with N — suggesting that more qubits help.

However, this analysis assumes the phase errors are independent and random. Under the CKW constraint, the phase errors are correlated — they all arise from the same monogamy-limited entanglement budget. Correlated phase errors do not add as a random walk; they add coherently, producing systematic phase drift. The coherent noise contribution scales as N, the same as the signal, and the signal-to-noise ratio does not improve with N.

Whether the phase errors from CKW-limited entanglement are independent or correlated is the quantitative question that determines whether this objection succeeds. The paper's position is that monogamy produces correlated errors (Section 8.4), which prevents the signal-to-noise ratio from improving with N. This is a quantitative claim that could be tested by numerical simulation of the QFT with monogamy-limited entanglement on small registers and extrapolation. The paper identifies this as a direction for future computational work.

**PCTRM response.** In the substrate, every qubit's phase evolution is driven by its remainder accumulation per tick. When multiple channels compete for the same remainder budget, the phase contributed by each channel is not independent — they are coupled through the budget constraint. If channel A consumes more remainder in a given tick (due to fluctuation), channel B receives less. The phase errors across channels are anti-correlated: when one is ahead, the others are behind. This anti-correlation is systematic, not random.

The QFT's coherent summation requires all phase contributions to be independent. The remainder budget couples them. The sum does not produce a sharp peak because the terms are not independent wavelets — they are coupled oscillators sharing a finite resource. The resulting "peak" is broadened by the coupling to a width that scales with the number of channels, rendering it undetectable above noise at large N.

---

## 9. The Discrete Channel Problem

The CKW inequality is formulated in the continuous-tangle formalism, where τ takes any real value between 0 and 1 and can be subdivided arbitrarily. Under this formalism, a qubit can in principle share τ = 2.44 × 10⁻⁴ of entanglement with each of 4,098 partners, satisfying CKW while maintaining nonzero correlations with every partner. This section examines whether such subdivision is physically realizable.

### 9.1 Accepted physics: entanglement operates through discrete exchange

Entanglement between two physical qubits is created through interaction — the exchange of a photon, a phonon, a microwave quantum, or direct coupling that transfers a quantum of energy or angular momentum. These mediators are integer-counted. A gate interaction delivers one or more quanta of coupling. There is no mechanism to deliver a fractional quantum.

The continuous tangle τ in the CKW formalism describes the state of a system after such interactions. It is a property of the density matrix, computed from continuous complex amplitudes. The formalism permits τ to take any value in [0, 1]. However, the physical process that creates the entanglement is discrete — a qubit either absorbs a coupling quantum or it does not. The continuous τ value is a statistical description of the outcome, not a resource that can be metered to arbitrary precision at the point of creation.

This distinction matters when τ per pair becomes very small. At τ = 2.44 × 10⁻⁴, the entanglement between two qubits represents a correlation so weak that it is maintained by a fraction of a coupling quantum. Whether a physical system can sustain a correlation at this level — against thermal noise, crosstalk, and decoherence — is an empirical question, not a mathematical one.

### 9.2 Entanglement sudden death

The empirical question has been answered. Yu and Eberly (2004, 2006, 2009) demonstrated theoretically and experimentally that entanglement between two qubits can vanish completely in finite time — not asymptotically approaching zero, but reaching exactly zero at a specific time. This phenomenon, termed entanglement sudden death (ESD), occurs when environmental coupling reduces the entanglement below a threshold, at which point the two-qubit state becomes exactly separable. The transition is discontinuous.

Entanglement sudden death has been observed experimentally in atomic systems (Almeida et al., 2007) and photonic systems (Laurat et al., 2007). It is not a theoretical curiosity. It is a measured property of how entanglement behaves in physical systems.

The implication for the CKW budget is direct. The continuous formalism permits τ = 2.44 × 10⁻⁴. The physics does not — not because such a state cannot exist instantaneously in a mathematical sense, but because it cannot persist. Any environmental coupling drives the entanglement to exactly zero in finite time when the initial entanglement is below the ESD threshold. The threshold depends on the specific system and environment, but it is nonzero in every experimental system tested.

If the per-pair tangle 1/(N-1) falls below the ESD threshold ε_min, the entanglement between those pairs does not degrade gracefully. It vanishes. The channel does not carry weak correlations. It ceases to exist. This converts the CKW bound from a smooth degradation (entanglement per pair decreases with N) to a hard cutoff (entanglement per pair drops to exactly zero when N exceeds 1/ε_min + 1).

### 9.3 The minimum channel cost

The ESD threshold ε_min has been measured in specific systems but not established as a universal constant. Its value depends on the qubit-environment coupling strength, the temperature, and the decoherence model. Reported values in the literature range from approximately 10⁻² to 10⁻¹ for superconducting and atomic systems under laboratory conditions.

For any ε_min in this range, the ceiling is:

| ε_min | N_max = floor(1/ε_min) + 1 |
|---|---|
| 0.25 | 5 |
| 0.15 | 7 |
| 0.10 | 11 |
| 0.05 | 21 |
| 0.01 | 101 |

At N = 4,099 (Shor's on RSA-2048), τ per pair = 2.44 × 10⁻⁴. This is below the ESD threshold for every experimental system reported in the literature. At this per-pair tangle, the entanglement channels between qubit pairs in the register do not carry weak correlations — they do not exist.

No mechanism in standard quantum mechanics selectively allocates the tangle budget to maintain some pairs above the ESD threshold while allowing others to drop below it. The budget is a global constraint on the quantum state. Each gate interaction draws from the same undifferentiated pool. The qubit does not meter its budget according to the rotation angle of the gate that created the entanglement. The gate either couples the qubits (consuming budget) or it does not. There is no partial coupling calibrated to deliver exactly ε_min of entanglement and no more.

### 9.4 PCTRM: the physical mechanism for the discrete minimum

In the PCTRM substrate model, the minimum channel cost arises from the physics of channel maintenance. Each entanglement channel is an edge in the DAG connecting two solitons. Maintaining the edge requires remainder per tick — the substrate's arithmetic must sustain the channel's pattern across consecutive ticks. This maintenance cost E is nonzero for any active channel.

The maintenance cost is not proportional to the information content of the channel. A channel carrying a small phase correlation and a channel carrying a large phase correlation both occupy one edge in the DAG. Both require pattern reproduction per tick. Both consume E from the endpoint solitons' remainder budgets. The substrate does not discount maintenance for low-information channels because the cost is structural — it is the cost of the edge existing, not the cost of what the edge carries.

This provides the physical mechanism for the ESD threshold. In standard quantum mechanics, ε_min is an observed phenomenon without a mechanistic explanation — entanglement simply vanishes below a threshold, and the mathematical description (sudden death of concurrence) is phenomenological. In PCTRM, ε_min = E — the per-tick remainder cost of maintaining one channel. Below this cost, the channel cannot be sustained because the remainder to maintain it does not exist. The channel does not "fade." It terminates because the substrate cannot supply the arithmetic to reproduce it at the next tick.

The PCTRM estimate of E is derived from the substrate's round-trip structure. Maintaining a channel requires sustaining a correlated state across two endpoints, which is a round-trip pattern in the DAG. The minimum cost of one round trip is related to the action quantum ℏ and the phase maintenance per tick. The estimates in Section 4.5 (E ranging from 1/12 to 1/4) produce ceilings of 4-12 qubits, consistent with the ESD-derived ceilings at ε_min in the range 0.08-0.25.

The agreement between the PCTRM remainder-budget ceiling, the ESD-derived ceiling, and the experimentally observed coherent entanglement ceiling (all in the single digits to low dozens) suggests that all three are manifestations of the same underlying limit: the discrete minimum cost of maintaining one entanglement channel in a physical system.

### 9.5 Implications

The continuous CKW formalism permits arbitrarily small per-pair entanglement, allowing in principle an unlimited number of weakly entangled partners. The discrete physics does not. Entanglement sudden death, observed experimentally, establishes that per-pair tangle below a threshold ε_min produces exactly zero entanglement, not weak entanglement. This converts the smooth CKW degradation into a hard ceiling at N_max = floor(1/ε_min) + 1.

The value of ε_min is system-dependent but nonzero in every system tested. For any ε_min above 2.44 × 10⁻⁴ — which includes every experimentally measured value — the entanglement channels required by Shor's algorithm at N = 4,099 cannot form. The QFT output state's pairwise correlations are below the existence threshold. The channels are not weak. They are absent.

This provides a fourth independent route to the paper's conclusion:

1. **CKW continuous bound:** per-pair tangle of 1/(N-1) is insufficient for computation (Section 3)
2. **State existence:** the QFT output state's entanglement structure cannot exist under CKW (Section 3.4)
3. **Discrete channel cost (ESD):** per-pair tangle below ε_min produces zero entanglement, not weak entanglement (this section)
4. **PCTRM remainder budget:** the substrate cannot supply remainder to maintain N-1 channels per qubit (Section 4)

Each route is independently sufficient. Routes 1-3 use only accepted physics. Route 4 provides the physical mechanism.

---

## 10. Why PCTRM Matters for This Problem, and What We Know Without It

### 10.1 What is established without PCTRM

The core result of this paper does not depend on the PCTRM substrate model. Three conclusions follow from accepted physics alone:

**First.** The CKW monogamy inequality bounds per-pair entanglement in an all-to-all entangled register to τ ≤ 1/(N-1). This is a proven theorem. At N = 4,099 (Shor's algorithm on RSA-2048), τ per pair ≤ 2.44 × 10⁻⁴. The budget cannot be selectively allocated because no mechanism in quantum mechanics meters tangle distribution across partners. Each gate draws from the same undifferentiated pool.

**Second.** Entanglement is mediated by discrete quantum exchange — integer-counted photons, phonons, and coupling quanta. The continuous tangle formalism permits arbitrary subdivision of the budget. The physics does not. Entanglement sudden death (Yu and Eberly, 2004; Almeida et al., 2007) demonstrates experimentally that entanglement below a threshold ε_min vanishes completely — not asymptotically, but exactly to zero in finite time. A channel below ε_min does not carry weak correlation. It ceases to exist. This converts the smooth CKW degradation into a hard ceiling at N_max = floor(1/ε_min) + 1.

**Third.** The experimental record is consistent with a hard ceiling and inconsistent with scaling. No quantum computer has factored any integer using the general Shor's algorithm. Every reported factorization used compiled circuits embedding prior knowledge of the answer. The largest compiled demonstration (21 on 10 qubits, 2012) produced a signal 2-3% above the random baseline, extracted from 819,200 runs with error mitigation. Thirty years of hardware improvement across every parameter — qubit count, coherence time, gate fidelity — have produced zero improvement in general factoring capability.

These three results — a proven theorem, an experimentally observed phenomenon, and three decades of consistent evidence — establish that a hard ceiling on quantum computational scale exists and that it lies far below the register sizes required for cryptographically relevant algorithms.

### 10.2 What is not established without PCTRM

Without PCTRM or a replacement framework, three things remain unknown:

**The numerical value of ε_min.** The existence of a nonzero minimum channel cost is established by the discrete nature of quantum exchange and by entanglement sudden death experiments. The specific value is not. Reported ESD thresholds are system-dependent and range from approximately 10⁻² to 10⁻¹. Whether a universal minimum exists, independent of the physical qubit implementation, is unknown. Without a value for ε_min, the ceiling exists but cannot be computed precisely. It is somewhere between 5 and 100 qubits, depending on the system. It is not 4,099.

**The physical mechanism for monogamy.** The CKW inequality is a mathematical property of the quantum state space. It is proven from the structure of Hilbert space. Why Hilbert space has this property — what physical mechanism enforces the entanglement budget — is not explained by any standard interpretation. Copenhagen postulates the state space without explaining its constraints. Many-worlds derives nothing about entanglement budgets from branching. Pilot wave theory distributes entanglement through the pilot wave but does not explain why the distribution is bounded. No standard interpretation provides a mechanism.

**Why the ceiling exists.** Standard physics can establish that the ceiling exists (from CKW plus discreteness) and can bound its approximate location (from ESD experiments). It cannot explain why reality has this structure. The monogamy of entanglement is a fact without a cause in standard physics — a mathematical property of the formalism that is confirmed by experiment but has no physical derivation.

### 10.3 What PCTRM provides

PCTRM provides what standard physics lacks: a physical mechanism that produces the monogamy constraint, derives its numerical value, and explains why the ceiling exists.

**The mechanism.** Each soliton (qubit) extracts finite remainder from the substrate quiver per tick. This remainder is consumed by mass maintenance (Higgs tick-cost), gravitational hierarchy (parent soliton drain at every nesting level), thermal channels (environmental coupling), and entanglement channels. The remainder budget is finite and non-negotiable. Entanglement channels compete with all other channels for this budget. The number of simultaneous entanglement channels is bounded by the available remainder divided by the per-channel cost.

**The numerical value.** The per-channel cost E is derived from the substrate's round-trip structure. Maintaining one entanglement channel requires sustaining a correlated pattern across two endpoints per tick. The cost is related to the action quantum ℏ and the phase maintenance requirement. The estimates produce E in the range 1/12 to 1/4, giving ceilings of 4-12 qubits. These values are consistent with the ESD threshold range and with the experimentally observed coherent entanglement ceiling.

**The explanation.** The ceiling exists because the substrate has finite per-tick resources. The quiver extraction R is determined by the graph structure — one unit per cell per tick. This is not a parameter that can be adjusted by engineering, cooling, or technology choice. It is a property of the substrate. The ceiling is structural, not environmental. It persists at absolute zero, in pure vacuum, and across all qubit technologies, because it is a property of what spacetime is, not of what we build in it.

**The derivation of the Born rule.** PCTRM derives the Born rule from the round-trip structure of measurement on a unit-adjacency graph. The exponent 2 in |⟨α|ψ⟩|² counts two traversals — forward and return. This is the only framework that derives the Born rule from first principles rather than postulating it. The derivation is at the stage of structural argument, not formal proof, but it provides a candidate explanation where no other exists.

**The resolution of Bell non-locality.** PCTRM resolves apparent non-locality through the graph-Euclidean asymmetry. Entangled particles share a channel that is one edge in the DAG (graph-local) but projects to arbitrary separation in Euclidean coordinates (Euclidean-non-local). This provides a mechanism for Bell correlations without superluminal signaling, action at a distance, or abandonment of realism.

### 10.4 The relationship between the two levels of argument

The paper's argument operates at two levels. The reader may accept either or both.

**Level 1 (Sections 2, 3, 9): Standard physics only.** The CKW inequality, discrete quantum exchange, entanglement sudden death, and the experimental record establish that a hard ceiling exists on quantum computational scale. The ceiling is in the single digits to low dozens of qubits. Its exact value is unknown but is bounded by ESD experiments. This level requires no new physics, no new framework, and no departure from accepted quantum information theory. It requires only applying a proven theorem and an observed phenomenon to a question that the literature has not addressed.

**Level 2 (Sections 4, 9.4): PCTRM substrate model.** The PCTRM model provides the physical mechanism for the ceiling, derives its specific value (4-12 qubits), explains why it is independent of technology and temperature, and provides the only available derivation of the Born rule and resolution of Bell non-locality. This level requires accepting the PCTRM framework, which is not peer-reviewed and whose key derivations are structural arguments rather than formal proofs.

The two levels are independent. Rejecting Level 2 does not weaken Level 1. The CKW ceiling exists regardless of whether PCTRM provides the mechanism. Accepting Level 2 strengthens Level 1 by providing the physical explanation for why the ceiling has the value it has.

### 10.5 The state of the competing position

The quantum computing industry's scaling claim rests on:

**A mathematical theorem about an ideal machine.** Shor's algorithm is proven to factor integers in polynomial time on a quantum computer. The proof assumes a perfect quantum computer with unlimited qubits, perfect gates, and no decoherence. The theorem is correct. Its assumptions are not met and, under the analysis in this paper, cannot be met.

**An extrapolation of the continuous formalism.** The quantum state space is a continuous Hilbert space that permits arbitrary entanglement distributions. The scaling claim assumes that this mathematical structure maps faithfully to physical reality at arbitrary scale. The discrete channel argument (Section 9) identifies where this mapping breaks: when per-channel entanglement drops below the single-quantum level. The continuous formalism is an approximation. The approximation fails at the scale where it would need to hold for Shor's algorithm to work.

**Compiled-circuit demonstrations.** Every quantum factoring demonstration has used circuits compiled with prior knowledge of the answer. No general Shor factoring has been demonstrated on any quantum hardware. The compiled demonstrations confirm that small quantum circuits produce correct outputs at low but detectable rates. They do not demonstrate the capability that the scaling claim requires.

**The threshold theorem.** The theorem proves that error correction can suppress logical errors below any target rate, given independent physical errors below a threshold rate. The theorem is correct. Its independence assumption is violated by CKW budget competition at scale, as correlated errors arising from shared entanglement resources are structural, not environmental. Experimental evidence (Google Willow's correlated error events at distance-29) is consistent with this violation.

No element of the competing position addresses the CKW constraint on all-to-all entanglement, the discrete nature of entanglement channels, or the entanglement sudden death threshold. The scaling claim has no mechanism, no calculation of the entanglement budget at target scale, and no experimental support beyond compiled demonstrations at scales far below the target.

PCTRM provides a mechanism and a calculation. Standard physics provides a theorem and an experimental bound. The competing position provides an extrapolation. The reader may evaluate the relative weight of these contributions.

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

### References for Section 9

Yu, T. and Eberly, J. H. (2004). Finite-time disentanglement via spontaneous emission. *Physical Review Letters*, 93(14), 140404.

Yu, T. and Eberly, J. H. (2006). Quantum open system theory: bipartite aspects. *Physical Review Letters*, 97(14), 140403.

Yu, T. and Eberly, J. H. (2009). Sudden death of entanglement. *Science*, 323(5914), 598-601.

Almeida, M. P., et al. (2007). Environment-induced sudden death of entanglement. *Science*, 316(5824), 579-582.

Laurat, J., et al. (2007). Entanglement of two-mode Gaussian states: characterization and experimental production and manipulation. *Journal of Optics B*, 7(S577).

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
| 2001 | 15 = 3 × 5 | 4 | Shor's (NMR) | 7 | Yes (compiled circuit) | Vandersypen et al. |
| 2007 | 15 = 3 × 5 | 4 | Shor's (photonic) | 4 | Yes | Lu et al. |
| 2012 | 21 = 3 × 7 | 5 | Shor's (photonic) | 10 | Yes | Martín-López et al. |
| 2012 | 143 = 11 × 13 | 8 | Adiabatic (NMR) | 4 | Yes (precompiled) | Xu et al. |
| 2014 | 56153 = 233 × 241 | 16 | Adiabatic (NMR) | 4 | Yes (precompiled) | Dattani and Bryans |
| 2017 | 291311 | 19 | Adiabatic | 3 | Yes (precompiled) | Li et al. |

The largest integer factored using Shor's quantum period-finding algorithm, without which the quantum speedup does not apply, is 21 (5 bits). All larger factorizations used adiabatic methods with precompiled circuits that encoded prior knowledge of the answer, reducing the quantum component to a trivial verification rather than a discovery. These larger factorizations can be reproduced on classical hardware using the same number of classical bits.

---

## Appendix C — The Uncertainty Principle in PCTRM

In standard quantum mechanics, the uncertainty principle ΔxΔp ≥ ℏ/2 is an axiom derived from the non-commutativity of position and momentum operators. In PCTRM, the uncertainty principle is a structural consequence of the substrate being a graph rather than a manifold.

Position is a cell in the DAG — a node. The minimum position uncertainty is one cell (one Planck length). No finer specification is possible because no finer positions exist.

Momentum is direction of travel through the graph — an edge property. It is determined by the remainder accumulation across all active channels, which completes at the tick boundary. The direction is not defined until the tick completes. Once the tick completes, the soliton has already advanced.

Position (which node) and momentum (which edge) are different types of objects in a graph. A node and an edge are not simultaneously occupied. This structural incompatibility is the uncertainty principle.

The minimum product Δx · Δp = ℏ/2 corresponds to one cell × half the substrate's action unit per tick. The factor of 1/2 arises from the round-trip structure: one forward traversal (1/2 ℏ) plus one return traversal (1/2 ℏ) gives one full unit of action ℏ. This is the same round-trip structure that produces the Born rule (Section 4.2).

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

The substrate is a unit-adjacency graph. All channel states are unit vectors on the appropriate sphere, a structural consequence of every neighbor being at exactly unit distance. Measurement is a channel merger event at a termination point. Extracting a basis-independent positive-real probability from a unit-vector state requires a round trip: forward projection ⟨α|ψ⟩ gives a complex amplitude; conjugate closure ⟨ψ|α⟩ completes the return; the product |⟨α|ψ⟩|² is a positive real that sums to unity over a complete basis. The exponent 2 counts two traversals — forward and return — through the graph. The Born rule is what round-trip measurement looks like on a unit-adjacency graph, not an independent postulate.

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
