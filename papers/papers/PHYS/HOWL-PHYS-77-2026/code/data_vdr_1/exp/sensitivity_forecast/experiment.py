"""
sensitivity_forecast — For surviving kappa candidates, compute
measurement parameters needed for 5-sigma detection at three
gravitational potential scenarios.
"""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from vdr import VDR
from lib.experiment import Experiment
from lib.report import fmt, miss_pct, summary_counts, summary_line


class SensitivityForecastExperiment(Experiment):

    def run(self, ctx):
        r = {}

        # Delta-betas
        db = {
            "h_1s2s": ctx["delta_beta_h_1s2s"],
            "sr":     ctx["delta_beta_sr"],
            "cs":     ctx["delta_beta_cs"],
            "th229":  ctx["delta_beta_th229"],
        }

        # Gravitational potentials
        g = ctx["g_earth_ms2"]
        c = ctx["c_ms"]
        c_sq = c * c

        h_skytree = ctx["skytree_height_m"]
        h_mountain = ctx["mountain_height_m"]
        dphi_iss = ctx["iss_delta_phi_c2"]

        dphi_skytree = g * h_skytree / c_sq
        dphi_mountain = g * h_mountain / c_sq

        r["dphi_skytree"] = dphi_skytree
        r["dphi_mountain"] = dphi_mountain
        r["dphi_iss"] = dphi_iss

        # Current precision
        optical_prec = ctx["current_optical_precision"]
        cs_prec = ctx["current_cs_precision"]

        r["optical_precision"] = optical_prec
        r["cs_precision"] = cs_prec

        # Best pair: Th-229 vs Sr (largest delta_beta difference)
        diff_th_sr = db["th229"] - db["sr"]
        if diff_th_sr < VDR(0):
            diff_th_sr = VDR(0) - diff_th_sr
        r["diff_th229_sr"] = diff_th_sr

        # Best non-Th pair: Cs vs Sr
        diff_cs_sr = db["cs"] - db["sr"]
        if diff_cs_sr < VDR(0):
            diff_cs_sr = VDR(0) - diff_cs_sr
        r["diff_cs_sr"] = diff_cs_sr

        # For each scenario, compute required kappa for 5-sigma detection
        # 5-sigma: epsilon > 5 * precision
        # epsilon = kappa * diff * dphi
        # kappa_required = 5 * precision / (diff * dphi)

        scenarios = [
            ("skytree", dphi_skytree),
            ("mountain", dphi_mountain),
            ("iss", dphi_iss),
        ]

        pairs = [
            ("th_sr", diff_th_sr, optical_prec),
            ("cs_sr", diff_cs_sr, optical_prec),
        ]

        for pname, diff, prec in pairs:
            for sname, dphi in scenarios:
                if diff != VDR(0) and dphi != VDR(0):
                    denom = diff * dphi
                    kappa_5sigma = VDR(5) * prec / denom
                    r["kappa_5sig_%s_%s" % (pname, sname)] = kappa_5sigma

                    # Predicted epsilon at kappa = alpha_em^2
                    alpha_sq = VDR(1, 137 * 137)  # approximate
                    eps_alpha_sq = alpha_sq * diff * dphi
                    r["eps_alphasq_%s_%s" % (pname, sname)] = eps_alpha_sq

                    # Ratio: eps / precision (how many sigma at kappa=alpha^2)
                    if prec != VDR(0):
                        sigma_count = eps_alpha_sq / prec
                        r["sigma_%s_%s" % (pname, sname)] = sigma_count

        r["forecast_computed"] = "PASS"

        return r

    def report(self, results):
        lines = []
        statuses = []

        lines.append("=" * 70)
        lines.append("  SENSITIVITY FORECAST — Detection Requirements")
        lines.append("=" * 70)
        lines.append("")

        lines.append("  Gravitational potentials (delta_phi/c^2):")
        lines.append("    Skytree (450m):   %s" % fmt(results["dphi_skytree"], 20))
        lines.append("    Mountain (3000m): %s" % fmt(results["dphi_mountain"], 20))
        lines.append("    ISS:              %s" % fmt(results["dphi_iss"], 20))
        lines.append("")

        lines.append("  Current precision:")
        lines.append("    Optical clocks:   %s" % fmt(results["optical_precision"], 20))
        lines.append("    Cs fountain:      %s" % fmt(results["cs_precision"], 20))
        lines.append("")

        lines.append("  Key pair delta_beta differences:")
        lines.append("    Th-229 vs Sr:     %s" % fmt(results["diff_th229_sr"], 6))
        lines.append("    Cs vs Sr:         %s" % fmt(results["diff_cs_sr"], 6))
        lines.append("")

        lines.append("  Required kappa for 5-sigma detection:")
        lines.append("  %-12s  %-15s  %-15s  %-15s" % ("Pair", "Skytree", "Mountain", "ISS"))
        lines.append("  " + "-" * 60)
        for pname in ["th_sr", "cs_sr"]:
            vals = []
            for sname in ["skytree", "mountain", "iss"]:
                key = "kappa_5sig_%s_%s" % (pname, sname)
                if key in results:
                    vals.append(fmt(results[key], 12))
                else:
                    vals.append("—")
            lines.append("  %-12s  %-15s  %-15s  %-15s" % (pname, vals[0], vals[1], vals[2]))

        lines.append("")
        lines.append("  Predicted sigma count at kappa = alpha_em^2:")
        for pname in ["th_sr", "cs_sr"]:
            for sname in ["skytree", "mountain", "iss"]:
                key = "sigma_%s_%s" % (pname, sname)
                if key in results:
                    lines.append("    %s @ %s: %s sigma" % (pname, sname, fmt(results[key], 4)))

        lines.append("")
        statuses.append(results["forecast_computed"])
        lines.append("  Forecast computed?  %s" % results["forecast_computed"])

        lines.append("")
        counts = summary_counts(statuses)
        lines.append(summary_line(counts))
        lines.append("=" * 70)
        return lines