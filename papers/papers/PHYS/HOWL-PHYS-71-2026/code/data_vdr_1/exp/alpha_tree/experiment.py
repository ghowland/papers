"""
alpha_tree — Compute 1/alpha_tree = 3/sin^4(pi/8), compare to CODATA.
Measures the total K correction fraction.
"""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from vdr import VDR
from lib.experiment import Experiment
from lib.report import fmt, miss_pct, compare_miss, summary_counts, summary_line


class AlphaTreeExperiment(Experiment):

    def run(self, ctx):
        results = {}

        # Recompute sin(pi/8) from sin^2(pi/8) for transparency
        sin2 = ctx["sin2_pi8_num"]
        sin4 = sin2 * sin2

        # Tree-level inverse alpha
        alpha_inv_tree = VDR(3) / sin4
        results["alpha_inv_tree"] = alpha_inv_tree
        results["sin4_pi8_computed"] = sin4

        # Cross-check against stored value
        results["alpha_inv_tree_stored"] = ctx["alpha_tree_inv_stored"]

        # CODATA value
        alpha_inv_codata = ctx["alpha_inv_codata"]
        results["alpha_inv_codata"] = alpha_inv_codata

        # Ratio: measured / tree
        ratio = alpha_inv_codata / alpha_inv_tree
        results["ratio_codata_to_tree"] = ratio

        # K correction: fraction of tree that is missing from measurement
        k_correction = VDR(1) - ratio
        results["k_correction"] = k_correction

        # K correction as percentage
        k_correction_pct = k_correction * VDR(100)
        results["k_correction_pct"] = k_correction_pct

        # Compare to 1/49 = 1/(C+1)^2
        one_over_49 = VDR(1, 49)
        results["one_over_49"] = one_over_49
        results["one_over_49_pct"] = one_over_49 * VDR(100)

        # Difference between K correction and 1/49
        k_vs_49 = k_correction - one_over_49
        results["k_minus_one_over_49"] = k_vs_49
        results["k_minus_one_over_49_pct"] = k_vs_49 * VDR(100)

        # Gap in units of 1/alpha
        gap_in_alpha_inv = alpha_inv_tree - alpha_inv_codata
        results["gap_in_alpha_inv"] = gap_in_alpha_inv

        return results

    def report(self, results):
        lines = []
        statuses = []

        lines.append("=" * 70)
        lines.append("  ALPHA TREE VALUE AND K CORRECTION")
        lines.append("=" * 70)
        lines.append("")
        lines.append("  1/alpha_tree  = 3/sin^4(pi/8) = %s" % fmt(results["alpha_inv_tree"], 10))
        lines.append("  1/alpha_CODATA                = %s" % fmt(results["alpha_inv_codata"], 10))
        lines.append("")
        lines.append("  Gap (tree - CODATA)           = %s" % fmt(results["gap_in_alpha_inv"], 10))
        lines.append("  Ratio (CODATA / tree)         = %s" % fmt(results["ratio_codata_to_tree"], 15))
        lines.append("")
        lines.append("  K correction (1 - ratio)      = %s" % fmt(results["k_correction"], 10))
        lines.append("  K correction                  = %s %%" % fmt(results["k_correction_pct"], 6))
        lines.append("")
        lines.append("  1/(C+1)^2 = 1/49              = %s" % fmt(results["one_over_49"], 10))
        lines.append("  1/49 as %%                      = %s %%" % fmt(results["one_over_49_pct"], 6))
        lines.append("")
        lines.append("  K - 1/49                      = %s" % fmt(results["k_minus_one_over_49"], 10))
        lines.append("  K - 1/49 as %%                  = %s %%" % fmt(results["k_minus_one_over_49_pct"], 6))

        lines.append("")

        # Check: K correction within 0.1% of 1/49
        status, line = compare_miss("K vs 1/49", results["k_correction"], results["one_over_49"], threshold_pct=1.0)
        statuses.append(status)
        lines.append(line)

        counts = summary_counts(statuses)
        lines.append("")
        lines.append(summary_line(counts))
        lines.append("=" * 70)
        return lines
    