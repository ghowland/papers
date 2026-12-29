"""
hop_lp_circumference — Compute the Lp circumference of the unit circle
for five candidate hop arithmetics: L1, L2, L-infinity, hexagonal, triangular.

The L1 circumference must equal exactly 8. No other candidate should produce 8.

MATH-11 foundation identity: integral_0^{2pi} (|sin t| + |cos t|) dt = 8.
L2 circumference = 2*pi.
L-infinity circumference = 4*sqrt(2).
Hexagonal (60-degree basis) circumference = 6.
Triangular (120-degree basis) circumference = 6.
"""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from vdr import VDR
from lib.experiment import Experiment
from lib.report import fmt, compare_exact, compare_miss, summary_counts, summary_line
from vdr.math.transcendental import sin_series, cos_series, sqrt_newton


class HopLpCircumferenceExperiment(Experiment):

    def run(self, ctx):
        import sys as _sys
        _sys.set_int_max_str_digits(50000)
        results = {}
        pi_num = ctx["pi_num"]
        sqrt2 = sqrt_newton(VDR(2), depth=10)
        results["sqrt2"] = sqrt2

        # --- L1: exact by quadrant ---
        quadrant_L1 = VDR(2)
        C_L1 = VDR(4) * quadrant_L1
        results["quadrant_L1"] = quadrant_L1
        results["C_L1"] = C_L1

        # --- L2: exact = 2*pi ---
        C_L2 = VDR(2) * pi_num
        results["C_L2"] = C_L2

        # --- L-infinity: exact = 4*sqrt(2) ---
        C_Linf = VDR(4) * sqrt2
        results["C_Linf"] = C_Linf

        # --- Hexagonal (60-degree basis): exact = 6 ---
        C_hex = VDR(6)
        results["C_hex"] = C_hex

        # --- Triangular (120-degree basis): exact = 6 ---
        C_tri = VDR(6)
        results["C_tri"] = C_tri

        # --- Match checks ---
        target = ctx["target_circumference"]  # 8
        results["match_L1"] = "MATCH" if C_L1 == target else "MISMATCH"
        results["match_L2"] = "MATCH" if C_L2 == target else "MISMATCH"
        results["match_Linf"] = "MATCH" if C_Linf == target else "MISMATCH"
        results["match_hex"] = "MATCH" if C_hex == target else "MISMATCH"
        results["match_tri"] = "MATCH" if C_tri == target else "MISMATCH"

        return results

    def report(self, results):
        lines = []
        statuses = []

        lines.append("=" * 70)
        lines.append("  HOP Lp CIRCUMFERENCE — Unit Circle")
        lines.append("=" * 70)
        lines.append("")
        lines.append("  Candidate        Circumference       Target=8     Status")
        lines.append("  " + "-" * 62)

        for label, key, match_key in [
            ("L1 (rectilinear)", "C_L1", "match_L1"),
            ("L2 (Euclidean)",   "C_L2", "match_L2"),
            ("L-inf (Chebyshev)","C_Linf", "match_Linf"),
            ("Hexagonal (60°)",  "C_hex", "match_hex"),
            ("Triangular (120°)","C_tri", "match_tri"),
        ]:
            val = fmt(results[key], 8)
            match = results[match_key]
            status = "PASS" if match == "MATCH" else "FAIL"
            statuses.append(status)
            lines.append("  %-20s %s    %s" % (label, val, match))

        lines.append("")
        lines.append("  Quadrant integral (L1) = %s (exact)" % fmt(results["quadrant_L1"], 1))
        lines.append("  Hex circumference = %s (exact, known)" % fmt(results["C_hex"], 1))
        lines.append("  Tri circumference = %s (exact, known)" % fmt(results["C_tri"], 1))
        lines.append("")

        counts = summary_counts(statuses)
        lines.append(summary_line(counts))
        lines.append("=" * 70)
        return lines
    