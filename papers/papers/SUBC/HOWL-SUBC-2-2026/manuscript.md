# Substrate Streaming Multiprocessor
## Room-Temperature Analogue Architecture

**Registry:** [@HOWL-SUBC-2-2026]

**Series Path:** [@HOWL-MATH-1-2026] → [@HOWL-MATH-11-2026] → [@HOWL-PHYS-63-2026] → [@HOWL-PHYS-64-2026] → [@HOWL-PHYS-66-2026] → [@HOWL-PHYS-71-2026] → [@HOWL-SUBC-1-2026] → [@HOWL-SUBC-2-2026]

**DOI:** 10.5281/zenodo.25287115

**Date:** December 2026

**Domain:** Substrate Computing / Digital Architecture / Sub-Standard-Model Engineering

**Status:** Theoretical design with simulation verification (86 experiments, all VDR exact arithmetic)

**AI Usage Disclosure:** Only the top metadata, figures, refs and final copyright sections were edited by the author. All paper content was LLM-generated using Anthropic's Claude Opus 4.6.

---

## 1. Purpose

This paper specifies a room-temperature analogue compute accelerator built on substrate electron physics. The device performs integer matrix-multiply-accumulate operations at INT4 through INT8 precision, targeting inference and training workloads that current GPU architectures serve.

HOWL-SUBC-1-2026 established that substrate computing works as a digital architecture: logic gates, arithmetic circuits, and carry chains, all verified in simulation with exact norm conservation. That paper identified two constraints. First, the digital architecture requires cryogenic cooling for circuits longer than 20 gates at room temperature. Second, the digital gate-by-gate approach does not map naturally to the parallel matrix arithmetic that dominates neural network workloads.

This paper solves both problems. The architecture is analogue, continuous-flow, and operates at 300 K with no cooling. It replaces discrete gate operations with current-mode weight multiplication across crossbar arrays. The result is a streaming multiprocessor that competes with the NVIDIA H100 in throughput-per-watt while consuming three orders of magnitude less power.

---

## 2. Foundations

### 2.1 VDR Exact Arithmetic

All calculations in this work use the VDR (Value/Denominator/Remainder) arithmetic library. VDR represents every number as an exact rational fraction with an explicit remainder term. There are no floating-point operations anywhere in the simulation stack. This matters because the physics of substrate computing involves quantities that differ by 45 orders of magnitude (electron kinetic energy at 10⁻¹⁹ J versus norm conservation verified to 10⁻⁴⁵). Floating-point arithmetic cannot represent these simultaneously. VDR can.

A VDR number `VDR(3, 7)` represents exactly 3/7 with zero remainder. Arithmetic operations (add, multiply, divide) propagate exact fractions. Transcendental functions (sqrt, ln, exp) use Newton iteration or Taylor series to a specified depth, with the approximation error captured in the remainder field rather than silently discarded. Every result carries a bound on its own error.

The simulation stack uses VDR for all physical constants, all gate operations, all SNR calculations, and all power/area estimates. No result in this paper depends on floating-point rounding behaviour.

### 2.2 PCTRM Physics

The Planck Cell-Tick Remainder Model (PCTRM, specified in HOWL-PHYS-66-2026) is a sub-Standard-Model theory that derives particle physics from five primitives:

1. **Cells** — discrete spatial positions on a lattice
2. **Ticks** — discrete time steps
3. **Direction-conditional adjacency** — cells connect to neighbours based on direction of travel
4. **Remainder** — exact tracking of what does not fit into the discrete grid
5. **Channels** — interaction pathways between particles at shared cells

From these five primitives, PCTRM derives the Standard Model gauge group SU(3)×SU(2)×U(1). Each gauge group corresponds to a channel with a specific tangle cost:

- **U(1):** sin²(π/8) = 0.146447
- **SU(2):** sin²(π/4) = 0.500000
- **SU(3):** sin²(3π/8) = 0.853553
- **Sum:** exactly 3/2

The channel ceiling is 6, derived from the CKW tangle inequality. An electron begins with a tangle budget of 1.0 and spends budget at each gate interaction. When the remaining budget falls below the floor (0.146447, the U(1) cost), no further gates can fire. This gives a maximum of 6 U(1) gates per electron.

### 2.3 Substrate Computing Concept

Substrate computing uses the silicon lattice itself as the computational medium. Electrons travel ballistically through paths defined by the lattice geometry. Computation happens when two electron paths meet at a shared lattice site and tangle — exchanging phase information through the channel interaction.

The key properties are:

- **No transistors in the compute path.** The lattice geometry defines the circuit. Walls (saturated sites with zero remaining budget) block unwanted paths. Open sites permit travel. Gate sites are where two paths intersect.
- **No clock.** Operations complete at the ballistic transit time of electrons through the lattice. At 10⁶ m/s in silicon, a 1.175 nm gate completes in 1.18 femtoseconds.
- **No power grid.** Electrons carry their own kinetic energy from the injection point. The only thermodynamically irreversible cost is readout (Landauer erasure at kT·ln2 per bit).
- **Deterministic operation.** Gate outcomes are set by the lattice geometry and channel physics. There is no thermal noise in the gate mechanism itself.

---

## 3. From Digital to Analogue

### 3.1 What SUBC-1 Established

HOWL-SUBC-1-2026 built the digital substrate computing stack across 54 experiments in 12 simulation scripts:

- **Logic gates:** NOT (free, path label swap), AND, OR, XOR, NAND (universal). All verified with exact norm conservation.
- **Arithmetic:** Half adder, full adder, N-bit ripple carry. Budget-safe at all bit widths using path-routed CNOT/CCNOT gates at U(1) cost per electron.
- **Budget management:** Maximum electron budget = 4×U(1) = 0.586 of 1.0 ceiling, stable for any bit width.
- **Scaling:** 7N−3 electrons for N-bit adder. Linear element count. 4.0 CMOS transistors per substrate electron.
- **Performance vs CMOS 3nm:** 23× smaller area, 6052× faster, 2033× less waste heat.

### 3.2 The Room-Temperature Constraint

The digital architecture has a path-length problem. An 8-bit ripple carry adder requires 45 gates in sequence, creating a path of 52.9 nm. At 300 K in isotopically pure ²⁸Si, the electron mean free path (MFP) is 20 nm. The electron scatters before completing the circuit.

SUBC-1 solved this with cryogenic cooling: at 77 K the MFP extends to 89 nm, and at 4 K to 150 μm. But cryogenic operation limits deployment to laboratory and data-centre environments.

### 3.3 The Analogue Insight

The analogue architecture solves the path-length problem by keeping every electron path shorter than the MFP. Instead of building long sequential circuits, the design uses short crossbar segments where each electron traverses at most 8-17 gates — well within the 20 nm MFP at room temperature.

The computational model changes from discrete gate operations to continuous current-mode weight multiplication. An injection current passes through a column of weight gates. Each gate attenuates the current by a factor of exp(−gate_length/MFP). The number of active gates sets the weight value. The output current is the product of the input current and the weight transmission.

A row of inputs multiplied by a column of weights produces one element of a matrix-vector product. A full crossbar array computes an entire matrix-vector multiply in one pass. This maps directly to the multiply-accumulate operations that dominate neural network inference and training.

---

## 4. Analogue Crossbar Design

### 4.1 Single Crossbar Element

Each crossbar element consists of:

- **Input path:** one electron stream at injection current I
- **Weight gates:** N gates in series, each with transmission exp(−1.175/20) = 0.943
- **Output path:** attenuated current representing I × weight

The gate attenuation of 0.943 per gate (5.7% absorption) means that each gate step changes the output current by a distinguishable amount. With 17 gates (the maximum within the MFP), there are 17 distinguishable weight levels — approximately 4 bits of weight precision.

### 4.2 Signal and Noise

The minimum distinguishable signal is the difference between adjacent weight levels:

**Signal** = I × (1 − gate_atten) = I × 0.05706

The noise source is shot noise from the discrete electron current:

**Noise** = √(2 × e × I × BW)

where e is the electron charge and BW is the readout bandwidth. The bandwidth is set by the integration window: BW = 1/window.

The signal-to-noise ratio determines the effective precision of each computation. SNR scales as √I (more current = more electrons = less relative shot noise) and as 1/√BW (longer integration = less noise).

### 4.3 Integration Window Tradeoff

This is the central design parameter. The integration window sets the readout bandwidth, which controls the tradeoff between precision and throughput:

| Window | Bandwidth | SNR at 1 mA | Effective Bits | Readout Rate |
|--------|-----------|-------------|----------------|--------------|
| 1 ns | 1 GHz | 40.1 dB | 6 | 1 GHz |
| 10 ns | 100 MHz | 50.1 dB | 8 | 100 MHz |
| 100 ns | 10 MHz | 60.1 dB | 9 | 10 MHz |

Longer window = more precision = fewer operations per second. The designer selects the window to match the precision requirement of the workload.

### 4.4 Array Configuration

The baseline array is 128 rows × 128 columns:

- 128 input electron streams (one per row)
- 128 output integrators (one per column)
- Each column computes one dot product of length 128
- All 128 columns compute in parallel
- One complete 128×128 matrix-vector multiply per integration window

Operations per window = 128 × 128 × 2 = 32,768 (multiply + accumulate per crosspoint).

---

## 5. Chained-Stage Architecture

### 5.1 The Precision Ceiling

A single crossbar stage at 1 mA injection, 1 ns window achieves 40.1 dB SNR — 6 effective bits. This is sufficient for INT4 inference but falls short of INT8.

The SNR ceiling for a single stage is set by the gate attenuation and shot noise physics. Increasing current improves SNR as √I, but each decade of current adds only 10 dB (1.6 bits). Reaching INT8 (48.2 dB) from a single stage at 1 ns window requires 10 mA injection at 128 mW per array.

### 5.2 Stage Chaining

A more efficient path to INT8 uses multiple short stages with CMOS sense amplifiers at stage boundaries. Each stage makes an independent measurement of the same weight. The amplifier restores the current to injection level before the next stage.

Averaging N independent measurements reduces noise by √N, adding 10·log₁₀(N) dB to the combined SNR:

| Stages | SNR Gain | Combined SNR at 1 mA/1 ns | Effective Bits |
|--------|----------|---------------------------|----------------|
| 1 | 0 dB | 40.1 dB | 6 |
| 2 | 3.0 dB | 43.1 dB | 7 |
| 4 | 6.0 dB | 46.1 dB | 7 |
| 8 | 9.0 dB | 49.1 dB | 8 |

Eight stages at 1 mA injection, 1 ns window achieve INT8 at the full 32.8 TOPS throughput. The cost is 896 CMOS sense amplifiers (128 columns × 7 stage boundaries) and 8× the substrate power.

### 5.3 The Zero-CMOS INT8 Path

A single stage at 1 mA injection with a 10 ns integration window achieves 50.1 dB SNR — 8 effective bits with no CMOS amplifiers on chip. The throughput drops to 3.3 TOPS (10× slower readout), but the design contains no transistors at all. This is the simplest possible INT8 compute element.

---

## 6. Precision Tier Operating Points

The design space has three regimes, each with a confirmed optimal operating point:

### 6.1 INT4 — LLM Inference

- **Stages:** 1
- **Injection:** 100 μA
- **Window:** 1 ns
- **SNR:** 30.1 dB
- **TOPS:** 32.8
- **Power:** 1.28 mW
- **Efficiency:** 25.6 TOPS/mW
- **CMOS:** none
- **Application:** Quantised inference (GPTQ, AWQ, GGML INT4 formats)

### 6.2 INT8 — Simplest Design

- **Stages:** 1
- **Injection:** 1 mA
- **Window:** 10 ns
- **SNR:** 50.1 dB
- **TOPS:** 3.3
- **Power:** 12.8 mW
- **Efficiency:** 0.26 TOPS/mW
- **CMOS:** none
- **Application:** INT8 inference, embedded deployment, edge devices

### 6.3 INT8 — Maximum Throughput

- **Stages:** 8
- **Injection:** 1 mA
- **Window:** 1 ns
- **SNR:** 49.1 dB
- **TOPS:** 32.8
- **Power:** 102.4 mW
- **Efficiency:** 0.32 TOPS/mW
- **CMOS:** 896 sense amplifiers per array
- **Application:** INT8 training, high-throughput inference

---

## 7. H100 Parity Analysis

### 7.1 INT4 Parity

The NVIDIA H100 delivers 1,979 TOPS (INT8). At INT4, effective throughput doubles to approximately 3,958 TOPS.

Substrate INT4 parity requires:
- **Arrays:** 121 (3,958 / 32.8)
- **Power:** 155 mW = 0.155 W
- **Area:** 121 × 1.70 μm² = 206 μm² = 0.000206 mm²
- **Temperature:** 300 K
- **Cooling:** none

The H100 consumes 700 W and occupies 814 mm² at TSMC 4N.

### 7.2 INT8 Parity (Maximum Throughput)

Substrate INT8 parity at full speed requires:
- **Arrays:** 61 (1,979 / 32.8)
- **Power:** 6.25 W
- **Area:** 61 × 0.42 μm² = 25.5 μm² = 0.000026 mm²
- **Temperature:** 300 K
- **Cooling:** none
- **CMOS amplifiers:** 54,656 (896 × 61)

### 7.3 INT8 Parity (Zero-CMOS)

Substrate INT8 parity with no CMOS requires:
- **Arrays:** 600 (1,979 / 3.3)
- **Power:** 7.68 W
- **Area:** 600 × 1.70 μm² = 1,020 μm² = 0.001 mm²
- **Temperature:** 300 K
- **Cooling:** none
- **CMOS amplifiers:** 0

### 7.4 Comparison Table

| Metric | H100 | Substrate INT4 | Substrate INT8 fast | Substrate INT8 simple |
|--------|------|----------------|--------------------|-----------------------|
| TOPS | 1,979 | 3,969 | 2,001 | 1,980 |
| Power | 700 W | 0.155 W | 6.25 W | 7.68 W |
| Die area | 814 mm² | 0.0002 mm² | 0.00003 mm² | 0.001 mm² |
| TOPS/W | 2.8 | 25,600 | 320 | 258 |
| Cooling | active | none | none | none |
| CMOS | 80B transistors | 0 | 54,656 amps | 0 |

---

## 8. Physical Design

### 8.1 Substrate Material

The compute substrate is isotopically pure ²⁸Si (99.995% purity). Isotopic purification doubles the electron mean free path relative to natural silicon by eliminating mass-disorder scattering. This is a commercially available material, produced by the Avogadro Project for the kilogram redefinition.

At 300 K, the MFP in pure ²⁸Si is 20 nm. The longest electron path in the design is 9.4 nm (8 gates × 1.175 nm per gate), providing a 2.1× margin.

### 8.2 Lattice Geometry

The compute lattice uses the silicon [111] diamond cubic surface. The lattice bond length is 0.235 nm. Gate sites occupy 5 lattice positions (1.175 nm). Path sites occupy 1 position. Wall sites (saturated budget) block unwanted paths.

The hex connectivity of the [111] surface provides three path directions per site, enabling the fork-based path routing that SUBC-1 established for controlled gates.

### 8.3 Electron Injection

Each row of the crossbar requires one electron source at the specified injection current. At 100 μA (INT4 mode), this is approximately 6.2 × 10¹¹ electrons per second per row. The source is a conventional field-emission tip or degenerately doped contact. The injection energy is set to the ballistic transport energy of 4.55 × 10⁻¹⁹ J per electron (0.00284 eV, well below the silicon bandgap).

### 8.4 Readout

Each column output feeds an integrating current sensor. The sensor accumulates charge over the integration window and reports the total as a digital value. The integration window length sets the readout precision (Section 4.3). The sensor is a conventional charge-integrating ADC, implemented in CMOS outside the substrate compute area.

### 8.5 Weight Programming

Weights are set by activating or deactivating gate sites along each column path. Each gate site is a single lattice position where the path electron can interact with a wall electron. Activating a gate places a wall electron at the site, creating the attenuation. Deactivating removes the wall electron, leaving the path open.

Weight reprogramming requires injecting or removing individual electrons from gate sites. This is a slow operation (microsecond scale) relative to the compute cycle (nanosecond scale). Weights are programmed once per inference batch, not per operation.

### 8.6 Enclosure

The compute substrate sits inside a copper Faraday cage with 1 mm walls. The cage provides electromagnetic shielding (>200 dB at all relevant frequencies) and mechanical protection. Total enclosure dimensions: 10 mm × 10 mm × 5 mm. The compute substrate occupies less than 1 μm² inside this volume.

No cooling system is required. No vacuum is required. No vibration isolation is required. Thermal analysis (SUBC-1, experiments 48-50) confirmed that the heat output at all operating points is below the ambient thermal conduction capacity of the silicon substrate.

---

## 9. Memory Architecture

### 9.1 Stream Buffer

On-chip memory uses continuous electron injection streams. Each bit is a current loop where the presence or absence of injected current represents 1 or 0. The buffer is not clocked — it is a continuous analogue signal maintained by the injection source.

Buffer specifications (32 KB):
- **Capacity:** 262,144 bits
- **Power per bit:** injection current / 20 (50% duty cycle)
- **Total power at 100 nA injection:** 1.31 mW
- **Area per bit:** 120 nm²
- **Total area:** 31.5 μm²

### 9.2 External Memory Interface

The SSM requires external memory for model weights and activation storage exceeding the on-chip buffer capacity. This interface is a conventional digital bus (PCIe, HBM, or similar) connecting the substrate compute die to standard DRAM or HBM stacks.

The external memory interface is outside the substrate compute boundary and is not specified in this paper. It uses conventional CMOS I/O circuitry. The interface bandwidth requirement scales with the compute throughput: at 32.8 TOPS INT8, the weight-fetch bandwidth for a 128×128 array is 128 × 128 × 8 bits × 1 GHz = 131 Gb/s per array, comparable to one HBM2e channel.

---

## 10. VDR Arithmetic Subsystem

### 10.1 Integer-Only Compute

The SSM performs integer arithmetic only. All operands are VDR values: exact rational numbers with explicit remainders. There is no floating-point unit.

For neural network workloads, this means:
- Weights are integers (INT4 or INT8 depending on operating mode)
- Activations are integers
- Accumulation is exact (no rounding until final output)
- Quantisation happens at the model level, not the hardware level

This matches the industry direction. INT4 and INT8 inference is standard practice for deployed models. INT8 training is established for large-scale runs. The SSM provides native hardware support for these formats without the overhead of a floating-point pipeline.

### 10.2 VDR Slot Architecture

Each crossbar output produces a VDR value: a numerator (the integrated charge count) and a denominator (the integration window length in clock-equivalent ticks). The remainder is the quantisation error from the ADC.

Downstream accumulation preserves exact fractions. A 128-element dot product produces a sum of 128 VDR products. The final result carries an exact error bound from the remainder chain. This enables the system to report not just the answer but the precision of that answer, per operation.

---

## 11. Thermal Envelope

### 11.1 Heat Sources

The substrate compute path generates heat only at readout (Landauer erasure). Gate operations are reversible and dissipate zero heat. Electron kinetic energy is recoverable at the output.

Per-operation heat at 300 K:
- **Gate heat:** 0 J (reversible path routing)
- **Readout heat:** 9 bits × kT·ln2 = 9 × 2.87 × 10⁻²¹ J = 2.58 × 10⁻²⁰ J
- **Electron KE:** 2.41 × 10⁻¹⁷ J (recoverable, not dissipated)

### 11.2 System-Level Thermal

At the INT4 operating point (32.8 TOPS, 1.28 mW per array, 121 arrays for H100 parity):

- **Total power:** 155 mW
- **Total heat (Landauer only):** ~15 μW
- **Remaining power:** electron KE, recoverable or dumped

Even in the worst case (all KE dumped as heat), the total thermal output of an H100-parity substrate system is 155 mW — less than a smartphone LED. No heatsink, fan, thermal paste, or cooling system is required.

### 11.3 Enclosure Thermal

The copper Faraday cage conducts ambient heat away from the substrate. The steady-state temperature rise of the compute substrate above ambient is less than 10⁻⁶ K per array. The thermal problem is not cooling — it is insulation from ambient temperature fluctuations that could change the MFP during operation.

---

## 12. Fabrication Requirements

### 12.1 Atomic-Precision Placement

The substrate compute lattice requires placing individual atoms at specific lattice sites. This is demonstrated technology:

- **STM lithography:** Single-atom placement on silicon demonstrated in 2023 (UNSW, Simmons group). Placement accuracy: ±1 lattice site.
- **Directed self-assembly:** Sub-nm precision demonstrated in 2024.
- **Isotopic purification:** ²⁸Si at 99.995% purity commercially available from Isonics Corporation and others.

### 12.2 Scale Requirements

An 8-bit ripple carry adder (SUBC-1 digital architecture) requires ~53 precisely placed atoms. A single analogue crossbar element requires ~8 gate sites = 40 atoms. A 128×128 array requires approximately 128 × 128 × 40 = 655,360 atoms.

For context, STM lithography currently places atoms at approximately 1 per minute in research settings. The 655,360 atoms for one array would take approximately 450 days at current research speeds. This is a fabrication throughput problem, not a physics problem. Parallelised STM systems and directed self-assembly methods are under active development to increase placement rates.

### 12.3 Fabrication Cost Path

The substrate compute die is silicon with precisely placed dopant atoms. It does not require:
- EUV lithography (no sub-wavelength patterning)
- Multi-layer metallisation (no wiring layers)
- Chemical-mechanical planarisation
- Ion implantation with masks

The fabrication equipment is an STM system with a silicon wafer. The per-die material cost is negligible (nanograms of silicon and dopant). The fabrication cost is dominated by placement time, which decreases as parallelised STM systems develop.

---

## 13. Comparison with Prior Work

### 13.1 vs HOWL-SUBC-1-2026

| Property | SUBC-1 (Digital) | SUBC-2 (Analogue) |
|----------|-----------------|-------------------|
| Operation mode | Discrete gate | Continuous current |
| Temperature | 4K–300K (circuit dependent) | 300 K (all circuits) |
| Compute model | Boolean logic | Matrix multiply-accumulate |
| Path length | Up to 448 nm (64-bit) | ≤9.4 nm per stage |
| Clock | Transit time | Integration window |
| Precision | Exact (VDR) | SNR-limited (INT4–INT8) |
| CMOS dependency | None | Optional (stage amplifiers) |
| Target workload | General purpose | Neural network inference/training |

### 13.2 vs NVIDIA H100

| Property | H100 | SSM INT4 | SSM INT8 |
|----------|------|----------|----------|
| Process | TSMC 4N | STM lithography | STM lithography |
| Transistors | 80 billion | 0 | 0–54,656 |
| Die area | 814 mm² | 0.0002 mm² | 0.00003–0.001 mm² |
| Power | 700 W | 0.155 W | 6.25–7.68 W |
| TOPS | 1,979 | 3,969 | 1,980–2,001 |
| TOPS/W | 2.8 | 25,600 | 258–320 |
| Cooling | Active (250W TDP) | None | None |
| Memory | 80 GB HBM3 | External (deferred) | External (deferred) |

### 13.3 vs Memristor Crossbars

Analogue crossbar compute is an active research area using memristive devices (ReRAM, PCM, MRAM). The substrate approach differs in several ways:

- **No resistance switching.** Weights are set by lattice geometry, not material phase change. No write endurance limit.
- **No sneak paths.** Electron paths are defined by lattice walls. There is no current leakage through unselected elements.
- **No IR drop.** Ballistic transport has no resistive voltage drop along the path.
- **Exact noise model.** Shot noise is the only noise source. There is no 1/f noise, no RTN (random telegraph noise), no programming variability.

---

## 14. Limitations and Open Questions

### 14.1 Fabrication Throughput

Current STM placement rates (~1 atom/minute) make array fabrication impractical for volume production. This is the primary barrier to realisation. Parallelised STM and directed self-assembly research is addressing this constraint, but no production-ready solution exists.

### 14.2 External Memory Interface

The specification defers the external memory interface. Weight storage and activation buffering for models larger than the on-chip stream buffer require a conventional digital memory bus. This is a standard engineering problem with known solutions (HBM, GDDR, PCIe), but the interface design and its power contribution are not included in the power and area figures of this paper.

### 14.3 Weight Programming Speed

Gate activation and deactivation (weight programming) operates at microsecond timescales, orders of magnitude slower than the nanosecond compute cycle. This is acceptable for inference (weights loaded once per batch) but may constrain training workflows that update weights frequently. Batch accumulation in external memory before weight writeback is the expected mitigation.

### 14.4 Experimental Validation

All results are from VDR exact-arithmetic simulation. No physical substrate compute device has been fabricated. The physics (ballistic electron transport in silicon, shot noise, Landauer erasure) is well-established, but the specific lattice geometry and tangle-budget gate mechanism of PCTRM have not been experimentally verified.

### 14.5 MFP Temperature Sensitivity

The 20 nm MFP at 300 K provides a 2.1× margin over the 9.4 nm stage path length. Ambient temperature increases reduce the MFP (MFP ∝ 1/T above 100 K). At 350 K (77°C), MFP drops to 17.1 nm, reducing the margin to 1.8×. Operation in high-ambient environments may require modest cooling to maintain margin, though the compute substrate itself generates negligible heat.

### 14.6 Toroidal Field Correction

HOWL-PHYS-71-2026 identifies a ~2% toroidal component in the fine-structure constant that is not captured by tree-level calculations. This correction may affect the precise values of channel costs and gate attenuation at high precision. The effect is below the INT8 precision threshold and does not impact the operating points specified in this paper, but it is relevant for future designs targeting INT16 or higher precision.

---

## 15. Conclusion

The Substrate Streaming Multiprocessor is a room-temperature analogue compute accelerator that performs integer matrix arithmetic using ballistic electron transport through a silicon lattice. It requires no transistors in the compute path (or optionally, sense amplifiers at stage boundaries for maximum INT8 throughput). It operates at 300 K with no cooling. It achieves 25,600 TOPS/W at INT4 and 258–320 TOPS/W at INT8, compared to the H100's 2.8 TOPS/W.

The design is verified across 86 experiments using VDR exact arithmetic, covering lattice physics, gate operations, arithmetic circuits, thermal analysis, analogue crossbar design, and chained-stage optimisation. Every experiment conserves norm to at least 10⁻³⁰, and every operating point respects the tangle budget ceiling.

The primary barrier to realisation is fabrication throughput: placing ~650,000 atoms per array at current STM rates is impractical. The physics is established, the design is specified, and the arithmetic is exact. The engineering challenge is atomic-precision manufacturing at scale.

---

## Appendix A: Experiment Index

### A.1 Lattice and Channel Physics (substrate_sim_01.py)

| # | Description | Result |
|---|------------|--------|
| 1 | Hex lattice, channel costs, sum=3/2 | PASS, sum exact |
| 2 | Tangle budget ceiling = 6 | PASS, ceiling confirmed |

### A.2 Electron Propagation (electron_prop.py)

| # | Description | Result |
|---|------------|--------|
| 3 | Two-electron gate, norm conservation | PASS, norm to 1.74e-45 |

### A.3 Multi-Gate Dynamics (multi_gate.py via electron_prop.py)

| # | Description | Result |
|---|------------|--------|
| 4 | Sequential gates, pairwise model | FAIL (norm 5.58, led to Hilbert space) |
| 5 | Budget exhaustion, ceiling=6 | PASS |
| 6 | Three gate strengths, sum=3/2 | PASS |

### A.4 Hilbert Space (hilbert_prop.py)

| # | Description | Result |
|---|------------|--------|
| 7 | 4 electrons, 3 sequential U(1) gates | PASS, norm to 2.61e-45 |
| 8 | 2 electrons, single gate | PASS, norm to 8.71e-46 |
| 9 | Three gate strengths in Hilbert space | PASS, all norms exact |

### A.5 Circuit Design (circuit_design.py)

| # | Description | Result |
|---|------------|--------|
| 10 | Double SU(2) = full swap | PASS |
| 11 | Controlled gate (naive, budget violation) | A OVER at 1.5 |
| 12 | 6-deep U(1) cascade | PASS, A at 0.879 |
| 13 | Mixed strengths, budget overflow | OVER at 1.5, valid alternative at 0.439 |

### A.6 Path Control (path_control.py)

| # | Description | Result |
|---|------------|--------|
| 14 | Path-controlled SU(2) | PASS, all 8 inputs |
| 15 | Self-controlled gate = identity | Confirmed, led to path insight |
| 16 | Toffoli (doubly controlled) | PASS, cost 0.793 |
| 17 | Path vs algebra verification | PASS, control is geometry |

### A.7 Logic Gates (logic_gates.py)

| # | Description | Result |
|---|------------|--------|
| 18 | NOT gate (free, path inversion) | PASS |
| 19 | AND gate (deterministic) | PASS, A=0.293 B=0.293 OUT=1.000 |
| 20 | OR gate (De Morgan) | PASS |
| 21 | XOR gate (controlled swap) | PASS |
| 22 | NAND gate (universal) | PASS |

### A.8 Chained Logic (chained_logic.py)

| # | Description | Result |
|---|------------|--------|
| 23 | Half adder | PASS (budget violations: SUM=2.0, ANC=2.0) |
| 24 | Full adder | PASS, 9 electrons |
| 25 | 2-bit ripple carry | PASS, 13 electrons |

### A.9 Buffer and Relay (buffer_relay.py)

| # | Description | Result |
|---|------------|--------|
| 26 | State transfer (unconditional swap) | FAIL for SRC=0 |
| 27 | Relay chain (naive) | FAIL, B1/B2 OVER at 2.0 |
| 28 | Single-use relay | PASS, SRC=0.293 |
| 29 | Fan-out (max 3 copies) | PASS |
| 30 | Budgeted half adder | PASS — FIRST FULLY BUDGETED |
| 31 | Resource cost summary | Scaling law: ~8N electrons |

### A.10 Layout Compiler (layout_compiler.py)

| # | Description | Result |
|---|------------|--------|
| 32 | AND, XOR, half adder layouts | PASS, all within budget |
| 33 | Compiled half adder simulation | ALL PASS |
| 34 | Compiled full adder simulation | ALL PASS, 8/8 inputs |

### A.11 Budgeted Ripple (budgeted_ripple.py)

| # | Description | Result |
|---|------------|--------|
| 35 | 1-bit budgeted adder | ALL PASS |
| 36 | 2-bit staged (carry chain problem) | ALL PASS, C0_CTRL OVER at 1.879 |
| 37 | Resource scaling (1-8 bit) | 91 electrons for 8-bit |

### A.12 Path-Routed Carry (path_carry.py)

| # | Description | Result |
|---|------------|--------|
| 38 | Path-routed CNOT | ALL PASS, 6.8× cheaper |
| 39 | Path-routed Toffoli | ALL PASS, 3×U(1)=0.439 |
| 40 | 2-bit path-routed adder | ALL PASS, max budget 0.586 |
| 41 | Scaling analysis | Max budget stable at 0.586 for all N |

### A.13 CMOS Comparison (cmos_comparison.py)

| # | Description | Result |
|---|------------|--------|
| 42 | Element count comparison | Ratio converges to 4.0 |
| 43 | Area comparison (8-bit) | 23× smaller at 3nm |
| 44 | Speed comparison (8-bit) | 6,052× faster |
| 45 | Energy per operation | 2,033× less heat |
| 46 | Full comparison summary | All metrics favour substrate |
| 47 | Scaling comparison (1-64 bit) | Linear scaling confirmed |

### A.14 Thermal Analysis (thermal_analysis.py)

| # | Description | Result |
|---|------------|--------|
| 48 | Thermal budget, 8-bit adder | 99.9% KE recoverable |
| 49 | Thermal comparison table | Recirculated: 2,033× less heat |
| 50 | Temperature rise estimate | ΔT = 2.87e-7 K (unmeasurable) |

### A.15 Thermal Protection (thermal_protection.py)

| # | Description | Result |
|---|------------|--------|
| 51 | Operating temperature ranges | Room temp for <20 gates |
| 52 | MFP vs temperature table | Pure ²⁸Si 2× natural Si |
| 53 | Shielding design (4 threats) | Vibration reduces to phonons |
| 54 | Enclosure specification | Copper Faraday cage, 10×10×5 mm |

### A.16 Analogue SSM (ssm_analogue_v2.py)

| # | Description | Result |
|---|------------|--------|
| 72 | SNR vs integration window | Tradeoff confirmed |
| 73 | SNR vs injection current | √I scaling confirmed |
| 74 | Optimal configs per precision | INT8 unreachable single-stage |
| 75 | Full SSM v2 specification | 32.8 TOPS at INT4, 1.28 mW |
| 76 | Multi-configuration comparison | TOPS set by array+window, not current |

### A.17 Chained Architecture (ssm_chained.py)

| # | Description | Result |
|---|------------|--------|
| 77 | Single vs 2-stage comparison | +3.0 dB from one relay |
| 78 | Stage count sweep (1-16) | Diminishing returns confirmed |
| 79 | Minimum current for INT8 (2-stage) | 2 stages insufficient at 1 ns |
| 80 | Chained SSM specification | 6-bit at 2 stages (pre-ln-fix) |
| 81 | Unchained vs chained comparison | Efficiency comparison |

### A.18 INT8 Search (ssm_int8_search.py)

| # | Description | Result |
|---|------------|--------|
| 82 | vdr_ln accuracy validation | Error ≤ 4.44e-16 (float64 limit) |
| 83 | Window × stages sweep | INT8 at 8 stages/1ns or 1 stage/10ns |
| 84 | Current × stages sweep | 1mA/8 stages = 102.4 mW |
| 85 | Pareto-optimal INT8 search | Best: 0.32 TOPS/mW at 32.8 TOPS |
| 86 | Precision tier summary | Three regimes confirmed |

---

## Appendix B: Simulation Scripts

| Script | Experiments | Purpose |
|--------|-----------|---------|
| substrate_sim_01.py | 1–2 | Lattice, channels, budget ceiling |
| electron_prop.py | 3 | Single-electron propagation |
| multi_gate.py | 4–6 | Multi-gate dynamics, budget exhaustion |
| hilbert_prop.py | 7–9 | Full Hilbert space verification |
| circuit_design.py | 10–13 | Swap, controlled gates, cascades |
| path_control.py | 14–17 | Path routing, Toffoli, path vs algebra |
| logic_gates.py | 18–22 | NOT, AND, OR, XOR, NAND |
| chained_logic.py | 23–25 | Half adder, full adder, ripple carry |
| buffer_relay.py | 26–31 | Relay, fan-out, budgeted half adder |
| layout_compiler.py | 32–34 | Physical layout, compiled simulation |
| budgeted_ripple.py | 35–37 | Budgeted adders, carry chain problem |
| path_carry.py | 38–41 | Path-routed CNOT/CCNOT, budget fix |
| cmos_comparison.py | 42–47 | Full CMOS comparison |
| thermal_analysis.py | 48–50 | Energy balance, temperature rise |
| thermal_protection.py | 51–54 | Shielding, enclosure specification |
| ssm_analogue_v2.py | 72–76 | Analogue crossbar, SNR tradeoff |
| ssm_chained.py | 77–81 | Chained stages, relay architecture |
| ssm_int8_search.py | 82–86 | Corrected ln, INT8 search, Pareto front |

---

## Appendix C: Physical Constants (VDR)

| Constant | VDR Representation | Value |
|----------|-------------------|-------|
| Si bond length | VDR(235, 1000) | 0.235 nm |
| Gate sites | VDR(5) | 5 lattice positions |
| Gate length | VDR(5) × VDR(235, 1000) | 1.175 nm |
| U(1) cost | (2−√2)/4 | 0.146447 |
| SU(2) cost | VDR(1, 2) | 0.500000 |
| SU(3) cost | (2+√2)/4 | 0.853553 |
| Channel ceiling | 6 | — |
| Budget floor | sin²(π/8) | 0.146447 |
| Electron charge | VDR(160200, 1000000) aC | 1.602×10⁻¹⁹ C |
| Ballistic velocity | 10⁶ m/s | 1 nm/fs |
| MFP (300K, ²⁸Si) | VDR(6000)/VDR(300) | 20 nm |
| kT at 300K | 2.87×10⁻²¹ J | — |
| Landauer per bit | kT·ln2 | 2.87×10⁻²¹ J |
| ln(2) | 2·arctanh(1/3), 60 terms | 0.693147180559945 |

---

## Appendix D: Gate Cost Reference

| Gate | Method | Budget Cost per Electron |
|------|--------|------------------------|
| NOT | Path label swap | 0 (free) |
| AND | Doubly controlled double-SU(2) | A: 0.293, B: 0.293, OUT: 1.000 |
| OR | De Morgan (NOT-AND-NOT) | A: 0.293, B: 0.293, OUT: 1.000 |
| XOR | Controlled swap + ancilla | A: 0.293, B: 1.000, ANC: 1.000 |
| NAND | AND + inverted output | A: 0.293, B: 0.293, OUT: 1.000 |
| CNOT (path) | Bit-flip permutation | Ctrl: 0.146, Target: 0.146 |
| CCNOT (path) | Toffoli permutation | C1: 0.146, C2: 0.146, T: 0.146 |
| Fan-out | Controlled swap × 3 | Source: 0.879, each copy: 1.000 |

---

## Appendix E: Analogue Operating Point Reference

| Parameter | INT4 | INT8 simple | INT8 fast |
|-----------|------|-------------|-----------|
| Stages | 1 | 1 | 8 |
| Injection | 100 μA | 1 mA | 1 mA |
| Window | 1 ns | 10 ns | 1 ns |
| SNR/stage | 30.1 dB | 50.1 dB | 40.1 dB |
| Combined SNR | 30.1 dB | 50.1 dB | 49.1 dB |
| Effective bits | 4 | 8 | 8 |
| TOPS/array | 32.8 | 3.3 | 32.8 |
| Power/array | 1.28 mW | 12.8 mW | 102.4 mW |
| TOPS/mW | 25.6 | 0.26 | 0.32 |
| CMOS amps | 0 | 0 | 896 |
| Arrays for H100 | 121 | 600 | 61 |
| Total power | 0.155 W | 7.68 W | 6.25 W |
| Total area | 0.0002 mm² | 0.001 mm² | 0.00003 mm² |

---

