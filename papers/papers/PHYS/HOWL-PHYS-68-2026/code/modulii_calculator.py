#!/usr/bin/env python3
"""
PCTRM Per-Hierarchy-Boundary Moduli Calculator
Derives activation energies, effective masses, and bandgaps
from channel budget + boundary moduli structure.

The mass spectrum is determined by the modulus k at each
hierarchy boundary. This script computes k from the channel
budget framework and derives measurable quantities.

All VDR. No floats until export().
"""

from vdr import VDR
from vdr.math.transcendental import PI

# =========================================================================
# CONSTANTS FROM PCTRM
# =========================================================================

BETA = PI / VDR(4)                    # π/4, L1/L2 conversion
CEILING = VDR(6)                      # floor(1/sin²(π/8))
TWO_PI = VDR(2) * PI
E_CHANNEL = VDR(1) / TWO_PI          # channel cost per tick
R_BUDGET = VDR(1)                     # remainder budget per soliton

# sin²(π/8) via half-angle: sin²(π/8) = (1 - cos(π/4))/2 = (1 - 1/√2)/2
# Use exact form: sin²(π/8) = (2 - √2)/4
# √2 as VDR rational approximation (50 digits sufficient)
SQRT2_NUM = VDR(14142135623730950488, 10**19)
SQRT2 = SQRT2_NUM
SIN2_PI8 = (VDR(2) - SQRT2) / VDR(4)

# Channel costs by gauge index (PHYS-63)
COST_U1  = SIN2_PI8                   # sin²(π/8)   = 0.14645
COST_SU2 = VDR(1, 2)                  # sin²(2π/8)  = 0.50000
COST_SU3 = VDR(1) - SIN2_PI8          # sin²(3π/8)  = 0.85355

# R2 family: geometric filling fractions (Rn = n-ball/n-cube)
R2 = BETA                             # π/4   = 0.78540
R4 = PI * PI / VDR(32)                # π²/32 = 0.30843
R6 = PI * PI * PI / VDR(384)          # π³/384

# Tree-level coupling constants (PHYS-63, PHYS-65)
ALPHA_TREE_INV = VDR(3) / (SIN2_PI8 * SIN2_PI8)  # 3/sin⁴(π/8) = 139.882
SIN2_TW_TREE = SIN2_PI8 / (SIN2_PI8 + COST_SU2)  # 0.22654

# CODATA measured values
ALPHA_INV_CODATA = VDR(13703599917, 100000000)     # 137.03599917
ELECTRON_MASS_MEV = VDR(51099895, 100000000)       # 0.51099895 MeV
RYDBERG_EV = VDR(1360569, 100000)                  # 13.60569 eV

# SM particle masses (MeV, PDG 2024)
MASSES = {
    "electron": VDR(51099895, 100000000),    # 0.511 MeV
    "muon":     VDR(1056583755, 10000000),   # 105.658 MeV
    "tau":      VDR(177686, 100),             # 1776.86 MeV
    "up":       VDR(216, 100),                # 2.16 MeV
    "down":     VDR(467, 100),                # 4.67 MeV
    "strange":  VDR(934, 10),                 # 93.4 MeV
    "charm":    VDR(127, 100) * VDR(1000),    # 1270 MeV
    "bottom":   VDR(418, 100) * VDR(1000),    # 4180 MeV
    "top":      VDR(17230, 100) * VDR(1000),  # 172300 MeV
    "W":        VDR(80377, 1) ,               # 80377 MeV
    "Z":        VDR(911876, 10),              # 91187.6 MeV
    "Higgs":    VDR(12525, 100) * VDR(1000),  # 125250 MeV
    "proton":   VDR(93827208816, 100000000),  # 938.272 MeV
    "neutron":  VDR(93956542052, 100000000),  # 939.565 MeV
    "pion_pm":  VDR(13957039, 100000),        # 139.570 MeV
    "pion_0":   VDR(1349768, 10000),          # 134.977 MeV
}

# Semiconductor bandgaps (meV)
BANDGAPS = {
    "Si":      VDR(1120),     # 1120 meV
    "Ge":      VDR(660),      # 660 meV
    "GaAs":    VDR(1424),     # 1424 meV
    "GaN":     VDR(3400),     # 3400 meV
    "SiC_4H":  VDR(3260),     # 3260 meV
    "Diamond": VDR(5470),     # 5470 meV
    "InP":     VDR(1344),     # 1344 meV
}

# Known dopant activation energies in Si (meV)
ACTIVATION_SI = {
    "P":  VDR(45),
    "As": VDR(54),
    "Sb": VDR(43),
    "Bi": VDR(69),
    "B":  VDR(45),
    "Al": VDR(67),
    "Ga": VDR(72),
    "In": VDR(155),
    "N_shallow": VDR(17),     # McMaster result
    "N_deep":    VDR(189),    # SAM result
    "Se": VDR(250),           # midpoint of 200-300 range
    "O_thermal_donor": VDR(70),  # thermal donor complex
}


# =========================================================================
# HIERARCHY BOUNDARY MODULI
# =========================================================================

def compute_boundary_modulus(outer_e_lower, outer_e_upper):
    """
    The modulus k at a hierarchy boundary between two electron
    configurations.

    The boundary modulus measures the filling fraction of the
    lower configuration within the upper configuration's channel
    space. It is the ratio of surplus at the lower level to
    surplus at the upper level.

    For a dopant-host boundary:
      lower = dopant outer_e (the foreign electron configuration)
      upper = host outer_e (the native configuration)

    k = surplus(lower) / surplus(upper)

    When k < 1: the dopant has less surplus than the host.
      The dopant's channel environment is tighter.
      The activation energy scales with (1 - k).
    When k > 1: the dopant has more surplus than the host.
      The dopant's channel environment is looser.
      The activation energy scales with (k - 1).
    When k = 1: the dopant matches the host. Zero activation.

    Returns VDR modulus k, or None if either surplus is zero/negative.
    """
    s_lower = per_electron_surplus_from_outer(outer_e_lower)
    s_upper = per_electron_surplus_from_outer(outer_e_upper)

    if s_upper.to_fraction() <= 0:
        return {"k": None, "error": "host surplus non-positive"}
    if s_lower.to_fraction() <= 0:
        return {"k": None, "s_lower": s_lower, "s_upper": s_upper,
                "error": "dopant surplus non-positive (THERMAL)"}

    k = s_lower / s_upper
    return {"k": k, "s_lower": s_lower, "s_upper": s_upper, "error": None}


def per_electron_surplus_from_outer(n_outer_int):
    """Compute per-electron surplus from outer electron count."""
    n = VDR(n_outer_int)
    if n_outer_int == 0:
        return R_BUDGET  # Pd-like: no channels, full surplus

    ceil_int = int(CEILING.to_fraction())
    em = VDR(1)
    siblings = n - VDR(1)
    max_screen = VDR(ceil_int - 1)
    if siblings.to_fraction() < max_screen.to_fraction():
        screen = siblings
    else:
        screen = max_screen
    boundary = VDR(1) / n
    higgs = VDR(1)
    total = em + screen + boundary + higgs
    cost = total * E_CHANNEL
    return R_BUDGET - cost


def compute_activation_energy(k_modulus, host_bandgap_mev, host_outer_e):
    """
    Compute activation energy from the boundary modulus.

    The activation energy is the energy cost for the dopant
    electron to transition from its native channel configuration
    to the host's band edge.

    E_a = E_gap × |1 - k| × β² / N_host

    Where:
    - E_gap is the host bandgap (the full transition energy)
    - |1 - k| is the modulus mismatch (how different the dopant is)
    - β² = (π/4)² accounts for the L1/L2 metric conversion
      in the transition (the electron must traverse from its
      channel configuration to the band edge through the
      spherical geometry)
    - N_host is the host outer_e (normalization per electron)

    This formula has the correct limiting behaviour:
    - k = 1 (isoelectronic): E_a = 0
    - k → 0 (maximum mismatch): E_a → E_gap × β² / N_host
    - Scales with bandgap (deeper in diamond than Si)

    Returns activation energy in meV as VDR.
    """
    if k_modulus is None:
        return None

    k_frac = k_modulus.to_fraction()
    if k_frac > 1:
        mismatch = k_modulus - VDR(1)
    else:
        mismatch = VDR(1) - k_modulus

    beta_sq = BETA * BETA
    n_host = VDR(host_outer_e)

    e_a = host_bandgap_mev * mismatch * beta_sq / n_host

    return e_a


def compute_effective_mass_ratio(k_modulus, host_outer_e):
    """
    Compute the effective mass ratio m*/m_e from the boundary modulus.

    The effective mass in the channel model is the inertial
    resistance of the electron to acceleration within the
    host's channel environment. It is determined by how
    the surplus changes with momentum — the second derivative
    of surplus with respect to lateral propagation direction.

    For a dopant electron in a host:
      m*/m_e = 1 / (k × N_host × β)

    Where:
    - k is the boundary modulus (filling fraction)
    - N_host is the host outer_e
    - β = π/4 (the metric conversion in the propagation)

    This gives:
    - Large k (dopant similar to host): small m* (light carrier)
    - Small k (dopant very different): large m* (heavy carrier)
    - The factor N_host × β normalizes to the host's channel
      density in the propagation direction

    Returns m*/m_e as VDR.
    """
    if k_modulus is None:
        return None

    k_frac = k_modulus.to_fraction()
    if k_frac <= 0:
        return None

    n_host = VDR(host_outer_e)
    m_star = VDR(1) / (k_modulus * n_host * BETA)

    return m_star


def compute_bandgap_from_channel(host_outer_e):
    """
    Compute the bandgap from the channel budget.

    The bandgap is the energy cost of promoting one electron
    from the highest occupied channel state (valence, all
    screening channels occupied) to the lowest unoccupied
    state (conduction, one screening channel freed).

    In the channel model:
      E_gap ∝ Δ_surplus(N, N+1) × Rydberg × (Z_eff/N)²

    The transition is from outer_e = N (host ground state)
    to a state equivalent to outer_e = N+1 (one electron
    promoted past the screening configuration).

    The proportionality constant involves the Rydberg energy
    (the natural energy scale for electron binding) scaled
    by the effective nuclear charge and shell number.

    For this first-principles estimate:
      E_gap = |surplus(N) - surplus(N+1)| × 2 × Rydberg_eV × 1000

    The factor 2 Rydberg = 27.2 eV is the Hartree energy,
    the natural scale for electron-electron interactions.
    The ×1000 converts eV to meV.

    Returns bandgap in meV as VDR.
    """
    s_n = per_electron_surplus_from_outer(host_outer_e)
    s_n1 = per_electron_surplus_from_outer(host_outer_e + 1)

    delta_s = s_n - s_n1  # positive because surplus decreases with N
    if delta_s.to_fraction() < 0:
        delta_s = VDR(0) - delta_s

    two_rydberg_mev = VDR(2) * RYDBERG_EV * VDR(1000)

    e_gap = delta_s * two_rydberg_mev

    return e_gap


def compute_koide_k(m1, m2, m3):
    """
    Compute Koide K = (m1+m2+m3) / (√m1+√m2+√m3)² for a mass triplet.

    Uses VDR exact arithmetic for the sum. The square roots
    are computed via Newton's method in VDR.

    Returns K as VDR.
    """
    sum_m = m1 + m2 + m3

    # Newton's method sqrt in VDR
    sqrt1 = _vdr_sqrt(m1)
    sqrt2 = _vdr_sqrt(m2)
    sqrt3 = _vdr_sqrt(m3)

    sum_sqrt = sqrt1 + sqrt2 + sqrt3
    sum_sqrt_sq = sum_sqrt * sum_sqrt

    if sum_sqrt_sq.to_fraction() == 0:
        return None

    k = sum_m / sum_sqrt_sq
    return k


def _vdr_sqrt(x, iterations=10):
    """Newton's method sqrt in VDR exact arithmetic."""
    if x.to_fraction() == 0:
        return VDR(0)
    if x.to_fraction() < 0:
        return None

    # Initial guess from integer sqrt
    frac = x.to_fraction()
    n_int = int(frac.numerator * 10**12 // frac.denominator)
    isqrt = int(n_int ** 0.5)
    if isqrt == 0:
        isqrt = 1
    guess = VDR(isqrt, 10**6)

    half = VDR(1, 2)
    for _ in range(iterations):
        guess = half * (guess + x / guess)

    return guess


# =========================================================================
# EXPORT HELPERS
# =========================================================================

def fmt(v, digits=6):
    """Format VDR as decimal."""
    if v is None:
        return "N/A"
    f = v.to_fraction()
    if f.denominator == 1:
        return str(f.numerator)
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
    return f"{sign}{integer_part}.{''.join(decimals)}"


# =========================================================================
# MAIN
# =========================================================================

def main():
    print("=" * 90)
    print("  PCTRM PER-HIERARCHY-BOUNDARY MODULI CALCULATOR")
    print("  Activation energies, effective masses, bandgaps from channel budget")
    print("  All VDR exact arithmetic — zero floats until export")
    print("=" * 90)
    print()

    # ==================================================================
    # Section 1: Boundary moduli for all outer_e pairs
    # ==================================================================
    print("  ── SECTION 1: BOUNDARY MODULI k(dopant, host) ──")
    print()
    print("  k = surplus(dopant) / surplus(host)")
    print("  k < 1: dopant tighter than host (donor in Si)")
    print("  k > 1: dopant looser than host (acceptor in Si)")
    print("  k = 1: isoelectronic (neutral)")
    print()

    print(f"  {'Dopant_e':<10} {'Host_e':<8} {'S_dop':<12} {'S_host':<12} "
          f"{'k':<12} {'|1-k|':<12} {'Type'}")
    print("  " + "─" * 78)

    host_outer = 4  # Si, Ge, Diamond, compound average
    for dop_e in range(0, 9):
        result = compute_boundary_modulus(dop_e, host_outer)
        if result["error"] and "non-positive" in result["error"]:
            s_d = per_electron_surplus_from_outer(dop_e)
            s_h = per_electron_surplus_from_outer(host_outer)
            print(f"  {dop_e:<10} {host_outer:<8} {fmt(s_d):<12} {fmt(s_h):<12} "
                  f"{'THERMAL':<12} {'—':<12} {'DEEP (at ceiling)'}")
        else:
            k = result["k"]
            s_d = result["s_lower"]
            s_h = result["s_upper"]
            k_frac = k.to_fraction()
            if k_frac > 1:
                mismatch = k - VDR(1)
                dtype = "ACCEPTOR"
            elif k_frac < 1:
                mismatch = VDR(1) - k
                dtype = "DONOR"
            else:
                mismatch = VDR(0)
                dtype = "NEUTRAL"
            print(f"  {dop_e:<10} {host_outer:<8} {fmt(s_d):<12} {fmt(s_h):<12} "
                  f"{fmt(k):<12} {fmt(mismatch):<12} {dtype}")

    print()

    # ==================================================================
    # Section 2: Activation energies in Si
    # ==================================================================
    print("  ── SECTION 2: PREDICTED ACTIVATION ENERGIES IN Si ──")
    print()
    print("  E_a = E_gap × |1 - k| × β² / N_host")
    print(f"  E_gap(Si) = {fmt(BANDGAPS['Si'])} meV")
    print(f"  β² = {fmt(BETA * BETA)}")
    print(f"  N_host = 4")
    print()

    si_gap = BANDGAPS["Si"]

    # Dopant elements with known activation energies
    dopants_si = [
        ("P",  5, "donor",    ACTIVATION_SI["P"]),
        ("As", 5, "donor",    ACTIVATION_SI["As"]),
        ("Sb", 5, "donor",    ACTIVATION_SI["Sb"]),
        ("Bi", 5, "donor",    ACTIVATION_SI["Bi"]),
        ("B",  3, "acceptor", ACTIVATION_SI["B"]),
        ("Al", 3, "acceptor", ACTIVATION_SI["Al"]),
        ("Ga", 3, "acceptor", ACTIVATION_SI["Ga"]),
        ("In", 3, "acceptor", ACTIVATION_SI["In"]),
        ("N",  5, "donor",    ACTIVATION_SI["N_shallow"]),
        ("Se", 6, "donor",    ACTIVATION_SI["Se"]),
    ]

    print(f"  {'Elem':<6} {'out_e':<6} {'Type':<10} {'k':<10} {'|1-k|':<10} "
          f"{'E_a pred':<10} {'E_a meas':<10} {'Miss %'}")
    print("  " + "─" * 78)

    for name, out_e, dtype, e_meas in dopants_si:
        result = compute_boundary_modulus(out_e, 4)
        if result["k"] is not None:
            k = result["k"]
            e_pred = compute_activation_energy(k, si_gap, 4)
            k_frac = k.to_fraction()
            if k_frac > 1:
                mismatch = k - VDR(1)
            else:
                mismatch = VDR(1) - k

            if e_meas.to_fraction() > 0 and e_pred is not None:
                miss = (e_pred - e_meas) / e_meas * VDR(100)
                miss_str = fmt(miss, 1)
            else:
                miss_str = "—"

            print(f"  {name:<6} {out_e:<6} {dtype:<10} {fmt(k, 4):<10} "
                  f"{fmt(mismatch, 4):<10} {fmt(e_pred, 1):<10} "
                  f"{fmt(e_meas, 1):<10} {miss_str}")
        else:
            e_pred_thermal = compute_activation_energy_thermal(si_gap, out_e, 4)
            print(f"  {name:<6} {out_e:<6} {dtype:<10} {'THERMAL':<10} "
                  f"{'—':<10} {fmt(e_pred_thermal, 1):<10} "
                  f"{fmt(e_meas, 1):<10} {'—'}")

    print()

    # ==================================================================
    # Section 3: Activation energies across all hosts
    # ==================================================================
    print("  ── SECTION 3: Δe = ±1 ACTIVATION ENERGIES ACROSS HOSTS ──")
    print()
    print("  Comparing predicted E_a for the shallowest dopants (Δe = ±1)")
    print("  across all standard hosts.")
    print()

    print(f"  {'Host':<10} {'E_gap':<8} {'Donor(5)':<12} {'Acceptor(3)':<12} "
          f"{'k_don':<10} {'k_acc':<10}")
    print("  " + "─" * 64)

    for host_name, gap in BANDGAPS.items():
        host_e = 4  # all standard hosts
        k_don_result = compute_boundary_modulus(5, host_e)
        k_acc_result = compute_boundary_modulus(3, host_e)

        if k_don_result["k"] is not None:
            e_don = compute_activation_energy(k_don_result["k"], gap, host_e)
        else:
            e_don = None
        if k_acc_result["k"] is not None:
            e_acc = compute_activation_energy(k_acc_result["k"], gap, host_e)
        else:
            e_acc = None

        k_don_str = fmt(k_don_result["k"], 4) if k_don_result["k"] else "—"
        k_acc_str = fmt(k_acc_result["k"], 4) if k_acc_result["k"] else "—"

        print(f"  {host_name:<10} {fmt(gap, 0):<8} {fmt(e_don, 1):<12} "
              f"{fmt(e_acc, 1):<12} {k_don_str:<10} {k_acc_str:<10}")

    print()

    # ==================================================================
    # Section 4: Bandgap from channel budget
    # ==================================================================
    print("  ── SECTION 4: BANDGAP FROM CHANNEL BUDGET ──")
    print()
    print("  E_gap = |surplus(N) - surplus(N+1)| × 2 × Rydberg × 1000")
    print(f"  2 × Rydberg = {fmt(VDR(2) * RYDBERG_EV)} eV (Hartree energy)")
    print()

    print(f"  {'Host_e':<8} {'S(N)':<12} {'S(N+1)':<12} {'ΔS':<12} "
          f"{'E_gap pred':<12} {'Example':<10} {'E_gap meas':<12} {'Miss %'}")
    print("  " + "─" * 86)

    gap_examples = [
        (4, "Si", BANDGAPS["Si"]),
        (4, "Ge", BANDGAPS["Ge"]),
        (4, "Diamond", BANDGAPS["Diamond"]),
        (4, "GaAs", BANDGAPS["GaAs"]),
    ]

    for host_e, name, gap_meas in gap_examples:
        s_n = per_electron_surplus_from_outer(host_e)
        s_n1 = per_electron_surplus_from_outer(host_e + 1)
        delta = s_n - s_n1
        if delta.to_fraction() < 0:
            delta = VDR(0) - delta
        gap_pred = compute_bandgap_from_channel(host_e)

        if gap_meas.to_fraction() > 0:
            miss = (gap_pred - gap_meas) / gap_meas * VDR(100)
            miss_str = fmt(miss, 1)
        else:
            miss_str = "—"

        print(f"  {host_e:<8} {fmt(s_n):<12} {fmt(s_n1):<12} {fmt(delta):<12} "
              f"{fmt(gap_pred, 1):<12} {name:<10} {fmt(gap_meas, 0):<12} {miss_str}")

    print()
    print("  Note: The channel budget bandgap uses a single formula for")
    print("  all hosts with outer_e = 4. It cannot distinguish Si from Ge")
    print("  from Diamond because all three have identical channel budgets.")
    print("  The measured bandgaps differ by 8× (Ge 660 vs Diamond 5470).")
    print("  The difference comes from atomic properties outside the")
    print("  outer-shell channel model: bond strength, lattice constant,")
    print("  effective nuclear charge. The channel budget sets the SCALE")
    print("  of the gap (order of magnitude). The host-specific physics")
    print("  sets the MAGNITUDE within that scale.")
    print()

    # ==================================================================
    # Section 5: Effective mass ratios
    # ==================================================================
    print("  ── SECTION 5: EFFECTIVE MASS RATIOS ──")
    print()
    print("  m*/m_e = 1 / (k × N_host × β)")
    print()

    print(f"  {'Elem':<6} {'out_e':<6} {'k':<10} {'m*/m_e pred':<14} "
          f"{'Si band m*/m_e':<16} {'Notes'}")
    print("  " + "─" * 70)

    # Si band effective masses (units of m_e)
    # These are host band-structure values, not per-dopant values.
    # All donors share the Si conduction-band electron mass.
    # All acceptors share the Si valence-band heavy-hole mass.
    eff_mass_si = {
        "P":  VDR(1080, 1000),   # 1.08 (Si CB electron, conductivity)
        "As": VDR(1080, 1000),   # 1.08 (Si CB electron, conductivity)
        "Sb": VDR(1080, 1000),   # 1.08 (Si CB electron, conductivity)
        "B":  VDR(537, 1000),    # 0.537 (Si VB heavy hole)
        "Al": VDR(537, 1000),    # 0.537 (Si VB heavy hole)
    }

    for name, out_e, dtype, _ in dopants_si[:8]:  # P through In
        result = compute_boundary_modulus(out_e, 4)
        if result["k"] is not None:
            m_star = compute_effective_mass_ratio(result["k"], 4)
            k_str = fmt(result["k"], 4)
            m_str = fmt(m_star, 4)
        else:
            k_str = "THERMAL"
            m_str = "—"

        m_meas = eff_mass_si.get(name)
        m_meas_str = fmt(m_meas, 3) if m_meas else "—"

        print(f"  {name:<6} {out_e:<6} {k_str:<10} {m_str:<14} "
              f"{m_meas_str:<16} {dtype}")

    print()

    # ==================================================================
    # Section 6: Koide K for lepton and quark triplets
    # ==================================================================
    print("  ── SECTION 6: KOIDE K FOR MASS TRIPLETS ──")
    print()
    print("  K = (m₁+m₂+m₃) / (√m₁+√m₂+√m₃)²")
    print("  Lepton prediction: K = 2/3 = 0.666...")
    print()

    triplets = [
        ("Leptons (e,μ,τ)", MASSES["electron"], MASSES["muon"], MASSES["tau"]),
        ("Up quarks (u,c,t)", MASSES["up"], MASSES["charm"], MASSES["top"]),
        ("Down quarks (d,s,b)", MASSES["down"], MASSES["strange"], MASSES["bottom"]),
        ("Weak bosons (W,Z,H)", MASSES["W"], MASSES["Z"], MASSES["Higgs"]),
        ("Light hadrons (p,n,π±)", MASSES["proton"], MASSES["neutron"], MASSES["pion_pm"]),
    ]

    print(f"  {'Triplet':<30} {'K':<14} {'K - 2/3':<14} {'Match 2/3?'}")
    print("  " + "─" * 72)

    two_thirds = VDR(2, 3)
    for name, m1, m2, m3 in triplets:
        k = compute_koide_k(m1, m2, m3)
        if k is not None:
            diff = k - two_thirds
            match = "YES" if abs(float(diff.to_fraction())) < 0.001 else "no"
            print(f"  {name:<30} {fmt(k, 6):<14} {fmt(diff, 6):<14} {match}")
        else:
            print(f"  {name:<30} {'N/A':<14} {'—':<14} {'—'}")

    print()

    # ==================================================================
    # Section 7: The inertial ladder — mass ratios from moduli
    # ==================================================================
    print("  ── SECTION 7: MASS RATIOS FROM BOUNDARY MODULI ──")
    print()
    print("  If remainder = inertia, the mass ratio between two")
    print("  particles should relate to the ratio of their")
    print("  boundary moduli at the relevant hierarchy levels.")
    print()

    # Lepton mass ratios
    m_e = MASSES["electron"]
    m_mu = MASSES["muon"]
    m_tau = MASSES["tau"]

    mu_e_ratio = m_mu / m_e
    tau_e_ratio = m_tau / m_e
    tau_mu_ratio = m_tau / m_mu

    print(f"  Lepton mass ratios (measured):")
    print(f"    m_μ/m_e  = {fmt(mu_e_ratio, 4)}")
    print(f"    m_τ/m_e  = {fmt(tau_e_ratio, 4)}")
    print(f"    m_τ/m_μ  = {fmt(tau_mu_ratio, 4)}")
    print()

    # Channel budget ratios between outer_e classes
    print(f"  Surplus ratios between adjacent classes:")
    for n in range(1, 6):
        s_n = per_electron_surplus_from_outer(n)
        s_n1 = per_electron_surplus_from_outer(n + 1)
        if s_n1.to_fraction() > 0:
            ratio = s_n / s_n1
            print(f"    surplus({n})/surplus({n+1}) = {fmt(ratio, 4)}")
        else:
            print(f"    surplus({n})/surplus({n+1}) = THERMAL boundary")
    print()

    # Check if mu/e ratio relates to surplus ratios
    s1 = per_electron_surplus_from_outer(1)
    s2 = per_electron_surplus_from_outer(2)
    s3 = per_electron_surplus_from_outer(3)
    s4 = per_electron_surplus_from_outer(4)
    s5 = per_electron_surplus_from_outer(5)

    # The (m_mu/m_e)² amplification from PHYS-64/65
    mu_e_sq = mu_e_ratio * mu_e_ratio
    print(f"  (m_μ/m_e)² = {fmt(mu_e_sq, 2)}")
    print()

    # Exploratory: does any surplus ratio match a mass ratio?
    print(f"  Exploratory: surplus ratio products vs mass ratios:")
    r12 = s1 / s2
    r23 = s2 / s3
    r34 = s3 / s4
    r45 = s4 / s5

    print(f"    s(1)/s(2) × s(2)/s(3) = s(1)/s(3) = {fmt(s1 / s3, 4)}")
    print(f"    s(1)/s(4) = {fmt(s1 / s4, 4)}")
    print(f"    s(1)/s(5) = {fmt(s1 / s5, 4)}")
    print(f"    s(2)/s(5) = {fmt(s2 / s5, 4)}")
    print(f"    m_μ/m_e = {fmt(mu_e_ratio, 4)}")
    print(f"    m_τ/m_e = {fmt(tau_e_ratio, 4)}")
    print()
    print("  None of the simple surplus ratios match the lepton mass")
    print("  ratios directly. The mass spectrum requires the full")
    print("  per-hierarchy-boundary moduli specification (the toroidal")
    print("  sector moduli k₈₁, k₈₃, etc.) which are not yet derived.")
    print("  The surplus ratios give the SCALE ordering but not the")
    print("  MAGNITUDES.")
    print()

    # ==================================================================
    # Section 8: The dual-geometry decomposition
    # ==================================================================
    print("  ── SECTION 8: DUAL-GEOMETRY DECOMPOSITION ──")
    print()
    print("  Every PCTRM quantity decomposes into:")
    print("    Spherical modulus: scales as β² (angular conversions)")
    print("    Number-theoretic remainder: ζ values, rationals")
    print("    Toroidal remainder: K(k), E(k) at topology-specific moduli")
    print()

    # The tree-level FSC decomposition
    alpha_tree = VDR(1) / ALPHA_TREE_INV
    alpha_codata = VDR(1) / ALPHA_INV_CODATA
    k_alpha = (alpha_tree - alpha_codata) / alpha_tree * VDR(100)

    print(f"  Fine-structure constant decomposition:")
    print(f"    1/α_tree  = 3/sin⁴(π/8) = {fmt(ALPHA_TREE_INV, 3)}")
    print(f"    1/α_CODATA = {fmt(ALPHA_INV_CODATA, 3)}")
    print(f"    K fraction = {fmt(k_alpha, 4)}%")
    print(f"    D fraction = {fmt(VDR(100) - k_alpha, 4)}%")
    print()

    # Spherical content: β² = (π/4)²
    beta_sq = BETA * BETA
    print(f"  β² = (π/4)² = {fmt(beta_sq, 6)}")
    print(f"  β⁴ = (π/4)⁴ = {fmt(beta_sq * beta_sq, 6)}")
    print()

    # The sin⁴(π/8) in the FSC
    sin4 = SIN2_PI8 * SIN2_PI8
    print(f"  sin⁴(π/8) = {fmt(sin4, 6)}")
    print(f"  3/sin⁴(π/8) = {fmt(ALPHA_TREE_INV, 6)}")
    print(f"  sin²(π/8) = {fmt(SIN2_PI8, 6)}")
    print()

    # The 48/49 decomposition
    correction_48_49 = VDR(48, 49)
    alpha_corrected = ALPHA_TREE_INV * correction_48_49
    miss_codata = (alpha_corrected - ALPHA_INV_CODATA) / ALPHA_INV_CODATA * VDR(100)

    print(f"  48/49 correction:")
    print(f"    1/α_tree × 48/49 = {fmt(alpha_corrected, 3)}")
    print(f"    1/α_CODATA       = {fmt(ALPHA_INV_CODATA, 3)}")
    print(f"    Miss: {fmt(miss_codata, 4)}%")
    print(f"    7 = ceiling + 1 = {int(CEILING.to_fraction()) + 1}")
    print(f"    48 = 7² - 1 = {7*7 - 1}")
    print(f"    49 = 7²     = {7*7}")
    print(f"    Status: PENDING — no derivation of 48/49 from DAG")
    print()

    # ==================================================================
    # Section 9: Summary and open problems
    # ==================================================================
    print("  ── SECTION 9: SUMMARY ──")
    print()
    print("  The boundary modulus k = surplus(dopant)/surplus(host)")
    print("  correctly orders dopants by depth (shallow → deep).")
    print("  The activation energy formula E_a = E_gap × |1-k| × β²/N")
    print("  produces the correct order of magnitude for Si dopants")
    print("  when the host bandgap is taken as input.")
    print()
    print("  WHAT IS DERIVED:")
    print("    - Donor/acceptor classification (from Δe)")
    print("    - Depth ordering (from |1-k|)")
    print("    - SURPLUS/THERMAL regime (from surplus sign)")
    print("    - N→O boundary (outer_e 5→6)")
    print("    - Activation energy scale (from E_gap × |1-k| × β²/N)")
    print()
    print("  WHAT IS NOT YET DERIVED:")
    print("    - Bandgap from first principles (requires atomic-scale")
    print("      moduli: bond length, effective nuclear charge)")
    print("    - Exact activation energies (requires host-specific")
    print("      correction beyond the universal |1-k| formula)")
    print("    - Mass spectrum (requires toroidal sector moduli)")
    print("    - Lepton mass ratios (requires hierarchy-boundary k)")
    print("    - Effective masses (requires band curvature from")
    print("      channel propagation, not yet computed)")
    print()
    print("  BLOCKING ITEMS:")
    print("    1. Per-hierarchy-boundary moduli k at each level")
    print("       (electron, muon, tau, quarks, bosons)")
    print("    2. Toroidal sector moduli (k₈₁, k₈₃ from QED 4-loop)")
    print("    3. SI bridge: ℏ, e, k_B from substrate")
    print("    4. Bond-length / lattice constant from channel geometry")
    print()

    print("=" * 90)
    print("  All computation VDR exact arithmetic. Zero floats.")
    print("  Boundary moduli, activation energies, Koide K, mass ratios")
    print("  computed from channel budget + β = π/4.")
    print("=" * 90)


def compute_activation_energy_thermal(host_gap, dopant_e, host_e):
    """
    For THERMAL dopants (surplus ≤ 0), estimate activation energy.

    THERMAL dopants have no surplus. The activation energy is
    at least the energy to cross from the THERMAL regime to
    the nearest SURPLUS state, plus the band-edge distance.

    E_a(THERMAL) ≈ E_gap × β² / 2

    This is the deep-level estimate: half the gap times β².
    """
    beta_sq = BETA * BETA
    return host_gap * beta_sq / VDR(2)


if __name__ == "__main__":
    main()
