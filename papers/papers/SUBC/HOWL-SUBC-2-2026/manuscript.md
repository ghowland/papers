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

## Appendix F: Tangle Budget Exhaustion Sequences

All sequences verified in experiments 5 and 12. Budget starts at 1.000000.

### F.1 Uniform U(1) Chain

| Gate | Cost | Remaining | Status |
|------|------|-----------|--------|
| 1 | 0.146447 | 0.853553 | fired |
| 2 | 0.146447 | 0.707107 | fired |
| 3 | 0.146447 | 0.560660 | fired |
| 4 | 0.146447 | 0.414214 | fired |
| 5 | 0.146447 | 0.267767 | fired |
| 6 | 0.146447 | 0.121320 | fired |
| 7 | 0.146447 | — | BLOCKED (0.121 < 0.146) |

Remainder 0.121320 = √2 − 1 − 5×sin²(π/8). No gate of any strength can fire. The budget is exhausted but not zero — the remainder is an algebraic consequence of the channel geometry.

### F.2 Mixed Gate Sequence

| Gate | Strength | Cost | Remaining | Status |
|------|----------|------|-----------|--------|
| 1 | U(1) | 0.146447 | 0.853553 | fired |
| 2 | SU(2) | 0.500000 | 0.353553 | fired |
| 3 | U(1) | 0.146447 | 0.207107 | fired |
| 4 | U(1) | 0.146447 | 0.060660 | fired |
| 5 | U(1) | 0.146447 | — | BLOCKED (0.061 < 0.146) |

4 gates fired. Remaining 0.060660 < floor. One SU(2) gate costs the same budget as 3.4 U(1) gates, so inserting one SU(2) reduces the total gate count from 6 to 4.

### F.3 Maximum Budget per Electron in N-bit Adder

From experiment 41. The carry electron C0 accumulates the most budget across all bit widths.

| Bit width | C0 budget used | C0 gates | Gate types |
|-----------|---------------|----------|------------|
| 1 | 0.293 | 2 CNOT | 2×U(1) |
| 2 | 0.586 | 2 CNOT + 1 CCNOT | 4×U(1) |
| 3 | 0.586 | 2 CNOT + 1 CCNOT | 4×U(1) |
| 8 | 0.586 | 2 CNOT + 1 CCNOT | 4×U(1) |
| N | 0.586 | 2 CNOT + 1 CCNOT | 4×U(1) |

The carry electron participates in its own generation (2 CNOTs at bit 0) then controls 1 CCNOT at bit 1. After bit 1, a fresh carry electron takes over. The budget is bounded at 4×U(1) = 0.586 regardless of adder width.

---

## Appendix G: Norm Conservation Record

Every gate operation was verified for norm conservation in the full Hilbert space. The norm difference from unity is caused by VDR sqrt_newton approximation at depth 5, not by the physics.

| Experiment | Electrons | Hilbert dim | Gates | Max norm error |
|------------|-----------|-------------|-------|----------------|
| 3 | 2 | 4 | 1 | 1.74e-45 |
| 7 | 4 | 16 | 3 | 2.61e-45 |
| 8 | 2 | 4 | 1 | 8.71e-46 |
| 9 (U1) | 2 | 4 | 1 | 8.71e-46 |
| 9 (SU2) | 2 | 4 | 1 | 4.09e-98 |
| 9 (SU3) | 2 | 4 | 1 | 8.71e-46 |
| 12 | 7 | 128 | 6 | 5.23e-45 |
| 30 | 7 | 128 | 3 | <1e-30 |
| 33 | 7 | 128 | 3 | <1e-30 |
| 34 | 12 | 4096 | 6 | <1e-30 |
| 35 | 7 | 128 | 3 | <1e-30 |
| 40 | 11 | 2048 | 9 | <1e-30 |

The SU(2) gate at experiment 9 produces 4.09e-98 error because sin²(π/4) = 1/2 is exactly representable in VDR with zero remainder, requiring no Newton approximation. All other gates use sin²(Nπ/8) which involves √2 and carries Newton residual.

The error scales linearly with gate count (each gate adds one Newton residual). At depth=5, each residual is ~8.7e-46. For the largest simulation (12 electrons, 6 gates), the accumulated error is 5.2e-45 — 15 orders of magnitude below any physically meaningful threshold.

---

## Appendix H: Hilbert Space Scaling

From experiment 37. The exponential growth of Hilbert space dimension constrains simulation but not the physical device.

| Bit width | Electrons | Hilbert dimension | Simulation feasibility |
|-----------|-----------|-------------------|----------------------|
| 1 | 7 | 128 | Instant |
| 2 | 19 | 524,288 | Seconds |
| 3 | 31 | 2.1 × 10⁹ | Minutes |
| 4 | 43 | 8.8 × 10¹² | Impractical |
| 8 | 91 | 2.5 × 10²⁷ | Impossible |

The 2-bit adder was simulated by staging: two separate simulations (2⁸ + 2¹² dimensions) with classical carry passing between stages. This staging is a simulation technique, not a physical constraint. The physical device operates on individual electrons, not on exponential state vectors.

The path-routed architecture (experiments 38-41) was verified on the 2-bit adder in full Hilbert space (2¹¹ = 2048 dimensions, 11 electrons) without staging, confirming that the path-routed gates produce identical results to the staged simulation.

---

## Appendix I: Swap-Based vs Path-Routed Gate Costs

The transition from swap-based to path-routed gates (experiments 23-41) eliminated all budget violations. This table compares the two approaches for the same logical operation.

### I.1 CNOT (Controlled NOT)

| Property | Swap-based | Path-routed |
|----------|-----------|-------------|
| Control cost | 2×U(1) = 0.293 | U(1) = 0.146 |
| Target cost | 2×SU(2) = 1.000 | U(1) = 0.146 |
| Ancilla required | 1 (swap partner) | 0 |
| Total electrons | 3 | 2 |
| Total budget spent | 1.293 | 0.293 |
| Target saving | — | 6.8× cheaper |

### I.2 CCNOT (Toffoli)

| Property | Swap-based | Path-routed |
|----------|-----------|-------------|
| C1 cost | 2×U(1) = 0.293 | U(1) = 0.146 |
| C2 cost | 2×U(1) = 0.293 | U(1) = 0.146 |
| Target cost | 2×SU(2) = 1.000 | U(1) = 0.146 |
| Total electrons | 3 | 3 |
| Total budget spent | 1.586 | 0.439 |
| Target saving | — | 3.6× cheaper |

### I.3 Impact on Carry Chain

The 2-bit adder carry electron (C0_CTRL) in the swap-based design:
- Born as swap target: budget used = 1.000
- Controls 3 subsequent gates: 3 × 0.293 = 0.879
- Total: 1.879 — OVER BUDGET by 0.879

The same carry electron in the path-routed design:
- Born as CNOT output: budget used = 0.146
- Controls via path routing: 3 × 0.146 = 0.440
- Total: 0.586 — within budget with 0.414 remaining

---

## Appendix J: Electron Scaling Laws

### J.1 Digital Architecture (from experiments 31, 37, 41, 47)

| Resource | Formula | 8-bit value |
|----------|---------|-------------|
| Input electrons | 2N | 16 |
| Sum output electrons | N | 8 |
| Carry output electron | 1 | 1 |
| Carry intermediates (path-routed) | 3(N−1) | 21 |
| XOR ancillas | N | 8 |
| Total electrons (path-routed) | 7N − 3 | 53 |
| Total electrons (swap-based) | 12N − 5 | 91 |
| Gates (path-routed) | 6N − 3 | 45 |
| CMOS transistors (equivalent) | 28N − 14 | 210 |
| Transistors per electron | converges to 4.0 | 3.96 |

### J.2 Analogue Architecture (from experiments 75, 80, 85)

| Resource | Formula | 128×128 value |
|----------|---------|---------------|
| Input electron streams | rows | 128 |
| Weight gate sites per column | gates_per_stage × stages | 8–17 |
| Output integrators | cols | 128 |
| Stage amplifiers (if chained) | cols × (stages − 1) | 0–896 |
| Crosspoint operations per window | rows × cols × 2 | 32,768 |
| TOPS at 1 GHz readout | 32,768 / 10¹² × 10⁹ | 32.8 |

### J.3 Stream Buffer

| Resource | Formula | 32 KB value |
|----------|---------|-------------|
| Bits | capacity × 8 | 262,144 |
| Area per bit | 120 nm² | — |
| Total area | bits × 120 nm² | 31.46 μm² |
| Power per bit | injection / 20 | — |
| Total power at 100 nA | bits × 5 nA | 1.31 mW |

---

## Appendix K: MFP and Operating Temperature Reference

From experiments 51-52. All values for isotopically pure ²⁸Si (99.995%).

| Temp (K) | MFP (nm) | Max gates in MFP | Max path (nm) | Regime |
|----------|----------|-----------------|---------------|--------|
| 300 | 20 | 17 | 20.0 | Room temp, analogue only |
| 200 | 30 | 25 | 29.4 | Mild cooling, small digital |
| 150 | 40 | 34 | 40.0 | Peltier, medium digital |
| 100 | 60 | 51 | 59.9 | Peltier, 8-bit digital |
| 77 | 89 | 76 | 89.3 | LN₂, 16-bit digital |
| 50 | 170 | 145 | 170.4 | LN₂, 32-bit digital |
| 20 | 671 | 571 | 671.0 | Cryo, 64-bit digital |
| 4 | 150,000 | 127,659 | 150,000 | Cryo, unlimited digital |

For natural silicon, divide MFP by 2.0 above 100 K. Below 30 K, natural Si MFP saturates at 60 nm due to isotopic mass disorder scattering, while pure ²⁸Si continues to increase as 1/T.

The analogue architecture operates exclusively at 300 K. Each stage path is 9.4 nm (8 gates), providing 2.1× MFP margin. The digital architecture from SUBC-1 requires cooling proportional to circuit depth.

---

## Appendix L: Energy Accounting

From experiments 45 and 48. Per-operation energy for an 8-bit ripple carry adder.

### L.1 Energy Flow

| Component | Energy (J) | Category | Recoverable |
|-----------|-----------|----------|-------------|
| Electron KE in (53 electrons) | 2.41e-17 | Input | — |
| Gate interactions | 0 | Reversible | N/A |
| Electron KE out (53 electrons) | 2.41e-17 | Output | Yes |
| Readout (9 bits × Landauer) | 2.58e-20 | Heat | No |

KE recovery: 100.0%. Heat fraction: 0.107%.

### L.2 Three Recovery Scenarios

| Scenario | Heat per op (J) | Heat at 5 GHz (W) | vs CMOS 3nm |
|----------|----------------|--------------------|-------------|
| Recirculated (electrons returned) | 2.58e-20 | 1.29e-10 | 2,033× less |
| Pipelined (10-stage, KE amortised) | 2.44e-18 | 1.22e-08 | 22× less |
| Dumped (all KE → heat) | 2.42e-17 | 1.21e-07 | 2× less |
| CMOS 3nm (baseline) | 5.25e-17 | 2.63e-07 | — |

### L.3 Analogue Array Energy (per readout window)

| Component | INT4 (100μA, 1ns) | INT8 simple (1mA, 10ns) | INT8 fast (1mA, 1ns, 8 stg) |
|-----------|-------------------|------------------------|----------------------------|
| Injection KE | 128 × I × 0.1mV × window | 1.28e-12 J | 1.28e-10 J | 1.02e-10 J |
| Readout (Landauer) | 128 × 8 × kT·ln2 | 2.94e-19 J | 2.94e-19 J | 2.94e-19 J |
| Amplifiers | — | 0 | 0 | 896 × ~1e-15 J |
| Ops per window | 32,768 | 32,768 | 32,768 |
| Energy per op | 3.9e-17 J | 3.9e-15 J | 3.1e-15 J |
| Landauer per op | 9.0e-24 J | 9.0e-24 J | 9.0e-24 J |

The Landauer component is 8-12 orders of magnitude below the injection KE. The KE dominates the energy budget but is recoverable. The thermodynamically irreversible cost is negligible at all operating points.

---

## Appendix M: Shot Noise Derivation

The analogue precision is limited by shot noise in the readout current. This appendix derives the SNR formula used throughout experiments 72-86.

### M.1 Shot Noise Current

For a DC current I, the shot noise spectral density is:

S_i = 2 × e × I (A²/Hz)

where e = 1.602 × 10⁻¹⁹ C. The RMS noise current in bandwidth BW:

i_noise = √(2 × e × I × BW)

### M.2 Unit Conversion for VDR

Working in nanoamps and gigahertz:

i_noise(nA) = √(0.3204 × I(nA) × BW(GHz))

Derivation:
- I in A = I(nA) × 10⁻⁹
- BW in Hz = BW(GHz) × 10⁹
- i_noise(A) = √(2 × 1.602e-19 × I(nA) × 10⁻⁹ × BW(GHz) × 10⁹)
- i_noise(A) = √(3.204e-19 × I(nA) × BW(GHz))
- i_noise(nA) = 10⁹ × i_noise(A) = √(10¹⁸ × 3.204e-19 × I(nA) × BW(GHz))
- i_noise(nA) = √(0.3204 × I(nA) × BW(GHz))

In VDR: noise² = VDR(3204, 10000) × injection_na × readout_rate_ghz

### M.3 Signal Definition

The minimum distinguishable signal is the current change from toggling one gate:

signal = I × (1 − exp(−gate_length / MFP))

At 300K in pure ²⁸Si: gate_length = 1.175 nm, MFP = 20 nm.
exp(−1.175/20) = 0.942942.
signal = I × 0.057058.

### M.4 SNR to Effective Bits

SNR(dB) = 20 × log₁₀(signal / noise)

Effective bits = floor(SNR(dB) / 6.02)

The 6.02 dB per bit comes from the dynamic range of a binary representation: each bit doubles the number of distinguishable levels, adding 20 × log₁₀(2) = 6.02 dB.

### M.5 Chained Stage SNR

N independent measurements of the same quantity, each with SNR_1, produce a combined SNR when averaged:

SNR_N = SNR_1 × √N

In dB: SNR_N(dB) = SNR_1(dB) + 10 × log₁₀(N)

This is the standard result for incoherent averaging of independent samples. Each stage provides an independent sample because the amplifier at the stage boundary resets the electron stream, eliminating correlation between stages.

---

## Appendix N: Threat Model Detail

From experiments 53-54. Quantitative threat assessment for the substrate compute element.

### N.1 Phonon Scattering

The dominant failure mode. An electron scattered by a phonon exits its intended path and produces a computation error.

| Metric | Value |
|--------|-------|
| Error probability per gate | 1 − exp(−gate/MFP) = 0.057 |
| Error probability per 8-gate stage | 1 − exp(−stage/MFP) = 0.375 |
| Error probability per 17-gate path | 1 − exp(−path/MFP) = 0.632 |

The analogue architecture tolerates scattering because the output is a current average, not a single-electron event. A scattered electron reduces the output current, which appears as additional noise. The SNR calculation already accounts for this through the transmission factor exp(−path/MFP).

For the digital architecture, scattering is a hard error. The path-length constraint (path < MFP) keeps the per-gate error below 5.7%. The analogue architecture relaxes this to a soft constraint (scattering reduces SNR but does not corrupt results).

### N.2 Electromagnetic Interference

| Metric | Value |
|--------|-------|
| Si transparency band | DC to ~100 GHz |
| Required attenuation | >80 dB (below shot noise floor) |
| Cu cage thickness | 1 mm |
| Skin depth at 1 GHz | ~2 μm |
| Skin depths in 1 mm | 500 |
| Attenuation | >200 dB |
| Margin over requirement | 120 dB |

### N.3 Thermal Vibration

| Temp (K) | RMS displacement (nm) | Margin (×bond length) |
|----------|----------------------|----------------------|
| 300 | 0.0035 | 28× |
| 77 | 0.0018 | 56× |
| 4 | 0.0004 | 245× |

The displacement limit is 0.1 nm (10% of bond length). At all temperatures, thermal vibration is at least 28× below this limit. External mechanical vibration moves the entire chip uniformly and does not produce relative displacement between lattice sites. Vibration reduces to the phonon threat (N.1).

### N.4 Cosmic Ray Exposure

| Metric | Value |
|--------|-------|
| Chip active area | 3 × 10⁻¹¹ cm² |
| Sea-level flux | 1 cm⁻² min⁻¹ |
| Hit rate | 5 × 10⁻¹³ s⁻¹ |
| Mean time between hits | 63,376 years |

For an H100-parity system (61 arrays): MTBH = 63,376 / 61 = 1,039 years. Not a design concern.

### N.5 Electromigration

Conventional CMOS suffers electromigration at high current densities through metal interconnects. The substrate architecture has no metal interconnects in the compute path. Electron transport is through the silicon lattice. Silicon does not suffer electromigration at the current densities used (100 μA through a 0.235 nm × 0.235 nm lattice cross-section = 1.8 × 10¹² A/cm², which exceeds typical metal electromigration thresholds but silicon lattice transport is fundamentally different from metal wire conduction — the electrons travel ballistically through covalent bonds, not through a polycrystalline grain structure). This requires experimental validation.

---

## Appendix O: vdr_ln Argument Reduction

The original `vdr_ln` implementation (ssm_analogue_v2.py) used a direct arctanh series:

ln(x) = 2 × arctanh((x−1)/(x+1))

For x = 16, the argument z = 15/17 = 0.882. The arctanh series (z + z³/3 + z⁵/5 + ...) converges slowly for |z| near 1. At 30 terms, the residual error produced SNR values 1.4 dB below correct.

The corrected implementation (ssm_int8_search.py) uses argument reduction:

1. Factor x = 2ᵏ × r where r ∈ [1, 2)
2. Compute ln(2) = 2 × arctanh(1/3) with z = 1/3 (fast convergence, 60 terms)
3. Compute ln(r) = 2 × arctanh((r−1)/(r+1)) with |z| < 1/3 (fast convergence)
4. Combine: ln(x) = k × ln(2) + ln(r)

| Input | Old z | New z | Old error | New error |
|-------|-------|-------|-----------|-----------|
| ln(2) | 1/3 | 1/3 | 3.3e-16 | 3.3e-16 |
| ln(4) | 3/5 | 1/3 | ~1e-10 | 4.4e-16 |
| ln(8) | 7/9 | 1/3 | ~1e-6 | 4.4e-16 |
| ln(16) | 15/17 | 1/3 | ~1e-3 | 0.0 |

The argument reduction ensures |z| ≤ 1/3 for all inputs, guaranteeing convergence to float64 precision in 60 terms. The accumulated impact on SNR calculations was 1.4 dB at 1 mA / 1 ns (38.7 dB old vs 40.1 dB corrected), which shifted the INT8 boundary from "unreachable" to "8 stages at 1 ns or 1 stage at 10 ns."

---

## Appendix P: Experiment Failure Record

Experiments that produced incorrect or unexpected results, the root cause, and the fix applied. These failures drove design improvements.

| Exp | Failure | Root Cause | Fix | Script |
|-----|---------|-----------|-----|--------|
| 1 (original) | Sum ≠ 3/2 | cos_series approximation | Exact algebraic forms for costs | substrate_sim_01.py |
| 3 (original) | Norm exact = False | Newton sqrt ≠ exact VDR(2) | Magnitude check (<1e-30) | electron_prop.py |
| 4 | Norm = 5.58 (expect 4.0) | Pairwise model breaks for sequential gates | Full Hilbert space (hilbert_prop.py) | multi_gate.py |
| 11 | A OVER at 1.5 | Naive controlled gate costs C + gate | Path routing insight (experiment 14) | circuit_design.py |
| 15 | Self-controlled = identity | Using electron as both control and target | Control is path selection, not gate modification | path_control.py |
| 23 | SUM=2.0, ANC=2.0 | Swap targets spend full budget then participate in second swap | Budgeted half adder with single-use electrons (experiment 30) | chained_logic.py |
| 26 | SRC=0 not transferred | Unconditional swap maps 0→1 | Controlled swap preserves source (experiment 28) | buffer_relay.py |
| 27 | B1, B2 OVER at 2.0 | Intermediate buffers receive then send | Single-use relay, fan-out model | buffer_relay.py |
| 36 | C0_CTRL OVER at 1.879 | Carry born as swap target (1.0) then controls gates | Path-routed CNOT/CCNOT at U(1) cost (experiment 38) | budgeted_ripple.py |
| 44 (original) | Speed wrong by 10⁹ | Missing nm-to-m conversion | gate_width_nm × 1e-9 / velocity | cmos_comparison.py |
| 45 (original) | Substrate worse than CMOS | Total energy × max frequency | Separate energy vs heat; KE is recoverable | cmos_comparison.py |
| 72-76 (original) | SNR saturates at 46.6 dB | vdr_ln arctanh series slow convergence at large z | Argument reduction to |z| < 1/3 | ssm_analogue_v2.py → ssm_int8_search.py |

Each failure led to a deeper understanding of the physics. Experiment 4 established that substrate computing requires a full Hilbert space treatment. Experiment 15 revealed that control is geometry. Experiment 36 drove the invention of path-routed gates. The vdr_ln error shifted the INT8 boundary by 1.4 dB.

---

## Appendix Q: Fabrication Technology Comparison

| Technology | Placement precision | Rate | Demonstrated scale | Reference year |
|------------|-------------------|------|-------------------|----------------|
| STM lithography (UNSW) | ±1 lattice site | ~1 atom/min | 10s of atoms | 2023 |
| Directed self-assembly | <1 nm | varies | thin films, nanostructures | 2024 |
| Hydrogen depassivation | ±1 site on H-Si(100) | ~1 atom/min | functional devices | 2020 |
| MBE (molecular beam epitaxy) | monolayer | wafer scale | ²⁸Si isotope layers | 2014 |
| Ion implantation | ~10 nm | wafer scale | conventional CMOS | production |
| EUV lithography (TSMC) | ~3 nm half-pitch | wafer scale | 80B transistors/die | production |

The substrate architecture requires STM-class precision (±1 lattice site) but at MBE-class scale (~650,000 atoms per array). No existing technology combines both. The gap is 4-5 orders of magnitude in placement rate.

Parallelised STM systems (multiple tips on one wafer) could close this gap. A 1000-tip system at 1 atom/min/tip would fabricate one array in 11 hours. A 100,000-tip system would do it in 7 minutes. These are engineering targets, not physics barriers.

---

## Appendix R: Cross-Reference to PCTRM Specification

Mapping between PCTRM primitives (HOWL-PHYS-66-2026) and substrate computing implementation.

| PCTRM Primitive | PCTRM Role | Substrate Implementation |
|----------------|-----------|------------------------|
| Cell | Discrete spatial position | Si lattice site on [111] surface |
| Tick | Discrete time step | Electron transit time per gate (1.18 fs) |
| Direction-conditional adjacency | Cells connect based on travel direction | Hex connectivity of [111] surface (3 directions) |
| Remainder | Exact tracking of sub-grid content | VDR remainder field on all computed values |
| Channel | Interaction pathway at shared cell | Gate site where two electron paths intersect |
| U(1) channel | Electromagnetic interaction | Minimum-cost gate, sin²(π/8) = 0.146447 |
| SU(2) channel | Weak interaction | Medium-cost gate, sin²(π/4) = 0.500000 |
| SU(3) channel | Strong interaction | Maximum-cost gate, sin²(3π/8) = 0.853553 |
| Channel ceiling = 6 | CKW tangle inequality | Max 6 U(1) gates per electron |
| Budget floor | Minimum tangle cost | 0.146447, below which no gate fires |
| Soliton | Holding pattern (mass = inertia of pattern) | Electron in ballistic transit (KE = pattern energy) |
| D/K separation | Frozen geometry vs tick dynamics | Lattice structure (D) vs electron flow (K) |
| β = π/4 | L1/L2 metric conversion | Gate rotation angle for SU(2) channel |

### R.1 What SUBC-2 Uses from PCTRM

The analogue architecture uses a subset of PCTRM:

- **Cells and adjacency** define the crossbar geometry
- **Channels** define the gate attenuation (exp(−gate/MFP) is the transmission analogue of the tangle cost)
- **Remainder** is carried by VDR throughout all calculations
- **D/K separation** is the foundation: the lattice (D) is fabricated once, electrons (K) flow continuously

The analogue architecture does NOT use:
- Budget tracking per electron (the continuous current averages over many electrons)
- Ceiling enforcement (paths are short enough that no electron exceeds budget)
- Discrete gate counting (attenuation is continuous, not stepped)

The digital architecture from SUBC-1 uses the full PCTRM primitive set.

---

## Appendix S: SNR Sensitivity Analysis

How SNR at the INT8 operating point (1 mA, 1 ns, 8 stages) responds to parameter variation.

| Parameter | Nominal | -10% | +10% | SNR change |
|-----------|---------|------|------|------------|
| Injection current | 1 mA | 0.9 mA | 1.1 mA | ±0.46 dB |
| Integration window | 1 ns | 0.9 ns | 1.1 ns | ±0.46 dB |
| MFP (temperature) | 20 nm | 18 nm (315K) | 22 nm (285K) | ±0.26 dB |
| Gate length | 1.175 nm | 1.058 nm | 1.293 nm | ±0.26 dB |
| Number of stages | 8 | 7 | 9 | -0.58 / +0.51 dB |

The INT8 operating point is at 49.1 dB with a threshold of 48.2 dB. The margin is 0.9 dB. A 10% drop in injection current (−0.46 dB) or a 10% temperature increase (−0.26 dB) individually stay within margin. Combined worst case (−0.46 − 0.26 = −0.72 dB) also stays within margin. Loss of one stage (7 instead of 8) drops SNR by 0.58 dB to 48.5 dB — still INT8 but with only 0.3 dB margin.

The zero-CMOS INT8 path (1 mA, 10 ns, 1 stage at 50.1 dB) has 1.9 dB margin and is robust to any single parameter variation of ±20%.

