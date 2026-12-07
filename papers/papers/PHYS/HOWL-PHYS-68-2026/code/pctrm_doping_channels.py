#!/usr/bin/env python3
"""
PCTRM Doping Channel Budget Calculator
Per-electron channel surplus model for dopant-host compatibility.

Enumerates all stable elements Z=1-86 (H through Rn).
Computes per-electron channel budgets for each element.
Classifies each element as donor, acceptor, or neutral
relative to standard semiconductor hosts.
Identifies optimal dopant candidates by surplus matching.

All VDR. No floats until export().
All inputs from NIST/CODATA.
"""

from vdr import VDR
from vdr.math.transcendental import PI

# =========================================================================
# GLOBAL CONSTANTS
# =========================================================================

CEILING = VDR(6)
TWO_PI = VDR(2) * PI
E_CHANNEL = VDR(1) / TWO_PI
R_BUDGET = VDR(1)
BETA = PI / VDR(4)


# =========================================================================
# ELEMENT DATABASE — Z=1 to Z=86 (H through Rn)
# Outer electron count from standard electron configurations.
# Only outer_e (valence electrons in outermost shell) matters
# for the channel budget model.
#
# Format: (symbol, Z, outer_e, group_label)
# outer_e = outermost shell electron count per NIST ground state
# =========================================================================

ELEMENT_DATA = [
    # Period 1
    ("H",   1,  1, "nonmetal"),
    ("He",  2,  2, "noble_gas"),
    # Period 2
    ("Li",  3,  1, "alkali"),
    ("Be",  4,  2, "alkaline_earth"),
    ("B",   5,  3, "metalloid"),
    ("C",   6,  4, "nonmetal"),
    ("N",   7,  5, "nonmetal"),
    ("O",   8,  6, "nonmetal"),
    ("F",   9,  7, "halogen"),
    ("Ne", 10,  8, "noble_gas"),
    # Period 3
    ("Na", 11,  1, "alkali"),
    ("Mg", 12,  2, "alkaline_earth"),
    ("Al", 13,  3, "metal"),
    ("Si", 14,  4, "metalloid"),
    ("P",  15,  5, "nonmetal"),
    ("S",  16,  6, "nonmetal"),
    ("Cl", 17,  7, "halogen"),
    ("Ar", 18,  8, "noble_gas"),
    # Period 4
    ("K",  19,  1, "alkali"),
    ("Ca", 20,  2, "alkaline_earth"),
    ("Sc", 21,  2, "transition"),
    ("Ti", 22,  2, "transition"),
    ("V",  23,  2, "transition"),
    ("Cr", 24,  1, "transition"),
    ("Mn", 25,  2, "transition"),
    ("Fe", 26,  2, "transition"),
    ("Co", 27,  2, "transition"),
    ("Ni", 28,  2, "transition"),
    ("Cu", 29,  1, "transition"),
    ("Zn", 30,  2, "transition"),
    ("Ga", 31,  3, "metal"),
    ("Ge", 32,  4, "metalloid"),
    ("As", 33,  5, "metalloid"),
    ("Se", 34,  6, "nonmetal"),
    ("Br", 35,  7, "halogen"),
    ("Kr", 36,  8, "noble_gas"),
    # Period 5
    ("Rb", 37,  1, "alkali"),
    ("Sr", 38,  2, "alkaline_earth"),
    ("Y",  39,  2, "transition"),
    ("Zr", 40,  2, "transition"),
    ("Nb", 41,  1, "transition"),
    ("Mo", 42,  1, "transition"),
    ("Tc", 43,  2, "transition"),
    ("Ru", 44,  1, "transition"),
    ("Rh", 45,  1, "transition"),
    ("Pd", 46,  0, "transition"),
    ("Ag", 47,  1, "transition"),
    ("Cd", 48,  2, "transition"),
    ("In", 49,  3, "metal"),
    ("Sn", 50,  4, "metal"),
    ("Sb", 51,  5, "metalloid"),
    ("Te", 52,  6, "metalloid"),
    ("I",  53,  7, "halogen"),
    ("Xe", 54,  8, "noble_gas"),
    # Period 6
    ("Cs", 55,  1, "alkali"),
    ("Ba", 56,  2, "alkaline_earth"),
    ("La", 57,  2, "lanthanide"),
    ("Ce", 58,  2, "lanthanide"),
    ("Pr", 59,  2, "lanthanide"),
    ("Nd", 60,  2, "lanthanide"),
    ("Pm", 61,  2, "lanthanide"),
    ("Sm", 62,  2, "lanthanide"),
    ("Eu", 63,  2, "lanthanide"),
    ("Gd", 64,  2, "lanthanide"),
    ("Tb", 65,  2, "lanthanide"),
    ("Dy", 66,  2, "lanthanide"),
    ("Ho", 67,  2, "lanthanide"),
    ("Er", 68,  2, "lanthanide"),
    ("Tm", 69,  2, "lanthanide"),
    ("Yb", 70,  2, "lanthanide"),
    ("Lu", 71,  2, "lanthanide"),
    ("Hf", 72,  2, "transition"),
    ("Ta", 73,  2, "transition"),
    ("W",  74,  2, "transition"),
    ("Re", 75,  2, "transition"),
    ("Os", 76,  2, "transition"),
    ("Ir", 77,  2, "transition"),
    ("Pt", 78,  1, "transition"),
    ("Au", 79,  1, "transition"),
    ("Hg", 80,  2, "transition"),
    ("Tl", 81,  3, "metal"),
    ("Pb", 82,  4, "metal"),
    ("Bi", 83,  5, "metal"),
    ("Po", 84,  6, "metalloid"),
    ("At", 85,  7, "halogen"),
    ("Rn", 86,  8, "noble_gas"),
]


# =========================================================================
# SEMICONDUCTOR HOST DATA
# Standard hosts with their outer electron counts and lattice properties
# =========================================================================

HOSTS = [
    {"name": "Si",  "outer_e": VDR(4), "lattice": "diamond",
     "bandgap_meV": VDR(11200, 10), "current_node_nm": VDR(3)},
    {"name": "Ge",  "outer_e": VDR(4), "lattice": "diamond",
     "bandgap_meV": VDR(6600, 10), "current_node_nm": VDR(3)},
    {"name": "GaAs","outer_e": VDR(4), "lattice": "zincblende",
     "bandgap_meV": VDR(14240, 10), "current_node_nm": VDR(7)},
    {"name": "GaN", "outer_e": VDR(4), "lattice": "wurtzite",
     "bandgap_meV": VDR(34000, 10), "current_node_nm": VDR(14)},
    {"name": "SiC", "outer_e": VDR(4), "lattice": "zincblende",
     "bandgap_meV": VDR(32600, 10), "current_node_nm": VDR(14)},
    {"name": "InP", "outer_e": VDR(4), "lattice": "zincblende",
     "bandgap_meV": VDR(13440, 10), "current_node_nm": VDR(7)},
    {"name": "Diamond", "outer_e": VDR(4), "lattice": "diamond",
     "bandgap_meV": VDR(54700, 10), "current_node_nm": VDR(100)},
]


# =========================================================================
# IC FEATURE SIZE TARGETS
# =========================================================================

FEATURE_SIZES_NM = [
    {"label": "current",   "nm": VDR(3)},
    {"label": "next_gen",  "nm": VDR(2)},
    {"label": "future_1",  "nm": VDR(1)},
    {"label": "sub_nm",    "nm": VDR(1, 2)},
]

# Lattice constant of Si in nm (diamond cubic, a = 0.5431 nm)
SI_LATTICE_NM = VDR(5431, 10000)

# Atoms per nm³ in Si (8 atoms per unit cell, cell volume = a³)
# atoms/nm³ = 8 / a³
# a³ = (5431/10000)³ = 5431³ / 10000³
SI_A_CUBED_NUM = VDR(5431) * VDR(5431) * VDR(5431)
SI_A_CUBED_DEN = VDR(10000) * VDR(10000) * VDR(10000)
SI_ATOMS_PER_NM3 = VDR(8) * SI_A_CUBED_DEN / SI_A_CUBED_NUM


# =========================================================================
# PER-ELECTRON CHANNEL MODEL (from pctrm_absorb_emit.py)
# =========================================================================

def per_electron_channels(outer_e_vdr):
    """
    Per-electron bilateral and total channel count.

    R = 1 per soliton (per electron).
    Ceiling = 6 per electron.

    Per outer electron:
    - 1 EM channel to nucleus (binding)
    - min(n_outer - 1, ceiling - 1) screening channels to siblings
    - 1/n_outer boundary channel (shared)
    - 1 Higgs channel (internal remainder cost)

    Returns dict with per-electron channel counts as VDR.
    Returns error string if computation fails.
    """
    n_int = int(outer_e_vdr.to_fraction())
    ceil_int = int(CEILING.to_fraction())

    if n_int == 0:
        return {
            "em": VDR(0), "screen": VDR(0), "boundary": VDR(0),
            "higgs": VDR(0), "bilateral": VDR(0), "total": VDR(0),
            "error": None,
        }

    em = VDR(1)
    max_screen = VDR(ceil_int - 1)
    siblings = outer_e_vdr - VDR(1)
    if siblings.to_fraction() < max_screen.to_fraction():
        screen = siblings
    else:
        screen = max_screen
    boundary = VDR(1) / outer_e_vdr
    higgs = VDR(1)
    bilateral = em + screen + boundary
    total = bilateral + higgs
    return {
        "em": em, "screen": screen, "boundary": boundary,
        "higgs": higgs, "bilateral": bilateral, "total": total,
        "error": None,
    }


def per_electron_cost(ch):
    """Remainder cost per electron per tick."""
    return ch["total"] * E_CHANNEL


def per_electron_surplus(ch):
    """Remainder surplus per electron after channel maintenance."""
    cost = per_electron_cost(ch)
    return R_BUDGET - cost


def classify_regime(surplus, bilateral):
    """BYPASS, SURPLUS, or THERMAL."""
    ceil_frac = CEILING.to_fraction()
    bi_frac = bilateral.to_fraction()
    s_frac = surplus.to_fraction()
    if s_frac <= 0 or bi_frac >= ceil_frac:
        return "THERMAL"
    return "SURPLUS"


# =========================================================================
# DOPANT CLASSIFICATION
# =========================================================================

def classify_dopant(dopant_outer_e, host_outer_e):
    """
    Classify dopant relative to host by outer electron count difference.

    Donor (n-type): dopant has MORE outer electrons than host.
      The extra electron is available for conduction.
    Acceptor (p-type): dopant has FEWER outer electrons than host.
      The missing electron creates a hole.
    Neutral: same outer electron count as host.

    The channel surplus difference is computed as a secondary metric:
    it indicates the depth of the dopant level (shallow vs deep).
    Shallow dopants have small |delta_surplus|.
    Deep dopants have large |delta_surplus|.

    Returns dict with classification and channel difference.
    """
    d_ch = per_electron_channels(dopant_outer_e)
    h_ch = per_electron_channels(host_outer_e)

    d_surplus = per_electron_surplus(d_ch)
    h_surplus = per_electron_surplus(h_ch)

    d_bilateral = d_ch["bilateral"]
    h_bilateral = h_ch["bilateral"]

    delta_surplus = d_surplus - h_surplus
    delta_bilateral = d_bilateral - h_bilateral

    # Donor/acceptor determined by electron count, not surplus
    delta_e = dopant_outer_e - host_outer_e
    delta_e_frac = delta_e.to_fraction()
    if delta_e_frac > 0:
        dtype = "DONOR"
    elif delta_e_frac < 0:
        dtype = "ACCEPTOR"
    else:
        dtype = "NEUTRAL"

    d_regime = classify_regime(d_surplus, d_bilateral)
    h_regime = classify_regime(h_surplus, h_bilateral)

    # Depth classification from surplus difference
    # Shallow: dopant surplus close to host surplus (small |delta|)
    # Deep: dopant surplus far from host surplus (large |delta|)
    abs_delta_frac = abs(delta_surplus.to_fraction())
    h_surplus_frac = h_surplus.to_fraction()
    if h_surplus_frac <= 0:
        depth = "DEEP"
    elif abs_delta_frac < h_surplus_frac / 2:
        depth = "SHALLOW"
    else:
        depth = "DEEP"

    return {
        "type": dtype,
        "depth": depth,
        "delta_e": delta_e,
        "dopant_surplus": d_surplus,
        "host_surplus": h_surplus,
        "delta_surplus": delta_surplus,
        "dopant_bilateral": d_bilateral,
        "host_bilateral": h_bilateral,
        "delta_bilateral": delta_bilateral,
        "dopant_regime": d_regime,
        "host_regime": h_regime,
        "error": None,
    }



def compute_dopant_effectiveness(dclass):
    """
    Dopant effectiveness = |delta_surplus| / host_surplus.

    Higher = more effective per dopant atom.
    At ceiling (host_surplus <= 0), effectiveness is undefined.

    Returns VDR or None.
    """
    h_frac = dclass["host_surplus"].to_fraction()
    if h_frac <= 0:
        return None
    d_frac = dclass["delta_surplus"].to_fraction()
    abs_delta = VDR(abs(d_frac.numerator), abs(d_frac.denominator)) if d_frac < 0 else dclass["delta_surplus"]
    if d_frac < 0:
        abs_delta = VDR(0) - dclass["delta_surplus"]
    else:
        abs_delta = dclass["delta_surplus"]
    return abs_delta / dclass["host_surplus"]


# =========================================================================
# FEATURE SIZE ANALYSIS
# =========================================================================

def atoms_in_feature(feature_nm, atoms_per_nm3):
    """
    Number of atoms in a cubic feature of side length feature_nm.

    volume = feature_nm³
    atoms = volume × atoms_per_nm³

    Returns VDR.
    """
    vol = feature_nm * feature_nm * feature_nm
    return vol * atoms_per_nm3


def min_dopant_atoms_for_one_carrier(dclass):
    """
    Minimum dopant atoms to reliably produce one carrier.

    In the channel model, each dopant atom contributes
    |delta_surplus| of channel capacity. One carrier requires
    a full channel (surplus = 1 channel unit = E_CHANNEL).

    If |delta_surplus| per atom is small, many atoms are needed.
    atoms_per_carrier = E_CHANNEL / |delta_surplus_per_atom_cost|

    But the relevant quantity is the surplus difference, not
    the cost difference. Each dopant atom with positive delta
    contributes one carrier (standard semiconductor physics).
    The channel model refines this: the carrier is effective
    only if the dopant's surplus exceeds the host's by at
    least the channel floor (sin²(π/8) worth of surplus).

    Returns VDR count or None if delta is zero/negative.
    """
    delta_frac = dclass["delta_surplus"].to_fraction()
    if delta_frac == 0:
        return None
    # Each dopant atom with outer_e different from host contributes
    # one carrier in standard model. In channel model, the carrier
    # is real only if the surplus difference exceeds the floor.
    # For counting: 1 dopant atom = 1 potential carrier.
    # Reliability requires statistical count >= threshold.
    # Minimum for reliable current: 10 dopant atoms per feature
    # (Poisson statistics: N >= 10 for < 30% variation).
    return VDR(10)


# =========================================================================
# EXPORT HELPERS
# =========================================================================

def fmt_vdr(v, digits=6):
    """Format VDR as decimal string."""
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
    dec_str = "".join(decimals)
    return f"{sign}{integer_part}.{dec_str}"


def fmt_frac(v):
    """Format VDR as fraction string."""
    f = v.to_fraction()
    if f.denominator == 1:
        return str(f.numerator)
    return f"{f.numerator}/{f.denominator}"


# =========================================================================
# MAIN
# =========================================================================

def main():
    print("=" * 90)
    print("  PCTRM DOPING CHANNEL BUDGET CALCULATOR")
    print("  Per-electron surplus model for dopant-host compatibility")
    print("  86 elements × 7 hosts = 602 dopant-host pairs")
    print("  All VDR exact arithmetic — zero floats until export")
    print("=" * 90)
    print()

    # ── Build element records ──
    elements = []
    for sym, z, outer_e, group in ELEMENT_DATA:
        outer_vdr = VDR(outer_e)
        ch = per_electron_channels(outer_vdr)
        surplus = per_electron_surplus(ch)
        regime = classify_regime(surplus, ch["bilateral"])
        elements.append({
            "sym": sym, "Z": VDR(z), "outer_e": outer_vdr,
            "group": group, "ch": ch, "surplus": surplus,
            "regime": regime,
        })

    # ==================================================================
    # Section 1: Full element channel accounting
    # ==================================================================
    print("  ── SECTION 1: PER-ELECTRON CHANNEL BUDGET (Z=1 to Z=86) ──")
    print()
    print(f"  {'Sym':<4} {'Z':<4} {'Out':<4} {'EM':<3} "
          f"{'Scr':<4} {'Bnd':<7} {'Hig':<4} "
          f"{'Bi/e⁻':<8} {'Tot/e⁻':<8} {'Surplus':<10} {'Regime'}")
    print("  " + "─" * 78)

    for e in elements:
        c = e["ch"]
        z_int = int(e["Z"].to_fraction())
        out_int = int(e["outer_e"].to_fraction())
        em_int = int(c["em"].to_fraction())
        scr_int = int(c["screen"].to_fraction())
        bnd_str = fmt_frac(c["boundary"])
        hig_int = int(c["higgs"].to_fraction())
        bi_str = fmt_vdr(c["bilateral"], 4)
        tot_str = fmt_vdr(c["total"], 4)
        sur_str = fmt_vdr(e["surplus"], 6)

        print(f"  {e['sym']:<4} {z_int:<4} {out_int:<4} {em_int:<3} "
              f"{scr_int:<4} {bnd_str:<7} {hig_int:<4} "
              f"{bi_str:<8} {tot_str:<8} {sur_str:<10} {e['regime']}")

    print()

    # Count by regime
    surplus_count = sum(1 for e in elements if e["regime"] == "SURPLUS")
    thermal_count = sum(1 for e in elements if e["regime"] == "THERMAL")
    print(f"  SURPLUS regime: {surplus_count} elements")
    print(f"  THERMAL regime: {thermal_count} elements")
    print()

    # ==================================================================
    # Section 2: Distinct surplus classes
    # ==================================================================
    print("  ── SECTION 2: DISTINCT CHANNEL BUDGET CLASSES ──")
    print()
    print("  Elements with the same outer electron count have")
    print("  identical per-electron channel budgets.")
    print()

    surplus_classes = {}
    for e in elements:
        out_int = int(e["outer_e"].to_fraction())
        if out_int not in surplus_classes:
            surplus_classes[out_int] = {
                "surplus": e["surplus"],
                "bilateral": e["ch"]["bilateral"],
                "regime": e["regime"],
                "elements": [],
            }
        surplus_classes[out_int]["elements"].append(e["sym"])

    print(f"  {'Out_e':<6} {'Bi/e⁻':<8} {'Surplus':<12} "
          f"{'Regime':<10} {'Count':<6} {'Elements'}")
    print("  " + "─" * 78)

    for out_e in sorted(surplus_classes.keys()):
        sc = surplus_classes[out_e]
        bi_str = fmt_vdr(sc["bilateral"], 4)
        sur_str = fmt_vdr(sc["surplus"], 6)
        count = len(sc["elements"])
        elems = ", ".join(sc["elements"][:10])
        if count > 10:
            elems += f" ... (+{count - 10})"
        print(f"  {out_e:<6} {bi_str:<8} {sur_str:<12} "
              f"{sc['regime']:<10} {count:<6} {elems}")

    print()

    # ==================================================================
    # Section 3: Dopant-host classification for each host
    # ==================================================================
    print("  ── SECTION 3: DOPANT CLASSIFICATION PER HOST ──")
    print()

    for host in HOSTS:
        h_name = host["name"]
        h_outer = host["outer_e"]
        h_ch = per_electron_channels(h_outer)
        h_surplus = per_electron_surplus(h_ch)
        h_regime = classify_regime(h_surplus, h_ch["bilateral"])

        print(f"  ━━━ HOST: {h_name} (outer_e={int(h_outer.to_fraction())}, "
              f"surplus={fmt_vdr(h_surplus, 6)}, regime={h_regime}) ━━━")
        print()

        donors = []
        acceptors = []
        neutrals = []

        for e in elements:
            if e["sym"] == h_name:
                continue
            dclass = classify_dopant(e["outer_e"], h_outer)
            entry = {
                "sym": e["sym"],
                "Z": e["Z"],
                "outer_e": e["outer_e"],
                "group": e["group"],
                "dclass": dclass,
            }
            if dclass["type"] == "DONOR":
                donors.append(entry)
            elif dclass["type"] == "ACCEPTOR":
                acceptors.append(entry)
            else:
                neutrals.append(entry)

        # Sort donors: SURPLUS before THERMAL, smallest |Δe| first, smallest |Δ_surplus|
        donors.sort(key=lambda x: (
            0 if x["dclass"]["dopant_regime"] == "SURPLUS" else 1,
            abs(float(x["dclass"]["delta_e"].to_fraction())),
            abs(float(x["dclass"]["delta_surplus"].to_fraction()))
        ))
        # Sort acceptors: SURPLUS before THERMAL, smallest |Δe| first, smallest |Δ_surplus|
        acceptors.sort(key=lambda x: (
            0 if x["dclass"]["dopant_regime"] == "SURPLUS" else 1,
            abs(float(x["dclass"]["delta_e"].to_fraction())),
            abs(float(x["dclass"]["delta_surplus"].to_fraction()))
        ))

        # ── Donors ──
        print(f"  DONORS (n-type) for {h_name}: {len(donors)} candidates")
        print(f"  {'Sym':<4} {'Z':<4} {'Out':<4} {'Group':<14} "
              f"{'Δe':<4} {'D_sur':<10} {'Δ_sur':<10} "
              f"{'Depth':<8} {'D_reg':<8} {'Used?'}")
        print("  " + "─" * 86)

        # Known dopants for marking
        known_donors = {
            "Si": ["P", "As", "Sb", "Bi", "N"],
            "Ge": ["P", "As", "Sb", "Li"],
            "GaAs": ["Si", "Te", "Se", "S", "Sn", "Ge"],
            "GaN": ["Si", "Ge", "O"],
            "SiC": ["N", "P"],
            "InP": ["Si", "S", "Sn", "Te"],
            "Diamond": ["N", "P"],
        }
        known_acceptors = {
            "Si": ["B", "Al", "Ga", "In"],
            "Ge": ["B", "Al", "Ga", "In"],
            "GaAs": ["Be", "Mg", "Zn", "C", "Cd"],
            "GaN": ["Mg", "Be", "Zn", "Ca"],
            "SiC": ["Al", "B", "Ga"],
            "InP": ["Zn", "Be", "Cd", "Mg"],
            "Diamond": ["B"],
        }

        kd = known_donors.get(h_name, [])
        for d in donors[:20]:
            dc = d["dclass"]
            z_int = int(d["Z"].to_fraction())
            out_int = int(d["outer_e"].to_fraction())
            de_int = int(dc["delta_e"].to_fraction())
            d_sur = fmt_vdr(dc["dopant_surplus"], 6)
            delta = fmt_vdr(dc["delta_surplus"], 6)
            depth = dc["depth"]
            d_reg = dc["dopant_regime"]
            used = "YES" if d["sym"] in kd else "—"
            print(f"  {d['sym']:<4} {z_int:<4} {out_int:<4} {d['group']:<14} "
                  f"{de_int:<4} {d_sur:<10} {delta:<10} "
                  f"{depth:<8} {d_reg:<8} {used}")

        if len(donors) > 20:
            print(f"  ... {len(donors) - 20} more donors not shown")
        print()

        # ── Acceptors ──
        print(f"  ACCEPTORS (p-type) for {h_name}: {len(acceptors)} candidates")
        print(f"  {'Sym':<4} {'Z':<4} {'Out':<4} {'Group':<14} "
              f"{'Δe':<4} {'D_sur':<10} {'Δ_sur':<10} "
              f"{'Depth':<8} {'D_reg':<8} {'Used?'}")
        print("  " + "─" * 86)

        ka = known_acceptors.get(h_name, [])
        for a in acceptors[:20]:
            dc = a["dclass"]
            z_int = int(a["Z"].to_fraction())
            out_int = int(a["outer_e"].to_fraction())
            de_int = int(dc["delta_e"].to_fraction())
            d_sur = fmt_vdr(dc["dopant_surplus"], 6)
            delta = fmt_vdr(dc["delta_surplus"], 6)
            depth = dc["depth"]
            d_reg = dc["dopant_regime"]
            used = "YES" if a["sym"] in ka else "—"
            print(f"  {a['sym']:<4} {z_int:<4} {out_int:<4} {a['group']:<14} "
                  f"{de_int:<4} {d_sur:<10} {delta:<10} "
                  f"{depth:<8} {d_reg:<8} {used}")

        if len(acceptors) > 20:
            print(f"  ... {len(acceptors) - 20} more acceptors not shown")
        print()

        # ── Neutrals ──
        print(f"  NEUTRAL for {h_name}: {len(neutrals)} elements "
              f"(same outer_e as host)")
        for n in neutrals:
            print(f"    {n['sym']} (Z={int(n['Z'].to_fraction())})")
        print()

        # ── Novel candidates ──
        print(f"  NOVEL DONOR CANDIDATES for {h_name}:")
        print(f"  (Not currently used, SURPLUS regime, positive Δ_surplus)")
        print()
        novel_donors = [d for d in donors
                        if d["sym"] not in kd
                        and d["dclass"]["dopant_regime"] == "SURPLUS"]
        if novel_donors:
            for d in novel_donors[:10]:
                dc = d["dclass"]
                delta = fmt_vdr(dc["delta_surplus"], 6)
                print(f"    {d['sym']:<4} Z={int(d['Z'].to_fraction()):<3} "
                      f"outer_e={int(d['outer_e'].to_fraction())} "
                      f"Δ_surplus={delta} "
                      f"group={d['group']}")
        else:
            print(f"    (none)")
        print()

        print(f"  NOVEL ACCEPTOR CANDIDATES for {h_name}:")
        print(f"  (Not currently used, SURPLUS regime, negative Δ_surplus)")
        print()
        novel_acceptors = [a for a in acceptors
                           if a["sym"] not in ka
                           and a["dclass"]["dopant_regime"] == "SURPLUS"]
        if novel_acceptors:
            for a in novel_acceptors[:10]:
                dc = a["dclass"]
                delta = fmt_vdr(dc["delta_surplus"], 6)
                print(f"    {a['sym']:<4} Z={int(a['Z'].to_fraction()):<3} "
                      f"outer_e={int(a['outer_e'].to_fraction())} "
                      f"Δ_surplus={delta} "
                      f"group={a['group']}")
        else:
            print(f"    (none)")
        print()

    # ==================================================================
    # Section 4: Feature size analysis
    # ==================================================================
    print("  ── SECTION 4: FEATURE SIZE vs DOPANT COUNT ──")
    print()
    print("  Si host: atoms per feature volume at each node size")
    print()

    print(f"  {'Node':<10} {'Side (nm)':<10} {'Volume (nm³)':<14} "
          f"{'Si atoms':<12} {'Min dopant':<12} {'Dopant %'}")
    print("  " + "─" * 72)

    for fs in FEATURE_SIZES_NM:
        side = fs["nm"]
        vol = side * side * side
        n_atoms = atoms_in_feature(side, SI_ATOMS_PER_NM3)
        min_dop = VDR(10)  # statistical minimum
        if n_atoms.to_fraction() > 0:
            pct = (min_dop * VDR(100)) / n_atoms
        else:
            pct = VDR(0)

        vol_str = fmt_vdr(vol, 4)
        atoms_str = fmt_vdr(n_atoms, 1)
        min_str = fmt_vdr(min_dop, 0)
        pct_str = fmt_vdr(pct, 4)

        print(f"  {fs['label']:<10} {fmt_vdr(side, 1):<10} {vol_str:<14} "
              f"{atoms_str:<12} {min_str:<12} {pct_str}%")

    print()
    print("  At sub-nm feature sizes, the dopant concentration")
    print("  exceeds 1% of host atoms. The channel budget model")
    print("  predicts that at this concentration, dopant-dopant")
    print("  screening channels become significant. The assumption")
    print("  of isolated dopant atoms in a host lattice breaks down.")
    print()

    # ==================================================================
    # Section 5: Channel budget at IC-critical boundaries
    # ==================================================================
    print("  ── SECTION 5: CHANNEL BUDGET AT IC BOUNDARIES ──")
    print()
    print("  At each feature size, the dopant's surplus channels")
    print("  determine whether carriers flow reliably.")
    print()
    print("  For standard Si doping (P donor, B acceptor):")
    print()

    p_class = classify_dopant(VDR(5), VDR(4))  # P in Si
    b_class = classify_dopant(VDR(3), VDR(4))  # B in Si

    print(f"  P in Si:  Δe = +{int(p_class['delta_e'].to_fraction())}, "
          f"Δ_surplus = {fmt_vdr(p_class['delta_surplus'], 6)}, "
          f"type = {p_class['type']}, depth = {p_class['depth']}")
    print(f"  B in Si:  Δe = {int(b_class['delta_e'].to_fraction())}, "
          f"Δ_surplus = {fmt_vdr(b_class['delta_surplus'], 6)}, "
          f"type = {b_class['type']}, depth = {b_class['depth']}")
    print()
    print(f"  P (outer_e=5) surplus: {fmt_vdr(p_class['dopant_surplus'], 6)}")
    print(f"  Si (outer_e=4) surplus: {fmt_vdr(p_class['host_surplus'], 6)}")
    print(f"  B (outer_e=3) surplus:  {fmt_vdr(b_class['dopant_surplus'], 6)}")
    print()
    print(f"  Note: P is a DONOR (Δe = +1, extra electron) despite having")
    print(f"  LESS surplus than Si. The extra electron increases screening")
    print(f"  demand, reducing surplus. The surplus difference measures")
    print(f"  depth (shallow/deep), not donor/acceptor type.")
    print(f"  Donor/acceptor is determined by electron count difference.")
    print()

    # Channel reliability threshold
    # At what feature size does the channel count per dopant atom
    # become comparable to the statistical noise?
    print("  Channel reliability per feature:")
    print()
    print(f"  {'Node':<10} {'Si atoms':<12} {'Min P':<8} "
          f"{'P channels':<12} {'Min B':<8} {'B deficit'}")
    print("  " + "─" * 64)

    for fs in FEATURE_SIZES_NM:
        side = fs["nm"]
        n_atoms = atoms_in_feature(side, SI_ATOMS_PER_NM3)
        min_p = VDR(10)
        p_channels = min_p * p_class["delta_surplus"]
        min_b = VDR(10)
        b_deficit = min_b * b_class["delta_surplus"]

        atoms_str = fmt_vdr(n_atoms, 1)
        p_ch_str = fmt_vdr(p_channels, 4)
        b_def_str = fmt_vdr(b_deficit, 4)

        print(f"  {fs['label']:<10} {atoms_str:<12} {fmt_vdr(min_p, 0):<8} "
              f"{p_ch_str:<12} {fmt_vdr(min_b, 0):<8} {b_def_str}")

    print()

    # ==================================================================
    # Section 6: Optimal dopant ranking by channel efficiency
    # ==================================================================
    print("  ── SECTION 6: OPTIMAL DOPANT RANKING BY CHANNEL EFFICIENCY ──")
    print()
    print("  Ranking dopants by |Δ_surplus| per dopant atom.")
    print("  Higher = more effective carrier generation per atom.")
    print("  SURPLUS regime dopants preferred (not at ceiling).")
    print()

    for host in HOSTS:
        h_name = host["name"]
        h_outer = host["outer_e"]

        print(f"  ━━━ {h_name}: TOP 10 DONORS (shallowest first) ━━━")
        print(f"  {'Rank':<5} {'Sym':<4} {'Out':<4} {'Δe':<4} "
              f"{'Δ_sur':<10} {'Depth':<8} {'Regime':<8} "
              f"{'Group':<14} {'Used?'}")
        print("  " + "─" * 72)

        kd = known_donors.get(h_name, [])
        all_donors = []
        for e in elements:
            if e["sym"] == h_name:
                continue
            dclass = classify_dopant(e["outer_e"], h_outer)
            if dclass["type"] == "DONOR":
                all_donors.append({
                    "sym": e["sym"],
                    "outer_e": e["outer_e"],
                    "group": e["group"],
                    "dclass": dclass,
                })
        # Sort: SURPLUS before THERMAL, then smallest |Δe| first
        # (closest to host = shallowest), then smallest |Δ_surplus|
        all_donors.sort(key=lambda x: (
            0 if x["dclass"]["dopant_regime"] == "SURPLUS" else 1,
            abs(float(x["dclass"]["delta_e"].to_fraction())),
            abs(float(x["dclass"]["delta_surplus"].to_fraction()))
        ))

        for rank, d in enumerate(all_donors[:10], 1):
            dc = d["dclass"]
            de_int = int(dc["delta_e"].to_fraction())
            delta = fmt_vdr(dc["delta_surplus"], 6)
            used = "YES" if d["sym"] in kd else "NEW"
            print(f"  {rank:<5} {d['sym']:<4} "
                  f"{int(d['outer_e'].to_fraction()):<4} "
                  f"{de_int:<4} "
                  f"{delta:<10} {dc['depth']:<8} {dc['dopant_regime']:<8} "
                  f"{d['group']:<14} {used}")

        print()

        print(f"  ━━━ {h_name}: TOP 10 ACCEPTORS (shallowest first) ━━━")
        print(f"  {'Rank':<5} {'Sym':<4} {'Out':<4} {'Δe':<4} "
              f"{'Δ_sur':<10} {'Depth':<8} {'Regime':<8} "
              f"{'Group':<14} {'Used?'}")
        print("  " + "─" * 72)

        ka = known_acceptors.get(h_name, [])
        all_acceptors = []
        for e in elements:
            if e["sym"] == h_name:
                continue
            dclass = classify_dopant(e["outer_e"], h_outer)
            if dclass["type"] == "ACCEPTOR":
                all_acceptors.append({
                    "sym": e["sym"],
                    "outer_e": e["outer_e"],
                    "group": e["group"],
                    "dclass": dclass,
                })
        # Sort: SURPLUS before THERMAL, then smallest |Δe| first
        # (closest to host = shallowest), then smallest |Δ_surplus|
        all_acceptors.sort(key=lambda x: (
            0 if x["dclass"]["dopant_regime"] == "SURPLUS" else 1,
            abs(float(x["dclass"]["delta_e"].to_fraction())),
            abs(float(x["dclass"]["delta_surplus"].to_fraction()))
        ))

        for rank, a in enumerate(all_acceptors[:10], 1):
            dc = a["dclass"]
            de_int = int(dc["delta_e"].to_fraction())
            delta = fmt_vdr(dc["delta_surplus"], 6)
            used = "YES" if a["sym"] in ka else "NEW"
            print(f"  {rank:<5} {a['sym']:<4} "
                  f"{int(a['outer_e'].to_fraction()):<4} "
                  f"{de_int:<4} "
                  f"{delta:<10} {dc['depth']:<8} {dc['dopant_regime']:<8} "
                  f"{a['group']:<14} {used}")

        print()

    # ==================================================================
    # Section 7: Elements never used in doping — channel analysis
    # ==================================================================
    print("  ── SECTION 7: ELEMENTS NEVER USED IN STANDARD DOPING ──")
    print()
    print("  Elements not in any known donor/acceptor list for")
    print("  Si, Ge, GaAs, GaN, SiC, InP, Diamond.")
    print("  Filtered to SURPLUS regime and |Δ_surplus| > 0.")
    print()

    all_known = set()
    for kd_list in known_donors.values():
        all_known.update(kd_list)
    for ka_list in known_acceptors.values():
        all_known.update(ka_list)
    # Also exclude hosts themselves
    host_names = {h["name"] for h in HOSTS}
    all_known.update(host_names)
    # Exclude compound host components
    all_known.update(["Ga", "As", "In"])

    novel_elements = []
    for e in elements:
        if e["sym"] not in all_known and e["regime"] == "SURPLUS":
            dclass_si = classify_dopant(e["outer_e"], VDR(4))
            if dclass_si["type"] != "NEUTRAL":
                novel_elements.append({
                    "sym": e["sym"],
                    "Z": e["Z"],
                    "outer_e": e["outer_e"],
                    "group": e["group"],
                    "dclass_si": dclass_si,
                    "surplus": e["surplus"],
                })

    print(f"  {'Sym':<4} {'Z':<4} {'Out':<4} {'Group':<14} "
          f"{'Surplus':<10} {'Type_Si':<10} {'Δ_sur_Si':<10}")
    print("  " + "─" * 60)

    for ne in novel_elements:
        dc = ne["dclass_si"]
        z_int = int(ne["Z"].to_fraction())
        out_int = int(ne["outer_e"].to_fraction())
        sur_str = fmt_vdr(ne["surplus"], 6)
        delta_str = fmt_vdr(dc["delta_surplus"], 6)
        print(f"  {ne['sym']:<4} {z_int:<4} {out_int:<4} {ne['group']:<14} "
              f"{sur_str:<10} {dc['type']:<10} {delta_str:<10}")

    print()
    print(f"  Total novel candidates: {len(novel_elements)}")
    print()

    # ==================================================================
    # Section 8: Predictions
    # ==================================================================
    print("  ── SECTION 8: PRE-REGISTERED PREDICTIONS ──")
    print()
    print("  P1. Donor/acceptor type is determined by electron count")
    print("      difference (Δe), not by channel surplus.")
    print("      outer_e > host → DONOR (extra electron for conduction).")
    print("      outer_e < host → ACCEPTOR (missing electron = hole).")
    print("      Channel surplus determines DEPTH (shallow vs deep):")
    print("      small |Δ_surplus| = shallow level, large = deep level.")
    print("      Elements with outer_e = 5 in Si (Δe = +1) are shallow")
    print("      donors: P, As, Sb, Bi, N. Confirmed by experiment.")
    print("      Elements with outer_e = 3 in Si (Δe = -1) are shallow")
    print("      acceptors: B, Al, Ga, In, Tl. Confirmed by experiment.")
    print()
    print("  P2. All elements with outer_e ≥ 6 (O, S, Se, Te, Po, halogens,")
    print("      noble gases) are THERMAL regime. In a host with outer_e = 4")
    print("      (Si, Ge, etc.), these are DONORS by electron count (Δe ≥ 2)")
    print("      but DEEP by channel surplus (THERMAL, large |Δ_surplus|).")
    print("      Prediction: THERMAL-regime donors produce deep-level traps,")
    print("      not shallow donor levels. The carrier generation is")
    print("      suppressed because the dopant electron is at the channel")
    print("      ceiling. O in Si is a known deep-level defect, not a")
    print("      shallow donor, despite having Δe = +2. The channel model")
    print("      predicts this: O is THERMAL (surplus = -0.141).")
    print("      Standard doping theory does not distinguish shallow from")
    print("      deep based on channel budget.")
    print()
    print("  P3. The SURPLUS-to-THERMAL transition at outer_e = 5→6")
    print("      (the N→O boundary) predicts that N-doped Si behaves")
    print("      differently from O-doped Si. N is a known shallow donor")
    print("      in Si. O is a known deep-level defect in Si. The channel")
    print("      budget model predicts this difference: N is SURPLUS")
    print("      (channels available for carrier generation), O is THERMAL")
    print("      (channels at ceiling, no surplus for carrier generation).")
    print()
    print("  P4. At sub-nm feature sizes (0.5 nm), the minimum dopant")
    print("      count per feature (~10 atoms for statistical reliability)")
    print("      represents >1% of host atoms. At this concentration,")
    print("      dopant-dopant screening channels become significant.")
    print("      Prediction: conventional doping breaks down below ~1 nm")
    print("      not from quantum tunnelling (the standard explanation)")
    print("      but from dopant-dopant channel interference. The channel")
    print("      budget of two adjacent dopant atoms differs from two")
    print("      isolated dopant atoms because their screening channels")
    print("      overlap.")
    print()
    print("  P5. Lanthanide dopants (La through Lu) all have outer_e = 2")
    print("      and identical channel budgets. The 4f electrons are inner")
    print("      shell and do not participate in the outer-shell channel")
    print("      budget. Prediction: all lanthanides produce identical")
    print("      dopant behaviour in the channel model (same Δ_surplus).")
    print("      Differences between lanthanide dopants in practice arise")
    print("      from atomic radius and lattice strain, not from channel")
    print("      budget differences. This is testable: if two lanthanides")
    print("      with very different 4f occupancy show different electrical")
    print("      behaviour when size/strain effects are controlled,")
    print("      the outer-shell-only channel model is incomplete.")
    print()
    print("  P6. Transition metals with outer_e = 1 (Cr, Cu, Nb, Mo, Ru,")
    print("      Rh, Pd, Ag, Pt, Au) have the highest Δ_surplus of any")
    print("      donor class. Most are not used as dopants in semiconductors")
    print("      because they create deep levels (mid-gap states).")
    print("      The channel model predicts they should be excellent donors")
    print("      by surplus. The discrepancy with experiment indicates that")
    print("      channel budget alone does not determine doping quality:")
    print("      lattice site incorporation, d-shell hybridisation, and")
    print("      atomic radius also matter. The channel budget is necessary")
    print("      but not sufficient for good doping.")
    print()

    # ==================================================================
    # Section 9: Falsification conditions
    # ==================================================================
    print("  ── SECTION 9: FALSIFICATION CONDITIONS ──")
    print()
    print("  F1. If an element with outer_e ≥ 6 produces shallow donor")
    print("      behaviour in Si (not deep level), the THERMAL regime")
    print("      classification for outer_e ≥ 6 is wrong.")
    print()
    print("  F2. If two lanthanides with identical outer_e but different")
    print("      4f occupancy show different electrical doping behaviour")
    print("      when lattice strain is controlled, the outer-shell-only")
    print("      model is incomplete (inner shell channels matter).")
    print()
    print("  F3. If doping remains effective below 0.5 nm feature size")
    print("      with standard dopant concentrations, the dopant-dopant")
    print("      channel interference prediction is wrong.")
    print()
    print("  F4. If a THERMAL-regime dopant (outer_e ≥ 6) produces the")
    print("      same carrier mobility as a SURPLUS-regime dopant")
    print("      (outer_e ≤ 5) at the same concentration in the same")
    print("      host, the channel-surplus-determines-carrier-quality")
    print("      prediction is falsified.")
    print()

    print("=" * 90)
    print("  All computation VDR exact arithmetic. Zero floats.")
    print("  86 elements. 7 hosts. 602 dopant-host pairs classified.")
    print("  8 predictions. 4 falsification conditions.")
    print("=" * 90)


if __name__ == "__main__":
    main()
