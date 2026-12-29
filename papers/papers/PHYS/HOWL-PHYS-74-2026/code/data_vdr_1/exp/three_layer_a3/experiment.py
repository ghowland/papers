"""
Three-layer decomposition of A₃ (three-loop QED coefficient).

Nine terms decomposed into spherical modulus (β²+β⁴),
number-theoretic β⁰, and toroidal β⁰ (zero at three loops).
"""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from vdr import VDR
from lib.experiment import Experiment
from lib.report import fmt


# Li₄(1/2) computed as VDR rational approximation
# Li₄(1/2) = 0.51747906167389938633...
LI4_HALF_NUM = 51747906167389939
LI4_HALF_DEN = 100000000000000000


class ThreeLayerA3Experiment(Experiment):

    def run(self, ctx):
        pi2 = ctx["pi_squared"]
        pi4 = ctx["pi_fourth"]
        ln2 = ctx["ln2"]
        z3 = ctx["zeta3"]
        z5 = ctx["zeta5"]

        ln2_sq = ln2 * ln2
        ln2_4 = ln2_sq * ln2_sq
        li4_half = VDR(LI4_HALF_NUM, LI4_HALF_DEN)

        # Nine terms
        t_rational = ctx["a3_rational"]  # 28259/5184
        t_pi2 = ctx["a3_pi2_coeff"] * pi2  # (17101/810)π²
        t_pi2ln2 = ctx["a3_pi2ln2_coeff"] * pi2 * ln2  # -(298/9)π²ln2
        t_pi4 = ctx["a3_pi4_coeff"] * pi4  # -(239/2160)π⁴
        t_z3 = ctx["a3_z3_coeff"] * z3  # (139/18)ζ(3)
        t_z5 = ctx["a3_z5_coeff"] * z5  # -(215/24)ζ(5)
        t_pi2z3 = ctx["a3_pi2z3_coeff"] * pi2 * z3  # (83/72)π²ζ(3)
        # Li₄ combination: (100/3)(Li₄(1/2) + ln⁴2/24 - π²ln²2/24)
        li4_combo_beta0 = ctx["a3_li4_coeff"] * (li4_half + ln2_4 / VDR(24))
        li4_combo_beta2 = ctx["a3_li4_coeff"] * (VDR(0) - pi2 * ln2_sq / VDR(24))

        # Classification
        # β⁰ (number-theoretic): rational, ζ(3), ζ(5), Li₄ β⁰ part
        layer1_total = t_rational + t_z3 + t_z5 + li4_combo_beta0

        # β² (spherical): π² terms, π²ζ(3) mixed term, Li₄ β² part
        modulus_beta2 = t_pi2 + t_pi2ln2 + t_pi2z3 + li4_combo_beta2

        # β⁴ (spherical): π⁴ term
        modulus_beta4 = t_pi4

        modulus_total = modulus_beta2 + modulus_beta4

        layer2_total = VDR(0)  # zero at 3 loops

        a3_total = layer1_total + modulus_total

        # Cancellation
        all_terms = [t_rational, t_pi2, t_pi2ln2, t_pi4, t_z3, t_z5,
                     t_pi2z3, li4_combo_beta0, li4_combo_beta2]
        pos_sum = VDR(0)
        neg_sum = VDR(0)
        for t in all_terms:
            if t.to_fraction() > 0:
                pos_sum = pos_sum + t
            else:
                neg_sum = neg_sum - t
        total_mag = pos_sum + neg_sum
        abs_net = a3_total if a3_total.to_fraction() >= 0 else VDR(0) - a3_total
        cancellation = (total_mag - abs_net) / total_mag * VDR(100)

        # Fractions
        l1_abs = layer1_total if layer1_total.to_fraction() >= 0 else VDR(0) - layer1_total
        mod_abs = modulus_total if modulus_total.to_fraction() >= 0 else VDR(0) - modulus_total
        total_abs = l1_abs + mod_abs
        l1_frac = l1_abs / total_abs * VDR(100)
        mod_frac = mod_abs / total_abs * VDR(100)

        return {
            "term_rational": t_rational,
            "term_pi2": t_pi2,
            "term_pi2ln2": t_pi2ln2,
            "term_pi4": t_pi4,
            "term_z3": t_z3,
            "term_z5": t_z5,
            "term_pi2z3": t_pi2z3,
            "term_li4_beta0": li4_combo_beta0,
            "term_li4_beta2": li4_combo_beta2,
            "layer1_total": layer1_total,
            "modulus_beta2": modulus_beta2,
            "modulus_beta4": modulus_beta4,
            "modulus_total": modulus_total,
            "layer2_total": layer2_total,
            "a3_total": a3_total,
            "positive_sum": pos_sum,
            "negative_sum": neg_sum,
            "cancellation_pct": cancellation,
            "layer1_fraction_pct": l1_frac,
            "modulus_fraction_pct": mod_frac,
            "largest_term": t_pi2ln2,
        }

    def report(self, results):
        lines = []
        lines.append("=" * 70)
        lines.append("  THREE-LAYER DECOMPOSITION OF A₃")
        lines.append("=" * 70)
        lines.append("")
        lines.append("  Layers:")
        lines.append(f"    Modulus β²:       {fmt(results['modulus_beta2'])}")
        lines.append(f"    Modulus β⁴:       {fmt(results['modulus_beta4'])}")
        lines.append(f"    Modulus total:    {fmt(results['modulus_total'])} ({fmt(results['modulus_fraction_pct'],1)}%)")
        lines.append(f"    Layer 1 (β⁰ NT): {fmt(results['layer1_total'])} ({fmt(results['layer1_fraction_pct'],1)}%)")
        lines.append(f"    Layer 2 (β⁰ T):  {fmt(results['layer2_total'])}")
        lines.append(f"    Net A₃:          {fmt(results['a3_total'])}")
        lines.append(f"    Cancellation:    {fmt(results['cancellation_pct'],1)}%")
        lines.append(f"    Largest term:    {fmt(results['largest_term'])}")
        lines.append("=" * 70)
        return lines

