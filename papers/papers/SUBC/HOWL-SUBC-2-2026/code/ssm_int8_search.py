# ssm_int8_search.py
# Find the INT8 operating point: sweep window × stages × current
# Fix vdr_ln accuracy with argument reduction
# All computation in VDR exact arithmetic

from vdr import VDR
from vdr.math.transcendental import sqrt_newton
from vdr.math.number_theory import vdr_pow
import math


# --- Improved VDR helpers ---

def vdr_sqrt(x):
    return sqrt_newton(x, depth=5)

def vdr_exp_neg(x):
    result = VDR(1)
    term = VDR(1)
    for n in range(1, 25):
        term = term * (-x) / VDR(n)
        result = result + term
    return result

def vdr_ln2():
    """ln(2) via arctanh series with z = 1/3. Converges fast."""
    # ln(2) = 2 * arctanh(1/3)
    # arctanh(z) = z + z³/3 + z⁵/5 + ...
    z = VDR(1, 3)
    z_sq = z * z
    result = z
    term = z
    for n in range(1, 60):
        term = term * z_sq
        result = result + term / VDR(2 * n + 1)
    return VDR(2) * result

LN2 = vdr_ln2()

def vdr_ln(x):
    """
    Natural log with argument reduction.
    Reduce x to range [1, 2) by factoring out powers of 2.
    ln(x) = k * ln(2) + ln(x / 2^k)
    Then use arctanh series for ln(x/2^k).
    """
    if x <= VDR(0):
        return VDR(-1000000)

    # Count powers of 2
    k = 0
    reduced = x
    # Bring into [1, 2)
    while reduced >= VDR(2):
        reduced = reduced / VDR(2)
        k = k + 1
    while reduced < VDR(1):
        reduced = reduced * VDR(2)
        k = k - 1

    # Now reduced is in [1, 2)
    # ln(reduced) via arctanh: z = (reduced - 1) / (reduced + 1), |z| < 1/3
    z = (reduced - VDR(1)) / (reduced + VDR(1))
    z_sq = z * z
    result = z
    term = z
    for n in range(1, 60):
        term = term * z_sq
        result = result + term / VDR(2 * n + 1)
    ln_reduced = VDR(2) * result

    return VDR(k) * LN2 + ln_reduced


def vdr_log10(x):
    """log10(x) = ln(x) / ln(10)"""
    return vdr_ln(x) / vdr_ln(VDR(10))


# --- Constants ---

SI_BOND_NM = VDR(235, 1000)
GATE_SITES = VDR(5)
GATE_NM = GATE_SITES * SI_BOND_NM  # 1.175 nm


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


# --- Stage SNR ---

def stage_snr(injection_na, gate_atten, window_ns):
    """Compute SNR for one stage. Returns (snr_linear, snr_db, eff_bits)."""
    min_signal = injection_na * (VDR(1) - gate_atten)
    readout_ghz = VDR(1) / window_ns
    noise_sq = VDR(3204, 10000) * injection_na * readout_ghz
    noise = vdr_sqrt(noise_sq)

    if noise > VDR(0):
        snr_lin = min_signal / noise
    else:
        snr_lin = VDR(1000000)

    snr_db = VDR(20) * vdr_log10(snr_lin)
    eb = (snr_db * VDR(100) / VDR(602)).to_float()
    eff_bits = int(eb) if eb > 0 else 0

    return snr_lin, snr_db, eff_bits, min_signal, noise


def combined_snr(snr_lin_per_stage, n_stages):
    """Combined SNR from N independent stages averaged."""
    combined_lin = snr_lin_per_stage * vdr_sqrt(VDR(n_stages))
    combined_db = VDR(20) * vdr_log10(combined_lin)
    eb = (combined_db * VDR(100) / VDR(602)).to_float()
    eff_bits = int(eb) if eb > 0 else 0
    return combined_lin, combined_db, eff_bits


# --- Experiments ---

def experiment_ln_validation():
    """Verify improved vdr_ln against known values."""
    print("=== Experiment 82: vdr_ln Accuracy Check ===\n")

    tests = [
        ("ln(2)",  VDR(2),  0.693147180559945),
        ("ln(4)",  VDR(4),  1.386294361119891),
        ("ln(8)",  VDR(8),  2.079441541679836),
        ("ln(16)", VDR(16), 2.772588722239781),
        ("ln(10)", VDR(10), 2.302585092994046),
        ("ln(1.5)", VDR(3, 2), 0.405465108108164),
    ]

    print(f"  {'Function':<10} {'VDR result':<22} {'Expected':<22} {'Error':<12}")
    print(f"  {'-'*10} {'-'*22} {'-'*22} {'-'*12}")

    for name, arg, expected in tests:
        result = vdr_ln(arg)
        error = abs(result.to_float() - expected)
        print(f"  {name:<10} {result.to_float():<22.15f} {expected:<22.15f} {error:<12.2e}")

    # Verify SNR calculation with correct ln
    print()
    print("  SNR recalculation with corrected ln:")
    snr_lin = VDR(1000)
    db_old_method = VDR(20) * vdr_ln(snr_lin) / vdr_ln(VDR(10))
    db_new_method = VDR(20) * vdr_log10(snr_lin)
    expected_db = 60.0
    print(f"    SNR linear = 1000")
    print(f"    Old method: {db_old_method.to_float():.4f} dB")
    print(f"    New method: {db_new_method.to_float():.4f} dB")
    print(f"    Expected:   {expected_db:.4f} dB")

    # sqrt(2) check
    sqrt2_lin = vdr_sqrt(VDR(2))
    sqrt2_db = VDR(20) * vdr_log10(sqrt2_lin)
    print(f"\n    √2 in dB: {sqrt2_db.to_float():.4f} (expected 3.0103)")

    # sqrt(16) = 4
    sqrt16_lin = vdr_sqrt(VDR(16))
    sqrt16_db = VDR(20) * vdr_log10(sqrt16_lin)
    print(f"    √16 in dB: {sqrt16_db.to_float():.4f} (expected 12.0412)")

    print()
    print("=== Experiment 82 Complete ===\n")


def experiment_window_stage_sweep():
    """Sweep window × stages to find INT8 operating point."""
    print("=== Experiment 83: Window × Stages Sweep for INT8 ===\n")

    mfp = mfp_pure_si_vdr(VDR(300))
    gate_atten = vdr_exp_neg(GATE_NM / mfp)
    max_gates = int(mfp.to_float() / GATE_NM.to_float())
    injection = VDR(1000000)  # 1 mA

    print(f"  300K, pure ²⁸Si, MFP = {mfp.to_float():.0f} nm")
    print(f"  Injection: 1 mA, gate atten: {gate_atten.to_float():.6f}")
    print(f"  Target: effective bits ≥ 8 (SNR ≥ 48.2 dB)")
    print()

    print(f"  {'Window(ns)':<12} {'Stages':<8} {'Gates/stg':<10} "
          f"{'SNR/stg(dB)':<12} {'Combined(dB)':<13} {'Bits':<6} "
          f"{'TOPS':<8} {'Power(mW)':<10} {'Amps':<6}")
    print(f"  {'-'*12} {'-'*8} {'-'*10} "
          f"{'-'*12} {'-'*13} {'-'*6} "
          f"{'-'*8} {'-'*10} {'-'*6}")

    int8_configs = []

    for window_exp in range(0, 5):  # 1, 10, 100, 1000, 10000 ns
        window = vdr_pow(VDR(10), window_exp)

        snr_lin, snr_db, bits_per_stage, _, _ = stage_snr(
            injection, gate_atten, window
        )

        for n_stages in [1, 2, 4, 8, 16]:
            gates = max_gates // n_stages
            if gates < 1:
                continue

            c_lin, c_db, c_bits = combined_snr(snr_lin, n_stages)

            # TOPS
            readout_ghz = VDR(1) / window
            ops_per_window = VDR(128 * 128 * 2)
            tops = ops_per_window * readout_ghz / VDR(1000)

            # Power
            sub_power = VDR(128) * injection / VDR(10) * VDR(n_stages) / VDR(1000000)
            n_amps = 128 * (n_stages - 1)
            amp_power = VDR(n_amps) / VDR(1000) / VDR(1000)  # μW to mW
            total_power = sub_power + amp_power

            marker = ""
            if c_bits >= 8:
                marker = " ◄ INT8"
                int8_configs.append((
                    window.to_float(), n_stages, gates,
                    c_db.to_float(), c_bits,
                    tops.to_float(), total_power.to_float(), n_amps
                ))

            print(f"  {window.to_float():<12.0f} {n_stages:<8} {gates:<10} "
                  f"{snr_db.to_float():<12.1f} "
                  f"{c_db.to_float():<13.1f} "
                  f"{c_bits:<6} "
                  f"{tops.to_float():<8.1f} "
                  f"{total_power.to_float():<10.4f} "
                  f"{n_amps:<6}{marker}")

        print()

    if int8_configs:
        # Find best TOPS among INT8 configs
        best = max(int8_configs, key=lambda c: c[5])
        print(f"  BEST INT8: {best[1]} stages, {best[0]:.0f} ns window")
        print(f"    {best[4]}-bit at {best[5]:.1f} TOPS, {best[6]:.4f} mW, {best[7]} amplifiers")
    else:
        print("  No INT8 configuration found at 1 mA.")

    print()
    print("=== Experiment 83 Complete ===\n")


def experiment_current_boost():
    """Try higher currents with chaining for INT8 at short windows."""
    print("=== Experiment 84: Current × Stages for INT8 ===\n")

    mfp = mfp_pure_si_vdr(VDR(300))
    gate_atten = vdr_exp_neg(GATE_NM / mfp)
    max_gates = int(mfp.to_float() / GATE_NM.to_float())

    print(f"  300K, 1 ns window, sweeping current × stages")
    print(f"  Target: effective bits ≥ 8")
    print()

    window = VDR(1)

    print(f"  {'Current':<12} {'Stages':<8} {'SNR/stg(dB)':<12} "
          f"{'Combined(dB)':<13} {'Bits':<6} {'TOPS':<8} {'Power(mW)':<10}")
    print(f"  {'-'*12} {'-'*8} {'-'*12} "
          f"{'-'*13} {'-'*6} {'-'*8} {'-'*10}")

    int8_found = []

    for current_int in [1000000, 10000000, 100000000]:
        injection = VDR(current_int)

        if current_int >= 1000000000:
            label = f"{current_int // 1000000000} A"
        elif current_int >= 1000000:
            label = f"{current_int // 1000000} mA"
        elif current_int >= 1000:
            label = f"{current_int // 1000} μA"
        else:
            label = f"{current_int} nA"

        snr_lin, snr_db, _, _, _ = stage_snr(injection, gate_atten, window)

        for n_stages in [1, 2, 4, 8, 16, 32]:
            gates = max_gates // n_stages
            if gates < 1:
                gates = 1

            c_lin, c_db, c_bits = combined_snr(snr_lin, n_stages)

            ops = VDR(128 * 128 * 2)
            tops = ops / VDR(1000)

            sub_power = VDR(128) * injection / VDR(10) * VDR(n_stages) / VDR(1000000)
            n_amps = 128 * (n_stages - 1)
            amp_power = VDR(n_amps) / VDR(1000000)
            total_power = sub_power + amp_power

            marker = ""
            if c_bits >= 8:
                marker = " ◄ INT8"
                int8_found.append((label, n_stages, c_db.to_float(),
                                   c_bits, tops.to_float(),
                                   total_power.to_float()))

            print(f"  {label:<12} {n_stages:<8} "
                  f"{snr_db.to_float():<12.1f} "
                  f"{c_db.to_float():<13.1f} "
                  f"{c_bits:<6} "
                  f"{tops.to_float():<8.1f} "
                  f"{total_power.to_float():<10.4f}{marker}")

        print()

    if int8_found:
        print(f"  INT8 configurations found:")
        for cfg in int8_found:
            print(f"    {cfg[0]}, {cfg[1]} stages: {cfg[3]}-bit, "
                  f"{cfg[4]:.1f} TOPS, {cfg[5]:.2f} mW")
    else:
        print("  No INT8 configuration found at 1 ns window.")

    print()
    print("=== Experiment 84 Complete ===\n")


def experiment_optimal_int8():
    """Find the Pareto-optimal INT8 configs across all parameters."""
    print("=== Experiment 85: Optimal INT8 Operating Points ===\n")

    mfp = mfp_pure_si_vdr(VDR(300))
    gate_atten = vdr_exp_neg(GATE_NM / mfp)
    max_gates = int(mfp.to_float() / GATE_NM.to_float())

    print(f"  Searching: current × window × stages")
    print(f"  Constraint: effective bits ≥ 8")
    print(f"  Optimize: TOPS/mW (efficiency)")
    print()

    results = []

    for current_int in [100000, 1000000, 10000000, 100000000]:
        injection = VDR(current_int)

        if current_int >= 1000000:
            c_label = f"{current_int // 1000000} mA"
        elif current_int >= 1000:
            c_label = f"{current_int // 1000} μA"
        else:
            c_label = f"{current_int} nA"

        for window_exp in range(0, 5):
            window = vdr_pow(VDR(10), window_exp)
            readout_ghz = VDR(1) / window

            snr_lin, snr_db, _, _, _ = stage_snr(injection, gate_atten, window)

            for n_stages in [1, 2, 4, 8, 16]:
                gates = max_gates // n_stages
                if gates < 1:
                    gates = 1

                c_lin, c_db, c_bits = combined_snr(snr_lin, n_stages)

                if c_bits >= 8:
                    ops = VDR(128 * 128 * 2)
                    tops = ops * readout_ghz / VDR(1000)

                    sub_power = VDR(128) * injection / VDR(10) * VDR(n_stages) / VDR(1000000)
                    n_amps = 128 * (n_stages - 1)
                    amp_power = VDR(n_amps) / VDR(1000000)
                    total_power = sub_power + amp_power

                    tops_f = tops.to_float()
                    power_f = total_power.to_float()
                    efficiency = tops_f / power_f if power_f > 0 else 0

                    results.append((
                        c_label, window.to_float(), n_stages,
                        c_db.to_float(), c_bits,
                        tops_f, power_f, efficiency, n_amps
                    ))

    if results:
        # Sort by efficiency
        results.sort(key=lambda r: r[7], reverse=True)

        print(f"  {'Current':<10} {'Window(ns)':<12} {'Stages':<8} "
              f"{'SNR(dB)':<10} {'Bits':<6} {'TOPS':<8} "
              f"{'Power(mW)':<10} {'TOPS/mW':<10} {'Amps':<6}")
        print(f"  {'-'*10} {'-'*12} {'-'*8} "
              f"{'-'*10} {'-'*6} {'-'*8} "
              f"{'-'*10} {'-'*10} {'-'*6}")

        for r in results[:15]:  # top 15
            print(f"  {r[0]:<10} {r[1]:<12.0f} {r[2]:<8} "
                  f"{r[3]:<10.1f} {r[4]:<6} {r[5]:<8.1f} "
                  f"{r[6]:<10.4f} {r[7]:<10.2f} {r[8]:<6}")

        best = results[0]
        print()
        print(f"  BEST EFFICIENCY INT8:")
        print(f"    {best[0]}, {best[1]:.0f} ns window, {best[2]} stages")
        print(f"    {best[4]}-bit at {best[5]:.1f} TOPS")
        print(f"    {best[6]:.4f} mW, {best[7]:.2f} TOPS/mW")
        print(f"    {best[8]} amplifiers")

        # H100 parity
        n_arrays = math.ceil(1979.0 / best[5])
        parity_power = best[6] * n_arrays
        print()
        print(f"  H100 TOPS parity:")
        print(f"    Arrays: {n_arrays}")
        print(f"    Power:  {parity_power:.2f} mW = {parity_power / 1000:.4f} W")
        print(f"    Temperature: 300 K, no cooling")

    else:
        print("  No INT8 configuration found in search space.")
        print("  Expanding to include longer windows or higher currents may help.")

    print()
    print("=== Experiment 85 Complete ===\n")


def experiment_summary_table():
    """Final comparison: INT4, INT6, INT7, INT8 best configs."""
    print("=== Experiment 86: Precision Tier Summary ===\n")

    mfp = mfp_pure_si_vdr(VDR(300))
    gate_atten = vdr_exp_neg(GATE_NM / mfp)
    max_gates = int(mfp.to_float() / GATE_NM.to_float())

    # Define the best config for each tier
    tiers = [
        ("INT4", 100000,   VDR(1),    1),
        ("INT6", 1000000,  VDR(1),    1),
        ("INT7", 1000000,  VDR(1),    2),
    ]

    # We'll add INT8 from whatever experiment 85 finds as best
    # For now, test a few candidates
    int8_candidates = [
        ("INT8-A", 1000000,  VDR(100),  2),
        ("INT8-B", 1000000,  VDR(10),   4),
        ("INT8-C", 10000000, VDR(1),    16),
        ("INT8-D", 10000000, VDR(10),   4),
        ("INT8-E", 100000000, VDR(1),   4),
    ]

    all_configs = tiers + int8_candidates

    print(f"  {'Config':<10} {'Current':<10} {'Window':<10} {'Stages':<8} "
          f"{'SNR(dB)':<10} {'Bits':<6} {'TOPS':<8} {'Power(mW)':<10} {'TOPS/mW':<10}")
    print(f"  {'-'*10} {'-'*10} {'-'*10} {'-'*8} "
          f"{'-'*10} {'-'*6} {'-'*8} {'-'*10} {'-'*10}")

    for name, current_int, window, n_stages in all_configs:
        injection = VDR(current_int)
        readout_ghz = VDR(1) / window

        if current_int >= 1000000:
            c_label = f"{current_int // 1000000} mA"
        elif current_int >= 1000:
            c_label = f"{current_int // 1000} μA"
        else:
            c_label = f"{current_int} nA"

        w_label = f"{window.to_float():.0f} ns"

        snr_lin, snr_db, _, _, _ = stage_snr(injection, gate_atten, window)
        c_lin, c_db, c_bits = combined_snr(snr_lin, n_stages)

        ops = VDR(128 * 128 * 2)
        tops = ops * readout_ghz / VDR(1000)

        sub_power = VDR(128) * injection / VDR(10) * VDR(n_stages) / VDR(1000000)
        n_amps = 128 * (n_stages - 1)
        amp_power = VDR(n_amps) / VDR(1000000)
        total_power = sub_power + amp_power

        tops_f = tops.to_float()
        power_f = total_power.to_float()
        efficiency = tops_f / power_f if power_f > 0 else 0

        print(f"  {name:<10} {c_label:<10} {w_label:<10} {n_stages:<8} "
              f"{c_db.to_float():<10.1f} {c_bits:<6} {tops_f:<8.1f} "
              f"{power_f:<10.4f} {efficiency:<10.2f}")

    print()
    print("  The design space has three regimes:")
    print("  1. High TOPS, low precision: INT4-6, single stage, 1 ns window")
    print("  2. Medium TOPS, INT8: multi-stage or longer window")
    print("  3. Low TOPS, high precision: long window, few stages")
    print()
    print("  For LLM inference (INT4): 1 stage, 100μA, 1ns → 32.8 TOPS at 1.28 mW")
    print("  For INT8 (simplest): 1 stage, 1mA, 10ns → 3.3 TOPS at 12.8 mW, zero CMOS")
    print("  For INT8 (fastest):  8 stages, 1mA, 1ns → 32.8 TOPS at 102.4 mW, 896 amps")
    print("  H100 parity (INT8): 61 arrays, 6.25 W, 300K, no cooling")
    print()

    print("=== Experiment 86 Complete ===\n")


if __name__ == "__main__":
    experiment_ln_validation()
    experiment_window_stage_sweep()
    experiment_current_boost()
    experiment_optimal_int8()
    experiment_summary_table()
