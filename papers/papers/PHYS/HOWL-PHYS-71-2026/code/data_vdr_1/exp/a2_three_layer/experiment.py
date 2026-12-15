"""
a2_three_layer — Decompose the two-loop QED coefficient A2 into
spherical (pi-powered), branching (zeta, ln, rational), and toroidal layers.
"""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from vdr import VDR
from lib.experiment import Experiment
from lib.report import fmt, miss_pct, summary_counts, summary_line


class A2ThreeLayerExperiment(Experiment):

    def run(self, ctx):
        results = {}

        pi2 = ctx["pi_squared"]
        z3 = ctx["zeta3"]
        ln2_val = ctx["ln2"]

        # A2 = 197/144 + (1/12)*pi^2 + (3/4)*zeta(3) + (-1/2)*pi^2*ln(2)
        # Analytical terms
        term_rational = ctx["a2_rational"]                      # 197/144
        term_pi2 = ctx["a2_pi2_coeff"] * pi2                    # (1/12)*pi^2
        term_pi2ln2 = ctx["a2_pi2ln2_coeff"] * pi2 * ln2_val   # (-1/2)*pi^2*ln(2)
        term_z3 = ctx["a2_z3_coeff"] * z3                       # (3/4)*zeta(3)

        results["term_rational"] = term_rational
        results["term_pi2"] = term_pi2
        results["term_pi2ln2"] = term_pi2ln2
        results["term_z3"] = term_z3

        # Spherical layer: terms containing pi^2 (angular content)
        spherical = term_pi2 + term_pi2ln2
        results["spherical"] = spherical

        # Branching layer: rational + zeta (radial shell counting)
        branching = term_rational + term_z3
        results["branching"] = branching

        # Toroidal layer: zero at two loops
        toroidal = VDR(0)
        results["toroidal"] = toroidal

        # Net A2
        net_a2 = spherical + branching + toroidal
        results["net_a2"] = net_a2

        # Cancellation using per-term absolute values (PHYS-69 method)
        all_terms = [term_rational, term_pi2, term_pi2ln2, term_z3]
        sum_abs_terms = VDR(0)
        for t in all_terms:
            t_frac = t.to_fraction()
            abs_t = abs(t_frac)
            sum_abs_terms = sum_abs_terms + VDR(abs_t.numerator, abs_t.denominator)

        net_frac = net_a2.to_fraction()
        abs_net = abs(net_frac)
        abs_net_vdr = VDR(abs_net.numerator, abs_net.denominator)

        results["sum_abs_terms"] = sum_abs_terms

        if sum_abs_terms.to_fraction() > 0:
            cancellation_pct = (VDR(1) - abs_net_vdr / sum_abs_terms) * VDR(100)
        else:
            cancellation_pct = VDR(0)

        results["cancellation_pct"] = cancellation_pct

        # Layer fractions (of |sph| + |branch|)
        abs_sph = abs(spherical.to_fraction())
        abs_br = abs(branching.to_fraction())
        abs_sph_vdr = VDR(abs_sph.numerator, abs_sph.denominator)
        abs_br_vdr = VDR(abs_br.numerator, abs_br.denominator)
        total_layer = abs_sph_vdr + abs_br_vdr

        if total_layer.to_fraction() > 0:
            results["spherical_fraction_pct"] = abs_sph_vdr / total_layer * VDR(100)
            results["branching_fraction_pct"] = abs_br_vdr / total_layer * VDR(100)
        else:
            results["spherical_fraction_pct"] = VDR(0)
            results["branching_fraction_pct"] = VDR(0)

        # Leakage: fraction that does not cancel
        results["leakage_pct"] = VDR(100) - cancellation_pct

        return results

    def report(self, results):
        lines = []

        lines.append("=" * 70)
        lines.append("  A2 THREE-LAYER DECOMPOSITION (Two-Loop)")
        lines.append("=" * 70)
        lines.append("")
        lines.append("  A2 = 197/144 + (1/12)*pi^2 + (3/4)*zeta(3) - (1/2)*pi^2*ln(2)")
        lines.append("")
        lines.append("  Individual terms:")
        lines.append("    197/144              = %s" % fmt(results["term_rational"], 10))
        lines.append("    (1/12)*pi^2          = %s" % fmt(results["term_pi2"], 10))
        lines.append("    (-1/2)*pi^2*ln(2)    = %s" % fmt(results["term_pi2ln2"], 10))
        lines.append("    (3/4)*zeta(3)        = %s" % fmt(results["term_z3"], 10))
        lines.append("")
        lines.append("  Layer decomposition:")
        lines.append("    Spherical (pi terms) = %s" % fmt(results["spherical"], 10))
        lines.append("    Branching (z,ln,rat) = %s" % fmt(results["branching"], 10))
        lines.append("    Toroidal             = %s" % fmt(results["toroidal"], 10))
        lines.append("    Net A2               = %s" % fmt(results["net_a2"], 10))
        lines.append("")
        lines.append("  Layer fractions:")
        lines.append("    |Spherical| / total  = %s %%" % fmt(results["spherical_fraction_pct"], 2))
        lines.append("    |Branching| / total  = %s %%" % fmt(results["branching_fraction_pct"], 2))
        lines.append("")
        lines.append("  Cancellation           = %s %%" % fmt(results["cancellation_pct"], 2))
        lines.append("  Leakage (1 - cancel)   = %s %%" % fmt(results["leakage_pct"], 4))
        lines.append("")
        lines.append("=" * 70)
        return lines