"""
alpha_chain_elements — Independently verify every element that feeds into
1/alpha = 3/sin^4(pi/8) * 48/49, tracing each to its source.
22 tests covering: beta, sin^2(pi/8), ceiling, partition, cost function,
tree 1/alpha, C+1=7, and 48/49.
"""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from vdr import VDR
from lib.experiment import Experiment
from lib.report import fmt, miss_pct, summary_counts, summary_line
from vdr.math.transcendental import sin_series


class AlphaChainElementsExperiment(Experiment):

    def run(self, ctx):
        r = {}
        pi = ctx["pi_num"]
        beta = ctx["beta"]
        ceiling = ctx["ceiling"]
        ceil_p1 = ctx["ceiling_plus_one"]
        sin2 = ctx["sin2_pi8_num"]
        sin4 = ctx["sin4_pi8"]
        cost_u1 = ctx["cost_u1"]
        cost_su2 = ctx["cost_su2"]
        cost_su3 = ctx["cost_su3"]
        p3 = ctx["partition_3"]
        p2 = ctx["partition_2"]
        p1 = ctx["partition_1"]
        C_L1 = ctx["C_L1"]
        V = ctx["vertex_count"]
        D = ctx["dimension"]
        codata = ctx["codata_alpha_inv"]

        # Element A: beta = pi/4
        beta_computed = pi / VDR(4)
        r["A1_beta_computed"] = beta_computed
        r["A1_beta_match"] = "PASS" if self._close(beta_computed, beta) else "FAIL"

        beta_from_circ = VDR(2) * pi / C_L1
        r["A2_beta_from_circ"] = beta_from_circ
        r["A2_beta_from_circ_match"] = "PASS" if self._close(beta_from_circ, beta) else "FAIL"

        r["A3_C_L1"] = C_L1
        r["A3_C_L1_eq_8"] = "PASS" if C_L1 == VDR(8) else "FAIL"

        # Element B: sin^2(pi/8)
        arg = pi / C_L1  # pi/8
        sin_val = sin_series(arg, depth=16)
        sin2_computed = sin_val * sin_val
        r["B4_sin2_computed"] = sin2_computed
        r["B4_sin2_match"] = "PASS" if self._close(sin2_computed, sin2) else "FAIL"

        r["B5_sin2_eq_cost_u1"] = "PASS" if self._close(sin2, cost_u1) else "FAIL"

        sin4_computed = sin2_computed * sin2_computed
        r["B6_sin4_computed"] = sin4_computed
        r["B6_sin4_match"] = "PASS" if self._close(sin4_computed, sin4) else "FAIL"

        # Element C: ceiling = 6
        inv_sin2 = VDR(1) / sin2_computed
        inv_float = float(inv_sin2.to_fraction())
        import math
        ceil_computed = int(math.floor(inv_float))
        r["C7_inv_sin2"] = round(inv_float, 6)
        r["C7_ceil_computed"] = VDR(ceil_computed)
        r["C7_ceil_eq_6"] = "PASS" if ceil_computed == 6 else "FAIL"

        r["C8_ceil_eq_vertex"] = "PASS" if ceiling == V else "FAIL"

        gauge_sum = p3 + p2 + p1
        r["C9_gauge_sum"] = gauge_sum
        r["C9_saturation"] = "PASS" if gauge_sum == ceiling else "FAIL"

        # Element D: partition {3,2,1}
        # Enumerate all partitions of 6 into distinct positive integers
        partitions = []
        for a in range(6, 0, -1):
            if a == 6:
                partitions.append((a,))
            for b in range(min(a-1, 6-a), 0, -1):
                if a + b == 6:
                    partitions.append((a, b))
                for c in range(min(b-1, 6-a-b), 0, -1):
                    if a + b + c == 6:
                        partitions.append((a, b, c))
        three_part = [p for p in partitions if len(p) == 3]
        r["D10_partition_count"] = VDR(len(partitions))
        r["D10_three_part_count"] = VDR(len(three_part))
        r["D10_unique_three_part"] = "PASS" if len(three_part) == 1 and three_part[0] == (3, 2, 1) else "FAIL"

        r["D11_nmax_eq_D"] = "PASS" if p3 == D else "FAIL"

        r["D12_nmax_eq_V_over_2"] = "PASS" if p3 == V / VDR(2) else "FAIL"

        # Element E: cost function at all three indices
        arg1 = pi / VDR(8)
        arg2 = VDR(2) * pi / VDR(8)
        arg3 = VDR(3) * pi / VDR(8)
        s1 = sin_series(arg1, depth=16)
        s2 = sin_series(arg2, depth=16)
        s3 = sin_series(arg3, depth=16)
        cost1 = s1 * s1
        cost2 = s2 * s2
        cost3 = s3 * s3
        r["E13_cost1_computed"] = cost1
        r["E13_cost1_match"] = "PASS" if self._close(cost1, cost_u1) else "FAIL"

        r["E14_cost2_computed"] = cost2
        r["E14_cost2_eq_half"] = "PASS" if self._close(cost2, VDR(1, 2)) else "FAIL"

        r["E15_cost3_computed"] = cost3
        r["E15_cost3_match"] = "PASS" if self._close(cost3, cost_su3) else "FAIL"

        cost_sum = cost1 + cost2 + cost3
        r["E16_cost_sum"] = cost_sum
        r["E16_cost_sum_eq_3_2"] = "PASS" if self._close(cost_sum, ctx["three_halves"]) else "FAIL"

        # Element F: tree 1/alpha
        tree_from_nmax = p3 / sin4_computed
        r["F17_tree_from_nmax"] = tree_from_nmax
        r["F17_tree_match"] = "PASS" if self._close(tree_from_nmax, VDR(139882250, 1000000)) else "FAIL"

        tree_from_vertex = V / (VDR(2) * sin4_computed)
        r["F18_tree_from_vertex"] = tree_from_vertex
        r["F18_routes_agree"] = "PASS" if self._close(tree_from_nmax, tree_from_vertex) else "FAIL"

        K_pct = (tree_from_nmax - codata) / codata * VDR(100)
        r["F19_K_correction_pct"] = K_pct
        r["F19_K_near_2pct"] = "PASS" if self._in_range(K_pct, 2.0, 2.1) else "FAIL"

        # Element G: C+1 = 7 and 48/49
        c_plus_1 = ceiling + VDR(1)
        r["G20_c_plus_1"] = c_plus_1
        r["G20_eq_7"] = "PASS" if c_plus_1 == VDR(7) else "FAIL"

        r["G21_eq_V_plus_1"] = "PASS" if c_plus_1 == V + VDR(1) else "FAIL"

        correction = VDR(1) - VDR(1) / (c_plus_1 * c_plus_1)
        r["G22_correction"] = correction
        r["G22_eq_48_49"] = "PASS" if correction == ctx["forty_eight_forty_nine"] else "FAIL"

        return r

    def _close(self, a, b, tol=0.0001):
        m = miss_pct(a, b)
        if m is None:
            return False
        return abs(m.to_fraction()) < tol

    def _in_range(self, v, lo, hi):
        f = float(v.to_fraction())
        return lo <= f <= hi

    def report(self, results):
        lines = []
        statuses = []
        lines.append("=" * 70)
        lines.append("  ALPHA CHAIN — Element Verification (22 tests)")
        lines.append("=" * 70)
        lines.append("")

        tests = [
            ("A1", "beta = pi/4", "A1_beta_match"),
            ("A2", "beta = 2pi/C_L1", "A2_beta_from_circ_match"),
            ("A3", "C_L1 == 8", "A3_C_L1_eq_8"),
            ("B4", "sin^2(pi/8) computed", "B4_sin2_match"),
            ("B5", "sin^2(pi/8) == cost(U1)", "B5_sin2_eq_cost_u1"),
            ("B6", "sin^4(pi/8) computed", "B6_sin4_match"),
            ("C7", "floor(1/sin^2) == 6", "C7_ceil_eq_6"),
            ("C8", "ceiling == vertex_count", "C8_ceil_eq_vertex"),
            ("C9", "3+2+1 == ceiling", "C9_saturation"),
            ("D10", "{3,2,1} unique 3-part", "D10_unique_three_part"),
            ("D11", "N_max == D", "D11_nmax_eq_D"),
            ("D12", "N_max == V/2", "D12_nmax_eq_V_over_2"),
            ("E13", "cost(1) == sin^2(pi/8)", "E13_cost1_match"),
            ("E14", "cost(2) == 1/2", "E14_cost2_eq_half"),
            ("E15", "cost(3) == sin^2(3pi/8)", "E15_cost3_match"),
            ("E16", "cost sum == 3/2", "E16_cost_sum_eq_3_2"),
            ("F17", "tree 1/alpha = 139.882", "F17_tree_match"),
            ("F18", "vertex route == nmax route", "F18_routes_agree"),
            ("F19", "K correction ~ 2.03%", "F19_K_near_2pct"),
            ("G20", "C+1 == 7", "G20_eq_7"),
            ("G21", "C+1 == V+1", "G21_eq_V_plus_1"),
            ("G22", "correction == 48/49", "G22_eq_48_49"),
        ]

        for tid, label, key in tests:
            status = results[key]
            statuses.append(status)
            lines.append("  %s  %-35s %s" % (tid, label, status))

        lines.append("")
        counts = summary_counts(statuses)
        lines.append(summary_line(counts))
        lines.append("=" * 70)
        return lines
    