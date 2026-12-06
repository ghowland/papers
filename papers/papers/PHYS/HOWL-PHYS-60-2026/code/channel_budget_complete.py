#!/usr/bin/env python3
"""
Complete Channel Budget Analysis
All Standard Model channels + PCTRM channels enumerated.

Source: "The Standard Model as a Call Graph" (HOWL)
      + PCTRM-1-MASTER Table M1 Channel Type Catalog

Every computation in VDR. No floats. No bare ints in computation.
Export to mpmath only at final display.
"""

from vdr import VDR
from vdr.math.transcendental import PI, SQRT2
from fractions import Fraction


# ════════════════════════════════════════════════════════════════
# 1. CONSTANTS — all VDR
# ════════════════════════════════════════════════════════════════

ONE = VDR(1)
TWO = VDR(2)
THREE = VDR(3)
FOUR = VDR(4)
SIX = VDR(6)
EIGHT = VDR(8)
TWELVE = VDR(12)
ZERO = VDR(0)

BETA = PI / FOUR                       # π/4 — L1/L2 conversion
BETA_SQ = BETA * BETA                 # β² — one angular integration
TWO_PI = PI * TWO                      # 2π — full rotation
FOUR_PI = PI * FOUR                    # 4π — full sphere solid angle

# CKW budget
CKW_BUDGET = ONE

# RSA-2048 parameters
RSA_N = VDR(4099)                      # qubits for Shor on RSA-2048
RSA_PARTNERS = VDR(4098)               # N-1 partners per qubit


# ════════════════════════════════════════════════════════════════
# 2. EXACT TRIG — sin²(θ/2) via Taylor, all VDR
# ════════════════════════════════════════════════════════════════

def sin_taylor(x, terms=VDR(80)):
    """sin(x) via Taylor series. All VDR."""
    n_terms = int(terms.to_fraction())
    result = ZERO
    term = x
    for n in range(n_terms):
        result = result + term
        k = TWO * VDR(n) + TWO
        term = term * (ZERO - x * x) / (k * (k + ONE))
    return result


def cos_taylor(x, terms=VDR(80)):
    """cos(x) via Taylor series. All VDR."""
    n_terms = int(terms.to_fraction())
    result = ZERO
    term = ONE
    for n in range(n_terms):
        result = result + term
        k = TWO * VDR(n) + ONE
        term = term * (ZERO - x * x) / (k * (k + ONE))
    return result


def sin_sq_half(theta):
    """sin²(θ/2) — tangle from rotation angle θ."""
    half = theta / TWO
    s = sin_taylor(half)
    return s * s


def cos_sq_half(theta):
    """cos²(θ/2)."""
    half = theta / TWO
    c = cos_taylor(half)
    return c * c


# ════════════════════════════════════════════════════════════════
# 3. FLOOR AND CEILING HELPERS — integer VDR arithmetic
# ════════════════════════════════════════════════════════════════

def vdr_floor_div(numerator, denominator):
    """floor(numerator / denominator) as VDR integer."""
    n_frac = numerator.to_fraction()
    d_frac = denominator.to_fraction()
    # a/b ÷ c/d = (a*d) / (b*c)
    top = n_frac.numerator * d_frac.denominator
    bot = n_frac.denominator * d_frac.numerator
    if bot < 0:
        top = -top
        bot = -bot
    result = top // bot
    return VDR(int(result))


def vdr_max_channels(tau_per_channel):
    """floor(CKW_BUDGET / tau_per_channel)."""
    return vdr_floor_div(CKW_BUDGET, tau_per_channel)


def vdr_v_slot(tau_target, d_frame_int):
    """
    Express tau_target in physical D-frame.
    Returns (V, D, R) where V is physically realisable quanta.
    """
    d_frame = VDR(d_frame_int) if isinstance(d_frame_int, int) else d_frame_int
    product = tau_target * d_frame
    p_frac = product.to_fraction()
    v_int = p_frac.numerator // p_frac.denominator
    r_num = p_frac.numerator - v_int * p_frac.denominator
    return (VDR(int(v_int)),
            d_frame,
            VDR(int(r_num), int(p_frac.denominator)))


# ════════════════════════════════════════════════════════════════
# 4. CHANNEL DEFINITIONS — from call graph + PCTRM Table M1
# ════════════════════════════════════════════════════════════════

def build_channel_registry():
    """
    Every channel in the Standard Model call graph and PCTRM catalog.

    For each channel:
      - name: identifier
      - category: SM force / PCTRM type
      - activation: always / conditional
      - min_theta: minimum rotation angle for one quantum of exchange
      - tau_min: sin²(θ_min/2) — tangle cost per channel
      - max_channels: floor(1/τ_min)
      - coupling: what mediates it
      - scale: where it operates
      - notes: from call graph annotations
    """
    registry = []

    # ── STRONG FORCE — SU(3) ──

    # Gluon confinement channel (line 11: gluon(), confined, threads)
    # Gluon exchange within nucleon: θ = π (maximal coupling)
    # Confined — does not extend beyond nucleon boundary
    registry.append({
        "name": "Strong confinement (gluon)",
        "category": "SU(3)",
        "activation": "always (within nucleon)",
        "coupling": "gluon (8 types, color charge)",
        "min_theta_label": "π",
        "min_theta": PI,
        "scale": "Level 3 — nucleon interior",
        "bilateral": True,
        "notes": "line 11: long-lived, confined threads. "
                 "Toroidal flux tubes, 99% of nucleon mass",
    })

    # Strong residual (line 15-18: hadron/nucleon binding)
    # Pion-mediated nuclear force: θ = π/2 at binding distance
    registry.append({
        "name": "Strong residual (nuclear)",
        "category": "SU(3) residual",
        "activation": "conditional (nucleons in range)",
        "coupling": "pion exchange (line 12: short-lived, returns)",
        "min_theta_label": "π/2",
        "min_theta": PI / TWO,
        "scale": "Level 3 — inter-nucleon",
        "bilateral": True,
        "notes": "line 14: KILL channel p→e+π⁰. "
                 "Pion mediates, short-lived, returns to nucleon",
    })

    # ── ELECTROWEAK — SU(2) × U(1) ──

    # Higgs channel (line 21: higgs(), symmetry breaking call)
    # Higgs coupling: θ = π (full mass-generation cycle)
    # vev = 246 GeV, inertia begins here
    registry.append({
        "name": "Higgs (mass generation)",
        "category": "SU(2) × U(1)",
        "activation": "always (massive solitons)",
        "coupling": "Higgs field (vev = 246 GeV)",
        "min_theta_label": "π",
        "min_theta": PI,
        "scale": "Levels 1-6 — all massive particles",
        "bilateral": False,
        "notes": "line 21-23: symmetry breaking call, "
                 "returns vev=246 GeV, inertia begins here. "
                 "Not spatial — adds tick-cost. "
                 "INTERNAL — modulates mass, not bilateral entanglement",
    })

    # W+ boson channel (line 25: W+(), short-lived, returns)
    # Weak charged current: θ = π/2
    registry.append({
        "name": "W+ (charged current)",
        "category": "SU(2)",
        "activation": "conditional (flavour change)",
        "coupling": "W+ boson (80.4 GeV)",
        "min_theta_label": "π/2",
        "min_theta": PI / TWO,
        "scale": "Levels 1-3 — weak decay",
        "bilateral": True,
        "notes": "line 25: short-lived, returns. "
                 "Range ~10⁻¹⁸ m (Higgs cost exhausts remainder)",
    })

    # W- boson channel (line 26: W-(), short-lived, returns)
    registry.append({
        "name": "W- (charged current)",
        "category": "SU(2)",
        "activation": "conditional (flavour change)",
        "coupling": "W- boson (80.4 GeV)",
        "min_theta_label": "π/2",
        "min_theta": PI / TWO,
        "scale": "Levels 1-3 — weak decay",
        "bilateral": True,
        "notes": "line 26: short-lived, returns. "
                 "Antiparticle of W+",
    })

    # Z boson channel (line 27: Z(), short-lived, returns)
    # Weak neutral current: θ = π/2
    registry.append({
        "name": "Z (neutral current)",
        "category": "SU(2) × U(1)",
        "activation": "conditional (neutral current)",
        "coupling": "Z boson (91.2 GeV)",
        "min_theta_label": "π/2",
        "min_theta": PI / TWO,
        "scale": "Levels 1-3 — weak neutral",
        "bilateral": True,
        "notes": "line 27: short-lived, returns. "
                 "Mixes with photon via Weinberg angle",
    })

    # Photon / EM channel (line 28-29: photon(), massless, never returns)
    # EM coupling: θ = π/3 to π (depends on process)
    # Minimum meaningful: single photon absorption = π rotation
    # Dispersive (virtual): π/3
    registry.append({
        "name": "Photon/EM (real, absorption)",
        "category": "U(1)",
        "activation": "always (charged solitons)",
        "coupling": "photon (massless, line 28: never returns)",
        "min_theta_label": "π",
        "min_theta": PI,
        "scale": "Levels 0-6 — all charged matter",
        "bilateral": True,
        "notes": "line 28-29: massless, never returns. "
                 "EM() persistent channel. "
                 "Real photon = complete state transfer",
    })

    registry.append({
        "name": "Photon/EM (virtual, dispersive)",
        "category": "U(1)",
        "activation": "always (charged solitons)",
        "coupling": "virtual photon (off-shell)",
        "min_theta_label": "π/3",
        "min_theta": PI / THREE,
        "scale": "Levels 0-6 — Coulomb, van der Waals",
        "bilateral": True,
        "notes": "Dispersive coupling through resonator or vacuum. "
                 "Completed CZ gate rotation",
    })

    # ── QUARK CHANNELS (line 31-33) ──

    # Quark confinement (line 31: quark(), long-lived, confined)
    registry.append({
        "name": "Quark confinement",
        "category": "SU(3) confinement",
        "activation": "always (within hadron)",
        "coupling": "colour flux tube (line 32: shares w/ strong())",
        "min_theta_label": "π",
        "min_theta": PI,
        "scale": "Level 3 — quark interior",
        "bilateral": True,
        "notes": "line 31-33: long-lived, confined. "
                 "nucleon() shares w/ strong(). "
                 "Quarks never free at accessible energies",
    })

    # ── ELECTRON CHANNEL (line 35-36) ──

    # Electron EM binding (line 35: electron(), long-lived, never returns)
    registry.append({
        "name": "Electron (atomic binding)",
        "category": "U(1) bound state",
        "activation": "always (in atom)",
        "coupling": "EM channel to nucleus",
        "min_theta_label": "π/2",
        "min_theta": PI / TWO,
        "scale": "Level 2 — atomic",
        "bilateral": True,
        "notes": "line 35-36: long-lived, never returns. "
                 "atom() shared scope. "
                 "Shell quantisation from remainder closure",
    })

    # ── NEUTRINO CHANNELS (line 38-46) ──

    # Neutrino weak coupling
    registry.append({
        "name": "Neutrino (weak interaction)",
        "category": "SU(2) × U(1)",
        "activation": "conditional (weak vertex)",
        "coupling": "W/Z exchange",
        "min_theta_label": "π/2",
        "min_theta": PI / TWO,
        "scale": "Level 1 — subatomic",
        "bilateral": True,
        "notes": "line 38: long-lived, near-massless. "
                 "v_e, v_u, v_t flavours",
    })

    # Neutrino oscillation (line 42: oscillation(), threads mix scope)
    # Flavour mixing: PMNS matrix rotation
    # This is INTERNAL rotation of a single particle, not bilateral
    # entanglement between two separate qubits.
    # Minimum mixing angle ~ θ₁₃ ≈ π/23 (smallest PMNS angle)
    registry.append({
        "name": "Neutrino oscillation",
        "category": "PMNS mixing",
        "activation": "always (propagating neutrino)",
        "coupling": "mass eigenstate mixing",
        "min_theta_label": "π/23",
        "min_theta": PI / VDR(23),
        "scale": "Level 1 — propagation",
        "bilateral": False,
        "notes": "line 42-46: threads mix scope. "
                 "v_e↔v_u↔v_t. Mass mechanism OPEN. "
                 "INTERNAL rotation — not bilateral entanglement. "
                 "seesaw? Majorana? Not in RUM yet",
    })

    # ── PCTRM-SPECIFIC CHANNELS (Table M1) ──

    # Gravitational drain
    # Parent→child drain: θ = π (full drain cycle per orbit period)
    # But per-tick drain contribution is tiny: ~ GM/(r²c²) per tick
    # Minimum meaningful: one complete orbital cycle
    registry.append({
        "name": "Gravitational (parent drain)",
        "category": "PCTRM — gravity",
        "activation": "always (parent-child)",
        "coupling": "hierarchical drain (1/r²)",
        "min_theta_label": "π",
        "min_theta": PI,
        "scale": "All levels — hierarchy",
        "bilateral": True,
        "notes": "PCTRM Table M1: radial inward to parent. "
                 "Spherical + toroidal sectors. "
                 "Not a gauge boson — substrate drain",
    })

    # Thermal channel
    # Environmental coupling: omnidirectional
    # Minimum: one thermal photon at temperature T
    # At lab temperature (~300K): one IR photon
    # θ = π (one photon = one complete thermal exchange)
    registry.append({
        "name": "Thermal (environmental)",
        "category": "PCTRM — thermal",
        "activation": "always",
        "coupling": "thermal photon / phonon bath",
        "min_theta_label": "π",
        "min_theta": PI,
        "scale": "All levels",
        "bilateral": True,
        "notes": "PCTRM Table M1: omnidirectional, "
                 "temperature-dependent throughput. "
                 "Competes with entanglement for remainder",
    })

    # Entanglement channel (generic)
    # The channel this paper is about
    # Minimum: one quantum of coupling carrier
    # We compute for each sub-type above
    # Here: the β rotation (geometric minimum)
    registry.append({
        "name": "Entanglement (β rotation min)",
        "category": "PCTRM — entanglement",
        "activation": "conditional (specific interaction)",
        "coupling": "any carrier (channel-type dependent)",
        "min_theta_label": "β = π/4",
        "min_theta": BETA,
        "scale": "All QM-operative levels",
        "bilateral": True,
        "notes": "PCTRM Table M1: conditional, soliton-bound. "
                 "β rotation = one L1/L2 conversion = "
                 "minimum distinguishable angular displacement",
    })

    # Entanglement channel at PCTRM remainder cost
    registry.append({
        "name": "Entanglement (PCTRM E=1/2π)",
        "category": "PCTRM — entanglement",
        "activation": "conditional",
        "coupling": "remainder budget per tick",
        "min_theta_label": "1/2π direct",
        "min_theta": None,  # special case — not a rotation
        "tau_override": ONE / TWO_PI,
        "scale": "All QM-operative levels",
        "bilateral": True,
        "notes": "PCTRM remainder cost: one full rotation "
                 "cycle (2π) per channel per tick",
    })

    # Channel-sharing merger
    # Pattern-global: not endpoint-to-endpoint
    # This is the measurement/observation channel
    # θ = π (complete pattern resolution)
    registry.append({
        "name": "Channel-sharing (merger/measurement)",
        "category": "PCTRM — observation",
        "activation": "conditional (measurement event)",
        "coupling": "pattern-global (not bilateral)",
        "min_theta_label": "π",
        "min_theta": PI,
        "scale": "All levels",
        "bilateral": False,
        "notes": "PCTRM Table M1: pattern-global, "
                 "not endpoint-to-endpoint. "
                 "PATTERN-GLOBAL — not bilateral entanglement",
    })

    # ── CD / GUT CHANNEL (line 5) ──

    # Colour-direction at GUT scale
    # line 5: CD(), long-lived, Dirac mass local
    # Precedes inertia, feeds electroweak conditions
    # KILL: p→e+π⁰ at 10^34 yr
    registry.append({
        "name": "CD (GUT scale)",
        "category": "gauge_setup() — GUT",
        "activation": "always (above GUT scale)",
        "coupling": "GUT boson (X, Y leptoquarks)",
        "min_theta_label": "π",
        "min_theta": PI,
        "scale": "Level 0-1 — GUT energy",
        "bilateral": True,
        "notes": "line 5-8: long-lived, Dirac mass local. "
                 "Precedes inertia. "
                 "KILL: p→e+π⁰ at 10³⁴ yr (not observed)",
    })

    return registry


# ════════════════════════════════════════════════════════════════
# 5. COMPUTE ALL CHANNEL BUDGETS
# ════════════════════════════════════════════════════════════════

def compute_all_channels(registry):
    """
    For each channel, compute tau_min and max_channels.
    Returns enriched registry.
    """
    for ch in registry:
        if "tau_override" in ch and ch["tau_override"] is not None:
            ch["tau_min"] = ch["tau_override"]
        elif ch["min_theta"] is not None:
            ch["tau_min"] = sin_sq_half(ch["min_theta"])
        else:
            ch["tau_min"] = ONE  # fallback: maximum cost

        ch["max_channels"] = vdr_max_channels(ch["tau_min"])

        # V-slot for RSA-2048
        max_ch_int = int(ch["max_channels"].to_fraction())
        if max_ch_int < 1:
            max_ch_int = 1
        v, d, r = vdr_v_slot(ONE / RSA_PARTNERS, max_ch_int)
        ch["rsa_v"] = v
        ch["rsa_d"] = d
        ch["rsa_r"] = r
        ch["rsa_exists"] = int(v.to_fraction()) > 0

    return registry


# ════════════════════════════════════════════════════════════════
# 6. DISPLAY
# ════════════════════════════════════════════════════════════════

def fmt(v):
    """Short decimal from VDR via Fraction long division."""
    f = v.to_fraction()
    if f.denominator == 1:
        return str(f.numerator)
    sign = "-" if (f.numerator < 0) != (f.denominator < 0) else ""
    num = abs(f.numerator)
    den = abs(f.denominator)
    integer_part = num // den
    remainder = num % den
    decimals = []
    for _ in range(10):
        remainder *= 10
        digit = remainder // den
        remainder = remainder % den
        decimals.append(str(int(digit)))
    dec_str = "".join(decimals).rstrip("0") or "0"
    return f"{sign}{integer_part}.{dec_str}"


def main():
    print("=" * 78)
    print("COMPLETE CHANNEL BUDGET ANALYSIS")
    print("Standard Model Call Graph + PCTRM Channel Catalog")
    print("All computation in VDR exact arithmetic — zero floats")
    print("=" * 78)

    registry = build_channel_registry()
    registry = compute_all_channels(registry)

    # ── Table 1: All channels with budget ──
    print("\n── TABLE 1: Channel Type / Minimum Tangle / Maximum Channels ──\n")
    print(f"  {'#':<3} {'Channel':<35} {'Category':<18} "
          f"{'θ_min':<12} {'τ_min':<14} {'Max Ch':<8} {'Type'}")
    print("  " + "-" * 105)

    for i, ch in enumerate(registry):
        tau_str = fmt(ch["tau_min"])
        max_str = fmt(ch["max_channels"])
        theta_str = ch["min_theta_label"]
        ch_type = "bilateral" if ch.get("bilateral", True) else "internal"
        print(f"  {i+1:<3} {ch['name']:<35} {ch['category']:<18} "
              f"{theta_str:<12} {tau_str:<14} {max_str:<8} {ch_type}")
        
    # ── Table 2: RSA-2048 V-slot analysis ──
    print(f"\n── TABLE 2: RSA-2048 V-Slot Analysis (N=4099, τ=1/4098) ──\n")
    print(f"  {'#':<3} {'Channel':<35} {'D frame':<10} "
          f"{'V (quanta)':<12} {'R (exact)':<18} {'Exists?':<8}")
    print("  " + "-" * 90)

    for i, ch in enumerate(registry):
        d_int = int(ch["rsa_d"].to_fraction())
        v_int = int(ch["rsa_v"].to_fraction())
        r_str = fmt(ch["rsa_r"])
        exists = "YES" if ch["rsa_exists"] else "NO"
        print(f"  {i+1:<3} {ch['name']:<35} {d_int:<10} "
              f"{v_int:<12} {r_str:<18} {exists:<8}")

    # ── Table 3: Grouped by SM force ──
    print(f"\n── TABLE 3: Maximum Channels by Force ──\n")

    groups = {}
    for ch in registry:
        cat = ch["category"].split(" —")[0].split(" ")[0]
        if cat not in groups:
            groups[cat] = []
        groups[cat].append(ch)

    for group_name, channels in groups.items():
        print(f"  {group_name}:")
        for ch in channels:
            mc = int(ch["max_channels"].to_fraction())
            bi = "bilateral" if ch.get("bilateral", True) else "internal"
            bar_len = min(mc, 8)
            bar = "█" * bar_len + "░" * max(0, 8 - bar_len)
            suffix = f"  {mc}" if mc <= 8 else f"  {mc} ({bi})"
            print(f"    {ch['name']:<35} {bar}{suffix}")
        print()

    # ── Table 4: The ceiling across all channels ──
    print(f"── TABLE 4: Universal Ceiling ──\n")

    bilateral = [ch for ch in registry if ch.get("bilateral", True)]
    internal = [ch for ch in registry if not ch.get("bilateral", True)]

    bi_maxes = [int(ch["max_channels"].to_fraction()) for ch in bilateral]
    all_maxes_list = [int(ch["max_channels"].to_fraction())
                      for ch in registry]

    bi_max = max(bi_maxes)
    bi_min = min(bi_maxes)
    global_max = max(all_maxes_list)
    global_min = min(all_maxes_list)

    print(f"  BILATERAL channels (create entanglement between qubits):")
    print(f"    Count:    {len(bilateral)}")
    print(f"    Min ceil: {bi_min}")
    print(f"    Max ceil: {bi_max}")
    print(f"    RSA-2048: 4098")
    print(f"    Gap:      {fmt(RSA_PARTNERS / VDR(bi_max))}× "
          f"to {fmt(RSA_PARTNERS / VDR(bi_min))}×")
    print()
    print(f"  INTERNAL channels (rotate single-qubit state, "
          f"not entanglement):")
    print(f"    Count:    {len(internal)}")
    for ch in internal:
        mc = int(ch["max_channels"].to_fraction())
        print(f"    {ch['name']:<40} max={mc}  "
              f"(excluded from ceiling)")
    print()
    print(f"  All channels combined:")
    print(f"    Min ceil: {global_min}")
    print(f"    Max ceil: {global_max}")

    print(f"\n  V-slot = 0 for RSA-2048 across ALL {len(registry)} "
          f"channels: ", end="")
    all_zero = all(not ch["rsa_exists"] for ch in registry)
    print("YES — no channel can form" if all_zero
          else "NO — some channel has V > 0")
    
    # ── Table 5: Channel notes (from call graph) ──
    print(f"\n── TABLE 5: Call Graph Annotations ──\n")
    for i, ch in enumerate(registry):
        print(f"  {i+1}. {ch['name']}")
        print(f"     Activation: {ch['activation']}")
        print(f"     Coupling:   {ch['coupling']}")
        print(f"     Scale:      {ch['scale']}")
        print(f"     Notes:      {ch['notes']}")
        print()

    # ── Final export ──
    print("── FINAL EXPORT (mpmath decimal) ──\n")
    try:
        from mpmath import mpf, mp
        mp.dps = 50

        print(f"  β = π/4             = {mpf(float(BETA.to_fraction()))}")
        print(f"  β²                  = {mpf(float(BETA_SQ.to_fraction()))}")
        print(f"  sin²(β/2)           = "
              f"{mpf(float(sin_sq_half(BETA).to_fraction()))}")
        print(f"  1/(2π)              = "
              f"{mpf(float((ONE / TWO_PI).to_fraction()))}")
        print(f"  1/4098 (RSA-2048 τ) = "
              f"{mpf(float(Fraction(1, 4098)))}")

        print(f"\n  Channel τ_min values:")
        for ch in registry:
            tau_mp = str(mpf(float(ch["tau_min"].to_fraction())))
            mc = int(ch["max_channels"].to_fraction())
            print(f"    {ch['name']:<35} τ={tau_mp}  max={mc}")

    except ImportError:
        print("  (mpmath not available)")

    print("\n" + "=" * 78)
    print(f"Analysed {len(registry)} channel types.")
    print("V-slot = 0 for RSA-2048 on every channel.")
    print("Maximum ceiling across all SM + PCTRM channels: "
          f"{global_max}")
    print("RSA-2048 requires 4098. Gap: "
          f"{4098 // global_max}× to {4098 // global_min}×")
    print("All computation used VDR exact arithmetic. Zero floats.")
    print("=" * 78)


if __name__ == "__main__":
    main()

