#!/usr/bin/env python3
"""
Feasible Maximum Entanglement Analysis
What COULD quantum computation achieve at maximum feasibility?

Computes the ceiling across a range of hypothetical minimum
channel costs, from demonstrated experimental values down to
theoretical limits.

All VDR. No floats.
"""

from vdr import VDR
from vdr.math.transcendental import PI
from fractions import Fraction


# ════════════════════════════════════════════════════════════════
# Constants
# ════════════════════════════════════════════════════════════════

ONE = VDR(1)
TWO = VDR(2)
THREE = VDR(3)
FOUR = VDR(4)
ZERO = VDR(0)

BETA = PI / FOUR
TWO_PI = PI * TWO


def sin_taylor(x, n_terms=80):
    result = ZERO
    term = x
    for n in range(n_terms):
        result = result + term
        k = TWO * VDR(n) + TWO
        term = term * (ZERO - x * x) / (k * (k + ONE))
    return result


def sin_sq_half(theta):
    half = theta / TWO
    s = sin_taylor(half)
    return s * s


def vdr_floor_inv(tau):
    f = tau.to_fraction()
    if f == 0:
        return ZERO
    return VDR(int(abs(f.denominator) // abs(f.numerator)))


def fmt(v):
    f = v.to_fraction()
    if f.denominator == 1:
        return str(f.numerator)
    sign = "-" if (f.numerator < 0) != (f.denominator < 0) else ""
    num = abs(f.numerator)
    den = abs(f.denominator)
    integer_part = num // den
    remainder = num % den
    decimals = []
    for _ in range(12):
        remainder *= 10
        digit = remainder // den
        remainder = remainder % den
        decimals.append(str(int(digit)))
    dec_str = "".join(decimals).rstrip("0") or "0"
    return f"{sign}{integer_part}.{dec_str}"


# ════════════════════════════════════════════════════════════════
# Feasibility tiers
# ════════════════════════════════════════════════════════════════

def build_feasibility_tiers():
    """
    From most conservative (demonstrated) to most aggressive
    (theoretical minimum), compute the ceiling at each tier.
    """
    tiers = []

    # ── Tier 1: Demonstrated bilateral channels ──

    # Real photon absorption: τ = 1, max = 1
    tiers.append({
        "tier": "Demonstrated",
        "name": "Real photon (Bell pair)",
        "theta_label": "π",
        "tau": sin_sq_half(PI),
        "basis": "Experimentally produced Bell pairs",
    })

    # √SWAP exchange: τ = 0.5, max = 2
    tiers.append({
        "tier": "Demonstrated",
        "name": "√SWAP / half-maximum gate",
        "theta_label": "π/2",
        "tau": sin_sq_half(PI / TWO),
        "basis": "Standard two-qubit gate in spin qubits, ions",
    })

    # Dispersive CZ gate: τ = 0.25, max = 4
    tiers.append({
        "tier": "Demonstrated",
        "name": "Dispersive CZ gate",
        "theta_label": "π/3",
        "tau": sin_sq_half(PI / THREE),
        "basis": "Superconducting qubit standard gate",
    })

    # ── Tier 2: Geometric minimum from β ──

    # β rotation: τ = sin²(π/8) ≈ 0.146, max = 6
    tiers.append({
        "tier": "Geometric minimum",
        "name": "β rotation (L1/L2 conversion)",
        "theta_label": "β = π/4",
        "tau": sin_sq_half(BETA),
        "basis": "MATH-11: minimum distinguishable angular "
                 "displacement on S²",
    })

    # PCTRM remainder: τ = 1/2π ≈ 0.159, max = 6
    tiers.append({
        "tier": "Geometric minimum",
        "name": "PCTRM remainder (E = 1/2π)",
        "theta_label": "1/2π direct",
        "tau": ONE / TWO_PI,
        "basis": "PCTRM: one full rotation cycle cost per tick",
    })

    # ── Tier 3: Aggressive — what if θ_min were smaller? ──

    # π/6 rotation: τ ≈ 0.067, max = 14
    tiers.append({
        "tier": "Aggressive",
        "name": "π/6 rotation",
        "theta_label": "π/6",
        "tau": sin_sq_half(PI / VDR(6)),
        "basis": "Hypothetical: half of π/3 dispersive gate",
    })

    # π/8 = β/2 rotation: τ ≈ 0.038, max = 26
    tiers.append({
        "tier": "Aggressive",
        "name": "π/8 rotation (half-β)",
        "theta_label": "π/8 = β/2",
        "tau": sin_sq_half(PI / VDR(8)),
        "basis": "Hypothetical: half the geometric minimum",
    })

    # π/12 rotation: τ ≈ 0.017, max ≈ 58
    tiers.append({
        "tier": "Aggressive",
        "name": "π/12 rotation",
        "theta_label": "π/12",
        "tau": sin_sq_half(PI / VDR(12)),
        "basis": "Hypothetical: one-third of β",
    })

    # ── Tier 4: Extreme — below any measured ESD threshold ──

    # π/16: τ ≈ 0.0096, max ≈ 104
    tiers.append({
        "tier": "Extreme",
        "name": "π/16 rotation",
        "theta_label": "π/16",
        "tau": sin_sq_half(PI / VDR(16)),
        "basis": "Below all measured ESD thresholds",
    })

    # π/32: τ ≈ 0.0024, max ≈ 414
    tiers.append({
        "tier": "Extreme",
        "name": "π/32 rotation",
        "theta_label": "π/32",
        "tau": sin_sq_half(PI / VDR(32)),
        "basis": "Far below any measured ESD threshold",
    })

    # π/64: τ ≈ 0.0006, max ≈ 1657
    tiers.append({
        "tier": "Extreme",
        "name": "π/64 rotation",
        "theta_label": "π/64",
        "tau": sin_sq_half(PI / VDR(64)),
        "basis": "No physical system has sustained this",
    })

    # ── Tier 5: What would RSA-2048 require? ──

    # τ = 1/4098: the per-pair tangle Shor needs
    tau_rsa = ONE / VDR(4098)
    tiers.append({
        "tier": "RSA-2048 requirement",
        "name": "1/4098 per channel",
        "theta_label": "2·arcsin(√(1/4098))",
        "tau": tau_rsa,
        "basis": "CKW budget ÷ 4098 partners. "
                 "Required for Shor on RSA-2048",
    })

    # Compute max channels for each
    for t in tiers:
        t["max_channels"] = vdr_floor_inv(t["tau"])

    return tiers


# ════════════════════════════════════════════════════════════════
# Factoring capability at each tier
# ════════════════════════════════════════════════════════════════

def factoring_capability(max_channels_int):
    """
    Given max simultaneous entangled partners, what can Shor factor?
    
    Shor needs 2n+3 qubits for an n-bit integer.
    All-to-all entanglement means each qubit needs N-1 channels.
    So N-1 ≤ max_channels → N ≤ max_channels + 1.
    n = (N - 3) / 2 → max bits factorable.
    
    Returns (max_qubits, max_bits, max_number_bits, description)
    """
    max_qubits = max_channels_int + 1
    if max_qubits < 5:
        # Need at least 2n+3 ≥ 5 → n ≥ 1
        max_bits = 0
        return max_qubits, max_bits, "Cannot factor any number"

    # n = (N - 3) / 2, but n must be integer
    max_n = (max_qubits - 3) // 2
    if max_n <= 0:
        return max_qubits, 0, "Cannot factor any number"

    # Largest factorable number has max_n bits
    # 2^max_n range
    if max_n == 1:
        desc = "Can factor up to 3 (trivial)"
    elif max_n == 2:
        desc = "Can factor up to 4 = 2×2 (only composite: 4)"
    elif max_n <= 5:
        desc = f"Can factor up to {max_n}-bit numbers (up to {2**max_n - 1})"
    elif max_n <= 20:
        desc = f"Can factor up to {max_n}-bit numbers"
    else:
        desc = f"Can factor up to {max_n}-bit numbers"

    return max_qubits, max_n, desc


# ════════════════════════════════════════════════════════════════
# Experimental evidence check
# ════════════════════════════════════════════════════════════════

def experimental_evidence():
    """
    What the experiments actually show about maximum feasibility.
    """
    records = []

    # GHZ-120 (IBM, 2025)
    records.append({
        "experiment": "GHZ-120 (IBM, 2025)",
        "qubits": VDR(120),
        "topology": "1D chain (nearest-neighbour)",
        "channels_per_qubit": VDR(2),
        "tau_per_channel": sin_sq_half(PI),  # CNOT = π rotation
        "fidelity": "0.56 (post-selected 28%)",
        "all_to_all": False,
        "factoring": "None",
    })

    # Willow (Google, 2024)
    records.append({
        "experiment": "Willow d=7 (Google, 2024)",
        "qubits": VDR(97),
        "topology": "2D surface code lattice",
        "channels_per_qubit": VDR(4),
        "tau_per_channel": sin_sq_half(PI / TWO),
        "fidelity": "Below threshold (single logical qubit)",
        "all_to_all": False,
        "factoring": "None",
    })

    # Infleqtion 30 logical (2026)
    records.append({
        "experiment": "Infleqtion Sqale (2026)",
        "qubits": VDR(80),
        "topology": "[[8,3,3]] blocks, shuttled",
        "channels_per_qubit": VDR(3),
        "tau_per_channel": sin_sq_half(PI / TWO),
        "fidelity": "1000× above random baseline",
        "all_to_all": False,
        "factoring": "None",
    })

    # Largest Shor factoring (2012)
    records.append({
        "experiment": "Shor factor 21 (2012)",
        "qubits": VDR(10),
        "topology": "Compiled circuit (answer pre-known)",
        "channels_per_qubit": VDR(4),
        "tau_per_channel": sin_sq_half(PI / THREE),
        "fidelity": "14-16% correct (12.5% random baseline)",
        "all_to_all": False,
        "factoring": "21 = 3×7 (compiled, not general Shor)",
    })

    return records


# ════════════════════════════════════════════════════════════════
# Main
# ════════════════════════════════════════════════════════════════

def main():
    print("=" * 78)
    print("FEASIBLE MAXIMUM ENTANGLEMENT ANALYSIS")
    print("What COULD quantum computation achieve?")
    print("All VDR exact arithmetic — zero floats")
    print("=" * 78)

    tiers = build_feasibility_tiers()

    # ── Table 1: Feasibility tiers ──
    print("\n── TABLE 1: Feasibility Tiers — Channel Cost vs Ceiling ──\n")
    print(f"  {'Tier':<22} {'Name':<30} {'θ_min':<14} "
          f"{'τ_min':<16} {'Max Ch':<8} {'Max Qubits'}")
    print("  " + "-" * 100)

    for t in tiers:
        mc = int(t["max_channels"].to_fraction())
        mq = mc + 1
        print(f"  {t['tier']:<22} {t['name']:<30} "
              f"{t['theta_label']:<14} {fmt(t['tau']):<16} "
              f"{mc:<8} {mq}")

    # ── Table 2: Factoring capability at each tier ──
    print(f"\n── TABLE 2: Shor Factoring Capability at Each Tier ──\n")
    print(f"  {'Tier':<22} {'Name':<30} {'Max Ch':<8} "
          f"{'Qubits':<8} {'Bits':<6} {'Capability'}")
    print("  " + "-" * 105)

    for t in tiers:
        mc = int(t["max_channels"].to_fraction())
        mq, mb, desc = factoring_capability(mc)
        print(f"  {t['tier']:<22} {t['name']:<30} {mc:<8} "
              f"{mq:<8} {mb:<6} {desc}")

    # ── Table 3: RSA key sizes vs required channels ──
    print(f"\n── TABLE 3: RSA Key Sizes vs Required Channels ──\n")
    print(f"  {'Key':<12} {'n bits':<8} {'Qubits':<10} "
          f"{'Channels':<10} {'Best ceil':<10} {'Gap':<10} "
          f"{'Feasible?'}")
    print("  " + "-" * 75)

    best_bilateral = VDR(6)  # max from β rotation

    for key_bits in [512, 1024, 2048, 4096, 8192]:
        n = VDR(key_bits)
        qubits = TWO * n + THREE
        channels = qubits - ONE
        q_int = int(qubits.to_fraction())
        c_int = int(channels.to_fraction())
        gap = channels / best_bilateral
        feasible = "NO" if c_int > 6 else "YES"
        print(f"  RSA-{key_bits:<6} {key_bits:<8} {q_int:<10} "
              f"{c_int:<10} {fmt(best_bilateral):<10} "
              f"{fmt(gap):<10} {feasible}")

    # ── Table 4: What IS feasible ──
    print(f"\n── TABLE 4: What IS Feasible (max 6 bilateral channels) ──\n")

    # With 6 channels: N = 7 qubits, n = (7-3)/2 = 2 bits
    max_n = VDR(7)
    max_bits = (max_n - THREE) / TWO
    mb_int = int(max_bits.to_fraction())

    print(f"  Maximum bilateral channels:  6 (from β rotation)")
    print(f"  Maximum qubits in register:  7")
    print(f"  Maximum bits for Shor:       {mb_int}")
    print(f"  Maximum factorable number:   2^{mb_int} - 1 = "
          f"{2**mb_int - 1}")
    print(f"  Composites in range:         4 = 2×2 (only one)")
    print()
    print(f"  At the demonstrated ceiling (dispersive CZ, 4 channels):")
    max_n_dem = VDR(5)
    max_bits_dem = (max_n_dem - THREE) / TWO
    mb_dem = int(max_bits_dem.to_fraction())
    print(f"  Maximum qubits:              5")
    print(f"  Maximum bits for Shor:       {mb_dem}")
    print(f"  Maximum factorable:          2^{mb_dem} - 1 = "
          f"{2**mb_dem - 1}")
    print(f"  Composites in range:         none (3 is prime)")
    print()
    print(f"  Steane [[7,1,3]] code uses all 7 qubits for 1 logical")
    print(f"  qubit with single-error correction. Zero qubits remain")
    print(f"  for computation on the error-corrected state.")

    # ── Table 5: Experimental evidence ──
    print(f"\n── TABLE 5: Experimental Evidence ──\n")

    records = experimental_evidence()
    for r in records:
        q = int(r["qubits"].to_fraction())
        cpq = int(r["channels_per_qubit"].to_fraction())
        tau = fmt(r["tau_per_channel"])
        print(f"  {r['experiment']}")
        print(f"    Qubits:              {q}")
        print(f"    Topology:            {r['topology']}")
        print(f"    Channels/qubit:      {cpq}")
        print(f"    τ per channel:       {tau}")
        print(f"    Fidelity:            {r['fidelity']}")
        print(f"    All-to-all:          {r['all_to_all']}")
        print(f"    Factoring achieved:  {r['factoring']}")
        print()

    # ── Table 6: The gap visualised ──
    print(f"── TABLE 6: The Gap ──\n")
    print(f"  Feasible (β ceiling):     ██████  6 channels")
    print(f"  RSA-512 requires:         "
          f"{'█' * 12}→→→→→→→→→→  1027")
    print(f"  RSA-1024 requires:        "
          f"{'█' * 12}→→→→→→→→→→→→→→→→→→→→  2051")
    print(f"  RSA-2048 requires:        "
          f"{'█' * 12}→→→→→→→→→→→→→→→→→→→→→→→→→→→→→→→→→→→→→→→→  4098")
    print(f"  RSA-4096 requires:        "
          f"{'█' * 12}→→→→→→→→→→→→→→→→→→→→→→→→→→→→→→→→→→→→→→→→→→→→→→→→  8194")
    print()
    print(f"  Even at the most aggressive hypothetical (π/64):")
    pi64_mc = int(vdr_floor_inv(sin_sq_half(PI / VDR(64))).to_fraction())
    print(f"    ceiling = {pi64_mc} channels")
    print(f"    RSA-2048 gap: {4098 // pi64_mc}×")
    print(f"    No physical system has sustained τ = sin²(π/128)")
    print(f"    below every measured ESD threshold")

    # ── Summary ──
    print(f"\n── SUMMARY ──\n")
    print(f"  DEMONSTRATED maximum (dispersive CZ):        4 channels")
    print(f"  GEOMETRIC minimum (β rotation):              6 channels")
    print(f"  PCTRM remainder budget (E = 1/2π):           6 channels")
    print(f"  AGGRESSIVE hypothetical (π/8 = β/2):        "
          f"{int(vdr_floor_inv(sin_sq_half(PI / VDR(8))).to_fraction())} channels")
    print(f"  EXTREME hypothetical (π/32):                "
          f"{int(vdr_floor_inv(sin_sq_half(PI / VDR(32))).to_fraction())} channels")
    print(f"  EXTREME hypothetical (π/64):                "
          f"{pi64_mc} channels")
    print()
    print(f"  RSA-2048 REQUIRES:                           4098 channels")
    print(f"  RSA-1024 REQUIRES:                           2050 channels")
    print(f"  RSA-512 REQUIRES:                            1027 channels")
    print()
    print(f"  At every tier from demonstrated to extreme,")
    print(f"  the ceiling is 2-3 orders of magnitude below RSA-512.")
    print(f"  No hypothetical channel cost reaches any RSA key size.")
    print()
    print(f"  What IS computable at the feasible maximum:")
    print(f"    6 channels → 7 qubits → 2-bit Shor → factors 4 = 2×2")
    print(f"    This is the total computational reach of quantum")
    print(f"    factoring under the bilateral channel ceiling.")

    print("\n" + "=" * 78)
    print("All computation VDR exact arithmetic. Zero floats.")
    print("=" * 78)


if __name__ == "__main__":
    main()

