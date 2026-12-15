"""
a4_toroidal — Test A4 = -(13/8) * K(0.995)/pi.
Decompose A4 and extract toroidal fraction.
Test cross-topology ratio C81a/C83a against 6*7.
Test topology moduli structural expressions.
"""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from vdr import VDR
from lib.experiment import Experiment
from lib.report import fmt, miss_pct, compare_miss, summary_counts, summary_line
from lib.elliptic import elliptic_k_agm


class A4ToroidalExperiment(Experiment):

    def run(self, ctx):
        results = {}

        pi_vdr = ctx["pi_num"]
        a4_exact = ctx["a4_total"]
        k83 = ctx["k83_extracted"]
        k81 = ctx["k81_extracted"]
        C = ctx["ceiling"]
        C1 = ctx["ceiling_plus_one"]
        beta = ctx["beta"]
        sin2 = ctx["sin2_pi8_num"]

        results["a4_exact"] = a4_exact

        # Test: A4 = -(13/8) * K(0.995) / pi
        k_host = VDR(995, 1000)
        k_host_sq = k_host * k_host
        K_val, info = elliptic_k_agm(k_host_sq, pi_vdr)

        if K_val is not None:
            a4_predicted = VDR(-13, 8) * K_val / pi_vdr
            results["K_at_0995"] = K_val
            results["a4_predicted"] = a4_predicted
            results["a4_miss_pct"] = miss_pct(a4_predicted, a4_exact)
        else:
            results["K_at_0995"] = "ERROR"
            results["a4_predicted"] = "ERROR"
            results["a4_miss_pct"] = "ERROR"

        # Cross-topology ratio: C81a / C83a
        c81a = ctx["laporta_c81a_magnitude"]
        c83a = ctx["laporta_c83a_magnitude"]
        cross_ratio = c81a / c83a
        results["cross_ratio_c81a_c83a"] = cross_ratio

        # Compare to C*(C+1) = 42
        target_42 = C * C1
        results["target_42"] = target_42
        results["cross_ratio_miss_from_42"] = miss_pct(cross_ratio, target_42)

        # Compare to C*(C+1) + beta/(C+1) = 42 + pi/(4*7) = 42.1122...
        target_refined = target_42 + beta / C1
        results["target_refined"] = target_refined
        results["cross_ratio_miss_refined"] = miss_pct(cross_ratio, target_refined)

        # Topology modulus structural expressions
        # sin(pi/8) ~ 0.38268...
        sin_pi8 = VDR(38268343236508977, 100000000000000000)

        # 1 - k81 ~ beta^3 * sin(pi/8)^4 / C^2
        # sin(pi/8)^4 = sin_pi8^4 (NOT sin^2(pi/8) squared, which would be the same
        # number, but we must use sin_pi8 to the 4th power here)
        sin_pi8_sq = sin_pi8 * sin_pi8
        sin_pi8_4th = sin_pi8_sq * sin_pi8_sq
        one_minus_k81 = VDR(1) - k81
        structural_k81 = beta * beta * beta * sin_pi8_4th / (C * C)
        results["one_minus_k81"] = one_minus_k81
        results["structural_k81"] = structural_k81
        results["k81_structural_miss"] = miss_pct(structural_k81, one_minus_k81)
        results["k81_ratio"] = structural_k81 / one_minus_k81 if one_minus_k81.to_fraction() != 0 else VDR(0)

        # 1 - k83 ~ beta * sin(pi/8)^3 * 7/6
        sin_pi8_3rd = sin_pi8_sq * sin_pi8
        one_minus_k83 = VDR(1) - k83
        structural_k83 = beta * sin_pi8_3rd * C1 / C
        results["one_minus_k83"] = one_minus_k83
        results["structural_k83"] = structural_k83
        results["k83_structural_miss"] = miss_pct(structural_k83, one_minus_k83)
        results["k83_ratio"] = structural_k83 / one_minus_k83 if one_minus_k83.to_fraction() != 0 else VDR(0)

        return results

    def report(self, results):
        lines = []
        statuses = []

        lines.append("=" * 70)
        lines.append("  A4 TOROIDAL DECOMPOSITION (Four-Loop)")
        lines.append("=" * 70)
        lines.append("")
        lines.append("  A4 exact                      = %s" % fmt(results["a4_exact"], 15))

        if not isinstance(results.get("a4_predicted"), str):
            lines.append("  A4 = -(13/8)*K(0.995)/pi      = %s" % fmt(results["a4_predicted"], 15))
            lines.append("  K(0.995)                       = %s" % fmt(results["K_at_0995"], 10))
            if results.get("a4_miss_pct") is not None:
                lines.append("  Miss                           = %s %%" % fmt(results["a4_miss_pct"], 6))
                status, line = compare_miss("A4 prediction", results["a4_predicted"], results["a4_exact"], threshold_pct=0.01)
                statuses.append(status)
                lines.append(line)

        lines.append("")
        lines.append("  --- Cross-Topology Ratio ---")
        lines.append("  C81a / C83a                    = %s" % fmt(results["cross_ratio_c81a_c83a"], 6))
        lines.append("  C*(C+1) = 42                   = %s" % fmt(results["target_42"], 6))
        if results.get("cross_ratio_miss_from_42") is not None:
            lines.append("  Miss from 42                   = %s %%" % fmt(results["cross_ratio_miss_from_42"], 4))
        lines.append("  C*(C+1) + beta/(C+1)           = %s" % fmt(results["target_refined"], 6))
        if results.get("cross_ratio_miss_refined") is not None:
            lines.append("  Miss refined                   = %s %%" % fmt(results["cross_ratio_miss_refined"], 4))

        lines.append("")
        lines.append("  --- Topology Modulus Structural Expressions ---")
        lines.append("  1 - k81                        = %s" % fmt(results["one_minus_k81"], 10))
        lines.append("  beta^3 * sin^4(pi/8) / C^2     = %s" % fmt(results["structural_k81"], 10))
        if results.get("k81_structural_miss") is not None:
            lines.append("  k81 structural miss             = %s %%" % fmt(results["k81_structural_miss"], 4))
            lines.append("  k81 ratio (struct/actual)       = %s" % fmt(results.get("k81_ratio", VDR(0)), 6))

        lines.append("  1 - k83                        = %s" % fmt(results["one_minus_k83"], 10))
        lines.append("  beta * sin^3(pi/8) * 7/6       = %s" % fmt(results["structural_k83"], 10))
        if results.get("k83_structural_miss") is not None:
            lines.append("  k83 structural miss             = %s %%" % fmt(results["k83_structural_miss"], 4))
            lines.append("  k83 ratio (struct/actual)       = %s" % fmt(results.get("k83_ratio", VDR(0)), 6))

        if not statuses:
            statuses.append("INFO")

        counts = summary_counts(statuses)
        lines.append("")
        lines.append(summary_line(counts))
        lines.append("=" * 70)
        return lines
    