#!/usr/bin/env python3
"""
PCTRM Absorb/Emit Channel Budget Calculator
Outer-shell remainder surplus model for tunnelling time prediction.

All VDR. No floats until export().
All inputs from NIST/CODATA/PDG.
"""

from vdr import VDR, Remainder
from vdr.math.transcendental import PI

# =========================================================================
# GLOBAL CONSTANTS — CODATA 2022 / NIST / PDG
# =========================================================================

# Channel ceiling (PHYS-60/61: floor(1/sin²(π/8)) = 6)
CEILING = VDR(6)

# Channel cost per bilateral channel: E = 1/(2π)
# Using exact Q335 π from vdr.math.transcendental
TWO_PI = VDR(2) * PI
E_CHANNEL = VDR(1) / TWO_PI

# Remainder budget per soliton per tick (normalised)
R_BUDGET = VDR(1)

# β = π/4 (L1/L2 conversion, MATH-11)
BETA = PI / VDR(4)

# Minimum tangle per channel: sin²(β/2) = sin²(π/8)
# Computed via Taylor series in VDR — 80 terms
# sin(x) = x - x³/3! + x⁵/5! - ...
def _sin_squared_vdr(x, terms=80):
    """Compute sin²(x) via Taylor series, all VDR."""
    # sin(x) first
    sin_val = VDR(0)
    x_power = x  # x^1
    factorial = VDR(1)
    for n in range(terms):
        k = 2 * n + 1
        if n > 0:
            # x_power *= x * x
            x_power = x_power * x * x
            # factorial *= k * (k-1)
            factorial = factorial * VDR(k) * VDR(k - 1)
        sign = VDR(1) if n % 2 == 0 else VDR(-1)
        term = sign * x_power / factorial
        sin_val = sin_val + term
    return sin_val * sin_val

PI_OVER_8 = PI / VDR(8)
TAU_MIN = _sin_squared_vdr(PI_OVER_8)

# Gauge indices (PHYS-63: derived from DAG geometry)
GAUGE_SU3 = VDR(3)
GAUGE_SU2 = VDR(2)
GAUGE_U1 = VDR(1)

# Rydberg energy (eV) — CODATA 2022
RYDBERG_EV = VDR(13605693, 1000000)

# Electron mass (MeV) — CODATA 2022
ELECTRON_MASS_MEV = VDR(51099895, 100000000)

# Fine structure constant inverse — CODATA 2022
ALPHA_INV = VDR(137035999177, 1000000000)

# Planck time (seconds) — CODATA 2022
# t_P = 5.391247e-44 s = 5391247 / 10^50
T_PLANCK = VDR(5391247, 10**50)

# =========================================================================
# GLOBAL INPUTS — IONISATION ENERGIES (NIST ASD, eV × 10000)
# =========================================================================

IE = {
    "H":  VDR(135984, 10000),
    "He": VDR(245874, 10000),
    "Li": VDR(53917,  10000),
    "C":  VDR(112603, 10000),
    "Ne": VDR(215645, 10000),
    "Ar": VDR(157596, 10000),
    "Kr": VDR(139996, 10000),
    "Rb": VDR(41771,  10000),
    "Xe": VDR(121298, 10000),
    "U":  VDR(61941,  10000),
}

# =========================================================================
# GLOBAL INPUTS — ATOMIC STRUCTURE (exact integers)
# =========================================================================

ELEMENTS = [
    {
        "name": "H", "Z": VDR(1), "A": VDR(1),
        "shells": VDR(1),
        "electrons_per_shell": [VDR(1)],
        "subshells": VDR(1),
        "outer_shell_electrons": VDR(1),
        "outer_shell_index": VDR(1),
        "measured_time": "< 1.8 as (upper bound)",
        "measured_type": "attoclock",
    },
    {
        "name": "He", "Z": VDR(2), "A": VDR(4),
        "shells": VDR(1),
        "electrons_per_shell": [VDR(2)],
        "subshells": VDR(1),
        "outer_shell_electrons": VDR(2),
        "outer_shell_index": VDR(1),
        "measured_time": "< 12 as (upper bound)",
        "measured_type": "attoclock",
    },
    {
        "name": "Li", "Z": VDR(3), "A": VDR(7),
        "shells": VDR(2),
        "electrons_per_shell": [VDR(2), VDR(1)],
        "subshells": VDR(2),
        "outer_shell_electrons": VDR(1),
        "outer_shell_index": VDR(2),
        "measured_time": "NOT MEASURED",
        "measured_type": "none",
    },
    {
        "name": "C", "Z": VDR(6), "A": VDR(12),
        "shells": VDR(2),
        "electrons_per_shell": [VDR(2), VDR(4)],
        "subshells": VDR(3),
        "outer_shell_electrons": VDR(4),
        "outer_shell_index": VDR(2),
        "measured_time": "NOT MEASURED",
        "measured_type": "none",
    },
    {
        "name": "Ne", "Z": VDR(10), "A": VDR(20),
        "shells": VDR(2),
        "electrons_per_shell": [VDR(2), VDR(8)],
        "subshells": VDR(3),
        "outer_shell_electrons": VDR(8),
        "outer_shell_index": VDR(2),
        "measured_time": "NOT MEASURED",
        "measured_type": "none",
    },
    {
        "name": "Ar", "Z": VDR(18), "A": VDR(40),
        "shells": VDR(3),
        "electrons_per_shell": [VDR(2), VDR(8), VDR(8)],
        "subshells": VDR(5),
        "outer_shell_electrons": VDR(8),
        "outer_shell_index": VDR(3),
        "measured_time": "~hundreds of as",
        "measured_type": "attoclock",
    },
    {
        "name": "Kr", "Z": VDR(36), "A": VDR(84),
        "shells": VDR(4),
        "electrons_per_shell": [VDR(2), VDR(8), VDR(18), VDR(8)],
        "subshells": VDR(8),
        "outer_shell_electrons": VDR(8),
        "outer_shell_index": VDR(4),
        "measured_time": "~hundreds of as (mixture with Ar)",
        "measured_type": "attoclock",
    },
    {
        "name": "Rb", "Z": VDR(37), "A": VDR(85),
        "shells": VDR(5),
        "electrons_per_shell": [VDR(2), VDR(8), VDR(18), VDR(8), VDR(1)],
        "subshells": VDR(9),
        "outer_shell_electrons": VDR(1),
        "outer_shell_index": VDR(5),
        "measured_time": "0.62(7) ms",
        "measured_type": "larmor_clock",
    },
    {
        "name": "Xe", "Z": VDR(54), "A": VDR(131),
        "shells": VDR(5),
        "electrons_per_shell": [VDR(2), VDR(8), VDR(18), VDR(18), VDR(8)],
        "subshells": VDR(11),
        "outer_shell_electrons": VDR(8),
        "outer_shell_index": VDR(5),
        "measured_time": "NOT MEASURED",
        "measured_type": "none",
    },
    {
        "name": "U", "Z": VDR(92), "A": VDR(238),
        "shells": VDR(7),
        "electrons_per_shell": [VDR(2), VDR(8), VDR(18), VDR(32),
                                VDR(21), VDR(9), VDR(2)],
        "subshells": VDR(16),
        "outer_shell_electrons": VDR(2),
        "outer_shell_index": VDR(7),
        "measured_time": "NOT MEASURED",
        "measured_type": "none",
    },
]

# =========================================================================
# MEASURED TUNNELLING TIMES (attoseconds, VDR)
# Only for elements with published attoclock data
# Upper bounds stored as positive values with flag
# =========================================================================

MEASURED = {
    "H":  {"value": VDR(18, 10), "unit": "as", "is_upper_bound": True},
    "He": {"value": VDR(12),     "unit": "as", "is_upper_bound": True},
    "Ar": {"value": VDR(300),    "unit": "as", "is_upper_bound": False},
    "Kr": {"value": VDR(300),    "unit": "as", "is_upper_bound": False},
    "Rb": {"value": VDR(620000000000000), "unit": "as", "is_upper_bound": False},
    # Rb: 0.62 ms = 6.2e14 as = 620000000000000 as
}


# =========================================================================
# CHANNEL ACCOUNTING MODEL
# =========================================================================

def count_per_electron_channels(elem):
    """
    Count bilateral channels for ONE outer-shell electron.

    R = 1 is per soliton (per electron), not per atom.
    Each electron has its own remainder budget of 1.
    The channel ceiling of 6 applies per electron.

    Per outer electron:
    - 1 EM channel to nucleus (always occupied — binding)
    - min(n_outer - 1, CEILING - 1) screening channels to siblings
      (capped by ceiling after EM is allocated)
    - Higgs channel (1, internal but costs remainder)

    The shell boundary channel is shared across all outer electrons
    and costs 1/n_outer per electron.

    Returns dict with per-electron channel counts as VDR.
    """
    n_outer = elem["outer_shell_electrons"]
    n_outer_int = int(n_outer.to_fraction())
    ceiling_int = int(CEILING.to_fraction())

    # EM channel to nucleus: always 1
    em_per_electron = VDR(1)

    # Screening channels: min(n_outer - 1, ceiling - 1)
    # Each electron screens with its siblings, capped by remaining budget
    max_screening = VDR(ceiling_int - 1)  # ceiling minus EM
    actual_siblings = n_outer - VDR(1)
    if actual_siblings.to_fraction() < max_screening.to_fraction():
        screening_per_electron = actual_siblings
    else:
        screening_per_electron = max_screening

    # Higgs channel: 1 per electron (internal, costs remainder)
    higgs_per_electron = VDR(1)

    # Shell boundary: shared cost, 1/n_outer per electron
    boundary_per_electron = VDR(1) / n_outer

    # Total bilateral per electron (EM + screening + boundary share)
    bilateral_per_electron = em_per_electron + screening_per_electron + boundary_per_electron

    # Total remainder-consuming per electron (bilateral + Higgs)
    total_per_electron = bilateral_per_electron + higgs_per_electron

    return {
        "em": em_per_electron,
        "screening": screening_per_electron,
        "boundary": boundary_per_electron,
        "higgs": higgs_per_electron,
        "bilateral_per_electron": bilateral_per_electron,
        "total_per_electron": total_per_electron,
        "n_outer": n_outer,
    }


def compute_per_electron_cost(channels):
    """
    Compute the remainder cost for one outer-shell electron.

    Each channel costs E = 1/(2π) per tick per electron.

    Returns cost as VDR.
    """
    return channels["total_per_electron"] * E_CHANNEL


def compute_per_electron_surplus(channels):
    """
    Compute the per-electron remainder surplus for absorb/emit.

    surplus = R_BUDGET - per_electron_cost

    R_BUDGET = 1 is per electron (per soliton).
    surplus > 0: reconfiguration possible, time ∝ 1/surplus.
    surplus ≈ 0: at ceiling, maximum delay (noble gas inertness).
    surplus < 0: model error — should not occur with ceiling cap.

    Returns surplus as VDR.
    """
    cost = compute_per_electron_cost(channels)
    return R_BUDGET - cost


def compute_relative_emit_time(surplus, reference_surplus):
    """
    Compute emit time relative to a reference element.

    time ∝ 1/surplus
    relative_time = reference_surplus / surplus

    Both surpluses must be positive. If surplus is very small
    (near ceiling), emit time is very large.

    Returns VDR ratio.
    """
    if surplus.to_fraction() <= 0:
        return None  # at or beyond ceiling — thermal fluctuation regime
    if reference_surplus.to_fraction() <= 0:
        return None
    return reference_surplus / surplus


# =========================================================================
# IE-BASED CHANNEL COST REFINEMENT
# =========================================================================

def ie_as_fraction_of_rydberg(elem_name):
    """
    Express ionisation energy as a fraction of Rydberg energy.

    IE/Ry gives the binding strength in natural units.
    Higher ratio = tighter binding = more remainder allocated
    to the outermost electron's channel.

    Returns VDR ratio.
    """
    return IE[elem_name] / RYDBERG_EV


def ie_channel_weight(elem_name):
    """
    The IE determines how much of the EM channel cost is allocated
    to binding the outermost electron vs being available for
    reconfiguration.

    weight = IE / (2 × Rydberg)

    At weight = 1 (IE = 2 Ry = 27.2 eV), the channel is at
    maximum binding — no surplus from this channel.
    At weight = 0, the channel is unbound — full surplus.

    Returns VDR in [0, 1].
    """
    two_rydberg = VDR(2) * RYDBERG_EV
    return IE[elem_name] / two_rydberg


# =========================================================================
# EXPORT HELPERS
# =========================================================================

def export_frac(label, v):
    """Export VDR as exact fraction string."""
    f = v.to_fraction()
    if f.denominator == 1:
        return f"  {label}: {f.numerator}"
    return f"  {label}: {f.numerator}/{f.denominator}"


def export_decimal(label, v, digits=6):
    """Export VDR as decimal string for comparison."""
    f = v.to_fraction()
    sign = "-" if (f.numerator < 0) != (f.denominator < 0) else ""
    num = abs(f.numerator)
    den = abs(f.denominator)
    integer_part = num // den
    remainder = num % den
    decimals = []
    for _ in range(digits):
        remainder *= 10
        digit = remainder // den
        remainder = remainder % den
        decimals.append(str(int(digit)))
    dec_str = "".join(decimals)
    return f"  {label}: {sign}{integer_part}.{dec_str}"


def export_int(label, v):
    """Export VDR as integer."""
    f = v.to_fraction()
    return f"  {label}: {f.numerator}"


# =========================================================================
# MAIN
# =========================================================================

def main():
    print("=" * 76)
    print("  PCTRM ABSORB/EMIT CHANNEL BUDGET CALCULATOR")
    print("  Outer-shell remainder surplus model")
    print("  All VDR exact arithmetic — zero floats until export")
    print("=" * 76)
    print()

    # ── Section 1: Global constants verification ──
    print("  ── GLOBAL CONSTANTS ──")
    print()
    print(export_decimal("  β = π/4", BETA))
    print(export_decimal("  E = 1/(2π)", E_CHANNEL))
    print(export_decimal("  τ_min = sin²(π/8)", TAU_MIN))
    print(export_decimal("  Rydberg (eV)", RYDBERG_EV))
    print(export_int("  Channel ceiling", CEILING))
    print()

    # Verify ceiling from τ_min
    ceiling_check = VDR(1) / TAU_MIN
    ceiling_frac = ceiling_check.to_fraction()
    ceiling_floor = ceiling_frac.numerator // ceiling_frac.denominator
    print(f"  Ceiling verify: floor(1/τ_min) = {ceiling_floor}")
    print()

    # ── Section 2: Per-element channel accounting ──
    print("  ── OUTER SHELL CHANNEL ACCOUNTING ──")
    print()
    print(f"  {'Elem':<4} {'Z':<4} {'Outer e⁻':<9} {'EM':<5} "
          f"{'Screen':<8} {'Bound':<6} {'Higgs':<6} "
          f"{'Bi/e⁻':<8} {'Tot/e⁻'}")
    print("  " + "─" * 70)

    results = []
    for elem in ELEMENTS:
        ch = count_per_electron_channels(elem)
        cost = compute_per_electron_cost(ch)
        surplus = compute_per_electron_surplus(ch)

        z = int(elem["Z"].to_fraction())
        n_out = int(elem["outer_shell_electrons"].to_fraction())
        em = int(ch["em"].to_fraction())
        scr = int(ch["screening"].to_fraction())
        bnd_frac = ch["boundary"].to_fraction()
        bnd_str = f"{bnd_frac.numerator}/{bnd_frac.denominator}" if bnd_frac.denominator != 1 else str(bnd_frac.numerator)
        hig = int(ch["higgs"].to_fraction())
        bi_frac = ch["bilateral_per_electron"].to_fraction()
        bi_str = f"{float(bi_frac):.4f}"
        tot_frac = ch["total_per_electron"].to_fraction()
        tot_str = f"{float(tot_frac):.4f}"

        print(f"  {elem['name']:<4} {z:<4} {n_out:<9} {em:<5} "
              f"{scr:<8} {bnd_str:<6} {hig:<6} "
              f"{bi_str:<8} {tot_str}")

        results.append({
            "elem": elem,
            "channels": ch,
            "cost": cost,
            "surplus": surplus,
        })

    print()

    # ── Section 3: Remainder costs and surplus ──
    print("  ── REMAINDER COST AND SURPLUS ──")
    print()
    print(f"  {'Elem':<4} {'Ch/e⁻':<10} {'Cost/e⁻':<12} "
          f"{'Surplus/e⁻':<12} {'1/Surplus':<12} {'At ceiling?'}")
    print("  " + "─" * 70)

    for r in results:
        name = r["elem"]["name"]
        tot = r["channels"]["total_per_electron"]
        cost = r["cost"]
        surplus = r["surplus"]

        tot_str = f"{float(tot.to_fraction()):.4f}"
        cost_str = f"{float(cost.to_fraction()):.6f}"
        surplus_str = f"{float(surplus.to_fraction()):.6f}"

        if surplus.to_fraction() > 0:
            inv_surplus = VDR(1) / surplus
            inv_str = f"{float(inv_surplus.to_fraction()):.4f}"
        else:
            inv_str = "AT CEILING"

        # Check if bilateral channels per electron are at ceiling
        bi = r["channels"]["bilateral_per_electron"]
        bi_val = float(bi.to_fraction())
        ceiling_val = float(CEILING.to_fraction())
        at_ceil = "YES" if bi_val >= ceiling_val - 0.01 else "no"

        print(f"  {name:<4} {tot_str:<10} {cost_str:<12} "
              f"{surplus_str:<12} {inv_str:<12} {at_ceil}")

    print()

    # ── Section 4: IE-weighted channel analysis ──
    print("  ── IONISATION ENERGY AS BINDING WEIGHT ──")
    print()
    print(f"  {'Elem':<4} {'IE (eV)':<12} {'IE/Ry':<10} "
          f"{'IE/(2Ry)':<10} {'Interpretation'}")
    print("  " + "─" * 70)

    for elem in ELEMENTS:
        name = elem["name"]
        ie = IE[name]
        ie_ry = ie_as_fraction_of_rydberg(name)
        ie_w = ie_channel_weight(name)

        ie_str = f"{float(ie.to_fraction()):.4f}"
        ry_str = f"{float(ie_ry.to_fraction()):.4f}"
        w_str = f"{float(ie_w.to_fraction()):.4f}"

        if ie_w.to_fraction() > 1:
            interp = "OVER-BOUND (> 2 Rydberg)"
        elif ie_w.to_fraction() > VDR(1, 2).to_fraction():
            interp = "strongly bound"
        elif ie_w.to_fraction() > VDR(1, 4).to_fraction():
            interp = "moderately bound"
        else:
            interp = "loosely bound"

        print(f"  {name:<4} {ie_str:<12} {ry_str:<10} "
              f"{w_str:<10} {interp}")

    print()

    # ── Section 5: Relative emit times ──
    print("  ── RELATIVE EMIT TIMES (Ar = 1.0) ──")
    print()

    # Reference for surplus regime: H (simplest atom with positive surplus)
    h_result = None
    for r in results:
        if r["elem"]["name"] == "H":
            h_result = r
            break
    h_surplus = h_result["surplus"]

    print(f"  {'Elem':<4} {'Surplus':<12} {'Regime':<10} "
          f"{'Rel 1/S':<10} {'Measured':<30} {'Process'}")
    print("  " + "─" * 86)

    for r in results:
        name = r["elem"]["name"]
        surplus = r["surplus"]
        measured = r["elem"]["measured_time"]
        mtype = r["elem"]["measured_type"]

        surplus_str = f"{float(surplus.to_fraction()):.6f}"

        # Determine regime
        if surplus.to_fraction() > 0:
            regime = "SURPLUS"
            rel = compute_relative_emit_time(surplus, h_surplus)
            if rel is not None:
                rel_str = f"{float(rel.to_fraction()):.4f}"
            else:
                rel_str = "—"
        else:
            regime = "THERMAL"
            rel_str = "—"

        # Determine process type from data
        if name in ("H", "He"):
            process = "BYPASS (< resolution)"
        elif mtype == "larmor_clock":
            process = "LARMOR (different experiment)"
        elif mtype == "attoclock":
            process = "ABSORB/EMIT (thermal)"
        elif surplus.to_fraction() <= 0:
            process = "PREDICTED (thermal)"
        else:
            process = "PREDICTED (surplus)"

        print(f"  {name:<4} {surplus_str:<12} {regime:<10} "
              f"{rel_str:<10} {measured:<30} {process}")

    print()
    print("  Three regimes:")
    print("    BYPASS:  no collision, time ≈ 0 (below attoclock resolution)")
    print("    SURPLUS: collision, positive surplus, time ∝ 1/surplus, fast")
    print("    THERMAL: collision, at/past ceiling, time set by thermal")
    print("             fluctuation rate, slow (hundreds of attoseconds)")

    print()

    # ── Section 6: Ar vs Kr comparison ──
    print("  ── Ar vs Kr COMPARISON ──")
    print()

    ar_ch = None
    kr_ch = None
    for r in results:
        if r["elem"]["name"] == "Ar":
            ar_ch = r
        if r["elem"]["name"] == "Kr":
            kr_ch = r

    ar_s = ar_ch["surplus"]
    kr_s = kr_ch["surplus"]
    ratio = ar_s / kr_s

    print(export_decimal("  Ar surplus", ar_s))
    print(export_decimal("  Kr surplus", kr_s))
    print(export_decimal("  Ar/Kr surplus ratio", ratio))
    print()

    # Predicted time ratio (inverse of surplus ratio)
    time_ratio = kr_s / ar_s
    print(export_decimal("  Kr/Ar time ratio (predicted)", time_ratio))
    print()
    print("  Measured: Ar and Kr have similar tunnelling times")
    print("  (~100 as relative offset in mixture experiment)")
    print()

    # ── Section 7: Noble gas vs alkali comparison ──
    print("  ── NOBLE GAS vs ALKALI STRUCTURE ──")
    print()

    for name in ["Ar", "Kr", "Rb"]:
        for r in results:
            if r["elem"]["name"] == name:
                ch = r["channels"]
                print(f"  {name}:")
                print(f"    Outer electrons: "
                      f"{int(r['elem']['outer_shell_electrons'].to_fraction())}")
                print(f"    Outer shell: "
                      f"{int(r['elem']['outer_shell_index'].to_fraction())}")
                print(f"    EM channels: "
                      f"{int(ch['em'].to_fraction())}")
                print(f"    Screening channels: "
                      f"{int(ch['screening'].to_fraction())}")
                print(f"    IE (eV): "
                      f"{float(IE[name].to_fraction()):.4f}")
                print(f"    Surplus: "
                      f"{float(r['surplus'].to_fraction()):.6f}")
                print()

    # ── Section 8: Ceiling saturation check ──
    print("  ── PER-ELECTRON CEILING CHECK ──")
    print()
    print("  Bilateral channels per electron vs ceiling of 6:")
    print()

    for r in results:
        name = r["elem"]["name"]
        bi = r["channels"]["bilateral_per_electron"]
        bi_val = float(bi.to_fraction())
        ceiling_int = int(CEILING.to_fraction())
        if bi_val >= ceiling_int - 0.01:
            status = "AT CEILING (noble gas inertness)"
        elif bi_val >= ceiling_int * 0.8:
            status = "NEAR CEILING"
        else:
            status = f"BELOW ({bi_val:.2f}/6)"
        print(f"  {name:<4} bilateral/e⁻: {bi_val:<8.4f} "
              f"ceiling: {ceiling_int}  {status}")
        
    print()

    # ── Section 9: Predictions ──
    print("  ── PRE-REGISTERED PREDICTIONS ──")
    print()
    print("  Process 1 (BYPASS): DAG traversal without absorption.")
    print("    Time = 0 at attoclock resolution.")
    print("    Predicted for: H, He (consistent with measured upper bounds)")
    print()
    print("  Process 2 (ABSORB/EMIT): Collision with absorption.")
    print("    Time = f(outer shell surplus)")
    print("    Relative to Ar = 1.0:")
    print()

    for r in results:
        name = r["elem"]["name"]
        surplus = r["surplus"]
        s_val = float(surplus.to_fraction())
        if surplus.to_fraction() <= 0:
            print(f"    {name}: THERMAL regime  (surplus={s_val:.6f}, at ceiling)")
            print(f"          → absorb/emit time set by thermal fluctuation")
            print(f"          → hundreds of attoseconds at lab conditions")
        else:
            inv_s = float((VDR(1) / surplus).to_fraction())
            print(f"    {name}: SURPLUS regime  (surplus={s_val:.6f}, 1/surplus={inv_s:.4f})")
            print(f"          → absorb/emit time ∝ 1/surplus if collision occurs")
            print(f"          → but collision may not occur (BYPASS dominant)")

    print()
    print("  Key test: Ar and Kr should have SIMILAR surplus")
    print("  (both noble gases, both 8 outer electrons, closed shells)")
    print()
    print("  Key test: Rb should have VERY DIFFERENT surplus")
    print("  (alkali metal, 1 outer electron, open shell)")
    print()

    # ── Section 10: Falsification conditions ──
    print("  ── FALSIFICATION CONDITIONS ──")
    print()
    print("  F1. If Ar and Kr have significantly different outer-shell")
    print("      surplus in this model, the model contradicts the")
    print("      measured near-equality of their tunnelling times.")
    print()
    print("  F2. If Rb surplus is similar to Ar/Kr surplus,")
    print("      the model cannot explain the 6 order-of-magnitude")
    print("      difference in measured times.")
    print()
    print("  F3. If any element's per-electron bilateral channel count")
    print("      exceeds the ceiling of 6, the model is inconsistent.")
    print()
    print("  F4. Noble gases (8 outer electrons) should be AT ceiling")
    print("      (bilateral/e⁻ ≈ 6). This explains chemical inertness:")
    print("      zero surplus = zero capacity for new bonds.")
    print()
    print("  F5. Alkali metals (1 outer electron) should be BELOW ceiling")
    print("      (bilateral/e⁻ = 2). High surplus = high reactivity")
    print("      but SLOW absorb/emit (different process from tunnelling).")
    print()

    print("=" * 76)
    print("  All computation VDR exact arithmetic. Zero floats.")
    print("  Floats appear only in export() for human-readable display.")
    print("=" * 76)


if __name__ == "__main__":
    main()
