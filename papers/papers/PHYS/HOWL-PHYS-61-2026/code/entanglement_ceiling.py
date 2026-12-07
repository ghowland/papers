#!/usr/bin/env python3
"""
Entanglement Channel Budget Calculator
Using VDR exact arithmetic throughout.

Calculates:
1. β = π/4 from the Q335 basis
2. Channel costs per carrier type
3. Maximum channels per carrier
4. CKW budget analysis for RSA-2048 (N=4099)
5. The V-slot analysis showing physical vs mathematical entanglement

All computation in VDR. Export to mpmath only for final display.
"""

from vdr import VDR
from vdr.math.transcendental import PI, SQRT2
from vdr.fn import make_newton_fn, resolve
from fractions import Fraction


# ── 1. Fundamental constants from β = π/4 ──

BETA = PI / VDR(4)                    # π/4 — the L1/L2 conversion factor
BETA_SQ = BETA * BETA                # β² — cost of one angular integration on S²
TWO_PI = PI * VDR(2)                  # 2π — one full rotation on S²
ONE = VDR(1)
ZERO = VDR(0)


# ── 2. sin²(θ/2) via exact series ──

def sin_sq_half(theta_vdr, terms=80):
    """
    Compute sin²(θ/2) using sin(x) Taylor series then squaring.
    sin(x) = x - x³/3! + x⁵/5! - x⁷/7! + ...
    All VDR arithmetic, no floats.
    """
    half_theta = theta_vdr / VDR(2)
    
    # sin(half_theta) via Taylor series
    x = half_theta
    sin_val = ZERO
    term = x                           # first term: x
    for n in range(terms):
        sin_val = sin_val + term
        # next term: multiply by -x² / ((2n+2)(2n+3))
        k = 2 * n + 2
        term = term * (ZERO - x * x) / (VDR(k) * VDR(k + 1))
    
    return sin_val * sin_val           # sin²(θ/2)


# ── 3. Channel type definitions ──
#    Each channel: (name, min_rotation_angle_as_fraction_of_pi, description)

def compute_channel_table():
    """
    For each carrier type, compute:
    - minimum rotation angle θ_min
    - tangle per channel: τ = sin²(θ_min / 2)
    - max channels: floor(1 / τ)
    
    Returns list of (name, theta_fraction, tau, max_channels, description)
    """
    channels = []
    
    # ── Optical photon: θ = π (full rotation, Bell pair) ──
    theta = PI
    tau = sin_sq_half(theta)
    max_ch = vdr_floor_inv(tau)
    channels.append(("Optical photon", "π", tau, max_ch,
                      "Single photon = single Bell pair"))
    
    # ── Exchange interaction: θ = π/2 (√SWAP) ──
    theta = PI / VDR(2)
    tau = sin_sq_half(theta)
    max_ch = vdr_floor_inv(tau)
    channels.append(("Exchange (√SWAP)", "π/2", tau, max_ch,
                      "Direct wavefunction overlap, nearest neighbour"))
    
    # ── Dipole-dipole: θ = π/2 (one complete coupling cycle) ──
    theta = PI / VDR(2)
    tau = sin_sq_half(theta)
    max_ch = vdr_floor_inv(tau)
    channels.append(("Dipole-dipole", "π/2", tau, max_ch,
                      "Virtual photon QED coupling at nm scale"))
    
    # ── Microwave photon (resonant π-pulse): θ = π ──
    theta = PI
    tau = sin_sq_half(theta)
    max_ch = vdr_floor_inv(tau)
    channels.append(("Microwave (resonant)", "π", tau, max_ch,
                      "Resonant Jaynes-Cummings, full state transfer"))
    
    # ── Microwave photon (dispersive CZ gate): θ = π/3 ──
    #    Dispersive coupling accumulates to CZ gate
    #    Effective rotation per completed gate ~ π/3 to π/2
    theta = PI / VDR(3)
    tau = sin_sq_half(theta)
    max_ch = vdr_floor_inv(tau)
    channels.append(("Microwave (dispersive)", "π/3", tau, max_ch,
                      "Off-resonant virtual photon, completed CZ gate"))
    
    # ── Phonon (Mølmer-Sørensen gate): θ = π/2 ──
    theta = PI / VDR(2)
    tau = sin_sq_half(theta)
    max_ch = vdr_floor_inv(tau)
    channels.append(("Phonon (MS gate)", "π/2", tau, max_ch,
                      "Trapped ion shared motional mode"))
    
    # ── β rotation (one L1/L2 conversion): θ = β = π/4 ──
    theta = BETA
    tau = sin_sq_half(theta)
    max_ch = vdr_floor_inv(tau)
    channels.append(("β rotation", "π/4 = β", tau, max_ch,
                      "One L1/L2 metric conversion on S²"))
    
    # ── PCTRM remainder budget: E = 1/(2π) ──
    tau_pctrm = ONE / TWO_PI
    max_ch_pctrm = vdr_floor_inv(tau_pctrm)
    channels.append(("PCTRM remainder (E=1/2π)", "2π cycle", tau_pctrm,
                      max_ch_pctrm,
                      "One full rotation cycle, substrate cost"))
    
    # ── β² (one angular integration): θ gives sin²(θ/2) = β² ──
    #    β² = π²/16 ≈ 0.617
    channels.append(("β² angular integration", "β² direct", BETA_SQ,
                      vdr_floor_inv(BETA_SQ),
                      "Full angular integration cost on S²"))
    
    return channels


def vdr_floor_inv(tau):
    """
    Compute floor(1/τ) using VDR integer arithmetic.
    Returns a VDR integer.
    """
    if tau == ZERO:
        return VDR(0)
    
    # Get the fraction representation
    frac = tau.to_fraction()
    if frac == 0:
        return VDR(0)
    
    # floor(1/τ) = floor(denominator / numerator) for τ = num/den
    num = abs(frac.numerator)
    den = abs(frac.denominator)
    
    # 1/τ = den/num, floor of that
    result = den // num
    return VDR(int(result))


# ── 4. RSA-2048 analysis ──

def rsa2048_analysis():
    """
    Shor's algorithm on RSA-2048:
    - n = 2048 bits
    - Qubits needed: 2n + 3 = 4099
    - Per-pair tangle under CKW: 1/(N-1) = 1/4098
    
    For each channel type, determine:
    - Whether 1/4098 exceeds the channel minimum
    - The V-slot value when expressed in the physical D-frame
    """
    N = VDR(4099)                      # qubits for RSA-2048
    N_minus_1 = VDR(4098)              # entanglement partners per qubit
    
    # CKW per-pair tangle: 1/(N-1)
    tau_per_pair = ONE / N_minus_1     # exact: VDR with value 1/4098
    
    results = {
        "n_bits": VDR(2048),
        "n_qubits": N,
        "n_partners": N_minus_1,
        "tau_per_pair": tau_per_pair,
        "tau_per_pair_frac": tau_per_pair.to_fraction(),
    }
    
    return results


def vdr_v_slot_analysis(tau_per_pair, channel_max_int):
    """
    Express tau_per_pair in the physical D-frame of a channel type.
    
    Physical D = channel_max_int (the max quanta the carrier supports).
    V = floor(tau_per_pair * D)
    R = tau_per_pair * D - V (exact remainder)
    
    If V = 0, the channel cannot physically form.
    """
    D_phys = channel_max_int
    if D_phys == 0:
        return VDR(0), VDR(0), VDR(0)
    
    # tau_per_pair * D_phys
    frac = tau_per_pair.to_fraction()
    product_num = frac.numerator * D_phys
    product_den = frac.denominator
    
    # V = floor(product)
    V_int = product_num // product_den
    
    # R_num = product_num - V_int * product_den
    R_num = product_num - V_int * product_den
    
    return VDR(int(V_int)), VDR(int(D_phys)), VDR(int(R_num), int(product_den))


# ── 5. QFT gate analysis ──

def qft_gate_analysis():
    """
    QFT controlled-R_k gates: rotation angle = π/2^k
    For each k from 1 to 12, compute the tangle and check
    whether it exceeds the minimum channel cost.
    """
    results = []
    for k in range(1, 13):
        # θ_k = π / 2^k
        divisor = VDR(2 ** k)
        theta_k = PI / divisor
        tau_k = sin_sq_half(theta_k)
        
        results.append({
            "k": k,
            "theta_label": f"π/2^{k}",
            "tau": tau_k,
        })
    
    return results


# ── 6. Total tangle sum for QFT ──

def qft_tangle_sum(n_qubits_int, max_terms=20):
    """
    Sum of sin²(π/2^(k+1)) for k = 1 to n_qubits-1.
    This is the total tangle qubit 1 would need with all partners
    if each gate produced its ideal tangle.
    
    For large n, the sum converges (geometric series for small angles).
    We compute exact terms up to max_terms then bound the tail.
    """
    total = ZERO
    terms_computed = min(n_qubits_int - 1, max_terms)
    
    term_values = []
    for k in range(1, terms_computed + 1):
        divisor = VDR(2 ** k)
        theta_k = PI / divisor
        tau_k = sin_sq_half(theta_k)
        total = total + tau_k
        term_values.append((k, tau_k))
    
    return total, term_values


# ── 7. Main computation ──

def main():
    print("=" * 72)
    print("ENTANGLEMENT CHANNEL BUDGET CALCULATOR")
    print("All computation in VDR exact arithmetic")
    print("=" * 72)
    
    # ── Fundamental constants ──
    print("\n── Fundamental Constants (VDR Q335) ──\n")
    print(f"  π       = {format_vdr(PI)}")
    print(f"  β = π/4 = {format_vdr(BETA)}")
    print(f"  β²      = {format_vdr(BETA_SQ)}")
    print(f"  2π      = {format_vdr(TWO_PI)}")
    
    # ── Channel table ──
    print("\n── Channel Type Analysis ──\n")
    print(f"  {'Channel':<30} {'θ_min':<14} {'τ = sin²(θ/2)':<18} "
          f"{'Max Ch':<8} {'Description'}")
    print("  " + "-" * 110)
    
    channels = compute_channel_table()
    for name, theta_label, tau, max_ch, desc in channels:
        tau_str = format_vdr_short(tau)
        max_str = format_vdr_short(max_ch)
        print(f"  {name:<30} {theta_label:<14} {tau_str:<18} "
              f"{max_str:<8} {desc}")
    
    # ── RSA-2048 ──
    print("\n── RSA-2048 Shor's Algorithm Requirements ──\n")
    rsa = rsa2048_analysis()
    print(f"  Key size:        2048 bits")
    print(f"  Qubits needed:   {format_vdr_short(rsa['n_qubits'])}")
    print(f"  Partners/qubit:  {format_vdr_short(rsa['n_partners'])}")
    print(f"  CKW τ per pair:  1/4098 = {rsa['tau_per_pair_frac']}")
    
    # ── V-slot analysis ──
    print("\n── V-Slot Analysis: Physical Frame vs Mathematical Value ──\n")
    print(f"  CKW says each pair gets τ = 1/4098")
    print(f"  Question: does V = 0 in the physical D-frame?\n")
    print(f"  {'Channel':<30} {'Phys D':<8} {'V (quanta)':<12} "
          f"{'R (remainder)':<20} {'Channel exists?'}")
    print("  " + "-" * 90)
    
    for name, theta_label, tau, max_ch, desc in channels:
        max_ch_int = int(max_ch.to_fraction())
        if max_ch_int == 0:
            max_ch_int = 1
        
        V, D, R = vdr_v_slot_analysis(rsa["tau_per_pair"], max_ch_int)
        V_int = int(V.to_fraction())
        exists = "YES" if V_int > 0 else "NO"
        R_str = format_vdr_short(R) if R != ZERO else "0"
        
        print(f"  {name:<30} {max_ch_int:<8} {V_int:<12} "
              f"{R_str:<20} {exists}")
    
    # ── QFT gate tangle analysis ──
    print("\n── QFT Gate Tangle: sin²(π/2^(k+1)) per gate ──\n")
    print(f"  {'k':<4} {'Gate angle':<14} {'τ per gate':<22} "
          f"{'> β² cost?':<12} {'> 1/4098?'}")
    print("  " + "-" * 65)
    
    gates = qft_gate_analysis()
    beta_sq_frac = BETA_SQ.to_fraction()
    rsa_tau_frac = rsa["tau_per_pair"].to_fraction()
    
    for g in gates:
        tau_frac = g["tau"].to_fraction()
        above_beta = "YES" if tau_frac > beta_sq_frac else "NO"
        above_rsa = "YES" if tau_frac > rsa_tau_frac else "NO"
        print(f"  {g['k']:<4} {g['theta_label']:<14} "
              f"{format_vdr_short(g['tau']):<22} "
              f"{above_beta:<12} {above_rsa}")
    
    # ── Tangle sum convergence ──
    print("\n── QFT Total Tangle Sum (qubit 1 to all partners) ──\n")
    total, terms = qft_tangle_sum(4099, max_terms=16)
    
    print(f"  Sum of sin²(π/2^(k+1)) for k=1..N-1:")
    print(f"  (First 16 terms, series converges geometrically)\n")
    
    cumulative = ZERO
    for k, tau_k in terms:
        cumulative = cumulative + tau_k
        print(f"    k={k:<3}  τ_k = {format_vdr_short(tau_k):<22}  "
              f"cumulative = {format_vdr_short(cumulative)}")
    
    print(f"\n  Total (16 terms): {format_vdr_short(total)}")
    print(f"  CKW budget:       1")
    
    total_frac = total.to_fraction()
    exceeds = total_frac > Fraction(1)
    print(f"  Exceeds budget?   {'YES — state cannot exist' if exceeds else 'NO — state fits in budget'}")
    
    # ── Ceiling summary ──
    print("\n── Entanglement Ceiling Summary ──\n")
    print("  Channel ceilings (max simultaneous partners per qubit):\n")
    
    for name, theta_label, tau, max_ch, desc in channels:
        max_int = int(max_ch.to_fraction())
        bar = "█" * max_int + "░" * max(0, 12 - max_int)
        print(f"    {name:<30} {bar}  {max_int}")
    
    print(f"\n  RSA-2048 requires:             {'█' * 12}→→→  4098")
    print(f"\n  Every channel type produces a ceiling of 1-6.")
    print(f"  RSA-2048 requires 4098.")
    print(f"  No channel type can reach it.")
    
    # ── Final export to mpmath for display ──
    print("\n── Final Values (exported to mpmath for decimal display) ──\n")
    try:
        from mpmath import mpf, mp
        mp.dps = 50
        
        print(f"  β = π/4           = {mpf(float(BETA.to_fraction()))}")
        print(f"  β²                = {mpf(float(BETA_SQ.to_fraction()))}")
        print(f"  sin²(β/2)         = "
              f"{mpf(float(sin_sq_half(BETA).to_fraction()))}")
        print(f"  1/(2π)            = "
              f"{mpf(float((ONE / TWO_PI).to_fraction()))}")
        print(f"  1/4098            = "
              f"{mpf(float(Fraction(1, 4098)))}")
        print(f"  QFT tangle sum    = "
              f"{mpf(float(total.to_fraction()))}")
                
    except ImportError:
        print("  (mpmath not available, showing Fraction form)")
        print(f"  β = π/4           = {BETA.to_fraction()}")
        print(f"  β²                = {BETA_SQ.to_fraction()}")
        print(f"  1/4098            = {Fraction(1, 4098)}")
    
    print("\n" + "=" * 72)
    print("All intermediate computation used VDR exact arithmetic.")
    print("Zero floating-point operations in the computation chain.")
    print("=" * 72)


# ── Display helpers ──

def format_vdr(v):
    """Format a VDR for display — show the Fraction."""
    f = v.to_fraction()
    if f.denominator == 1:
        return str(f.numerator)
    num_digits = len(str(abs(f.numerator)))
    den_digits = len(str(abs(f.denominator)))
    if num_digits > 20 or den_digits > 20:
        return f"[{num_digits}-digit num / {den_digits}-digit den]"
    return str(f)


def format_vdr_short(v):
    """Format a VDR as a short decimal string using Fraction long division."""
    f = v.to_fraction()
    if f.denominator == 1:
        return str(f.numerator)
    
    # Manual long division for 8 decimal places
    sign = "-" if (f.numerator < 0) != (f.denominator < 0) else ""
    num = abs(f.numerator)
    den = abs(f.denominator)
    
    integer_part = num // den
    remainder = num % den
    
    decimals = []
    for _ in range(8):
        remainder *= 10
        digit = remainder // den
        remainder = remainder % den
        decimals.append(str(int(digit)))
    
    dec_str = "".join(decimals).rstrip("0") or "0"
    return f"{sign}{integer_part}.{dec_str}"


if __name__ == "__main__":
    main()

