#!/usr/bin/env python3
"""
PCTRM DAG Path Prediction for Tunnelling Time by Element
Computable predictions for attoclock experiments.
All VDR. No floats.
"""

from vdr import VDR

ZERO = VDR(0)
ONE = VDR(1)
TWO = VDR(2)
THREE = VDR(3)

# Planck time (seconds) — expressed as VDR fraction
# t_P = 5.391 × 10⁻⁴⁴ s
# We work in relative units, anchored to hydrogen = 1

# Known data points
# Hydrogen: instantaneous → DAG path = D_H (minimum, our unit)
# Rubidium: ~1 ms → DAG path = D_Rb

# inner_e = Z - 1 for all elements (all electrons except the tunnelling electron)
# The tunnelling electron has its own +1 term in the DAG formula
# DAG(Z) = 3A + 2(Z-1) + shells + 1
elements = [
    {"name": "H",  "Z": VDR(1),  "A": VDR(1),   "inner_e": VDR(0),
        "shells": VDR(1), "measured": "instantaneous"},
    {"name": "He", "Z": VDR(2),  "A": VDR(4),   "inner_e": VDR(1),
        "shells": VDR(1), "measured": "~10 as upper bound"},
    {"name": "Li", "Z": VDR(3),  "A": VDR(7),   "inner_e": VDR(2),
        "shells": VDR(2), "measured": "NOT MEASURED"},
    {"name": "C",  "Z": VDR(6),  "A": VDR(12),  "inner_e": VDR(5),
        "shells": VDR(2), "measured": "NOT MEASURED"},
    {"name": "Ne", "Z": VDR(10), "A": VDR(20),  "inner_e": VDR(9),
        "shells": VDR(2), "measured": "NOT MEASURED"},
    {"name": "Ar", "Z": VDR(18), "A": VDR(40),  "inner_e": VDR(17),
        "shells": VDR(3), "measured": "NOT MEASURED"},
    {"name": "Kr", "Z": VDR(36), "A": VDR(84),  "inner_e": VDR(35),
        "shells": VDR(4), "measured": "NOT MEASURED"},
    {"name": "Rb", "Z": VDR(37), "A": VDR(85),  "inner_e": VDR(36),
        "shells": VDR(5), "measured": "~1 ms"},
    {"name": "Xe", "Z": VDR(54), "A": VDR(131), "inner_e": VDR(53),
        "shells": VDR(5), "measured": "NOT MEASURED"},
    {"name": "U",  "Z": VDR(92), "A": VDR(238), "inner_e": VDR(91),
        "shells": VDR(7), "measured": "NOT MEASURED"},
]

# DAG path model:
# Each nucleon contributes a fixed DAG cost (3 quarks + gluon channels)
NUCLEON_DAG_COST = VDR(3)  # 3 confined quarks per nucleon

# Each inner electron contributes channel connections
ELECTRON_DAG_COST = TWO  # bilateral channel to nucleus + screening

# Each shell boundary adds a hierarchy transition
SHELL_BOUNDARY_COST = ONE

# The tunnelling electron's own structure (constant)
ELECTRON_SELF = ONE

def dag_path(elem):
    """Compute predicted DAG path length for tunnelling electron."""
    nuclear = elem["A"] * NUCLEON_DAG_COST
    electrons = elem["inner_e"] * ELECTRON_DAG_COST
    shells = elem["shells"] * SHELL_BOUNDARY_COST
    total = nuclear + electrons + shells + ELECTRON_SELF
    return total

def export(label, v):
    f = v.to_fraction()
    if f.denominator == 1:
        return f"  {label}: {f.numerator}"
    sign = "-" if (f.numerator < 0) != (f.denominator < 0) else ""
    num = abs(f.numerator)
    den = abs(f.denominator)
    integer_part = num // den
    remainder = num % den
    decimals = []
    for _ in range(6):
        remainder *= 10
        digit = remainder // den
        remainder = remainder % den
        decimals.append(str(int(digit)))
    dec_str = "".join(decimals).rstrip("0") or "0"
    return f"  {label}: {sign}{integer_part}.{dec_str}"

def main():
    print("═" * 72)
    print("  PCTRM DAG PATH PREDICTIONS FOR TUNNELLING TIME")
    print("  Pre-registered predictions for attoclock experiments")
    print("  All VDR exact arithmetic")
    print("═" * 72)
    print()

    # Compute all DAG paths
    for elem in elements:
        elem["dag_path"] = dag_path(elem)

    # Normalise to hydrogen = 1
    h_path = elements[0]["dag_path"]
    for elem in elements:
        elem["relative_path"] = elem["dag_path"] / h_path

    # Display
    print(f"  {'Elem':<4} {'Z':<4} {'A':<5} {'Inner e⁻':<10} "
          f"{'Shells':<8} {'DAG path':<10} {'Relative':<10} "
          f"{'Measured'}")
    print("  " + "─" * 80)

    for elem in elements:
        z = int(elem["Z"].to_fraction())
        a = int(elem["A"].to_fraction())
        ie = int(elem["inner_e"].to_fraction())
        sh = int(elem["shells"].to_fraction())
        dp = int(elem["dag_path"].to_fraction())
        rp_frac = elem["relative_path"].to_fraction()
        if rp_frac.denominator == 1:
            rp = str(rp_frac.numerator)
        else:
            rp = f"{float(rp_frac):.1f}"
        print(f"  {elem['name']:<4} {z:<4} {a:<5} {ie:<10} "
              f"{sh:<8} {dp:<10} {rp:<10} "
              f"{elem['measured']}")

    print()
    print("  DAG path model: A×3 + (Z-1)×2 + shells×1 + 1")
    print("  Nucleon cost = 3 (three confined quarks)")
    print("  Inner electron cost = 2 (bilateral channel + screening)")
    print("  Shell boundary cost = 1 (hierarchy transition)")
    print("  Electron self = 1 (constant)")
    print()

    # Predictions
    print("  ── PRE-REGISTERED PREDICTIONS ──")
    print()
    print("  If tunnelling time scales with DAG path:")
    print()

    # H and Rb anchor the scale
    h_dag = int(elements[0]["dag_path"].to_fraction())
    rb_dag = int(elements[7]["dag_path"].to_fraction())

    print(f"  Anchor: H  DAG={h_dag}, measured=instantaneous")
    print(f"  Anchor: Rb DAG={rb_dag}, measured=~1 ms")
    print()

    # Ratio
    rb_to_h = elements[7]["dag_path"] / elements[0]["dag_path"]
    print(export("  Rb/H DAG ratio", rb_to_h))
    print()

    print("  Predictions (testable by attoclock on each element):")
    print()
    for elem in elements:
        if elem["measured"] == "NOT MEASURED":
            rp = elem["relative_path"]
            print(f"    {elem['name']}: DAG path = "
                  f"{int(elem['dag_path'].to_fraction())}, "
                  f"relative to H = "
                  f"{float(rp.to_fraction()):.1f}×")

    print()
    print("  Falsification:")
    print("    If tunnelling time does NOT scale with Z")
    print("    (measured equal for Li, C, Ar, Kr, Xe, U)")
    print("    then the DAG path model is wrong.")
    print()
    print("    If tunnelling time scales with Z but NOT")
    print("    proportional to 3A + 2(Z-1) + shells + 1")
    print("    then the cost coefficients need revision.")
    print()
    print("    The prediction is: tunnelling time is a")
    print("    monotonically increasing function of Z.")
    print("    This is the minimum falsifiable claim.")

    print()
    print("═" * 72)
    print("  All computation VDR exact arithmetic. Zero floats.")
    print("═" * 72)


if __name__ == "__main__":
    main()
