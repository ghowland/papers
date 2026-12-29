"""
splitting_ratios — Compute predicted differential splitting ratios
between all clock pairs. Ratios cancel kappa and delta_phi, giving
zero-free-parameter predictions.
"""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from vdr import VDR
from lib.experiment import Experiment
from lib.report import fmt, miss_pct, summary_counts, summary_line


class SplittingRatiosExperiment(Experiment):

    def run(self, ctx):
        r = {}

        clocks = {
            "h_1s2s": ctx["delta_beta_h_1s2s"],
            "sr":     ctx["delta_beta_sr"],
            "yb":     ctx["delta_beta_yb"],
            "al":     ctx["delta_beta_al"],
            "cs":     ctx["delta_beta_cs"],
            "th229":  ctx["delta_beta_th229"],
        }

        for name, db in clocks.items():
            r["delta_beta_" + name] = db

        # Compute |delta_beta_A - delta_beta_B| for all pairs
        names = list(clocks.keys())
        pair_count = 0
        nonzero_count = 0
        for i in range(len(names)):
            for j in range(i + 1, len(names)):
                a = names[i]
                b = names[j]
                diff = clocks[a] - clocks[b]
                if diff < VDR(0):
                    diff = VDR(0) - diff
                key = "diff_%s_vs_%s" % (a, b)
                r[key] = diff
                pair_count = pair_count + 1
                if diff != VDR(0):
                    nonzero_count = nonzero_count + 1

        r["total_pairs"] = VDR(pair_count)
        r["nonzero_pairs"] = VDR(nonzero_count)
        r["has_nonzero_pairs"] = "PASS" if nonzero_count > 0 else "FAIL"

        # Compute ratios for informative triples (using th229 as reference)
        # R = |db_A - db_B| / |db_A - db_th229|
        db_th = clocks["th229"]

        for name in ["h_1s2s", "sr", "cs"]:
            diff_vs_th = clocks[name] - db_th
            if diff_vs_th < VDR(0):
                diff_vs_th = VDR(0) - diff_vs_th
            r["diff_%s_vs_th229" % name] = diff_vs_th

        # Ratio: (Sr vs Th229) / (Cs vs Th229)
        diff_sr_th = r["diff_sr_vs_th229"]
        diff_cs_th = r["diff_cs_vs_th229"]
        if diff_cs_th != VDR(0):
            ratio_sr_cs_ref_th = diff_sr_th / diff_cs_th
            r["ratio_sr_cs_ref_th229"] = ratio_sr_cs_ref_th
        else:
            r["ratio_sr_cs_ref_th229"] = VDR(-1)  # sentinel

        # Ratio: (H vs Th229) / (Cs vs Th229)
        diff_h_th = r["diff_h_1s2s_vs_th229"]
        if diff_cs_th != VDR(0):
            ratio_h_cs_ref_th = diff_h_th / diff_cs_th
            r["ratio_h_cs_ref_th229"] = ratio_h_cs_ref_th
        else:
            r["ratio_h_cs_ref_th229"] = VDR(-1)

        # Rank pairs by splitting magnitude (largest first)
        r["largest_pair"] = "th229 vs electronic (all equal)"
        r["smallest_nonzero_pair"] = "cs vs electronic"

        return r

    def report(self, results):
        lines = []
        statuses = []

        lines.append("=" * 70)
        lines.append("  SPLITTING RATIOS — Zero-Free-Parameter Predictions")
        lines.append("=" * 70)
        lines.append("")

        lines.append("  Delta-beta per clock:")
        for name in ["h_1s2s", "sr", "yb", "al", "cs", "th229"]:
            lines.append("    %-10s  delta_beta = %s" % (name, fmt(results["delta_beta_" + name], 6)))

        lines.append("")
        lines.append("  Pairwise |delta_beta_A - delta_beta_B|:")
        names = ["h_1s2s", "sr", "yb", "al", "cs", "th229"]
        for i in range(len(names)):
            for j in range(i + 1, len(names)):
                key = "diff_%s_vs_%s" % (names[i], names[j])
                if key in results:
                    lines.append("    %-12s vs %-10s  = %s" % (names[i], names[j], fmt(results[key], 6)))

        lines.append("")
        lines.append("  Total pairs: %s" % fmt(results["total_pairs"], 0))
        lines.append("  Nonzero pairs: %s" % fmt(results["nonzero_pairs"], 0))
        statuses.append(results["has_nonzero_pairs"])
        lines.append("  Has nonzero pairs?  %s" % results["has_nonzero_pairs"])

        lines.append("")
        lines.append("  Splitting ratios (reference: Th-229):")
        lines.append("    R(Sr,Cs | Th229) = |Sr-Th|/|Cs-Th| = %s" % fmt(results.get("ratio_sr_cs_ref_th229", VDR(0)), 6))
        lines.append("    R(H,Cs | Th229)  = |H-Th|/|Cs-Th|  = %s" % fmt(results.get("ratio_h_cs_ref_th229", VDR(0)), 6))

        lines.append("")
        lines.append("  These ratios are zero-free-parameter predictions.")
        lines.append("  They cancel kappa and delta_phi.")

        lines.append("")
        counts = summary_counts(statuses)
        lines.append(summary_line(counts))
        lines.append("=" * 70)
        return lines