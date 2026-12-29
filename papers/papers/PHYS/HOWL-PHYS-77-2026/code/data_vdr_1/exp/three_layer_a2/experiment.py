"""
Three-layer decomposition of A₂ (two-loop QED coefficient).

Decomposes into:
  - Spherical modulus (β² terms containing π²)
  - Number-theoretic β⁰ (rational + ζ(3))
  - Toroidal β⁰ (zero at two loops)

Computes cancellation percentage.
"""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from vdr import VDR
from lib.experiment import Experiment
from lib.report import fmt


class ThreeLayerA2Experiment(Experiment):

    def run(self, ctx):
        pi2 = ctx["pi_squared"]
        ln2 = ctx["ln2"]
        z3 = ctx["zeta3"]

        # Four terms of A₂
        t_rational = ctx["a2_rational"]  # 197/144
        t_pi2 = ctx["a2_pi2_coeff"] * pi2  # (1/12)π²
        t_pi2ln2 = ctx["a2_pi2ln2_coeff"] * pi2 * ln2  # -(1/2)π²ln2
        t_z3 = ctx["a2_z3_coeff"] * z3  # (3/4)ζ(3)

        # Layer classification
        beta0_rational = t_rational
        beta0_z3 = t_z3
        layer1_total = beta0_rational + beta0_z3  # number-theoretic β⁰

        modulus_pi2 = t_pi2
        modulus_pi2ln2 = t_pi2ln2
        modulus_total = modulus_pi2 + modulus_pi2ln2  # spherical β²

        layer2_total = VDR(0)  # toroidal β⁰ — zero at 2 loops

        a2_total = layer1_total + modulus_total + layer2_total

        # Component magnitudes for cancellation
        pos_sum = VDR(0)
        neg_sum = VDR(0)
        for t in [t_rational, t_pi2, t_pi2ln2, t_z3]:
            if t.to_fraction() > 0:
                pos_sum = pos_sum + t
            else:
                neg_sum = neg_sum - t  # make positive for magnitude

        total_magnitude = pos_sum + neg_sum
        net_magnitude = a2_total
        if net_magnitude.to_fraction() < 0:
            abs_net = VDR(0) - net_magnitude
        else:
            abs_net = net_magnitude
        cancellation = (total_magnitude - abs_net) / total_magnitude * VDR(100)

        # Fractions
        layer1_abs = layer1_total
        if layer1_abs.to_fraction() < 0:
            layer1_abs = VDR(0) - layer1_abs
        modulus_abs = modulus_total
        if modulus_abs.to_fraction() < 0:
            modulus_abs = VDR(0) - modulus_abs
        total_abs = layer1_abs + modulus_abs
        layer1_frac = layer1_abs / total_abs * VDR(100)
        modulus_frac = modulus_abs / total_abs * VDR(100)

        return {
            "term_rational": t_rational,
            "term_pi2": t_pi2,
            "term_pi2ln2": t_pi2ln2,
            "term_z3": t_z3,
            "layer1_total": layer1_total,
            "modulus_total": modulus_total,
            "layer2_total": layer2_total,
            "a2_total": a2_total,
            "positive_sum": pos_sum,
            "negative_sum": neg_sum,
            "cancellation_pct": cancellation,
            "layer1_fraction_pct": layer1_frac,
            "modulus_fraction_pct": modulus_frac,
        }

    def report(self, results):
        lines = []
        lines.append("=" * 70)
        lines.append("  THREE-LAYER DECOMPOSITION OF A₂")
        lines.append("=" * 70)
        lines.append("")
        lines.append("  Terms:")
        lines.append(f"    197/144          = {fmt(results['term_rational'])}")
        lines.append(f"    (1/12)π²         = {fmt(results['term_pi2'])}")
        lines.append(f"    -(1/2)π²ln2      = {fmt(results['term_pi2ln2'])}")
        lines.append(f"    (3/4)ζ(3)        = {fmt(results['term_z3'])}")
        lines.append("")
        lines.append("  Layers:")
        lines.append(f"    Modulus (β²):     {fmt(results['modulus_total'])} ({fmt(results['modulus_fraction_pct'],1)}%)")
        lines.append(f"    Layer 1 (β⁰ NT): {fmt(results['layer1_total'])} ({fmt(results['layer1_fraction_pct'],1)}%)")
        lines.append(f"    Layer 2 (β⁰ T):  {fmt(results['layer2_total'])}")
        lines.append(f"    Net A₂:          {fmt(results['a2_total'])}")
        lines.append(f"    Cancellation:    {fmt(results['cancellation_pct'],1)}%")
        lines.append("=" * 70)
        return lines

