"""
a3_three_layer — Decompose the three-loop QED coefficient A3 into
spherical, branching, and toroidal layers.

Complete A3 (Laporta & Remiddi 1996):
  A3 = 28259/5184
     + (17101/810)*pi^2
     + (-298/9)*pi^2*ln(2)
     + (-239/2160)*pi^4
     + (139/18)*zeta(3)
     + (-215/24)*zeta(5)
     + (83/72)*pi^2*zeta(3)
     + (100/3)*Li4(1/2)
     + (-25/18)*pi^2*ln^2(2)
     + (25/18)*ln^4(2)
"""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from vdr import VDR
from lib.experiment import Experiment
from lib.report import fmt, compare_miss, summary_counts, summary_line


class A3ThreeLayerExperiment(Experiment):

    def run(self, ctx):
        results = {}

        pi2 = ctx["pi_squared"]
        pi4 = ctx["pi_fourth"]
        z3 = ctx["zeta3"]
        z5 = ctx["zeta5"]
        ln2_val = ctx["ln2"]
        li4_half = ctx["li4_half"]

        ln2_sq = ln2_val * ln2_val
        ln2_4th = ln2_sq * ln2_sq

        # All 10 terms of the complete A3
        term_rational = ctx["a3_rational"]                           # 28259/5184
        term_pi2 = ctx["a3_pi2_coeff"] * pi2                        # (17101/810)*pi^2
        term_pi2ln2 = ctx["a3_pi2ln2_coeff"] * pi2 * ln2_val        # (-298/9)*pi^2*ln(2)
        term_pi4 = ctx["a3_pi4_coeff"] * pi4                        # (-239/2160)*pi^4
        term_z3 = ctx["a3_z3_coeff"] * z3                            # (139/18)*zeta(3)
        term_z5 = ctx["a3_z5_coeff"] * z5                            # (-215/24)*zeta(5)
        term_pi2z3 = ctx["a3_pi2z3_coeff"] * pi2 * z3               # (83/72)*pi^2*zeta(3)
        term_li4 = ctx["a3_li4_coeff"] * li4_half                    # (100/3)*Li4(1/2)
        term_pi2ln2sq = ctx["a3_pi2ln2sq_coeff"] * pi2 * ln2_sq     # (-25/18)*pi^2*ln^2(2)
        term_ln4_2 = ctx["a3_ln4_2_coeff"] * ln2_4th                # (25/18)*ln^4(2)

        results["term_rational"] = term_rational
        results["term_pi2"] = term_pi2
        results["term_pi2ln2"] = term_pi2ln2
        results["term_pi4"] = term_pi4
        results["term_z3"] = term_z3
        results["term_z5"] = term_z5
        results["term_pi2z3"] = term_pi2z3
        results["term_li4"] = term_li4
        results["term_pi2ln2sq"] = term_pi2ln2sq
        results["term_ln4_2"] = term_ln4_2

        # Spherical layer: terms with pi^n as primary angular content
        spherical = term_pi2 + term_pi2ln2 + term_pi4 + term_pi2z3 + term_pi2ln2sq
        results["spherical"] = spherical

        # Branching layer: rational + zeta + Li4 + ln^4 (radial/combinatorial)
        branching = term_rational + term_z3 + term_z5 + term_li4 + term_ln4_2
        results["branching"] = branching

        # Toroidal layer: zero at three loops
        toroidal = VDR(0)
        results["toroidal"] = toroidal

        # Net A3
        net_a3 = spherical + branching + toroidal
        results["net_a3"] = net_a3

        # Expected A3 for cross-check
        a3_expected = VDR(1181241456587, 1000000000000)
        results["a3_expected"] = a3_expected
        results["a3_miss_pct"] = (net_a3 - a3_expected) / a3_expected * VDR(100)

        # Cancellation using individual term magnitudes (PHYS-69 method)
        all_terms = [term_rational, term_pi2, term_pi2ln2, term_pi4,
                     term_z3, term_z5, term_pi2z3, term_li4,
                     term_pi2ln2sq, term_ln4_2]
        sum_abs_terms = VDR(0)
        for t in all_terms:
            t_frac = t.to_fraction()
            abs_t = abs(t_frac)
            sum_abs_terms = sum_abs_terms + VDR(abs_t.numerator, abs_t.denominator)

        net_frac = net_a3.to_fraction()
        abs_net = abs(net_frac)
        abs_net_vdr = VDR(abs_net.numerator, abs_net.denominator)

        results["sum_abs_terms"] = sum_abs_terms

        if sum_abs_terms.to_fraction() > 0:
            cancellation_pct = (VDR(1) - abs_net_vdr / sum_abs_terms) * VDR(100)
        else:
            cancellation_pct = VDR(0)

        results["cancellation_pct"] = cancellation_pct
        results["leakage_pct"] = VDR(100) - cancellation_pct

        # Layer fractions (of |sph| + |br|)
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

        return results

    def report(self, results):
        lines = []
        statuses = []

        lines.append("=" * 70)
        lines.append("  A3 THREE-LAYER DECOMPOSITION (Three-Loop)")
        lines.append("=" * 70)
        lines.append("")
        lines.append("  Individual terms (10 total):")
        lines.append("    28259/5184             = %s" % fmt(results["term_rational"], 10))
        lines.append("    (17101/810)*pi^2       = %s" % fmt(results["term_pi2"], 10))
        lines.append("    (-298/9)*pi^2*ln2      = %s" % fmt(results["term_pi2ln2"], 10))
        lines.append("    (-239/2160)*pi^4        = %s" % fmt(results["term_pi4"], 10))
        lines.append("    (139/18)*zeta(3)       = %s" % fmt(results["term_z3"], 10))
        lines.append("    (-215/24)*zeta(5)      = %s" % fmt(results["term_z5"], 10))
        lines.append("    (83/72)*pi^2*zeta(3)   = %s" % fmt(results["term_pi2z3"], 10))
        lines.append("    (100/3)*Li4(1/2)       = %s" % fmt(results["term_li4"], 10))
        lines.append("    (-25/18)*pi^2*ln^2(2)  = %s" % fmt(results["term_pi2ln2sq"], 10))
        lines.append("    (25/18)*ln^4(2)        = %s" % fmt(results["term_ln4_2"], 10))
        lines.append("")
        lines.append("  Layer decomposition:")
        lines.append("    Spherical (pi terms)   = %s" % fmt(results["spherical"], 10))
        lines.append("    Branching (z,Li,rat)   = %s" % fmt(results["branching"], 10))
        lines.append("    Toroidal               = %s" % fmt(results["toroidal"], 10))
        lines.append("    Net A3                 = %s" % fmt(results["net_a3"], 10))
        lines.append("    Expected A3            = %s" % fmt(results["a3_expected"], 10))
        lines.append("    Net vs expected miss   = %s %%" % fmt(results["a3_miss_pct"], 6))
        lines.append("")
        lines.append("  Layer fractions:")
        lines.append("    |Spherical| / total    = %s %%" % fmt(results["spherical_fraction_pct"], 2))
        lines.append("    |Branching| / total    = %s %%" % fmt(results["branching_fraction_pct"], 2))
        lines.append("")
        lines.append("  Cancellation (per-term)  = %s %%" % fmt(results["cancellation_pct"], 2))
        lines.append("  Leakage (1 - cancel)     = %s %%" % fmt(results["leakage_pct"], 4))

        # Cross-check: net should match expected within 1%
        status, line = compare_miss("A3 net vs expected", results["net_a3"], results["a3_expected"], threshold_pct=1.0)
        statuses.append(status)
        lines.append("")
        lines.append(line)

        counts = summary_counts(statuses)
        lines.append("")
        lines.append(summary_line(counts))
        lines.append("=" * 70)
        return lines
    