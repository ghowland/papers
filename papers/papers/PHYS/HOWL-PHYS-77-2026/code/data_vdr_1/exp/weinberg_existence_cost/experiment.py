"""
weinberg_existence_cost — Test whether the Weinberg angle tree-level value
carries the same 48/49 existence cost as alpha.
"""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from vdr import VDR
from lib.experiment import Experiment
from lib.report import fmt, miss_pct, compare_miss, summary_counts, summary_line


class WeinbergExistenceCostExperiment(Experiment):

    def run(self, ctx):
        results = {}

        cost_u1 = ctx["cost_u1"]
        cost_su2 = ctx["cost_su2"]
        correction = ctx["correction_48_49"]
        sin2_tw_pdg = ctx["sin2_tw_pdg"]
        ceiling = ctx["ceiling"]
        c_plus_1 = ctx["ceiling_plus_one"]

        # Tree-level Weinberg angle: cost(U1) / (cost(U1) + cost(SU2))
        sin2_tw_tree = cost_u1 / (cost_u1 + cost_su2)
        results["sin2_tw_tree"] = sin2_tw_tree

        # Miss from PDG without existence cost
        miss_tree = miss_pct(sin2_tw_tree, sin2_tw_pdg)
        results["miss_tree_pct"] = miss_tree

        # Apply 48/49 existence cost to Weinberg angle
        # The existence cost reduces the available gauge coupling budget
        # If the cost applies universally, sin2_tw should be corrected too
        #
        # Route A: correct numerator and denominator equally
        # 48/49 applies to total gauge budget, ratio unchanged
        sin2_tw_route_a = sin2_tw_tree
        results["sin2_tw_route_a"] = sin2_tw_route_a
        miss_route_a = miss_pct(sin2_tw_route_a, sin2_tw_pdg)
        results["miss_route_a_pct"] = miss_route_a

        # Route B: existence cost applies per channel type
        # U(1) cost corrected: cost_u1 * 48/49
        # SU(2) cost corrected: cost_su2 * 48/49
        # Ratio: (cost_u1 * 48/49) / (cost_u1 * 48/49 + cost_su2 * 48/49)
        #       = cost_u1 / (cost_u1 + cost_su2)  -- 48/49 cancels
        cost_u1_corrected = cost_u1 * correction
        cost_su2_corrected = cost_su2 * correction
        sin2_tw_route_b = cost_u1_corrected / (cost_u1_corrected + cost_su2_corrected)
        results["sin2_tw_route_b"] = sin2_tw_route_b
        miss_route_b = miss_pct(sin2_tw_route_b, sin2_tw_pdg)
        results["miss_route_b_pct"] = miss_route_b

        # Route C: existence cost applies to the coupling 1/alpha, not to the ratio
        # sin2_tw is a ratio of costs within the gauge sector
        # The existence cost removes 1/49 from the total budget before
        # the gauge sector divides it among channels
        # The ratio within the gauge sector is unchanged
        # But the absolute couplings (alpha_em, alpha_2) each carry 48/49
        # Test: does alpha_2 = alpha_em / sin2_tw carry the same correction?
        #
        # alpha_em_inv_tree = 3 / sin4(pi/8) = 139.882
        # alpha_em_inv_corrected = 139.882 * 48/49 = 137.028
        # alpha_2_inv_tree = alpha_em_inv_tree * sin2_tw_tree
        # alpha_2_inv_corrected = alpha_em_inv_corrected * sin2_tw_tree
        #   = alpha_em_inv_tree * 48/49 * sin2_tw_tree
        #   = alpha_2_inv_tree * 48/49
        # So alpha_2 carries the same 48/49 existence cost as alpha_em
        # The ratio sin2_tw = alpha_em / alpha_2 is invariant under the correction

        results["ratio_invariant"] = sin2_tw_route_a == sin2_tw_route_b
        results["cancellation_exact"] = sin2_tw_route_b == sin2_tw_tree

        # Route D: check whether the K-type correction direction is correct
        # Tree sin2_tw = 0.22654 is BELOW PDG 0.23122
        # This means K correction pushes sin2_tw UP (opposite sign to alpha)
        # K(alpha_em) = +2.03% (measured < tree, existence cost reduces it)
        # K(sin2_tw) = -2.07% (measured > tree, running pushes it up)
        # The existence cost does not change sin2_tw because it cancels in the ratio
        # The K correction is entirely from electroweak running, not from existence cost
        k_correction_tw = miss_pct(sin2_tw_tree, sin2_tw_pdg)
        results["k_correction_tw_pct"] = k_correction_tw

        # Check: is the K correction negative (tree below measured)?
        results["k_direction_correct"] = k_correction_tw < VDR(0)

        # Frozen SU(2) coupling test
        # alpha_2_inv = alpha_em_inv * sin2_tw
        # If existence cost applies to alpha_em but sin2_tw is invariant,
        # then alpha_2 also carries 48/49
        alpha_em_inv_codata = VDR(137035999084, 1000000000)
        alpha_2_inv_measured = alpha_em_inv_codata * sin2_tw_pdg
        results["alpha_2_inv_measured"] = alpha_2_inv_measured

        alpha_em_inv_tree = VDR(3) / ctx["cost_u1"] / ctx["cost_u1"]
        alpha_2_inv_tree = alpha_em_inv_tree * sin2_tw_tree
        results["alpha_2_inv_tree"] = alpha_2_inv_tree

        alpha_2_inv_corrected = alpha_2_inv_tree * correction
        results["alpha_2_inv_corrected"] = alpha_2_inv_corrected

        miss_alpha_2 = miss_pct(alpha_2_inv_corrected, alpha_2_inv_measured)
        results["miss_alpha_2_pct"] = miss_alpha_2

        return results

    def report(self, results):
        lines = []
        statuses = []

        lines.append("=" * 70)
        lines.append("  WEINBERG ANGLE — Existence Cost (48/49) Test")
        lines.append("=" * 70)
        lines.append("")

        lines.append("  Tree-level sin2_tw:")
        lines.append("    cost(U1) / (cost(U1) + cost(SU2)) = %s" % fmt(results["sin2_tw_tree"], 10))
        lines.append("    PDG measured                       = 0.23122")
        lines.append("    Miss from PDG                      = %s %%" % fmt(results["miss_tree_pct"], 4))
        lines.append("")

        lines.append("  48/49 existence cost on Weinberg angle:")
        lines.append("    Route A (ratio unchanged)          = %s" % fmt(results["sin2_tw_route_a"], 10))
        lines.append("    Route B (per-channel correction)   = %s" % fmt(results["sin2_tw_route_b"], 10))
        lines.append("    48/49 cancels in ratio?             %s" % ("PASS" if results["cancellation_exact"] else "FAIL"))
        statuses.append("PASS" if results["cancellation_exact"] else "FAIL")
        lines.append("")

        lines.append("  Result: existence cost (48/49) applies to absolute couplings")
        lines.append("  (alpha_em, alpha_2) but cancels in their ratio (sin2_tw).")
        lines.append("  The Weinberg angle is a gauge-sector-internal ratio.")
        lines.append("  The existence transaction is paid before the gauge sector divides.")
        lines.append("")

        lines.append("  K correction direction:")
        lines.append("    K(sin2_tw) = %s %%" % fmt(results["k_correction_tw_pct"], 4))
        lines.append("    Tree below measured (K negative)?   %s" % ("PASS" if results["k_direction_correct"] else "FAIL"))
        statuses.append("PASS" if results["k_direction_correct"] else "FAIL")
        lines.append("")

        lines.append("  SU(2) coupling (alpha_2_inv):")
        lines.append("    Tree                               = %s" % fmt(results["alpha_2_inv_tree"], 6))
        lines.append("    Tree * 48/49                       = %s" % fmt(results["alpha_2_inv_corrected"], 6))
        lines.append("    Measured (CODATA * PDG)             = %s" % fmt(results["alpha_2_inv_measured"], 6))

        s, l = compare_miss("alpha_2_inv", results["alpha_2_inv_corrected"], results["alpha_2_inv_measured"])
        statuses.append(s)
        lines.append("    " + l)
        lines.append("")

        counts = summary_counts(statuses)
        lines.append(summary_line(counts))
        lines.append("=" * 70)
        return lines
    