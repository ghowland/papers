"""
hop_exhaustion_matrix — Assemble the 5x10 exhaustion matrix from all
hop arithmetic experiments. Determine MATCH/MISMATCH for each cell.
Prove by exhaustion that only L1 matches all 10 diagnostics.

Diagnostics:
  D1  Bounding ratio = pi/4
  D2  Lp circumference = 8
  D3  L2/Lp circumference ratio = pi/4
  D4  Bounding region side count = 4
  D5  Period decomposition: C_p * beta == 2*pi
  D6  Cost function denominator = C_p = 8
  D7  Fourier leading coefficient = 4/pi
  D8  h/hbar ratio = 8*beta (same test as D5)
  D9  Tree-level 1/alpha = 139.882 (within 0.001%)
  D10 48/49 correction = 48/49
"""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

import sys
from vdr import VDR
from lib.experiment import Experiment
from lib.report import fmt, miss_pct, summary_counts, summary_line


class HopExhaustionMatrixExperiment(Experiment):

    def run(self, ctx):
        sys.set_int_max_str_digits(10000)
        results = {}
        pi_num = ctx["pi_num"]
        beta = ctx["beta"]
        two_pi = VDR(2) * pi_num
        eight_beta = VDR(8) * beta

        candidates = ["L1", "L2", "Linf", "hex", "tri"]

        # Target values
        target_ratio = beta  # pi/4
        target_circ = ctx["target_circumference"]  # 8
        target_circ_ratio = beta  # pi/4
        target_sides = VDR(4)
        target_period = two_pi  # C_p * beta should equal 2*pi
        target_fourier = VDR(4) / pi_num  # 4/pi
        target_alpha = ctx["target_alpha_tree_inv"]  # 139.882...
        target_corr = ctx["target_correction"]  # 48/49

        for cand in candidates:
            C_p = ctx["C_" + cand]
            ratio = ctx["ratio_" + cand]
            ceiling = ctx["ceiling_" + cand]
            alpha_inv = ctx["alpha_tree_inv_" + cand]
            correction = ctx["correction_" + cand]
            fourier = ctx["fourier_" + cand]
            sides = ctx["sides_" + cand]

            prefix = cand + "_"

            # D1: bounding ratio = pi/4
            m1 = miss_pct(ratio, target_ratio)
            d1_match = self._check_match(m1, 0.01)
            results[prefix + "D1_val"] = ratio
            results[prefix + "D1_match"] = d1_match

            # D2: circumference = 8
            m2 = miss_pct(C_p, target_circ)
            d2_match = self._check_match(m2, 0.1)
            results[prefix + "D2_val"] = C_p
            results[prefix + "D2_match"] = d2_match

            # D3: L2/Lp ratio = pi/4
            circ_ratio = two_pi / C_p
            m3 = miss_pct(circ_ratio, target_circ_ratio)
            d3_match = self._check_match(m3, 0.01)
            results[prefix + "D3_val"] = circ_ratio
            results[prefix + "D3_match"] = d3_match

            # D4: side count = 4
            d4_match = "MATCH" if sides == target_sides else "MISMATCH"
            results[prefix + "D4_val"] = sides
            results[prefix + "D4_match"] = d4_match

            # D5: C_p * beta == 2*pi
            period_product = C_p * beta
            m5 = miss_pct(period_product, target_period)
            d5_match = self._check_match(m5, 0.01)
            results[prefix + "D5_val"] = period_product
            results[prefix + "D5_match"] = d5_match

            # D6: cost denominator = C_p = 8 (same as D2)
            d6_match = d2_match
            results[prefix + "D6_val"] = C_p
            results[prefix + "D6_match"] = d6_match

            # D7: Fourier coefficient = 4/pi
            m7 = miss_pct(fourier, target_fourier)
            d7_match = self._check_match(m7, 0.1)
            results[prefix + "D7_val"] = fourier
            results[prefix + "D7_match"] = d7_match

            # D8: 8*beta = 2*pi (same structural test as D5)
            d8_match = d5_match
            results[prefix + "D8_val"] = period_product
            results[prefix + "D8_match"] = d8_match

            # D9: tree 1/alpha within 0.001% of 139.882
            m9 = miss_pct(alpha_inv, target_alpha)
            d9_match = self._check_match(m9, 0.001)
            results[prefix + "D9_val"] = alpha_inv
            results[prefix + "D9_match"] = d9_match

            # D10: correction = 48/49
            m10 = miss_pct(correction, target_corr)
            d10_match = self._check_match(m10, 0.01)
            results[prefix + "D10_val"] = correction
            results[prefix + "D10_match"] = d10_match

            # Total matches
            matches = [results[prefix + "D%d_match" % d] for d in range(1, 11)]
            match_count = sum(1 for m in matches if m == "MATCH")
            results[prefix + "match_count"] = VDR(match_count)
            results[prefix + "all_match"] = "YES" if match_count == 10 else "NO"

        # Overall result
        l1_all = results["L1_all_match"]
        others_any = any(results[c + "_all_match"] == "YES" for c in ["L2", "Linf", "hex", "tri"])
        results["unique_L1"] = "PASS" if (l1_all == "YES" and not others_any) else "FAIL"

        return results

    def _check_match(self, miss_vdr, threshold):
        if miss_vdr is None:
            return "MISMATCH"
        m_frac = miss_vdr.to_fraction()
        return "MATCH" if abs(m_frac) < threshold else "MISMATCH"

    def report(self, results):
        lines = []
        candidates = ["L1", "L2", "Linf", "hex", "tri"]
        diag_labels = ["D1", "D2", "D3", "D4", "D5", "D6", "D7", "D8", "D9", "D10"]
        cand_names = {
            "L1": "L1 (rect)", "L2": "L2 (circ)", "Linf": "L-inf",
            "hex": "Hex", "tri": "Tri"
        }

        lines.append("=" * 78)
        lines.append("  PHYS-72 HOP ARITHMETIC EXHAUSTION MATRIX")
        lines.append("=" * 78)
        lines.append("")

        # Header
        header = "  %-12s" % "Candidate"
        for d in diag_labels:
            header += " %-4s" % d
        header += "  Total"
        lines.append(header)
        lines.append("  " + "-" * 72)

        # Rows
        statuses = []
        for cand in candidates:
            prefix = cand + "_"
            row = "  %-12s" % cand_names[cand]
            for d in diag_labels:
                match = results[prefix + d + "_match"]
                sym = " Y " if match == "MATCH" else " . "
                row += " %-4s" % sym
            count = fmt(results[prefix + "match_count"], 0)
            row += "  %s/10" % count
            lines.append(row)

            all_match = results[prefix + "all_match"]
            statuses.append("PASS" if all_match == "YES" else "FAIL")

        lines.append("  " + "-" * 72)
        lines.append("")

        # Detailed values for L1 (the winner)
        lines.append("  L1 diagnostic values:")
        diag_names = [
            "Bounding ratio", "Circumference", "L2/L1 ratio", "Side count",
            "C_p*beta", "Cost denom", "Fourier coeff", "h/hbar", "1/alpha_tree", "Correction"
        ]
        for i, d in enumerate(diag_labels):
            val = fmt(results["L1_" + d + "_val"], 8)
            lines.append("    %s %-18s = %s" % (d, diag_names[i], val))

        lines.append("")

        # Closest competitor detail
        lines.append("  L-inf (closest competitor) failures:")
        for d in diag_labels:
            match = results["Linf_" + d + "_match"]
            if match == "MISMATCH":
                val = fmt(results["Linf_" + d + "_val"], 8)
                lines.append("    %s = %s  MISMATCH" % (d, val))

        lines.append("")

        # Overall
        unique = results["unique_L1"]
        lines.append("  RESULT: %s" % unique)
        if unique == "PASS":
            lines.append("  L1 is the unique candidate matching all 10 diagnostics.")
            lines.append("  Hop arithmetic is uniquely L1-equivalent (square-equivalent).")
        else:
            lines.append("  Exhaustion FAILED: L1 did not uniquely match all diagnostics.")

        lines.append("")
        counts = summary_counts(statuses)
        lines.append(summary_line(counts))
        lines.append("=" * 78)
        return lines
    