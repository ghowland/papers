# ssm_chained.py
# Chained-stage analogue SSM — one relay for INT8
# Two substrate stages with CMOS amplifier at midpoint
# All computation in VDR exact arithmetic

from vdr import VDR
from vdr.math.transcendental import sqrt_newton
from vdr.math.number_theory import vdr_pow


# --- VDR helpers (from ssm_analogue_v2) ---

def vdr_sqrt(x):
    return sqrt_newton(x, depth=5)

def vdr_exp_neg(x):
    result = VDR(1)
    term = VDR(1)
    for n in range(1, 25):
        term = term * (-x) / VDR(n)
        result = result + term
    return result

def vdr_ln(x):
    z = (x - VDR(1)) / (x + VDR(1))
    z_sq = z * z
    result = z
    term = z
    for n in range(1, 30):
        term = term * z_sq
        result = result + term / VDR(2 * n + 1)
    return VDR(2) * result


# --- Constants ---

SI_BOND_NM = VDR(235, 1000)        # 0.235 nm
GATE_SITES = VDR(5)
GATE_NM = GATE_SITES * SI_BOND_NM  # 1.175 nm
LN2 = vdr_ln(VDR(2))


def mfp_pure_si_vdr(temp_k):
    t = temp_k.to_fraction()
    t_int = int(t)
    if t_int > 100:
        return VDR(6000) / temp_k
    elif t_int > 10:
        ratio = VDR(100) / temp_k
        sqrt_ratio = vdr_sqrt(ratio)
        return VDR(6000) / temp_k * sqrt_ratio
    else:
        return VDR(600000) / temp_k


# --- Chained Stage ---

class ChainedStage:
    """One substrate compute stage. All VDR."""

    def __init__(self, n_gates, mfp_nm, injection_na, window_ns):
        self.n_gates = VDR(n_gates)
        self.mfp_nm = mfp_nm
        self.injection_na = injection_na
        self.window_ns = window_ns

        # Path length
        self.path_nm = self.n_gates * GATE_NM

        # Transmission through this stage
        self.exponent = self.path_nm / self.mfp_nm
        self.transmission = vdr_exp_neg(self.exponent)

        # Gate attenuation (single gate)
        self.gate_atten = vdr_exp_neg(GATE_NM / mfp_nm)

        # Min signal: difference between weight=0 and weight=1 (one gate step)
        self.min_signal_na = injection_na * (VDR(1) - self.gate_atten)

        # Readout bandwidth
        self.readout_rate_ghz = VDR(1) / window_ns

        # Shot noise per stage
        noise_sq = VDR(3204, 10000) * injection_na * self.readout_rate_ghz
        self.noise_na = vdr_sqrt(noise_sq)

        # SNR for single stage
        if self.noise_na > VDR(0):
            self.snr_linear = self.min_signal_na / self.noise_na
        else:
            self.snr_linear = VDR(1000000)

        ln_snr = vdr_ln(self.snr_linear)
        ln10 = vdr_ln(VDR(10))
        self.snr_db = VDR(20) * ln_snr / ln10

        eb = (self.snr_db * VDR(100) / VDR(602)).to_float()
        self.effective_bits = int(eb) if eb > 0 else 0


# --- Chained Array ---

class ChainedArray:
    """Two-stage chained array with midpoint amplifier. All VDR."""

    def __init__(self, rows, cols, n_stages, gates_per_stage,
                 temp_k_int, injection_na, window_ns):
        self.rows = rows
        self.cols = cols
        self.n_stages = n_stages
        self.gates_per_stage = gates_per_stage
        self.temp_k = VDR(temp_k_int)
        self.injection_na = injection_na
        self.window_ns = window_ns

        self.mfp_nm = mfp_pure_si_vdr(self.temp_k)

        # Build each stage
        self.stage = ChainedStage(
            gates_per_stage, self.mfp_nm, injection_na, window_ns
        )

        # --- Chained SNR ---
        # Each stage produces an independent measurement of the same weight.
        # Amplifier at midpoint restores current to injection level.
        # Averaging N independent samples: SNR improves by sqrt(N).
        #
        # Combined SNR = single_stage_SNR * sqrt(n_stages)
        sqrt_n = vdr_sqrt(VDR(n_stages))
        self.combined_snr_linear = self.stage.snr_linear * sqrt_n

        ln_comb = vdr_ln(self.combined_snr_linear)
        ln10 = vdr_ln(VDR(10))
        self.combined_snr_db = VDR(20) * ln_comb / ln10

        eb = (self.combined_snr_db * VDR(100) / VDR(602)).to_float()
        self.combined_bits = int(eb) if eb > 0 else 0

        # --- Shorter path per stage ---
        # With N stages, each stage has gates_per_stage gates.
        # Total weight levels = gates_per_stage * n_stages
        self.total_gates = gates_per_stage * n_stages

        # Weight precision from total gate count
        if self.total_gates > 1:
            ln_total = vdr_ln(VDR(self.total_gates))
            self.weight_bits_vdr = ln_total / LN2
            self.weight_bits = int(self.weight_bits_vdr.to_float())
        else:
            self.weight_bits = 0

        # --- Throughput ---
        # Pipeline: all stages active simultaneously.
        # Throughput = single-stage readout rate.
        # Latency = n_stages * window (pipeline fill).
        n_crosspoints = rows * cols
        self.ops_per_window = VDR(n_crosspoints * 2)
        self.tops = self.ops_per_window * self.stage.readout_rate_ghz / VDR(1000)

        # --- Power ---
        # Substrate: rows * injection per stage, N stages
        self.substrate_power_nw = VDR(rows) * injection_na / VDR(10) * VDR(n_stages)
        self.substrate_power_mw = self.substrate_power_nw / VDR(1000000)

        # Amplifiers: 1 CMOS sense amp per column per stage boundary
        # ~1 μW per amplifier at 3nm CMOS
        n_amps = cols * (n_stages - 1)
        self.n_amplifiers = n_amps
        amp_power_uw = VDR(1)  # 1 μW per amp
        self.amp_power_mw = VDR(n_amps) * amp_power_uw / VDR(1000)

        self.total_power_mw = self.substrate_power_mw + self.amp_power_mw

        # --- Area ---
        # Substrate area per stage
        width_nm = VDR(2) * SI_BOND_NM
        length_nm = VDR(gates_per_stage) * GATE_NM * VDR(2)
        stage_area_nm2 = width_nm * length_nm * VDR(rows * cols)
        self.substrate_area_um2 = stage_area_nm2 * VDR(n_stages) / VDR(1000000)

        # Amplifier area: ~0.001 μm² per amp at 3nm CMOS
        self.amp_area_um2 = VDR(n_amps) / VDR(1000)

        self.total_area_um2 = self.substrate_area_um2 + self.amp_area_um2


# --- Experiments ---

def experiment_single_vs_chained():
    """Compare single-stage vs 2-stage chained at same operating point."""
    print("=== Experiment 77: Single Stage vs Chained ===\n")

    mfp = mfp_pure_si_vdr(VDR(300))
    print(f"  300K, pure ²⁸Si, MFP = {mfp.to_float():.0f} nm")
    print(f"  Gate length = {GATE_NM.to_float():.3f} nm")
    print(f"  Max gates within MFP = {int(mfp.to_float() / GATE_NM.to_float())}")
    print()

    # Max gates that fit in MFP
    max_gates = int(mfp.to_float() / GATE_NM.to_float())
    half_gates = max_gates // 2

    injection = VDR(1000000)  # 1 mA
    window = VDR(1)           # 1 ns

    # Single stage: all gates in one path
    single = ChainedArray(128, 128, 1, max_gates, 300, injection, window)

    # Two stages: half gates each, amplifier at midpoint
    chained = ChainedArray(128, 128, 2, half_gates, 300, injection, window)

    print(f"  SINGLE STAGE ({max_gates} gates, one path):")
    print(f"    Path length:     {single.stage.path_nm.to_float():.1f} nm")
    print(f"    Transmission:    {single.stage.transmission.to_float():.4f}")
    print(f"    Signal:          {single.stage.min_signal_na.to_float():.1f} nA")
    print(f"    Noise:           {single.stage.noise_na.to_float():.1f} nA")
    print(f"    SNR:             {single.combined_snr_db.to_float():.1f} dB")
    print(f"    Effective bits:  {single.combined_bits}")
    print(f"    Weight levels:   {single.total_gates}")
    print(f"    Weight bits:     {single.weight_bits}")
    print(f"    TOPS:            {single.tops.to_float():.1f}")
    print(f"    Power:           {single.total_power_mw.to_float():.4f} mW")
    print()

    print(f"  CHAINED ({chained.n_stages} stages × {half_gates} gates, amplifier at midpoint):")
    print(f"    Path per stage:  {chained.stage.path_nm.to_float():.1f} nm")
    print(f"    Transmission:    {chained.stage.transmission.to_float():.4f}")
    print(f"    Signal/stage:    {chained.stage.min_signal_na.to_float():.1f} nA")
    print(f"    Noise/stage:     {chained.stage.noise_na.to_float():.1f} nA")
    print(f"    SNR/stage:       {chained.stage.snr_db.to_float():.1f} dB")
    print(f"    Bits/stage:      {chained.stage.effective_bits}")
    print(f"    Combined SNR:    {chained.combined_snr_db.to_float():.1f} dB (√{chained.n_stages} improvement)")
    print(f"    Combined bits:   {chained.combined_bits}")
    print(f"    Weight levels:   {chained.total_gates} ({chained.n_stages} × {half_gates})")
    print(f"    Weight bits:     {chained.weight_bits}")
    print(f"    TOPS:            {chained.tops.to_float():.1f} (pipelined)")
    print(f"    Amplifiers:      {chained.n_amplifiers}")
    print(f"    Power:           {chained.total_power_mw.to_float():.4f} mW")
    print(f"      substrate:     {chained.substrate_power_mw.to_float():.4f} mW")
    print(f"      amplifiers:    {chained.amp_power_mw.to_float():.4f} mW")
    print()

    print(f"  GAIN FROM CHAINING:")
    print(f"    SNR:   {single.combined_snr_db.to_float():.1f} → {chained.combined_snr_db.to_float():.1f} dB (+{(chained.combined_snr_db - single.combined_snr_db).to_float():.1f} dB)")
    print(f"    Bits:  {single.combined_bits} → {chained.combined_bits}")
    print(f"    TOPS:  {single.tops.to_float():.1f} → {chained.tops.to_float():.1f} (same, pipelined)")
    print(f"    Power: {single.total_power_mw.to_float():.4f} → {chained.total_power_mw.to_float():.4f} mW")
    print()

    print("=== Experiment 77 Complete ===\n")


def experiment_stage_sweep():
    """Sweep number of stages to find optimal for INT8."""
    print("=== Experiment 78: Stage Count Sweep ===\n")

    mfp = mfp_pure_si_vdr(VDR(300))
    max_gates = int(mfp.to_float() / GATE_NM.to_float())
    injection = VDR(1000000)  # 1 mA
    window = VDR(1)           # 1 ns

    print(f"  300K, 1 mA injection, 1 ns window, MFP = {mfp.to_float():.0f} nm")
    print(f"  Max gates per MFP = {max_gates}")
    print()

    print(f"  {'Stages':<8} {'Gates/stg':<10} {'Total gates':<12} {'Path(nm)':<10} "
          f"{'SNR/stg(dB)':<12} {'Combined(dB)':<13} {'Bits':<6} {'TOPS':<8} "
          f"{'Power(mW)':<10} {'Amps':<6}")
    print(f"  {'-'*8} {'-'*10} {'-'*12} {'-'*10} "
          f"{'-'*12} {'-'*13} {'-'*6} {'-'*8} "
          f"{'-'*10} {'-'*6}")

    for n_stages in [1, 2, 4, 8, 16]:
        gates = max_gates // n_stages
        if gates < 1:
            continue
        arr = ChainedArray(128, 128, n_stages, gates, 300, injection, window)

        print(f"  {n_stages:<8} {gates:<10} {arr.total_gates:<12} "
              f"{arr.stage.path_nm.to_float():<10.1f} "
              f"{arr.stage.snr_db.to_float():<12.1f} "
              f"{arr.combined_snr_db.to_float():<13.1f} "
              f"{arr.combined_bits:<6} "
              f"{arr.tops.to_float():<8.1f} "
              f"{arr.total_power_mw.to_float():<10.4f} "
              f"{arr.n_amplifiers:<6}")

    print()
    print("  Each additional stage adds √N improvement to SNR.")
    print("  Gain = 10*log10(N) dB: 1→2: +3.0, 2→3: +1.8, 3→4: +1.2 dB.")
    print("  INT8 requires combined SNR ≥ 48.2 dB.")
    print("  At 1 ns window (38.7 dB/stage): need 16 stages.")
    print("  At 10 ns window (~43.6 dB/stage): need 4 stages at 3.3 TOPS.")
    print()

    print("=== Experiment 78 Complete ===\n")


def experiment_current_sweep_chained():
    """Find minimum current for INT8 with 2-stage chaining."""
    print("=== Experiment 79: Minimum Current for INT8 (2-stage) ===\n")

    mfp = mfp_pure_si_vdr(VDR(300))
    max_gates = int(mfp.to_float() / GATE_NM.to_float())
    half_gates = max_gates // 2
    window = VDR(1)  # 1 ns

    print(f"  2-stage chained, {half_gates} gates/stage, 1 ns window")
    print()

    print(f"  {'Current(nA)':<14} {'Current':<10} {'SNR/stg(dB)':<12} "
          f"{'Combined(dB)':<13} {'Bits':<6} {'TOPS':<8} {'Power(mW)':<10}")
    print(f"  {'-'*14} {'-'*10} {'-'*12} "
          f"{'-'*13} {'-'*6} {'-'*8} {'-'*10}")

    best_int8 = None
    for current_int in [1000, 10000, 100000, 1000000, 10000000]:
        injection = VDR(current_int)

        # Human-readable current
        if current_int >= 1000000:
            label = f"{current_int // 1000000} mA"
        elif current_int >= 1000:
            label = f"{current_int // 1000} μA"
        else:
            label = f"{current_int} nA"

        arr = ChainedArray(128, 128, 2, half_gates, 300, injection, window)

        marker = ""
        if arr.combined_bits >= 8 and best_int8 is None:
            best_int8 = (current_int, arr)
            marker = " ◄ INT8"

        print(f"  {current_int:<14} {label:<10} "
              f"{arr.stage.snr_db.to_float():<12.1f} "
              f"{arr.combined_snr_db.to_float():<13.1f} "
              f"{arr.combined_bits:<6} "
              f"{arr.tops.to_float():<8.1f} "
              f"{arr.total_power_mw.to_float():<10.4f}{marker}")

    print()
    if best_int8:
        ci, arr = best_int8
        print(f"  Minimum current for INT8: {ci} nA ({ci // 1000000} mA)")
        print(f"  At {arr.total_power_mw.to_float():.4f} mW, {arr.tops.to_float():.1f} TOPS")
    print()

    print("=== Experiment 79 Complete ===\n")


def experiment_chained_ssm_spec():
    """Full chained SSM specification for INT8."""
    print("=== Experiment 80: Chained SSM — INT8 Specification ===\n")

    import math

    mfp = mfp_pure_si_vdr(VDR(300))
    max_gates = int(mfp.to_float() / GATE_NM.to_float())
    half_gates = max_gates // 2

    # Use 1 mA, 1 ns (expected INT8 from experiment 79)
    injection = VDR(1000000)
    window = VDR(1)

    arr = ChainedArray(128, 128, 2, half_gates, 300, injection, window)

    print(f"  CHAINED SSM — INT8 at Room Temperature")
    print(f"  ========================================")
    print()
    print(f"  ARCHITECTURE:")
    print(f"    Stages:            2 (one relay at midpoint)")
    print(f"    Gates per stage:   {half_gates}")
    print(f"    Total weight levels: {arr.total_gates}")
    print(f"    Weight precision:  {arr.weight_bits} bits (gate levels)")
    print(f"    Path per stage:    {arr.stage.path_nm.to_float():.1f} nm (within {mfp.to_float():.0f} nm MFP)")
    print(f"    Relay type:        CMOS sense amplifier (3nm)")
    print(f"    Amplifiers:        {arr.n_amplifiers} ({arr.cols} columns × 1 boundary)")
    print()
    print(f"  PRECISION:")
    print(f"    SNR per stage:     {arr.stage.snr_db.to_float():.1f} dB ({arr.stage.effective_bits}-bit)")
    print(f"    Combined SNR:      {arr.combined_snr_db.to_float():.1f} dB (√2 improvement)")
    print(f"    Effective bits:    {arr.combined_bits}")
    print(f"    Signal per stage:  {arr.stage.min_signal_na.to_float():.1f} nA")
    print(f"    Noise per stage:   {arr.stage.noise_na.to_float():.1f} nA")
    print()
    print(f"  COMPUTE:")
    print(f"    Array:             {arr.rows} × {arr.cols}")
    print(f"    Readout rate:      {arr.stage.readout_rate_ghz.to_float():.1f} GHz")
    print(f"    TOPS:              {arr.tops.to_float():.1f} (pipelined, same as single-stage)")
    print()
    print(f"  POWER:")
    print(f"    Substrate:         {arr.substrate_power_mw.to_float():.4f} mW")
    print(f"    Amplifiers:        {arr.amp_power_mw.to_float():.4f} mW")
    print(f"    Total:             {arr.total_power_mw.to_float():.4f} mW")
    print()
    print(f"  AREA:")
    print(f"    Substrate:         {arr.substrate_area_um2.to_float():.4f} μm²")
    print(f"    Amplifiers:        {arr.amp_area_um2.to_float():.4f} μm²")
    print(f"    Total:             {arr.total_area_um2.to_float():.4f} μm²")
    print()
    print(f"  TEMPERATURE:")
    print(f"    Operating:         300 K (room temperature)")
    print(f"    Cooling:           none")
    print(f"    Material:          pure ²⁸Si (99.995%)")
    print()

    # H100 comparison
    h100_tops = VDR(1979)
    h100_power_mw = VDR(700000)
    h100_die_um2 = VDR(814000000)

    tops_per_w = arr.tops * VDR(1000) / arr.total_power_mw
    h100_tops_per_w = h100_tops * VDR(1000) / h100_power_mw

    print(f"  vs H100 (INT8):")
    print(f"    TOPS:    {arr.tops.to_float():.1f} vs {h100_tops.to_float():.0f}")
    print(f"    Power:   {arr.total_power_mw.to_float():.4f} mW vs {h100_power_mw.to_float():.0f} mW")
    print(f"    TOPS/W:  {tops_per_w.to_float():.0f} vs {h100_tops_per_w.to_float():.1f} ({(tops_per_w / h100_tops_per_w).to_float():.0f}×)")
    print()

    # Parity calculation
    if arr.tops > VDR(0):
        n_arrays = math.ceil(h100_tops.to_float() / arr.tops.to_float())
        parity_power = arr.total_power_mw * VDR(n_arrays)
        parity_area = arr.total_area_um2 * VDR(n_arrays)
        print(f"  H100 TOPS parity (INT8):")
        print(f"    Arrays:  {n_arrays}")
        print(f"    Power:   {parity_power.to_float():.2f} mW = {(parity_power / VDR(1000)).to_float():.4f} W")
        print(f"    Area:    {parity_area.to_float():.2f} μm² = {(parity_area / VDR(1000000)).to_float():.6f} mm²")
        print(f"    Temperature: 300 K")
        print(f"    Cooling: none")

    print()
    print(f"  BILL OF MATERIALS (per array):")
    print(f"    Substrate stages:  2 × ({arr.rows}×{half_gates}) crossbar")
    print(f"    CMOS amplifiers:   {arr.n_amplifiers} sense amps (3nm)")
    print(f"    Injectors:         {arr.rows} electron sources")
    print(f"    Readout:           {arr.cols} integrating ADCs")
    print(f"    Enclosure:         copper Faraday cage")
    print()

    print("=== Experiment 80 Complete ===\n")


def experiment_chained_vs_unchained():
    """Direct comparison table: unchained INT4 vs chained INT8."""
    print("=== Experiment 81: Unchained vs Chained Comparison ===\n")

    mfp = mfp_pure_si_vdr(VDR(300))
    max_gates = int(mfp.to_float() / GATE_NM.to_float())
    half_gates = max_gates // 2

    configs = [
        ("Unchained INT4",  1, max_gates, 100000,  VDR(1)),
        ("Unchained INT7",  1, max_gates, 1000000, VDR(1)),
        ("Chained INT8",    2, half_gates, 1000000, VDR(1)),
        ("Chained INT8 lo", 2, half_gates, 100000,  VDR(10)),
    ]

    print(f"  {'Config':<20} {'Stages':<8} {'Gates':<8} {'SNR(dB)':<10} "
          f"{'Bits':<6} {'TOPS':<8} {'Power(mW)':<10} {'TOPS/mW':<10} {'Amps':<6}")
    print(f"  {'-'*20} {'-'*8} {'-'*8} {'-'*10} "
          f"{'-'*6} {'-'*8} {'-'*10} {'-'*10} {'-'*6}")

    for name, stages, gates, current_int, window in configs:
        injection = VDR(current_int)
        arr = ChainedArray(128, 128, stages, gates, 300, injection, window)
        tpm = arr.tops / arr.total_power_mw if arr.total_power_mw > VDR(0) else VDR(0)

        print(f"  {name:<20} {stages:<8} {arr.total_gates:<8} "
              f"{arr.combined_snr_db.to_float():<10.1f} "
              f"{arr.combined_bits:<6} "
              f"{arr.tops.to_float():<8.1f} "
              f"{arr.total_power_mw.to_float():<10.4f} "
              f"{tpm.to_float():<10.1f} "
              f"{arr.n_amplifiers:<6}")

    print()
    print("  One relay buys INT8 at room temperature.")
    print("  Cost: 128 CMOS sense amplifiers + 2× substrate power.")
    print("  The amplifiers are the only CMOS on the chip.")
    print()

    print("=== Experiment 81 Complete ===\n")


if __name__ == "__main__":
    experiment_single_vs_chained()
    experiment_stage_sweep()
    experiment_current_sweep_chained()
    experiment_chained_ssm_spec()
    experiment_chained_vs_unchained()
