"""
null_redshift_codata — Compare PCTRM sector splitting predictions
against published null-redshift measurements.

Key dataset: Ashby, Parker, Patla (2018) Nature Physics.
H maser vs Cs fountain at NIST, annual solar modulation.
Delta_beta(H,Cs) = (2.2 +/- 2.5) x 10^-7.

If the central value is a real signal:
  kappa = delta_beta_measured / |db_H - db_Cs|

Compare extracted kappa against PCTRM candidates:
  alpha^3, alpha^2*(1-k83), alpha^2*(1-k81).
"""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from vdr import VDR
from lib.experiment import Experiment
from lib.report import fmt, miss_pct, summary_counts, summary_line


class NullRedshiftCodataExperiment(Experiment):

    def run(self, ctx):
        r = {}

        # Published measurements
        ashby_central = ctx["ashby_h_cs_central"]   # 2.2e-7
        ashby_sigma = ctx["ashby_h_cs_sigma"]       # 2.5e-7
        syrte_central = ctx["syrte_rb_cs_central"]  # 7.4e-7
        syrte_sigma = ctx["syrte_rb_cs_sigma"]      # 6.5e-7

        r["ashby_central"] = ashby_central
        r["ashby_sigma"] = ashby_sigma
        r["syrte_central"] = syrte_central
        r["syrte_sigma"] = syrte_sigma

        # PCTRM delta-betas
        db_h = ctx["delta_beta_h_1s2s"]   # H maser: purely EM, db = b1 = 4.1
        db_cs = ctx["delta_beta_cs"]       # Cs: mixed EM/QCD, db = 2.675
        db_sr = ctx["delta_beta_sr"]       # Sr: purely EM, db = 4.1
        db_th = ctx["delta_beta_th229"]    # Th-229: mostly QCD, db = -5.89

        r["db_h"] = db_h
        r["db_cs"] = db_cs

        # |db_H - db_Cs|
        diff_h_cs = db_h - db_cs
        if diff_h_cs < VDR(0):
            diff_h_cs = VDR(0) - diff_h_cs
        r["diff_h_cs"] = diff_h_cs

        # Part A: Extract kappa from Ashby central value
        # delta_beta_measured = kappa * |db_H - db_Cs|
        # kappa = delta_beta_measured / |db_H - db_Cs|
        kappa_extracted = ashby_central / diff_h_cs
        kappa_sigma = ashby_sigma / diff_h_cs
        r["kappa_extracted"] = kappa_extracted
        r["kappa_sigma"] = kappa_sigma
        r["kappa_upper_1sigma"] = kappa_extracted + kappa_sigma
        r["kappa_lower_1sigma"] = kappa_extracted - kappa_sigma

        # Part B: PCTRM kappa candidates
        alpha_inv = ctx["alpha_inv_codata"]
        alpha = VDR(1) / alpha_inv
        alpha_sq = alpha * alpha
        alpha_cu = alpha_sq * alpha

        k83 = ctx["k83_extracted"]
        k81 = ctx["k81_extracted"]
        one_minus_k83 = VDR(1) - k83
        one_minus_k81 = VDR(1) - k81

        kappa_alpha_cu = alpha_cu
        kappa_alpha_sq_k83 = alpha_sq * one_minus_k83
        kappa_alpha_sq_k81 = alpha_sq * one_minus_k81

        r["kappa_alpha_cu"] = kappa_alpha_cu
        r["kappa_alpha_sq_k83"] = kappa_alpha_sq_k83
        r["kappa_alpha_sq_k81"] = kappa_alpha_sq_k81

        # Part C: Compare each candidate to extracted kappa
        # Miss = (candidate - extracted) / extracted * 100
        for name, kval in [("alpha_cu", kappa_alpha_cu),
                           ("alpha_sq_k83", kappa_alpha_sq_k83),
                           ("alpha_sq_k81", kappa_alpha_sq_k81)]:
            miss = miss_pct(kval, kappa_extracted)
            r["miss_pct_" + name] = miss

            # Is the candidate within 1-sigma of extracted?
            diff_from_central = kval - kappa_extracted
            if diff_from_central < VDR(0):
                diff_from_central = VDR(0) - diff_from_central
            r["diff_from_central_" + name] = diff_from_central

            within_1sig = diff_from_central < kappa_sigma or diff_from_central == kappa_sigma
            r["within_1sigma_" + name] = "PASS" if within_1sig else "FAIL"

            # How many sigma away?
            if kappa_sigma > VDR(0):
                n_sigma = diff_from_central / kappa_sigma
                r["n_sigma_" + name] = n_sigma
            else:
                r["n_sigma_" + name] = VDR(0)

        # Part D: Predict what Ashby should have measured for each candidate
        for name, kval in [("alpha_cu", kappa_alpha_cu),
                           ("alpha_sq_k83", kappa_alpha_sq_k83),
                           ("alpha_sq_k81", kappa_alpha_sq_k81)]:
            predicted_dbeta = kval * diff_h_cs
            r["predicted_dbeta_" + name] = predicted_dbeta

        # Part E: Rb vs Cs check (SYRTE)
        # Rb hyperfine is also a nuclear transition like Cs
        # Both Rb and Cs are hyperfine transitions with nuclear magnetic moments
        # Rb has Z=37 (37p, 48n), Cs has Z=55 (55p, 78n)
        # Both have similar gauge decomposition: ~87% U(1), ~13% SU(3)
        # The Rb-Cs difference should be small because both are hyperfine
        # Rb anomalous fraction is similar to Cs (proton moment dominates both)
        # Prediction: Rb-Cs splitting ~ 0 (both have similar gauge content)
        # Measured: (7.4 +/- 6.5) x 10^-7, consistent with zero
        r["syrte_consistent_with_zero"] = "PASS" if (syrte_central - syrte_sigma) < VDR(0) else "FAIL"

        # Part F: Forward prediction for Th-229 vs Sr
        diff_th_sr = db_th - db_sr
        if diff_th_sr < VDR(0):
            diff_th_sr = VDR(0) - diff_th_sr
        r["diff_th_sr"] = diff_th_sr

        solar_dphi = ctx["solar_dphi_c2_amplitude"]
        r["solar_dphi_c2"] = solar_dphi

        for name, kval in [("alpha_cu", kappa_alpha_cu),
                           ("alpha_sq_k83", kappa_alpha_sq_k83)]:
            # Annual modulation amplitude for Th-229 vs Sr
            annual_th_sr = kval * diff_th_sr
            r["annual_th_sr_" + name] = annual_th_sr

            # Compare to optical precision
            # The annual modulation delta_beta is the EEP parameter
            # Actual frequency modulation = delta_beta * solar_dphi
            freq_mod = annual_th_sr * solar_dphi
            r["freq_mod_th_sr_" + name] = freq_mod

        return r

    def report(self, results):
        lines = []
        statuses = []

        lines.append("=" * 70)
        lines.append("  NULL REDSHIFT TEST — Ashby-Parker-Patla vs PCTRM")
        lines.append("=" * 70)
        lines.append("")

        lines.append("  Published measurement (Nature Physics 2018):")
        lines.append("    H maser vs Cs fountain at NIST Boulder")
        lines.append("    Annual solar modulation, delta_phi/c^2 = 3.3e-10")
        lines.append("    delta_beta(H,Cs) = (%s +/- %s) x 10^-7" % (
            fmt(results["ashby_central"] * VDR(10000000), 2),
            fmt(results["ashby_sigma"] * VDR(10000000), 2)))
        lines.append("")

        lines.append("  PCTRM gauge decomposition:")
        lines.append("    delta_beta(H)  = %s (purely EM)" % fmt(results["db_h"], 4))
        lines.append("    delta_beta(Cs) = %s (87%% EM, 13%% QCD)" % fmt(results["db_cs"], 4))
        lines.append("    |db_H - db_Cs| = %s" % fmt(results["diff_h_cs"], 6))
        lines.append("")

        lines.append("  Part A: Kappa extracted from Ashby central value")
        lines.append("    kappa = delta_beta_meas / |db_H - db_Cs|")
        lines.append("    kappa = %s" % fmt(results["kappa_extracted"], 10))
        lines.append("    sigma = %s" % fmt(results["kappa_sigma"], 10))
        lines.append("    1-sigma range: [%s, %s]" % (
            fmt(results["kappa_lower_1sigma"], 10),
            fmt(results["kappa_upper_1sigma"], 10)))
        lines.append("")

        lines.append("  Part B: PCTRM candidates vs extracted kappa")
        lines.append("  %-22s  %-15s  %-10s  %-10s  %-10s" % (
            "Candidate", "Value", "Miss%", "Within 1σ", "N sigma"))
        lines.append("  " + "-" * 72)
        for name, label in [("alpha_cu", "alpha^3"),
                            ("alpha_sq_k83", "alpha^2(1-k83)"),
                            ("alpha_sq_k81", "alpha^2(1-k81)")]:
            statuses.append(results["within_1sigma_" + name])
            lines.append("  %-22s  %-15s  %-10s  %-10s  %-10s" % (
                label,
                fmt(results["kappa_" + name], 10),
                fmt(results.get("miss_pct_" + name, VDR(0)), 4),
                results["within_1sigma_" + name],
                fmt(results["n_sigma_" + name], 4)))
        lines.append("")

        lines.append("  Part C: Predicted delta_beta for each candidate")
        for name, label in [("alpha_cu", "alpha^3"),
                            ("alpha_sq_k83", "alpha^2(1-k83)"),
                            ("alpha_sq_k81", "alpha^2(1-k81)")]:
            lines.append("    %s: delta_beta = %s" % (
                label, fmt(results["predicted_dbeta_" + name], 10)))
        lines.append("    Measured:               %s +/- %s" % (
            fmt(results["ashby_central"], 10),
            fmt(results["ashby_sigma"], 10)))
        lines.append("")

        lines.append("  Part D: Rb vs Cs cross-check (SYRTE)")
        lines.append("    Measured: (%s +/- %s) x 10^-7" % (
            fmt(results["syrte_central"] * VDR(10000000), 2),
            fmt(results["syrte_sigma"] * VDR(10000000), 2)))
        statuses.append(results["syrte_consistent_with_zero"])
        lines.append("    Consistent with zero (both hyperfine)?  %s" % results["syrte_consistent_with_zero"])
        lines.append("    (Expected: Rb and Cs have similar gauge content,")
        lines.append("     so their splitting should be near zero)")
        lines.append("")

        lines.append("  Part E: Forward prediction for Th-229 vs Sr")
        lines.append("    |db_Th - db_Sr| = %s" % fmt(results["diff_th_sr"], 6))
        for name, label in [("alpha_cu", "alpha^3"),
                            ("alpha_sq_k83", "alpha^2(1-k83)")]:
            lines.append("    %s: annual delta_beta = %s" % (
                label, fmt(results.get("annual_th_sr_" + name, VDR(0)), 10)))
            lines.append("    %s: freq modulation   = %s" % (
                label, fmt(results.get("freq_mod_th_sr_" + name, VDR(0)), 20)))
        lines.append("")

        counts = summary_counts(statuses)
        lines.append(summary_line(counts))
        lines.append("=" * 70)
        return lines