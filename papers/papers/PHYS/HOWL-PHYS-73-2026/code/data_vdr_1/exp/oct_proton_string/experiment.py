"""
oct_proton_string — Test proton lattice factor C = 6*beta = 3*pi/2
and string tension ratio = 8*beta/3 = 2*pi/3 against their 3D L1
octahedral decomposition: vertex_count * beta and face_count * beta / D.
"""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from vdr import VDR
from lib.experiment import Experiment
from lib.report import fmt, miss_pct, compare_miss, summary_counts, summary_line


class OctProtonStringExperiment(Experiment):

    def run(self, ctx):
        results = {}
        beta = ctx["beta"]
        pi_num = ctx["pi_num"]
        D = ctx["dimension"]
        vertex_count = ctx["vertex_count"]
        face_count = ctx["face_count"]

        # Proton lattice factor: C = vertex_count * beta = 6 * pi/4 = 3*pi/2
        c_predicted = vertex_count * beta
        results["c_predicted"] = c_predicted

        three_pi_2 = VDR(3) * pi_num / VDR(2)
        results["three_pi_2"] = three_pi_2

        # Cross-check: c_predicted == 3*pi/2
        m_self = miss_pct(c_predicted, three_pi_2)
        results["c_self_check_miss"] = m_self

        # BMW comparison
        bmw = ctx["bmw_c_measured"]
        bmw_unc = ctx["bmw_c_uncertainty"]
        results["bmw_measured"] = bmw
        results["bmw_uncertainty"] = bmw_unc

        m_bmw = miss_pct(c_predicted, bmw)
        results["c_vs_bmw_miss_pct"] = m_bmw

        # Sigma
        diff_bmw = c_predicted - bmw
        results["c_vs_bmw_diff"] = diff_bmw
        if bmw_unc > VDR(0):
            # Use float for abs since VDR may not support it directly
            diff_frac = diff_bmw.to_fraction()
            unc_frac = bmw_unc.to_fraction()
            sigma_float = abs(float(diff_frac)) / float(unc_frac)
            sigma_int = round(sigma_float * 1000)
            results["c_vs_bmw_sigma"] = VDR(sigma_int, 1000)
        else:
            results["c_vs_bmw_sigma"] = VDR(0)

        # String tension ratio: face_count * beta / D = 8 * (pi/4) / 3 = 2*pi/3
        st_predicted = face_count * beta / D
        results["st_predicted"] = st_predicted

        two_pi_3 = VDR(2) * pi_num / VDR(3)
        results["two_pi_3"] = two_pi_3

        m_st_self = miss_pct(st_predicted, two_pi_3)
        results["st_self_check_miss"] = m_st_self

        # Measured string tension ratio
        st_sqrt = ctx["string_tension_sqrt_mev"]
        lambda_qcd = ctx["lambda_qcd_2loop_mev"]
        st_measured = st_sqrt / lambda_qcd
        results["st_measured"] = st_measured

        m_st = miss_pct(st_predicted, st_measured)
        results["st_vs_measured_miss_pct"] = m_st

        # Proton / string tension ratio: (6*beta) / (8*beta/3) = 18/8 = 9/4
        ps_predicted = VDR(9, 4)
        results["ps_predicted"] = ps_predicted

        mass_p = ctx["mass_proton_mev"]
        ps_measured = mass_p / st_sqrt
        results["ps_measured"] = ps_measured

        m_ps = miss_pct(ps_predicted, ps_measured)
        results["ps_vs_measured_miss_pct"] = m_ps

        # Decomposition labels
        results["c_decomp"] = "vertex_count * beta = 6 * pi/4"
        results["st_decomp"] = "face_count * beta / D = 8 * pi/4 / 3"
        results["ps_decomp"] = "c / st = (6*beta) / (8*beta/3) = 9/4"

        return results

    def report(self, results):
        lines = []
        statuses = []

        lines.append("=" * 70)
        lines.append("  3D L1 OCTAHEDRON — Proton Lattice Factor & String Tension")
        lines.append("=" * 70)
        lines.append("")
        lines.append("  Proton lattice factor C:")
        lines.append("    Predicted (V*beta)   = %s" % fmt(results["c_predicted"], 6))
        lines.append("    3*pi/2               = %s" % fmt(results["three_pi_2"], 6))
        lines.append("    BMW measured          = %s +/- %s" % (
            fmt(results["bmw_measured"], 2), fmt(results["bmw_uncertainty"], 2)))
        lines.append("    Miss from BMW         = %s %%" % fmt(results["c_vs_bmw_miss_pct"], 3))
        lines.append("    Sigma from BMW        = %s" % fmt(results["c_vs_bmw_sigma"], 3))
        lines.append("")

        status_c = "PASS" if results["c_vs_bmw_sigma"] < VDR(1) else "FAIL"
        statuses.append(status_c)
        lines.append("    C = 6*beta within 1sigma of BMW?  %s" % status_c)

        lines.append("")
        lines.append("  String tension ratio:")
        lines.append("    Predicted (F*beta/D) = %s" % fmt(results["st_predicted"], 6))
        lines.append("    2*pi/3               = %s" % fmt(results["two_pi_3"], 6))
        lines.append("    Measured (440/210)    = %s" % fmt(results["st_measured"], 6))
        lines.append("    Miss                 = %s %%" % fmt(results["st_vs_measured_miss_pct"], 3))

        m_st = results["st_vs_measured_miss_pct"]
        status_st = "PASS" if m_st is not None and abs(m_st.to_fraction()) < 1.0 else "FAIL"
        statuses.append(status_st)
        lines.append("    Within 1%%?            %s" % status_st)

        lines.append("")
        lines.append("  Proton / string tension ratio:")
        lines.append("    Predicted (9/4)      = %s" % fmt(results["ps_predicted"], 4))
        lines.append("    Measured (m_p/sqrt_s) = %s" % fmt(results["ps_measured"], 4))
        lines.append("    Miss                 = %s %%" % fmt(results["ps_vs_measured_miss_pct"], 3))

        m_ps = results["ps_vs_measured_miss_pct"]
        status_ps = "PASS" if m_ps is not None and abs(m_ps.to_fraction()) < 10.0 else "INFO"
        statuses.append(status_ps)
        lines.append("    Within 10%%?           %s" % status_ps)

        lines.append("")
        counts = summary_counts(statuses)
        lines.append(summary_line(counts))
        lines.append("=" * 70)
        return lines
    