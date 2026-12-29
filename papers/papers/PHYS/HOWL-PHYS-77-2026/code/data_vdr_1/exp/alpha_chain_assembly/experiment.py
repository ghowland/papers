"""
alpha_chain_assembly — Assemble the full 1/alpha = 3/sin^4(pi/8) * 48/49
via two independent routes (gauge index and vertex) and compare to CODATA.
"""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from vdr import VDR
from lib.experiment import Experiment
from lib.report import fmt, miss_pct, summary_counts, summary_line
from vdr.math.transcendental import sin_series


class AlphaChainAssemblyExperiment(Experiment):

    def run(self, ctx):
        r = {}
        pi = ctx["pi_num"]
        sin4 = ctx["sin4_pi8"]
        ceiling = ctx["ceiling"]
        p3 = ctx["partition_3"]
        V = ctx["vertex_count"]
        codata = ctx["codata_alpha_inv"]

        # Recompute sin^4 from scratch for independence
        arg = pi / VDR(8)
        s = sin_series(arg, depth=16)
        sin4_fresh = s * s * s * s
        r["sin4_fresh"] = sin4_fresh

        # Route 1: gauge index
        r["R1_nmax"] = p3
        tree_gauge = p3 / sin4_fresh
        r["R1_tree"] = tree_gauge

        c_plus_1 = ceiling + VDR(1)
        correction_gauge = VDR(1) - VDR(1) / (c_plus_1 * c_plus_1)
        r["R1_correction"] = correction_gauge

        corrected_gauge = tree_gauge * correction_gauge
        r["R1_corrected"] = corrected_gauge

        miss_gauge = miss_pct(corrected_gauge, codata)
        r["R1_miss_pct"] = miss_gauge

        # Route 2: vertex
        r["R2_vertex"] = V
        tree_vertex = V / (VDR(2) * sin4_fresh)
        r["R2_tree"] = tree_vertex

        v_plus_1 = V + VDR(1)
        correction_vertex = VDR(1) - VDR(1) / (v_plus_1 * v_plus_1)
        r["R2_correction"] = correction_vertex

        corrected_vertex = tree_vertex * correction_vertex
        r["R2_corrected"] = corrected_vertex

        miss_vertex = miss_pct(corrected_vertex, codata)
        r["R2_miss_pct"] = miss_vertex

        # Agreement checks
        tree_match = miss_pct(tree_gauge, tree_vertex)
        r["routes_tree_agree_miss"] = tree_match
        r["routes_tree_agree"] = "PASS" if tree_match is not None and abs(tree_match.to_fraction()) < 0.0001 else "FAIL"

        corr_match = miss_pct(correction_gauge, correction_vertex)
        r["routes_corr_agree_miss"] = corr_match
        r["routes_corr_agree"] = "PASS" if corr_match is not None and abs(corr_match.to_fraction()) < 0.0001 else "FAIL"

        final_match = miss_pct(corrected_gauge, corrected_vertex)
        r["routes_final_agree_miss"] = final_match
        r["routes_final_agree"] = "PASS" if final_match is not None and abs(final_match.to_fraction()) < 0.0001 else "FAIL"

        # CODATA comparison
        r["codata"] = codata
        r["miss_from_codata_pct"] = miss_gauge
        r["within_001_pct"] = "PASS" if miss_gauge is not None and abs(miss_gauge.to_fraction()) < 0.01 else "FAIL"

        return r

    def report(self, results):
        lines = []
        statuses = []

        lines.append("=" * 70)
        lines.append("  ALPHA CHAIN — Assembly (Two Routes)")
        lines.append("=" * 70)
        lines.append("")
        lines.append("  Route 1 (gauge index N_max = 3):")
        lines.append("    Tree 1/alpha     = %s" % fmt(results["R1_tree"], 6))
        lines.append("    Correction       = %s" % fmt(results["R1_correction"], 8))
        lines.append("    Corrected        = %s" % fmt(results["R1_corrected"], 6))
        lines.append("    Miss from CODATA = %s %%" % fmt(results["R1_miss_pct"], 4))
        lines.append("")
        lines.append("  Route 2 (vertex count V = 6):")
        lines.append("    Tree 1/alpha     = %s" % fmt(results["R2_tree"], 6))
        lines.append("    Correction       = %s" % fmt(results["R2_correction"], 8))
        lines.append("    Corrected        = %s" % fmt(results["R2_corrected"], 6))
        lines.append("    Miss from CODATA = %s %%" % fmt(results["R2_miss_pct"], 4))
        lines.append("")

        for label, key in [
            ("Tree values agree", "routes_tree_agree"),
            ("Corrections agree", "routes_corr_agree"),
            ("Final values agree", "routes_final_agree"),
            ("Within 0.01% of CODATA", "within_001_pct"),
        ]:
            s = results[key]
            statuses.append(s)
            lines.append("  %-30s %s" % (label, s))

        lines.append("")
        counts = summary_counts(statuses)
        lines.append(summary_line(counts))
        lines.append("=" * 70)
        return lines
    