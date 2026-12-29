"""
hop_bounding_ratio — Compute the ratio of unit circle area to bounding
region area for five candidate hop arithmetics.

The L1 ratio must equal pi/4 = beta. The test checks which candidates
produce beta and which do not.

L1: bounding square side=2, area=4. Ratio = pi/4.
L2: bounding circle radius=1, area=pi. Ratio = 1.
L-inf: bounding square side=2, area=4. Ratio = pi/4 (same as L1 for this diagnostic).
Hex: bounding hexagon circumradius=1, area=3*sqrt(3)/2. Ratio = 2*pi/(3*sqrt(3)).
Tri: bounding triangle circumradius=1, area=3*sqrt(3)/4. Ratio = 4*pi/(3*sqrt(3)).
"""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from vdr import VDR
from lib.experiment import Experiment
from lib.report import fmt, miss_pct, summary_counts, summary_line
from vdr.math.transcendental import sqrt_newton


class HopBoundingRatioExperiment(Experiment):

    def run(self, ctx):
        import sys as _sys
        _sys.set_int_max_str_digits(50000)
        results = {}
        pi_num = ctx["pi_num"]
        beta = ctx["beta"]
        sqrt3 = sqrt_newton(VDR(3), depth=10)
        results["sqrt3"] = sqrt3

        circle_area = pi_num  # pi * r^2 with r=1

        # L1: bounding square, side = 2 (diameter), area = 4
        bound_L1 = VDR(4)
        ratio_L1 = circle_area / bound_L1
        results["bound_L1"] = bound_L1
        results["ratio_L1"] = ratio_L1

        # L2: bounding circle = the circle itself, area = pi
        bound_L2 = pi_num
        ratio_L2 = circle_area / bound_L2
        results["bound_L2"] = bound_L2
        results["ratio_L2"] = ratio_L2

        # L-inf: bounding square (axis-aligned), side = 2, area = 4
        bound_Linf = VDR(4)
        ratio_Linf = circle_area / bound_Linf
        results["bound_Linf"] = bound_Linf
        results["ratio_Linf"] = ratio_Linf

        # Hexagonal: regular hexagon, circumradius = 1
        # area = 3*sqrt(3)/2 * r^2 = 3*sqrt(3)/2
        bound_hex = VDR(3) * sqrt3 / VDR(2)
        ratio_hex = circle_area / bound_hex
        results["bound_hex"] = bound_hex
        results["ratio_hex"] = ratio_hex

        # Triangular: equilateral triangle, circumradius = 1
        # area = 3*sqrt(3)/4 * r^2... actually for circumradius R:
        # side = R*sqrt(3), area = (sqrt(3)/4) * side^2 = (sqrt(3)/4)*3*R^2 = 3*sqrt(3)/4
        bound_tri = VDR(3) * sqrt3 / VDR(4)
        ratio_tri = circle_area / bound_tri
        results["bound_tri"] = bound_tri
        results["ratio_tri"] = ratio_tri

        # Match checks against beta = pi/4
        for label, ratio_key in [
            ("L1", "ratio_L1"), ("L2", "ratio_L2"), ("Linf", "ratio_Linf"),
            ("hex", "ratio_hex"), ("tri", "ratio_tri")
        ]:
            m = miss_pct(results[ratio_key], beta)
            results["miss_beta_" + label] = m
            if m is not None:
                m_frac = m.to_fraction()
                results["match_beta_" + label] = "MATCH" if abs(m_frac) < 0.01 else "MISMATCH"
            else:
                results["match_beta_" + label] = "MISMATCH"

        return results

    def report(self, results):
        lines = []
        statuses = []

        lines.append("=" * 70)
        lines.append("  HOP BOUNDING RATIO — Circle / Bounding Region")
        lines.append("=" * 70)
        lines.append("")
        lines.append("  Candidate        Ratio              beta=pi/4    Status")
        lines.append("  " + "-" * 62)

        for label, ratio_key, match_key in [
            ("L1 (rectilinear)", "ratio_L1", "match_beta_L1"),
            ("L2 (Euclidean)",   "ratio_L2", "match_beta_L2"),
            ("L-inf (Chebyshev)","ratio_Linf","match_beta_Linf"),
            ("Hexagonal (60°)",  "ratio_hex","match_beta_hex"),
            ("Triangular (120°)","ratio_tri","match_beta_tri"),
        ]:
            val = fmt(results[ratio_key], 8)
            match = results[match_key]
            statuses.append("PASS" if match == "MATCH" else "INFO")
            miss_key = "miss_beta_" + match_key.split("_")[-1]
            miss_val = fmt(results.get(miss_key, "N/A"), 4)
            lines.append("  %-20s %s    %s  (miss %s%%)" % (label, val, match, miss_val))

        lines.append("")
        lines.append("  Note: L1 and L-inf both produce pi/4 for this diagnostic.")
        lines.append("  Other diagnostics (circumference, ceiling) distinguish them.")
        lines.append("")

        counts = summary_counts(statuses)
        lines.append(summary_line(counts))
        lines.append("=" * 70)
        return lines
    