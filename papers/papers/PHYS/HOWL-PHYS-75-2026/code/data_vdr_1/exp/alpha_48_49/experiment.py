"""
alpha_48_49 — Apply 48/49 correction, measure residual from CODATA.
Tests structural form 1 - 1/(C+1)^2 and elliptic interpretations.
"""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from vdr import VDR
from lib.experiment import Experiment
from lib.report import fmt, miss_pct, compare_miss, compare_exact, summary_counts, summary_line
from lib.elliptic import elliptic_k_agm, elliptic_e_series


class Alpha4849Experiment(Experiment):

    def run(self, ctx):
        results = {}

        alpha_inv_tree = ctx["alpha_inv_tree"]
        alpha_inv_codata = ctx["alpha_inv_codata"]
        pi_vdr = ctx["pi_num"]
        C = ctx["ceiling"]
        C1 = ctx["ceiling_plus_one"]

        # 48/49 correction
        correction = VDR(48, 49)
        results["correction_48_49"] = correction

        # Structural check: 1 - 1/(C+1)^2
        structural = VDR(1) - VDR(1) / (C1 * C1)
        results["structural_form"] = structural
        results["structural_equals_48_49"] = "EXACT" if structural == correction else "MISMATCH"

        # Predicted alpha inverse
        alpha_inv_predicted = alpha_inv_tree * correction
        results["alpha_inv_predicted"] = alpha_inv_predicted

        # Residual from CODATA
        residual = alpha_inv_codata - alpha_inv_predicted
        results["residual"] = residual

        # Residual as fraction of CODATA
        residual_frac = residual / alpha_inv_codata
        results["residual_frac"] = residual_frac
        results["residual_pct"] = residual_frac * VDR(100)

        # Elliptic form 1: K(0)/K(k_alpha) = 48/49 at k_alpha = 0.282
        # K(0) = pi/2
        k_alpha = VDR(282, 1000)
        k_alpha_sq = k_alpha * k_alpha
        K_at_k_alpha, info1 = elliptic_k_agm(k_alpha_sq, pi_vdr)
        K_at_0 = pi_vdr / VDR(2)

        if K_at_k_alpha is not None:
            elliptic_k_ratio = K_at_0 / K_at_k_alpha
            results["elliptic_k_form_ratio"] = elliptic_k_ratio
            results["elliptic_k_form_miss"] = miss_pct(elliptic_k_ratio, correction)
        else:
            results["elliptic_k_form_ratio"] = "ERROR"
            results["elliptic_k_form_miss"] = "ERROR"

        # Elliptic form 2: E(k)/K(k) = 48/49 at k = 0.202
        k_ek = VDR(202, 1000)
        k_ek_sq = k_ek * k_ek
        E_at_k, info2 = elliptic_e_series(k_ek_sq, pi_vdr, terms=6)
        K_at_k, info3 = elliptic_k_agm(k_ek_sq, pi_vdr)

        if E_at_k is not None and K_at_k is not None:
            ek_ratio = E_at_k / K_at_k
            results["elliptic_ek_form_ratio"] = ek_ratio
            results["elliptic_ek_form_miss"] = miss_pct(ek_ratio, correction)
        else:
            results["elliptic_ek_form_ratio"] = "ERROR"
            results["elliptic_ek_form_miss"] = "ERROR"

        return results

    def report(self, results):
        lines = []
        statuses = []

        lines.append("=" * 70)
        lines.append("  ALPHA 48/49 CORRECTION AND RESIDUAL")
        lines.append("=" * 70)
        lines.append("")
        lines.append("  48/49                         = %s" % fmt(results["correction_48_49"], 15))
        lines.append("  1 - 1/(C+1)^2                 = %s" % fmt(results["structural_form"], 15))
        lines.append("  Structural match              : %s" % results["structural_equals_48_49"])
        lines.append("")
        lines.append("  1/alpha_predicted (tree*48/49) = %s" % fmt(results["alpha_inv_predicted"], 10))
        lines.append("  1/alpha_CODATA                = %s" % fmt(results.get("alpha_inv_codata", results.get("residual")), 10))
        lines.append("")
        lines.append("  Residual (CODATA - predicted)  = %s" % fmt(results["residual"], 10))
        lines.append("  Residual / CODATA              = %s" % fmt(results["residual_frac"], 10))
        lines.append("  Residual %%                     = %s %%" % fmt(results["residual_pct"], 6))
        lines.append("")
        lines.append("  --- Elliptic Interpretations ---")

        if not isinstance(results.get("elliptic_k_form_ratio"), str):
            lines.append("  K(0)/K(0.282)                 = %s" % fmt(results["elliptic_k_form_ratio"], 10))
            if results.get("elliptic_k_form_miss") is not None:
                lines.append("  K(0)/K(k) miss from 48/49     = %s %%" % fmt(results["elliptic_k_form_miss"], 6))
        else:
            lines.append("  K(0)/K(0.282)                 = %s" % results["elliptic_k_form_ratio"])

        if not isinstance(results.get("elliptic_ek_form_ratio"), str):
            lines.append("  E(0.202)/K(0.202)             = %s" % fmt(results["elliptic_ek_form_ratio"], 10))
            if results.get("elliptic_ek_form_miss") is not None:
                lines.append("  E/K miss from 48/49           = %s %%" % fmt(results["elliptic_ek_form_miss"], 6))
        else:
            lines.append("  E(0.202)/K(0.202)             = %s" % results["elliptic_ek_form_ratio"])

        # Structural form must be exact
        if results["structural_equals_48_49"] == "EXACT":
            statuses.append("PASS")
            lines.append("")
            lines.append("  [PASS] 1 - 1/(C+1)^2 = 48/49 exactly")
        else:
            statuses.append("FAIL")
            lines.append("")
            lines.append("  [FAIL] 1 - 1/(C+1)^2 != 48/49")

        counts = summary_counts(statuses)
        lines.append("")
        lines.append(summary_line(counts))
        lines.append("=" * 70)
        return lines
    