"""
kappa_viable — Test the three surviving kappa candidates against
EEP bounds and compute predicted splitting at three gravitational
potential scenarios for the two key clock pairs.

Candidates:
  alpha^3                  ~ 3.88e-7
  alpha^2 * (1 - k_83)    ~ 1.52e-7
  alpha^2 * (1 - k_81)    ~ 3.2e-10
"""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from vdr import VDR
from lib.experiment import Experiment
from lib.report import fmt, miss_pct, summary_counts, summary_line


class KappaViableExperiment(Experiment):

    def run(self, ctx):
        r = {}

        alpha_inv = ctx["alpha_inv_codata"]
        alpha = VDR(1) / alpha_inv
        alpha_sq = alpha * alpha
        alpha_cu = alpha_sq * alpha

        k83 = ctx["k83_extracted"]
        k81 = ctx["k81_extracted"]
        one_minus_k83 = VDR(1) - k83
        one_minus_k81 = VDR(1) - k81

        kappa_max = ctx["kappa_max"]

        r["alpha"] = alpha
        r["alpha_sq"] = alpha_sq
        r["alpha_cu"] = alpha_cu
        r["k83"] = k83
        r["k81"] = k81
        r["one_minus_k83"] = one_minus_k83
        r["one_minus_k81"] = one_minus_k81
        r["kappa_max"] = kappa_max

        # Three candidates
        candidates = [
            ("alpha_cu", alpha_cu, "Three EM vertices"),
            ("alpha_sq_1mk83", alpha_sq * one_minus_k83, "Two vertices x topology-83 departure"),
            ("alpha_sq_1mk81", alpha_sq * one_minus_k81, "Two vertices x topology-81 departure"),
        ]

        for name, value, _desc in candidates:
            r["kappa_" + name] = value
            survives = value < kappa_max or value == kappa_max
            r["survives_" + name] = "PASS" if survives else "FAIL"
            r["margin_" + name] = kappa_max / value if value > VDR(0) else VDR(0)

        # Delta-betas for key pairs
        db_sr = ctx["delta_beta_sr"]
        db_cs = ctx["delta_beta_cs"]
        db_th = ctx["delta_beta_th229"]

        diff_th_sr = db_th - db_sr
        if diff_th_sr < VDR(0):
            diff_th_sr = VDR(0) - diff_th_sr
        diff_cs_sr = db_cs - db_sr
        if diff_cs_sr < VDR(0):
            diff_cs_sr = VDR(0) - diff_cs_sr

        r["diff_th_sr"] = diff_th_sr
        r["diff_cs_sr"] = diff_cs_sr

        # Gravitational potentials
        g = ctx["g_earth_ms2"]
        c = ctx["c_ms"]
        c_sq = c * c
        h_sky = ctx["skytree_height_m"]
        h_mtn = ctx["mountain_height_m"]
        dphi_iss = ctx["iss_delta_phi_c2"]

        dphi_sky = g * h_sky / c_sq
        dphi_mtn = g * h_mtn / c_sq

        r["dphi_skytree"] = dphi_sky
        r["dphi_mountain"] = dphi_mtn
        r["dphi_iss"] = dphi_iss

        scenarios = [
            ("skytree", dphi_sky),
            ("mountain", dphi_mtn),
            ("iss", dphi_iss),
        ]

        pairs = [
            ("th_sr", diff_th_sr),
            ("cs_sr", diff_cs_sr),
        ]

        prec = ctx["optical_precision"]
        r["optical_precision"] = prec

        # Compute epsilon and sigma for each candidate x pair x scenario
        for cname, kval, _desc in candidates:
            for pname, diff in pairs:
                for sname, dphi in scenarios:
                    eps = kval * diff * dphi
                    key_eps = "eps_%s_%s_%s" % (cname, pname, sname)
                    r[key_eps] = eps

                    if prec > VDR(0) and eps > VDR(0):
                        sigma = eps / prec
                        r["sigma_%s_%s_%s" % (cname, pname, sname)] = sigma
                    else:
                        r["sigma_%s_%s_%s" % (cname, pname, sname)] = VDR(0)

        # Summary: which candidates survive and are detectable
        for cname, kval, _desc in candidates:
            # Detectable = sigma > 5 for at least one pair x scenario
            best_sigma = VDR(0)
            for pname, diff in pairs:
                for sname, dphi in scenarios:
                    s = r.get("sigma_%s_%s_%s" % (cname, pname, sname), VDR(0))
                    if s > best_sigma:
                        best_sigma = s
            r["best_sigma_" + cname] = best_sigma
            r["detectable_" + cname] = "PASS" if float(best_sigma.to_fraction()) > 5.0 else "FAIL"

        return r

    def report(self, results):
        lines = []
        statuses = []

        lines.append("=" * 70)
        lines.append("  VIABLE KAPPA CANDIDATES — Laporta-Connected Predictions")
        lines.append("=" * 70)
        lines.append("")

        lines.append("  Components:")
        lines.append("    alpha         = %s" % fmt(results["alpha"], 10))
        lines.append("    alpha^2       = %s" % fmt(results["alpha_sq"], 10))
        lines.append("    alpha^3       = %s" % fmt(results["alpha_cu"], 10))
        lines.append("    1 - k_83      = %s" % fmt(results["one_minus_k83"], 10))
        lines.append("    1 - k_81      = %s" % fmt(results["one_minus_k81"], 10))
        lines.append("    kappa_max     = %s" % fmt(results["kappa_max"], 10))
        lines.append("")

        cands = [
            ("alpha_cu", "alpha^3"),
            ("alpha_sq_1mk83", "alpha^2 (1-k83)"),
            ("alpha_sq_1mk81", "alpha^2 (1-k81)"),
        ]

        lines.append("  Candidates vs kappa_max:")
        lines.append("  %-22s  %-15s  %-10s  %-10s" % ("Expression", "Value", "Survives", "Margin"))
        lines.append("  " + "-" * 62)
        for cname, label in cands:
            statuses.append(results["survives_" + cname])
            lines.append("  %-22s  %-15s  %-10s  %-10s" % (
                label,
                fmt(results["kappa_" + cname], 10),
                results["survives_" + cname],
                fmt(results["margin_" + cname], 2) + "x"))
        lines.append("")

        lines.append("  Key pair delta_beta differences:")
        lines.append("    Th-229 vs Sr: %s" % fmt(results["diff_th_sr"], 6))
        lines.append("    Cs vs Sr:     %s" % fmt(results["diff_cs_sr"], 6))
        lines.append("")

        lines.append("  Gravitational potentials:")
        lines.append("    Skytree:  %s" % fmt(results["dphi_skytree"], 20))
        lines.append("    Mountain: %s" % fmt(results["dphi_mountain"], 20))
        lines.append("    ISS:      %s" % fmt(results["dphi_iss"], 20))
        lines.append("")

        # Sigma table
        lines.append("  Predicted sigma count (signal / optical precision):")
        lines.append("")
        for cname, label in cands:
            lines.append("  kappa = %s:" % label)
            lines.append("  %-12s  %-15s  %-15s  %-15s" % ("Pair", "Skytree", "Mountain", "ISS"))
            lines.append("  " + "-" * 60)
            for pname in ["th_sr", "cs_sr"]:
                vals = []
                for sname in ["skytree", "mountain", "iss"]:
                    key = "sigma_%s_%s_%s" % (cname, pname, sname)
                    vals.append(fmt(results.get(key, VDR(0)), 4))
                lines.append("  %-12s  %-15s  %-15s  %-15s" % (pname, vals[0], vals[1], vals[2]))
            statuses.append(results["detectable_" + cname])
            lines.append("  Detectable (>5 sigma anywhere)?  %s" % results["detectable_" + cname])
            lines.append("  Best sigma: %s" % fmt(results["best_sigma_" + cname], 4))
            lines.append("")

        counts = summary_counts(statuses)
        lines.append(summary_line(counts))
        lines.append("=" * 70)
        return lines