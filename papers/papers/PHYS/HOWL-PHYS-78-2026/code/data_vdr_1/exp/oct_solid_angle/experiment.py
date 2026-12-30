"""
oct_solid_angle — Test the 3D solid angle decomposition 4*pi = 8*(pi/2)
and connections to h/hbar = 8*beta, Stefan-Boltzmann beta power, and
Einstein field equation 8*pi.
"""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from vdr import VDR
from lib.experiment import Experiment
from lib.report import fmt, compare_exact, summary_counts, summary_line


class OctSolidAngleExperiment(Experiment):

    def run(self, ctx):
        results = {}
        D = ctx["dimension"]
        pi_num = ctx["pi_num"]
        beta = ctx["beta"]
        two_pi = ctx["two_pi_num"]

        D_int = int(D.to_fraction())
        face_count = VDR(2 ** D_int)  # 8
        results["face_count"] = face_count

        # Total solid angle of sphere: 4*pi
        four_pi = VDR(4) * pi_num
        results["four_pi"] = four_pi

        # Solid angle per octant: 4*pi / 8 = pi/2
        per_octant = four_pi / face_count
        results["per_octant"] = per_octant

        pi_over_2 = pi_num / VDR(2)
        results["pi_over_2"] = pi_over_2

        from lib.report import miss_pct
        m1 = miss_pct(per_octant, pi_over_2)
        results["per_octant_eq_pi2"] = "MATCH" if m1 is not None and abs(m1.to_fraction()) < 0.001 else "MISMATCH"

        # 2D analog: 2*pi = 8 * (pi/4) = 8 * beta
        eight_beta = VDR(8) * beta
        results["eight_beta"] = eight_beta
        m2 = miss_pct(eight_beta, two_pi)
        results["eight_beta_eq_2pi"] = "MATCH" if m2 is not None and abs(m2.to_fraction()) < 0.001 else "MISMATCH"

        # Ratio: 3D per-octant / 2D per-step = (pi/2) / (pi/4) = 2 = D-1
        ratio_3d_2d = per_octant / beta
        results["ratio_3d_2d"] = ratio_3d_2d
        d_minus_1 = D - VDR(1)
        results["d_minus_1"] = d_minus_1
        m3 = miss_pct(ratio_3d_2d, d_minus_1)
        results["ratio_eq_d_minus_1"] = "MATCH" if m3 is not None and abs(m3.to_fraction()) < 0.001 else "MISMATCH"

        # Stefan-Boltzmann: pi^5 = (4*beta)^5 = 1024*beta^5
        # beta power = 5 = D + 2 (3 spatial + 2 from Planck integral)
        sb_beta_power = ctx["stefan_boltzmann_beta_power"]
        d_plus_2 = D + VDR(2)
        results["sb_beta_power"] = sb_beta_power
        results["d_plus_2"] = d_plus_2
        results["sb_power_eq_d_plus_2"] = "MATCH" if sb_beta_power == d_plus_2 else "MISMATCH"

        # Einstein field equation: 8*pi*G/c^4
        # 8*pi = face_count * pi = 8 * pi = 2 * 4*pi
        # In beta: 8*pi = 8 * 4*beta = 32*beta
        eight_pi = face_count * pi_num
        results["eight_pi"] = eight_pi
        thirty_two_beta = VDR(32) * beta
        results["thirty_two_beta"] = thirty_two_beta
        m4 = miss_pct(eight_pi, thirty_two_beta)
        results["eight_pi_eq_32beta"] = "MATCH" if m4 is not None and abs(m4.to_fraction()) < 0.001 else "MISMATCH"

        # pi^2 = 16*beta^2 (distinct from 4*pi)
        pi_sq = pi_num * pi_num
        results["pi_squared"] = pi_sq
        sixteen_beta_sq = VDR(16) * beta * beta
        results["sixteen_beta_sq"] = sixteen_beta_sq
        m5 = miss_pct(pi_sq, sixteen_beta_sq)
        results["pi_sq_eq_16beta2"] = "MATCH" if m5 is not None and abs(m5.to_fraction()) < 0.001 else "MISMATCH"

        return results

    def report(self, results):
        lines = []
        statuses = []

        lines.append("=" * 70)
        lines.append("  3D L1 OCTAHEDRON — Solid Angle Decomposition")
        lines.append("=" * 70)
        lines.append("")
        lines.append("  Face count (2^3)           = %s" % fmt(results["face_count"], 0))
        lines.append("  Total solid angle (4pi)    = %s" % fmt(results["four_pi"], 8))
        lines.append("  Per octant (4pi/8)         = %s" % fmt(results["per_octant"], 8))
        lines.append("  pi/2                       = %s" % fmt(results["pi_over_2"], 8))
        lines.append("  8*beta                     = %s" % fmt(results["eight_beta"], 8))
        lines.append("  3D/2D ratio                = %s" % fmt(results["ratio_3d_2d"], 4))
        lines.append("")

        for label, key in [
            ("4pi/8 == pi/2", "per_octant_eq_pi2"),
            ("8*beta == 2*pi", "eight_beta_eq_2pi"),
            ("3D/2D ratio == D-1 = 2", "ratio_eq_d_minus_1"),
            ("SB beta power == D+2 = 5", "sb_power_eq_d_plus_2"),
            ("8*pi == 32*beta", "eight_pi_eq_32beta"),
            ("pi^2 == 16*beta^2", "pi_sq_eq_16beta2"),
        ]:
            match = results[key]
            status = "PASS" if match == "MATCH" else "FAIL"
            statuses.append(status)
            lines.append("    %-38s %s" % (label, match))

        lines.append("")
        counts = summary_counts(statuses)
        lines.append(summary_line(counts))
        lines.append("=" * 70)
        return lines
    