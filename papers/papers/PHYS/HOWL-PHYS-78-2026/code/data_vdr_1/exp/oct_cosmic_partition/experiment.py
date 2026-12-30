"""
oct_cosmic_partition — Test Omega_DM = beta/D = pi/12 and the full
cosmic density partition against Planck measurements, with 3D L1
octahedral interpretation.
"""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from vdr import VDR
from lib.experiment import Experiment
from lib.report import fmt, miss_pct, summary_counts, summary_line


class OctCosmicPartitionExperiment(Experiment):

    def run(self, ctx):
        results = {}
        D = ctx["dimension"]
        beta = ctx["beta"]
        pi_num = ctx["pi_num"]

        # Omega_DM = beta / D = pi/12
        omega_dm_pred = beta / D
        results["omega_dm_pred"] = omega_dm_pred

        pi_over_12 = pi_num / VDR(12)
        results["pi_over_12"] = pi_over_12

        # Self-check
        m_self = miss_pct(omega_dm_pred, pi_over_12)
        results["omega_dm_self_check"] = m_self

        # Planck comparison
        omega_dm_planck = ctx["omega_dm_planck"]
        omega_dm_unc = ctx["omega_dm_unc"]
        results["omega_dm_planck"] = omega_dm_planck

        m_dm = miss_pct(omega_dm_pred, omega_dm_planck)
        results["omega_dm_miss_pct"] = m_dm

        diff_dm = omega_dm_pred - omega_dm_planck
        diff_frac = diff_dm.to_fraction()
        unc_frac = omega_dm_unc.to_fraction()
        sigma_dm = round(abs(float(diff_frac)) / float(unc_frac) * 1000)
        results["omega_dm_sigma"] = VDR(sigma_dm, 1000)

        # Cross-check: Omega_DM * D == beta
        dm_times_d = omega_dm_pred * D
        results["dm_times_d"] = dm_times_d
        m_cross = miss_pct(dm_times_d, beta)
        results["dm_times_d_eq_beta_miss"] = m_cross
        results["dm_times_d_eq_beta"] = "MATCH" if m_cross is not None and abs(m_cross.to_fraction()) < 0.001 else "MISMATCH"

        # Omega_b = 13/264
        i13 = ctx["integer_13"]
        i264 = ctx["integer_264"]
        omega_b_pred = i13 / i264
        results["omega_b_pred"] = omega_b_pred

        omega_b_planck = ctx["omega_b_planck"]
        omega_b_unc = ctx["omega_b_unc"]
        m_b = miss_pct(omega_b_pred, omega_b_planck)
        results["omega_b_miss_pct"] = m_b

        diff_b = omega_b_pred - omega_b_planck
        sigma_b = round(abs(float(diff_b.to_fraction())) / float(omega_b_unc.to_fraction()) * 1000)
        results["omega_b_sigma"] = VDR(sigma_b, 1000)

        # DM/baryon = 22*pi/13
        i22 = ctx["integer_22"]
        dm_baryon_pred = i22 * pi_num / i13
        results["dm_baryon_pred"] = dm_baryon_pred

        dm_baryon_meas = omega_dm_planck / omega_b_planck
        results["dm_baryon_meas"] = dm_baryon_meas

        m_dmb = miss_pct(dm_baryon_pred, dm_baryon_meas)
        results["dm_baryon_miss_pct"] = m_dmb

        # Omega_Lambda = 1 - pi/12 - 13/264 = (251 - 22*pi)/264
        i251 = ctx["integer_251"]
        omega_lambda_pred = (i251 - i22 * pi_num) / i264
        results["omega_lambda_pred"] = omega_lambda_pred

        omega_lambda_planck = ctx["omega_lambda_planck"]
        omega_lambda_unc = ctx["omega_lambda_unc"]
        m_lam = miss_pct(omega_lambda_pred, omega_lambda_planck)
        results["omega_lambda_miss_pct"] = m_lam

        diff_lam = omega_lambda_pred - omega_lambda_planck
        sigma_lam = round(abs(float(diff_lam.to_fraction())) / float(omega_lambda_unc.to_fraction()) * 1000)
        results["omega_lambda_sigma"] = VDR(sigma_lam, 1000)

        # Closure check: sum should be exactly 1
        # Algebraically: pi/12 + 13/264 + (251 - 22*pi)/264
        #   = pi/12 + 13/264 + 251/264 - 22*pi/264
        #   = pi/12 - 22*pi/264 + 264/264
        #   = pi/12 - pi/12 + 1 = 1
        # With rational pi approximation, check within rounding tolerance
        total = omega_dm_pred + omega_b_pred + omega_lambda_pred
        results["omega_total"] = total
        m_clo = miss_pct(total, VDR(1))
        results["closure_miss_pct"] = m_clo
        results["closure_eq_1"] = "MATCH" if m_clo is not None and abs(m_clo.to_fraction()) < 0.0000001 else "MISMATCH"
        results["closure_note"] = "Algebraically exact; residual from 20-digit pi approximation"

        return results

    def report(self, results):
        lines = []
        statuses = []

        lines.append("=" * 70)
        lines.append("  3D L1 OCTAHEDRON — Cosmic Density Partition")
        lines.append("=" * 70)
        lines.append("")
        lines.append("  Omega_DM = beta/D = pi/12:")
        lines.append("    Predicted         = %s" % fmt(results["omega_dm_pred"], 6))
        lines.append("    Planck            = %s" % fmt(results["omega_dm_planck"], 4))
        lines.append("    Miss              = %s %%" % fmt(results["omega_dm_miss_pct"], 3))
        lines.append("    Sigma             = %s" % fmt(results["omega_dm_sigma"], 3))

        s_dm = "PASS" if results["omega_dm_sigma"] < VDR(2) else "FAIL"
        statuses.append(s_dm)
        lines.append("    Within 2sigma?     %s" % s_dm)

        lines.append("")
        lines.append("  Omega_DM * D == beta?")
        lines.append("    DM * 3            = %s" % fmt(results["dm_times_d"], 8))
        s_cross = "PASS" if results["dm_times_d_eq_beta"] == "MATCH" else "FAIL"
        statuses.append(s_cross)
        lines.append("    Match beta?        %s" % s_cross)

        lines.append("")
        lines.append("  Omega_b = 13/264:")
        lines.append("    Predicted         = %s" % fmt(results["omega_b_pred"], 6))
        lines.append("    Miss              = %s %%" % fmt(results["omega_b_miss_pct"], 3))
        lines.append("    Sigma             = %s" % fmt(results["omega_b_sigma"], 3))

        s_b = "PASS" if results["omega_b_sigma"] < VDR(2) else "FAIL"
        statuses.append(s_b)
        lines.append("    Within 2sigma?     %s" % s_b)

        lines.append("")
        lines.append("  DM/baryon = 22*pi/13:")
        lines.append("    Predicted         = %s" % fmt(results["dm_baryon_pred"], 6))
        lines.append("    Measured          = %s" % fmt(results["dm_baryon_meas"], 6))
        lines.append("    Miss              = %s %%" % fmt(results["dm_baryon_miss_pct"], 3))

        m_dmb = results["dm_baryon_miss_pct"]
        s_dmb = "PASS" if m_dmb is not None and abs(m_dmb.to_fraction()) < 1.0 else "FAIL"
        statuses.append(s_dmb)
        lines.append("    Within 1%%?         %s" % s_dmb)

        lines.append("")
        lines.append("  Omega_Lambda = (251-22*pi)/264:")
        lines.append("    Predicted         = %s" % fmt(results["omega_lambda_pred"], 6))
        lines.append("    Miss              = %s %%" % fmt(results["omega_lambda_miss_pct"], 3))
        lines.append("    Sigma             = %s" % fmt(results["omega_lambda_sigma"], 3))

        s_lam = "PASS" if results["omega_lambda_sigma"] < VDR(2) else "FAIL"
        statuses.append(s_lam)
        lines.append("    Within 2sigma?     %s" % s_lam)

        lines.append("")
        lines.append("  Closure:")
        lines.append("    Total             = %s" % fmt(results["omega_total"], 12))
        s_clo = "PASS" if results["closure_eq_1"] == "MATCH" else "FAIL"
        statuses.append(s_clo)
        lines.append("    == 1 (algebraic)?  %s (residual from finite-digit pi)" % s_clo)

        lines.append("")
        counts = summary_counts(statuses)
        lines.append(summary_line(counts))
        lines.append("=" * 70)
        return lines
    