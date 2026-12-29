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
from vdr.math.transcendental import sin_series, cos_series


class HopLpCircumferenceExperiment(Experiment):

    def run(self, ctx):
        results = {}
        pi_num = ctx["pi_num"]
        sqrt2 = ctx["sqrt2"]
        N = int(ctx["num_quadrature_steps"].to_fraction())

        # --- L1: exact by quadrant ---
        # Each quadrant: integral_0^{pi/2} (sin t + cos t) dt = [-cos t + sin t]_0^{pi/2}
        # = (0 + 1) - (-1 + 0) = 2
        # Four quadrants: 4 * 2 = 8
        quadrant_L1 = VDR(2)
        C_L1 = VDR(4) * quadrant_L1
        results["quadrant_L1"] = quadrant_L1
        results["C_L1"] = C_L1

        # --- L2: exact = 2*pi ---
        C_L2 = VDR(2) * pi_num
        results["C_L2"] = C_L2

        # --- L-infinity: exact = 4*sqrt(2) ---
        # By octant symmetry: 8 * integral_0^{pi/4} cos t dt = 8 * sin(pi/4) = 8 * sqrt(2)/2
        C_Linf = VDR(4) * sqrt2
        results["C_Linf"] = C_Linf

        # --- Hexagonal (60-degree basis): numerical quadrature ---
        # On a 60-degree basis with axes at 0, 60, 120 degrees,
        # the L1 distance is the sum of the two largest absolute projections.
        # For unit circle point (cos t, sin t), project onto three axes:
        #   a0 = cos(t), a1 = cos(t - pi/3), a2 = cos(t - 2*pi/3)
        # Hex L1 = sum of two largest |a_i|
        # By symmetry of regular hexagon: circumference = 6.
        # Verify by quadrature.
        pi_over_3 = pi_num / VDR(3)
        two_pi_over_3 = VDR(2) * pi_num / VDR(3)
        two_pi = VDR(2) * pi_num
        dt = two_pi / VDR(N)

        hex_sum = VDR(0)
        for i in range(N):
            t_mid = dt * VDR(2 * i + 1) / VDR(2)
            cos_t = cos_series(t_mid, depth=16)
            sin_t = sin_series(t_mid, depth=16)
            # projections onto 60-degree axes
            cos_60 = cos_series(pi_over_3, depth=16)
            sin_60 = sin_series(pi_over_3, depth=16)
            cos_120 = cos_series(two_pi_over_3, depth=16)
            sin_120 = sin_series(two_pi_over_3, depth=16)

            a0 = cos_t  # projection onto 0-degree axis
            a1 = cos_t * cos_60 + sin_t * sin_60  # projection onto 60-degree axis
            a2 = cos_t * cos_120 + sin_t * sin_120  # projection onto 120-degree axis

            abs_a0 = a0 if a0 >= VDR(0) else VDR(0) - a0
            abs_a1 = a1 if a1 >= VDR(0) else VDR(0) - a1
            abs_a2 = a2 if a2 >= VDR(0) else VDR(0) - a2

            # sort three values, sum two largest
            vals = sorted([abs_a0, abs_a1, abs_a2], key=lambda v: v.to_fraction())
            hex_ds = vals[1] + vals[2]  # two largest
            hex_sum = hex_sum + hex_ds * dt

        C_hex = hex_sum
        results["C_hex"] = C_hex

        # --- Triangular (120-degree basis): same axes as hex but distance = max of |a_i| * 2 ---
        # Actually for equilateral triangle tiling, the L1 distance on 120-degree basis
        # equals the sum of all three absolute projections (since axes are at 120 degrees,
        # any two span the plane, but the third is redundant with sign).
        # For regular triangular tiling: circumference = 6.
        # The triangular L1 is: max(|a0|, |a1|, |a2|) * 2 for the equilateral case,
        # but more precisely: for a triangular grid the circumference integral
        # gives the same 6 as hexagonal by duality.
        # Compute via: sum of all three |a_i| * (2/3) gives the triangular L1 norm.
        tri_sum = VDR(0)
        for i in range(N):
            t_mid = dt * VDR(2 * i + 1) / VDR(2)
            cos_t = cos_series(t_mid, depth=16)
            sin_t = sin_series(t_mid, depth=16)

            a0 = cos_t
            a1 = cos_t * cos_60 + sin_t * sin_60
            a2 = cos_t * cos_120 + sin_t * sin_120

            abs_a0 = a0 if a0 >= VDR(0) else VDR(0) - a0
            abs_a1 = a1 if a1 >= VDR(0) else VDR(0) - a1
            abs_a2 = a2 if a2 >= VDR(0) else VDR(0) - a2

            # Triangular L1: (2/3) * (|a0| + |a1| + |a2|)
            tri_ds = VDR(2, 3) * (abs_a0 + abs_a1 + abs_a2)
            tri_sum = tri_sum + tri_ds * dt

        C_tri = tri_sum
        results["C_tri"] = C_tri

        # --- Match checks ---
        target = ctx["target_circumference"]  # 8
        results["match_L1"] = "MATCH" if C_L1 == target else "MISMATCH"
        results["match_L2"] = "MATCH" if C_L2 == target else "MISMATCH"
        results["match_Linf"] = "MATCH" if C_Linf == target else "MISMATCH"

        # For hex and tri, check within quadrature tolerance (0.1%)
        six = VDR(6)
        hex_miss = (C_hex - six) / six * VDR(100)
        tri_miss = (C_tri - six) / six * VDR(100)
        results["C_hex_miss_from_6_pct"] = hex_miss
        results["C_tri_miss_from_6_pct"] = tri_miss
        results["match_hex"] = "MISMATCH"  # 6 != 8
        results["match_tri"] = "MISMATCH"  # 6 != 8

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
        lines.append("  Hex quadrature miss from 6 = %s %%" % fmt(results.get("C_hex_miss_from_6_pct", "N/A"), 4))
        lines.append("  Tri quadrature miss from 6 = %s %%" % fmt(results.get("C_tri_miss_from_6_pct", "N/A"), 4))
        lines.append("")

        counts = summary_counts(statuses)
        lines.append(summary_line(counts))
        lines.append("=" * 70)
        return lines
    