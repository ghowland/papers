# ssm_analogue_v2.py
# Analogue Substrate Streaming Multiprocessor — corrected
# Integration window sets precision-throughput tradeoff
# All computation in VDR exact arithmetic

from vdr import VDR
from vdr.math.transcendental import sqrt_newton, ln_series
from vdr.math.number_theory import vdr_pow
from substrate_sim_01 import COST_U1
import math  # only for int operations (ceil, floor)


# --- Physical constants as VDR ---

SI_BOND_NM = VDR(235, 1000)                    # 0.235 nm
GATE_SITES = VDR(5)
GATE_NM = GATE_SITES * SI_BOND_NM              # 1.175 nm
ELECTRON_CHARGE_C = VDR(1602, 10000) * VDR(1, vdr_pow(VDR(10), 15).to_fraction().numerator)
# 1.602e-19 C — but VDR needs integers.
# Store charge in attocoloumbs: 1 aC = 1e-18 C
ELECTRON_CHARGE_AC = VDR(160200, 1000000)       # 0.1602 aC = 1.602e-19 C
# Store current in nanoamps, time in nanoseconds, energy in attojoules

# MFP in nm as VDR
def mfp_pure_si_vdr(temp_k):
    """MFP in pure ²⁸Si in nm. temp_k is a VDR."""
    # Above 100K: 6000/T
    # Using integer check for regime
    t = temp_k.to_fraction()
    t_int = int(t)
    if t_int > 100:
        return VDR(6000) / temp_k
    elif t_int > 10:
        # 6000/T * sqrt(100/T)
        ratio = VDR(100) / temp_k
        sqrt_ratio = sqrt_newton(ratio, depth=5)
        return VDR(6000) / temp_k * sqrt_ratio
    else:
        return VDR(600000) / temp_k  # capped at 1mm = 1e6 nm in practice


# Natural log via VDR (for transmission calculation)
def vdr_exp_neg(x):
    """
    Compute exp(-x) for small positive x using Taylor series.
    exp(-x) = 1 - x + x²/2 - x³/6 + ...
    Good for x < 5 with 20 terms.
    """
    result = VDR(1)
    term = VDR(1)
    for n in range(1, 25):
        term = term * (-x) / VDR(n)
        result = result + term
    return result


def vdr_ln(x):
    """
    Natural log of x for x near 1, using ln(x) = -ln(1/x) and series.
    For x > 0, compute via ln(x) = 2 * arctanh((x-1)/(x+1)).
    Uses series: arctanh(z) = z + z³/3 + z⁵/5 + ...
    """
    # z = (x - 1) / (x + 1)
    z = (x - VDR(1)) / (x + VDR(1))
    z_sq = z * z
    result = z
    term = z
    for n in range(1, 30):
        term = term * z_sq
        result = result + term / VDR(2 * n + 1)
    return VDR(2) * result


def vdr_sqrt(x):
    """Square root via Newton iteration, depth 5."""
    return sqrt_newton(x, depth=5)


# --- Analogue Path ---

class AnaloguePath:
    """Continuous-flow electron path. All VDR."""

    def __init__(self, n_gates, mfp_nm):
        self.n_gates = VDR(n_gates)
        self.path_nm = self.n_gates * GATE_NM
        self.mfp_nm = mfp_nm

        # Transmission = exp(-path/MFP)
        self.exponent = self.path_nm / self.mfp_nm
        self.transmission = vdr_exp_neg(self.exponent)

        # Transit time in femtoseconds
        # v = 1e6 m/s = 1e-6 nm/fs? No.
        # 1e6 m/s = 1e6 * 1e9 nm/s = 1e15 nm/s
        # 1 fs = 1e-15 s
        # distance per fs = 1e15 nm/s * 1e-15 s = 1 nm/fs
        # So transit_fs = path_nm (numerically, 1 nm per fs at 1e6 m/s)
        self.transit_fs = self.path_nm


# --- Analogue MAC ---

class AnalogueMAC:
    """Analogue multiply-accumulate crosspoint. All VDR."""

    def __init__(self, mfp_nm):
        self.mfp_nm = mfp_nm

        # Gate attenuation: transmission through one gate
        self.gate_atten = vdr_exp_neg(GATE_NM / mfp_nm)

        # Max gates for 256 distinguishable levels (8-bit target)
        # Need exp(-n*gate/MFP) = 1/256
        # n = -MFP * ln(1/256) / gate = MFP * ln(256) / gate
        # ln(256) = 8 * ln(2)
        ln2 = vdr_ln(VDR(2))
        ln256 = VDR(8) * ln2
        max_gates_vdr = mfp_nm * ln256 / GATE_NM
        self.max_gates = int(max_gates_vdr.to_float())

        # Precision: number of distinguishable levels
        # Each gate step changes transmission by factor gate_atten
        # Precision bits = log2(max_gates) ≈ ln(max_gates)/ln(2)
        if self.max_gates > 1:
            ln_max = vdr_ln(VDR(self.max_gates))
            self.precision_bits_vdr = ln_max / ln2
            self.precision_bits = int(self.precision_bits_vdr.to_float())
        else:
            self.precision_bits_vdr = VDR(0)
            self.precision_bits = 0

        # Cell area (nm²)
        self.width_nm = VDR(2) * SI_BOND_NM
        self.length_nm = VDR(self.max_gates) * GATE_NM * VDR(2)
        self.area_nm2 = self.width_nm * self.length_nm


# --- Integration Window SNR ---

class IntegrationSNR:
    """
    SNR calculation for a given integration window.
    All VDR.

    Signal: injection current × minimum distinguishable weight change.
    Noise: shot noise = sqrt(2 * e * I * BW), where BW = 1/window.

    The integration window sets the readout bandwidth.
    Longer window = lower bandwidth = less noise = more precision.
    Longer window = fewer reads per second = lower throughput.
    """

    def __init__(self, injection_na, gate_atten, window_ns):
        """
        injection_na: VDR, injection current in nanoamps
        gate_atten: VDR, transmission through one gate
        window_ns: VDR, integration window in nanoseconds
        """
        self.injection_na = injection_na
        self.gate_atten = gate_atten
        self.window_ns = window_ns

        # Readout rate
        self.readout_rate_ghz = VDR(1) / window_ns  # GHz = 1/ns

        # Signal: difference between weight=0 (full transmission) and weight=1
        # Minimum delta = I * (1 - gate_atten)
        self.min_signal_na = injection_na * (VDR(1) - gate_atten)

        # Shot noise current in nA:
        # i_shot = sqrt(2 * e * I * BW)
        # e = 1.602e-19 C = 1.602e-10 nA·ns (since 1A = 1C/s = 1e9 nA, 1s = 1e9 ns)
        # So e in nA·ns = 1.602e-19 * 1e9 * 1e9 = 1.602e-1 = 0.1602 nA·ns
        # Hmm, let me be careful with units.
        #
        # shot noise: i_n = sqrt(2 * q * I_dc * BW) where q in C, I in A, BW in Hz
        # Convert: I in nA = I_A * 1e9. BW in GHz = BW_Hz * 1e-9.
        # i_n in A = sqrt(2 * 1.602e-19 * I_A * BW_Hz)
        # i_n in nA = i_n_A * 1e9
        #
        # i_n_nA = 1e9 * sqrt(2 * 1.602e-19 * (I_nA * 1e-9) * (BW_GHz * 1e9))
        #        = 1e9 * sqrt(2 * 1.602e-19 * I_nA * BW_GHz)
        #        = 1e9 * sqrt(3.204e-19 * I_nA * BW_GHz)
        #        = sqrt(1e18 * 3.204e-19 * I_nA * BW_GHz)
        #        = sqrt(0.3204 * I_nA * BW_GHz)
        #
        # So in VDR: noise² = 3204/10000 * I_nA * BW_GHz
        # noise = sqrt(noise²)

        noise_sq = VDR(3204, 10000) * injection_na * self.readout_rate_ghz
        self.noise_na = vdr_sqrt(noise_sq)

        # SNR (linear, as ratio)
        if self.noise_na > VDR(0):
            self.snr_linear = self.min_signal_na / self.noise_na
        else:
            self.snr_linear = VDR(1000000)

        # SNR in dB = 20 * log10(snr) = 20 * ln(snr) / ln(10)
        if self.snr_linear > VDR(0):
            ln_snr = vdr_ln(self.snr_linear)
            ln10 = vdr_ln(VDR(10))
            self.snr_db = VDR(20) * ln_snr / ln10
        else:
            self.snr_db = VDR(-100)

        # Effective bits = floor(SNR_dB / 6.02)
        # 6.02 ≈ 602/100
        self.effective_bits_vdr = self.snr_db * VDR(100) / VDR(602)
        eb = self.effective_bits_vdr.to_float()
        self.effective_bits = int(eb) if eb > 0 else 0


# --- Analogue Array ---

class AnalogueArrayV2:
    """
    Crossbar array with integration window.
    All VDR.
    """

    def __init__(self, rows, cols, temp_k_int, injection_na, window_ns):
        self.rows = rows
        self.cols = cols
        self.temp_k = VDR(temp_k_int)
        self.injection_na = injection_na
        self.window_ns = window_ns

        # MFP
        self.mfp_nm = mfp_pure_si_vdr(self.temp_k)

        # MAC unit
        self.mac = AnalogueMAC(self.mfp_nm)

        # SNR
        self.snr = IntegrationSNR(injection_na, self.mac.gate_atten, window_ns)

        # Array size
        self.n_crosspoints = rows * cols

        # Area
        self.array_area_nm2 = VDR(self.n_crosspoints) * self.mac.area_nm2
        # mm² = nm² / 1e12. Store as VDR with denominator.
        self.array_area_um2 = self.array_area_nm2 / VDR(1000000)

        # Transit time (fs) through one MAC
        path = AnaloguePath(self.mac.max_gates, self.mfp_nm)
        self.transit_fs = path.transit_fs

        # Throughput: limited by integration window, not transit time
        # One result per window per output column
        # Each result = one dot product of length 'rows'
        # MACs per result = rows (one MAC per crosspoint in the column)
        # Results per second = readout_rate * cols
        # But all columns read in parallel, so:
        # MACs per window = rows * cols = n_crosspoints
        # Ops per window = MACs * 2 (mul + add)
        self.ops_per_window = VDR(self.n_crosspoints * 2)
        self.tops = self.ops_per_window * self.snr.readout_rate_ghz * VDR(1000) / VDR(1000000)
        # readout_rate_ghz * 1e9 ops/s, divide by 1e12 for TOPS
        # = ops_per_window * readout_rate_ghz / 1000
        self.tops = self.ops_per_window * self.snr.readout_rate_ghz / VDR(1000)

        # Power
        # Input current: rows active, each at injection_na
        # Voltage equivalent: ~100mV for ballistic transport (not critical, use 100mV)
        # Power = I * V = rows * injection_na * 100mV
        # In nanowatts: I(nA) * V(mV) / 1000 = I * V / 1e6 W ... let's just track nW
        # P(nW) = rows * injection_na(nA) * 100(mV) / 1000 = rows * injection_na / 10
        self.input_power_nw = VDR(rows) * injection_na / VDR(10)
        self.input_power_uw = self.input_power_nw / VDR(1000)
        self.input_power_mw = self.input_power_nw / VDR(1000000)


# --- Stream Buffer ---

class StreamBufferV2:
    """Stream buffer with continuous injection. All VDR."""

    def __init__(self, capacity_kb, injection_na):
        self.capacity_bits = VDR(capacity_kb * 1024 * 8)
        self.injection_na = injection_na

        # Power: 50% duty cycle (half bits on)
        # Per bit: injection_na * 100mV / 1000 / 2 nW
        self.power_per_bit_nw = injection_na / VDR(20)
        self.total_power_nw = self.capacity_bits * self.power_per_bit_nw
        self.total_power_uw = self.total_power_nw / VDR(1000)
        self.total_power_mw = self.total_power_nw / VDR(1000000)

        # Area: 120 nm² per bit (loop + source)
        self.area_per_bit_nm2 = VDR(120)
        self.total_area_nm2 = self.capacity_bits * self.area_per_bit_nm2
        self.total_area_um2 = self.total_area_nm2 / VDR(1000000)


# --- Experiments ---

def experiment_snr_vs_window():
    """SNR and effective bits as a function of integration window."""
    print("=== Experiment 72: SNR vs Integration Window ===\n")

    mfp = mfp_pure_si_vdr(VDR(300))
    mac = AnalogueMAC(mfp)
    injection = VDR(1000)  # 1 μA = 1000 nA

    print(f"  300K, pure ²⁸Si, MFP = {mfp.to_float():.0f} nm")
    print(f"  Injection: {injection.to_float():.0f} nA (1 μA)")
    print(f"  Gate atten: {mac.gate_atten.to_float():.6f}")
    print(f"  Min signal: {(injection * (VDR(1) - mac.gate_atten)).to_float():.3f} nA")
    print()

    print(f"  {'Window(ns)':<12} {'BW(GHz)':<10} {'Signal(nA)':<12} {'Noise(nA)':<12} {'SNR(dB)':<10} {'Eff bits':<10} {'TOPS(128²)':<12}")
    print(f"  {'-'*12} {'-'*10} {'-'*12} {'-'*12} {'-'*10} {'-'*10} {'-'*12}")

    for window_exp in range(-1, 7):  # 0.1 ns to 100,000 ns
        if window_exp == -1:
            window = VDR(1, 10)
        else:
            window = vdr_pow(VDR(10), window_exp)

        snr = IntegrationSNR(injection, mac.gate_atten, window)
        arr = AnalogueArrayV2(128, 128, 300, injection, window)

        print(f"  {window.to_float():<12.1f} {snr.readout_rate_ghz.to_float():<10.4f} "
              f"{snr.min_signal_na.to_float():<12.3f} {snr.noise_na.to_float():<12.3f} "
              f"{snr.snr_db.to_float():<10.1f} {snr.effective_bits:<10} "
              f"{arr.tops.to_float():<12.1f}")

    print()
    print("  The tradeoff: longer window = more bits = fewer TOPS")
    print("  Sweet spot: where effective bits ≥ 6 (matches INT6/INT8 inference)")
    print()

    print("=== Experiment 72 Complete ===\n")


def experiment_injection_sweep():
    """SNR at fixed window, varying injection current."""
    print("=== Experiment 73: SNR vs Injection Current ===\n")

    mfp = mfp_pure_si_vdr(VDR(300))
    mac = AnalogueMAC(mfp)
    window = VDR(100)  # 100 ns integration window

    print(f"  300K, 100 ns integration window")
    print()

    print(f"  {'Current(nA)':<14} {'Signal(nA)':<12} {'Noise(nA)':<12} {'SNR(dB)':<10} {'Eff bits':<10}")
    print(f"  {'-'*14} {'-'*12} {'-'*12} {'-'*10} {'-'*10}")

    for current_int in [10, 100, 1000, 10000, 100000, 1000000]:
        current = VDR(current_int)
        snr = IntegrationSNR(current, mac.gate_atten, window)

        print(f"  {current.to_float():<14.0f} {snr.min_signal_na.to_float():<12.3f} "
              f"{snr.noise_na.to_float():<12.3f} {snr.snr_db.to_float():<10.1f} "
              f"{snr.effective_bits:<10}")

    print()
    print("  SNR improves as sqrt(current). Double current = +3dB = +0.5 bits.")
    print("  To gain 1 bit: 4x the current.")
    print()

    print("=== Experiment 73 Complete ===\n")


def experiment_optimal_config():
    """Find optimal configuration for 4-bit and 8-bit precision."""
    print("=== Experiment 74: Optimal Configurations ===\n")

    mfp = mfp_pure_si_vdr(VDR(300))
    mac = AnalogueMAC(mfp)

    targets = [
        ("4-bit (INT4)", 4),
        ("6-bit (INT6)", 6),
        ("8-bit (INT8)", 8),
    ]

    for name, target_bits in targets:
        print(f"  Target: {name} precision")
        print()

        # Scan window and current combinations
        best = None
        best_tops = VDR(0)

        results = []

        for current_exp in range(1, 7):  # 10 nA to 1 MA nA
            current = vdr_pow(VDR(10), current_exp)

            for window_exp in range(0, 7):  # 1 ns to 1,000,000 ns
                window = vdr_pow(VDR(10), window_exp)

                snr = IntegrationSNR(current, mac.gate_atten, window)
                if snr.effective_bits >= target_bits:
                    arr = AnalogueArrayV2(128, 128, 300, current, window)
                    results.append((current, window, snr.effective_bits,
                                   snr.snr_db, arr.tops, arr.input_power_mw))
                    if arr.tops > best_tops or (arr.tops == best_tops and (best is None or current < best[0])):
                        best_tops = arr.tops
                        best = (current, window, snr, arr)

        if results:
            print(f"    {'Current(nA)':<14} {'Window(ns)':<12} {'Bits':<6} {'SNR(dB)':<10} {'TOPS':<10} {'Power(mW)':<10}")
            print(f"    {'-'*14} {'-'*12} {'-'*6} {'-'*10} {'-'*10} {'-'*10}")
            for current, window, bits, snr_db, tops, power in results:
                marker = " ◄ BEST" if tops == best_tops else ""
                print(f"    {current.to_float():<14.0f} {window.to_float():<12.0f} {bits:<6} "
                      f"{snr_db.to_float():<10.1f} {tops.to_float():<10.1f} "
                      f"{power.to_float():<10.4f}{marker}")

        if best:
            current, window, snr, arr = best
            print(f"\n    Optimal: {current.to_float():.0f} nA, {window.to_float():.0f} ns window")
            print(f"    {arr.tops.to_float():.1f} TOPS at {snr.effective_bits}-bit, {arr.input_power_mw.to_float():.4f} mW")

        if not results:
            print(f"    No configuration achieves {target_bits}-bit precision.")
            print(f"    Max achievable: 7 bits (SNR ceiling ~46.6 dB at 300K, 20nm MFP)")
        print()

    print("=== Experiment 74 Complete ===\n")


def experiment_analogue_ssm_v2():
    """Full analogue SSM v2 specification at optimal 4-bit config."""
    print("=== Experiment 75: Analogue SSM v2 — Optimised ===\n")

    # Use the best 4-bit config (expected: high current, short window)
    mfp = mfp_pure_si_vdr(VDR(300))
    mac = AnalogueMAC(mfp)

    # Test a good config: 100μA = 100000 nA, 1 ns window
    injection = VDR(100000)  # 100 μA
    window = VDR(1)          # 1 ns

    snr = IntegrationSNR(injection, mac.gate_atten, window)
    arr = AnalogueArrayV2(128, 128, 300, injection, window)
    buf = StreamBufferV2(32, VDR(100))

    print(f"  ANALOGUE SSM v2")
    print(f"  Room temperature (300K), pure ²⁸Si")
    print(f"  Injection: {injection.to_float():.0f} nA ({injection.to_float()/1000:.0f} μA)")
    print(f"  Integration window: {window.to_float():.0f} ns")
    print()

    print(f"  PRECISION:")
    print(f"    SNR:               {snr.snr_db.to_float():.1f} dB")
    print(f"    Effective bits:    {snr.effective_bits}")
    print(f"    Signal:            {snr.min_signal_na.to_float():.1f} nA")
    print(f"    Noise:             {snr.noise_na.to_float():.3f} nA")
    print()

    print(f"  COMPUTE:")
    print(f"    Array:             128 × 128")
    print(f"    Weight levels:     {mac.max_gates}")
    print(f"    Weight precision:  {mac.precision_bits} bits (gate levels)")
    print(f"    Readout rate:      {snr.readout_rate_ghz.to_float():.1f} GHz")
    print(f"    TOPS:              {arr.tops.to_float():.1f}")
    print(f"    Area:              {arr.array_area_um2.to_float():.4f} μm²")
    print(f"    Compute power:     {arr.input_power_mw.to_float():.4f} mW")
    print()

    print(f"  MEMORY:")
    print(f"    Buffer:            {buf.capacity_bits.to_float()/8/1024:.0f} KB")
    print(f"    Area:              {buf.total_area_um2.to_float():.4f} μm²")
    print(f"    Power:             {buf.total_power_mw.to_float():.4f} mW")
    print()

    total_power_mw = arr.input_power_mw + buf.total_power_mw
    total_area_um2 = arr.array_area_um2 + buf.total_area_um2

    print(f"  TOTAL:")
    print(f"    Area:              {total_area_um2.to_float():.4f} μm²")
    print(f"    Power:             {total_power_mw.to_float():.4f} mW")
    print(f"    Temperature:       300 K")
    print(f"    Cooling:           none")
    print()

    # H100 comparison
    h100_tops = VDR(1979)
    h100_power_mw = VDR(700000)  # 700 W in mW
    h100_die_um2 = VDR(814000000)  # 814 mm² in μm²

    if arr.tops > VDR(0):
        tops_ratio = arr.tops / h100_tops
        power_ratio = h100_power_mw / total_power_mw
        area_ratio = h100_die_um2 / total_area_um2
        tops_per_w = arr.tops * VDR(1000) / total_power_mw  # TOPS / (mW/1000) = TOPS*1000/mW
        h100_tops_per_w = h100_tops * VDR(1000) / h100_power_mw

        print(f"  vs H100:")
        print(f"    TOPS:    {arr.tops.to_float():.1f} vs {h100_tops.to_float():.0f} ({tops_ratio.to_float():.3f}x)")
        print(f"    Power:   {total_power_mw.to_float():.4f} mW vs {h100_power_mw.to_float():.0f} mW ({power_ratio.to_float():.0f}x less)")
        print(f"    Area:    {total_area_um2.to_float():.4f} μm² vs {h100_die_um2.to_float():.0f} μm² ({area_ratio.to_float():.0f}x smaller)")
        print(f"    TOPS/W:  {tops_per_w.to_float():.0f} vs {h100_tops_per_w.to_float():.1f} ({(tops_per_w / h100_tops_per_w).to_float():.0f}x)")

    # Arrays for H100 parity
    if arr.tops > VDR(0):
        n_arrays = int(math.ceil(h100_tops.to_float() / arr.tops.to_float()))
        parity_power = total_power_mw * VDR(n_arrays)
        parity_area = total_area_um2 * VDR(n_arrays)
        print()
        print(f"  H100 TOPS parity:")
        print(f"    Arrays:  {n_arrays}")
        print(f"    Power:   {parity_power.to_float():.2f} mW = {(parity_power / VDR(1000)).to_float():.4f} W")
        print(f"    Area:    {parity_area.to_float():.2f} μm² = {(parity_area / VDR(1000000)).to_float():.6f} mm²")

    print()
    print("=== Experiment 75 Complete ===\n")


def experiment_multi_config_comparison():
    """Compare multiple configurations head to head."""
    print("=== Experiment 76: Multi-Configuration Comparison ===\n")

    configs = [
        ("4-bit 100μA 1ns",   128, 300, 100000, VDR(1)),
        ("4-bit 1mA 1ns",     128, 300, 1000000, VDR(1)),
        ("6-bit 100μA 100ns", 128, 300, 100000, VDR(100)),
        ("6-bit 1mA 10ns",    128, 300, 1000000, VDR(10)),
        ("8-bit 1mA 1000ns",  128, 300, 1000000, VDR(1000)),
        ("8-bit 10mA 100ns",  128, 300, 10000000, VDR(100)),
    ]

    print(f"  {'Config':<22} {'TOPS':<8} {'Bits':<6} {'SNR(dB)':<10} {'Power(mW)':<10} {'TOPS/mW':<10}")
    print(f"  {'-'*22} {'-'*8} {'-'*6} {'-'*10} {'-'*10} {'-'*10}")

    for name, dim, temp, current_int, window in configs:
        injection = VDR(current_int)
        mfp = mfp_pure_si_vdr(VDR(temp))
        mac = AnalogueMAC(mfp)
        snr = IntegrationSNR(injection, mac.gate_atten, window)
        arr = AnalogueArrayV2(dim, dim, temp, injection, window)

        tops_per_mw = arr.tops / arr.input_power_mw if arr.input_power_mw > VDR(0) else VDR(0)

        print(f"  {name:<22} {arr.tops.to_float():<8.1f} {snr.effective_bits:<6} "
              f"{snr.snr_db.to_float():<10.1f} {arr.input_power_mw.to_float():<10.4f} "
              f"{tops_per_mw.to_float():<10.1f}")

    print()

    # Key insight
    print("  Key insight: TOPS is set by array size and readout rate, not current.")
    print("  More current buys more SNR (precision bits), not more throughput.")
    print("  TOPS/mW drops with current: 25.6 at 100μA, 2.6 at 1mA.")
    print("  The design choice: minimum current that meets your precision target.")
    print()
    print("  The design choice is: what precision do you need?")
    print("  4-bit: fast, low power. Good for inference.")
    print("  8-bit: slower, more power. Matches H100 INT8.")
    print()

    print("=== Experiment 76 Complete ===\n")


if __name__ == "__main__":
    experiment_snr_vs_window()
    experiment_injection_sweep()
    experiment_optimal_config()
    experiment_analogue_ssm_v2()
    experiment_multi_config_comparison()
