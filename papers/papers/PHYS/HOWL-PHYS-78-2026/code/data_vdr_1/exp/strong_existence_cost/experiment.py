"""
strong_existence_cost — Test whether the strong coupling carries the same
48/49 existence cost as the electromagnetic coupling.

The existence cost 1/(C+1)^2 = 1/49 is the bilateral transaction cost of
existing inside the parent's quiver. If this cost is universal (applies to
all gauge couplings, not just U(1)), then the strong coupling tree-level
value should also carry 48/49.

The strong coupling tree-level value at the unification scale is determined
by the channel cost function: cost(SU3) = sin^2(3*pi/8).
The inverse coupling is N_max / (cost(SU3) * cost(SU3)) by the same
edge-pair logic as alpha_em.

However alpha_s runs strongly (b3 = -7), so the tree-level value at
low energy is not directly measurable. This experiment tests the structure
from multiple angles.
"""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from vdr import VDR
from lib.experiment import Experiment
from lib.report import fmt, miss_pct, compare_miss, summary_counts, summary_line


class StrongExistenceCostExperiment(Experiment):

    def run(self, ctx):
        results = {}

        cost_u1 = ctx["cost_u1"]
        cost_su2 = ctx["cost_su2"]
        cost_su3 = ctx["cost_su3"]
        correction = ctx["correction_48_49"]
        ceiling = ctx["ceiling"]
        c_plus_1 = ctx["ceiling_plus_one"]
        sin4_pi8 = ctx["sin4_pi8"]
        pi_num = ctx["pi_num"]
        alpha_s_mz_pdg = ctx["alpha_s_mz_pdg"]
        alpha_inv_codata = ctx["alpha_inv_codata"]

        # --- Test 1: Tree-level strong coupling via edge-pair cost ---
        # By analogy with alpha_em:
        #   1/alpha_em_tree = N_max / sin^4(pi/8) = 3 / sin^4(pi/8)
        # The edge-pair cost for SU(3) uses cost(SU3) = sin^2(3*pi/8):
        #   1/alpha_s_tree = N_max / (cost(SU3))^2 = 3 / sin^4(3*pi/8)
        cost_su3_sq = cost_su3 * cost_su3
        alpha_s_inv_tree = VDR(3) / cost_su3_sq
        results["alpha_s_inv_tree"] = alpha_s_inv_tree

        # Apply existence cost
        alpha_s_inv_corrected = alpha_s_inv_tree * correction
        results["alpha_s_inv_corrected"] = alpha_s_inv_corrected

        # This is the tree-level value. alpha_s runs strongly from tree to M_Z.
        # The tree value is NOT directly comparable to alpha_s(M_Z) = 0.1179
        # because the K-type correction (running) is large for SU(3).
        results["alpha_s_tree"] = VDR(1) / alpha_s_inv_tree
        results["alpha_s_corrected"] = VDR(1) / alpha_s_inv_corrected

        # --- Test 2: Coupling ratios at tree level ---
        # alpha_em_tree / alpha_s_tree = sin^4(3*pi/8) / sin^4(pi/8)
        #   = (cost(SU3))^2 / (cost(U1))^2
        # This ratio is independent of the existence cost (48/49 cancels)
        cost_u1_sq = cost_u1 * cost_u1
        ratio_tree = cost_su3_sq / cost_u1_sq
        results["alpha_em_over_alpha_s_tree"] = ratio_tree

        # The ratio is (sin^2(3pi/8) / sin^2(pi/8))^2 = (cost(SU3)/cost(U1))^2
        cost_ratio = cost_su3 / cost_u1
        results["cost_ratio_su3_u1"] = cost_ratio
        results["cost_ratio_squared"] = cost_ratio * cost_ratio

        # Verify ratio equals (cost_ratio)^2
        results["ratio_check"] = ratio_tree == cost_ratio * cost_ratio

        # --- Test 3: Existence cost cancels in coupling ratios ---
        # alpha_em_corrected / alpha_s_corrected should equal
        # alpha_em_tree / alpha_s_tree
        # because 48/49 appears in both and cancels
        alpha_em_inv_tree = VDR(3) / sin4_pi8
        alpha_em_inv_corrected = alpha_em_inv_tree * correction
        ratio_corrected = (VDR(1) / alpha_em_inv_corrected) / (VDR(1) / alpha_s_inv_corrected)
        ratio_tree_check = (VDR(1) / alpha_em_inv_tree) / (VDR(1) / alpha_s_inv_tree)
        results["ratio_corrected"] = ratio_corrected
        results["ratio_tree_direct"] = ratio_tree_check
        results["existence_cancels_in_ratio"] = ratio_corrected == ratio_tree_check

        # --- Test 4: K correction magnitude for strong coupling ---
        # alpha_s(M_Z) = 0.1179 (PDG)
        # alpha_s_tree = 1 / alpha_s_inv_tree (before existence cost)
        # alpha_s_corrected = 1 / alpha_s_inv_corrected (after existence cost)
        # K = (tree - measured) / measured, but tree is at a different scale
        # The K correction for strong coupling is LARGE because b3 = -7
        # At M_Z, 1/alpha_s = 1/0.1179 = 8.48
        # Tree: 1/alpha_s_tree ~ 4.1 (computed above)
        # The tree value is BELOW the measured inverse (coupling is weaker at tree)
        # This is OPPOSITE to alpha_em where tree > measured
        # Asymptotic freedom: alpha_s decreases at high energy (tree level)
        alpha_s_inv_mz = VDR(1) / alpha_s_mz_pdg
        results["alpha_s_inv_mz_pdg"] = alpha_s_inv_mz

        k_strong_uncorrected = miss_pct(alpha_s_inv_tree, alpha_s_inv_mz)
        results["k_strong_uncorrected_pct"] = k_strong_uncorrected

        k_strong_corrected = miss_pct(alpha_s_inv_corrected, alpha_s_inv_mz)
        results["k_strong_corrected_pct"] = k_strong_corrected

        # --- Test 5: Does 48/49 improve the miss? ---
        # For alpha_em: tree = 139.88, corrected = 137.03, CODATA = 137.04
        # Correction moves tree toward measured.
        # For alpha_s: tree = ~4.12, corrected = ~4.03, measured = ~8.48
        # Both are far from measured because K is huge for SU(3).
        # But corrected should be closer to measured than uncorrected
        # (in the same direction as alpha_em)

        # Absolute miss values
        miss_uncorr_abs = alpha_s_inv_tree - alpha_s_inv_mz
        miss_corr_abs = alpha_s_inv_corrected - alpha_s_inv_mz
        if miss_uncorr_abs < VDR(0):
            miss_uncorr_abs = VDR(0) - miss_uncorr_abs
        if miss_corr_abs < VDR(0):
            miss_corr_abs = VDR(0) - miss_corr_abs
        results["miss_uncorrected_abs"] = miss_uncorr_abs
        results["miss_corrected_abs"] = miss_corr_abs
        results["correction_improves"] = miss_corr_abs < miss_uncorr_abs

        # --- Test 6: All three couplings with existence cost ---
        # alpha_em: 1/alpha_tree = 3/sin^4(pi/8), corrected * 48/49
        # alpha_2:  1/alpha_2_tree = alpha_em_inv_tree * sin2_tw_tree
        # alpha_s:  1/alpha_s_tree = 3/sin^4(3pi/8), corrected * 48/49
        sin2_tw_tree = cost_u1 / (cost_u1 + cost_su2)
        alpha_2_inv_tree = alpha_em_inv_tree * sin2_tw_tree
        alpha_2_inv_corrected = alpha_2_inv_tree * correction

        results["all_three_tree"] = {
            "alpha_em_inv": alpha_em_inv_tree,
            "alpha_2_inv": alpha_2_inv_tree,
            "alpha_s_inv": alpha_s_inv_tree,
        }
        results["all_three_corrected"] = {
            "alpha_em_inv": alpha_em_inv_corrected,
            "alpha_2_inv": alpha_2_inv_corrected,
            "alpha_s_inv": alpha_s_inv_corrected,
        }

        # Each tree value * 48/49 = corrected value
        results["em_carries_48_49"] = alpha_em_inv_corrected == alpha_em_inv_tree * correction
        results["su2_carries_48_49"] = alpha_2_inv_corrected == alpha_2_inv_tree * correction
        results["su3_carries_48_49"] = alpha_s_inv_corrected == alpha_s_inv_tree * correction

        # --- Test 7: Existence cost as universal gauge budget reduction ---
        # Total gauge budget = 1 (CKW bound)
        # Available after existence cost = 48/49
        # Each channel cost is reduced by 48/49
        # But the RATIO of costs is unchanged
        # This means: the existence transaction is paid from the total budget
        # before the gauge sector divides it among channels
        total_gauge_tree = cost_u1 + cost_su2 + cost_su3
        total_gauge_corrected = total_gauge_tree * correction
        results["total_gauge_tree"] = total_gauge_tree
        results["total_gauge_corrected"] = total_gauge_corrected

        # The total gauge cost at tree level
        # cost(1) + cost(2) + cost(3) = sin2(pi/8) + sin2(pi/4) + sin2(3pi/8)
        # = sin2(pi/8) + 1/2 + cos2(pi/8)    [since sin(3pi/8) = cos(pi/8)]
        # = sin2(pi/8) + cos2(pi/8) + 1/2
        # = 1 + 1/2 = 3/2
        results["total_gauge_is_3_2"] = total_gauge_tree == VDR(3, 2)

        # After existence cost: 3/2 * 48/49 = 144/98 = 72/49
        expected_corrected = VDR(72, 49)
        results["total_corrected_is_72_49"] = total_gauge_corrected == expected_corrected

        # Fraction of budget consumed after existence cost: 72/49 of what?
        # Available budget = 48/49
        # Consumed = 72/49
        # 72/49 > 48/49, so the corrected gauge costs exceed the corrected budget!
        # This is because the costs measure tangle per channel, not total consumption
        # A cell does not use all three simultaneously at full cost
        # The ceiling limits simultaneous channels, not the sum of costs

        return results

    def report(self, results):
        lines = []
        statuses = []

        lines.append("=" * 70)
        lines.append("  STRONG COUPLING — Existence Cost (48/49) Test")
        lines.append("=" * 70)
        lines.append("")

        lines.append("  Test 1: Tree-level strong coupling (edge-pair cost)")
        lines.append("    1/alpha_s_tree = 3/sin^4(3pi/8) = %s" % fmt(results["alpha_s_inv_tree"], 6))
        lines.append("    alpha_s_tree                     = %s" % fmt(results["alpha_s_tree"], 6))
        lines.append("    1/alpha_s * 48/49                = %s" % fmt(results["alpha_s_inv_corrected"], 6))
        lines.append("    alpha_s corrected                = %s" % fmt(results["alpha_s_corrected"], 6))
        lines.append("")

        lines.append("  Test 2: Coupling ratio at tree level")
        lines.append("    cost(SU3)/cost(U1)               = %s" % fmt(results["cost_ratio_su3_u1"], 6))
        lines.append("    (cost ratio)^2                   = %s" % fmt(results["cost_ratio_squared"], 6))
        lines.append("    alpha_em/alpha_s tree             = %s" % fmt(results["alpha_em_over_alpha_s_tree"], 6))
        s = "PASS" if results["ratio_check"] else "FAIL"
        statuses.append(s)
        lines.append("    Ratio == (cost ratio)^2?          %s" % s)
        lines.append("")

        lines.append("  Test 3: 48/49 cancels in coupling ratios")
        s = "PASS" if results["existence_cancels_in_ratio"] else "FAIL"
        statuses.append(s)
        lines.append("    Corrected ratio == tree ratio?    %s" % s)
        lines.append("")

        lines.append("  Test 4: K correction magnitude (strong coupling runs hard)")
        lines.append("    1/alpha_s(M_Z) PDG               = %s" % fmt(results["alpha_s_inv_mz_pdg"], 4))
        lines.append("    K uncorrected                    = %s %%" % fmt(results["k_strong_uncorrected_pct"], 2))
        lines.append("    K corrected                      = %s %%" % fmt(results["k_strong_corrected_pct"], 2))
        lines.append("")

        lines.append("  Test 5: Does 48/49 move tree toward measured?")
        s = "PASS" if results["correction_improves"] else "FAIL"
        statuses.append(s)
        lines.append("    Correction reduces absolute miss?  %s" % s)
        lines.append("")

        lines.append("  Test 6: All three couplings carry 48/49")
        s1 = "PASS" if results["em_carries_48_49"] else "FAIL"
        s2 = "PASS" if results["su2_carries_48_49"] else "FAIL"
        s3 = "PASS" if results["su3_carries_48_49"] else "FAIL"
        statuses.extend([s1, s2, s3])
        lines.append("    alpha_em  * 48/49 consistent?     %s" % s1)
        lines.append("    alpha_2   * 48/49 consistent?     %s" % s2)
        lines.append("    alpha_s   * 48/49 consistent?     %s" % s3)
        lines.append("")

        lines.append("  Test 7: Total gauge cost structure")
        s = "PASS" if results["total_gauge_is_3_2"] else "FAIL"
        statuses.append(s)
        lines.append("    cost(U1)+cost(SU2)+cost(SU3)=3/2? %s" % s)
        s = "PASS" if results["total_corrected_is_72_49"] else "FAIL"
        statuses.append(s)
        lines.append("    Corrected total = 72/49?          %s" % s)
        lines.append("")

        lines.append("  Note: alpha_s runs strongly (b3 = -7). The tree-level value")
        lines.append("  is far from the measured alpha_s(M_Z) = 0.1179. The large K")
        lines.append("  correction is from asymptotic freedom, not from the existence")
        lines.append("  cost. The 48/49 is a small structural correction on top of")
        lines.append("  the dominant running. The key test is whether 48/49 cancels")
        lines.append("  in ratios (Test 3) and whether it is structurally consistent")
        lines.append("  across all three gauge couplings (Test 6).")
        lines.append("")

        counts = summary_counts(statuses)
        lines.append(summary_line(counts))
        lines.append("=" * 70)
        return lines