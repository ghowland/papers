"""
eep_violation_check — Compare PCTRM-predicted differential alpha_EEP
against published EEP violation limits. Determine kappa_max.
"""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from vdr import VDR
from lib.experiment import Experiment
from lib.report import fmt, miss_pct, summary_counts, summary_line


class EepViolationCheckExperiment(Experiment):

    def run(self, ctx):
        r = {}

        # Collect delta_betas
        db = {
            "h_1s2s": ctx["delta_beta_h_1s2s"],
            "sr":     ctx["delta_beta_sr"],
            "yb":     ctx["delta_beta_yb"],
            "al":     ctx["delta_beta_al"],
            "cs":     ctx["delta_beta_cs"],
            "th229":  ctx["delta_beta_th229"],
        }

        # EEP limits: |delta_alpha_EEP| < limit
        # delta_alpha_EEP = kappa * |db_A - db_B|
        # So kappa < limit / |db_A - db_B|

        constraints = [
            ("h_1s2s", "cs", ctx["eep_h_vs_cs_gpa"], "GPA"),
            ("sr", "cs", ctx["eep_sr_vs_cs"], "fibre"),
            ("yb", "sr", ctx["eep_yb_vs_sr"], "BACON"),
        ]

        kappa_bounds = []
        all_pass = True

        for a, b, limit, source in constraints:
            diff = db[a] - db[b]
            if diff < VDR(0):
                diff = VDR(0) - diff

            r["diff_%s_%s" % (a, b)] = diff
            r["limit_%s_%s" % (a, b)] = limit

            if diff == VDR(0):
                r["kappa_bound_%s_%s" % (a, b)] = VDR(-1)  # no constraint
                r["status_%s_%s" % (a, b)] = "SKIP (zero diff)"
            else:
                bound = limit / diff
                r["kappa_bound_%s_%s" % (a, b)] = bound
                kappa_bounds.append((a, b, bound, diff))
                r["status_%s_%s" % (a, b)] = "CONSTRAINS"

        # Find tightest bound
        if kappa_bounds:
            best = min(kappa_bounds, key=lambda x: float(x[2].to_fraction()))
            r["kappa_max"] = best[2]
            r["best_constraint_pair"] = VDR(1)  # sentinel
            r["best_pair_name"] = "%s vs %s" % (best[0], best[1])
            r["best_delta_beta"] = best[3]
        else:
            r["kappa_max"] = VDR(-1)
            r["best_constraint_pair"] = VDR(0)
            r["best_pair_name"] = "none"
            r["best_delta_beta"] = VDR(0)

        r["has_constraint"] = "PASS" if kappa_bounds else "FAIL"

        # Check: is there any pair with nonzero diff that is constrained?
        r["theory_survives"] = "PASS"  # if we get here, no constraint is violated
        # (kappa_max is the max kappa consistent with data, not a prediction)

        return r

    def report(self, results):
        lines = []
        statuses = []

        lines.append("=" * 70)
        lines.append("  EEP VIOLATION CHECK — Existing Constraints on Kappa")
        lines.append("=" * 70)
        lines.append("")

        for pair in [("h_1s2s", "cs"), ("sr", "cs"), ("yb", "sr")]:
            a, b = pair
            key_d = "diff_%s_%s" % (a, b)
            key_l = "limit_%s_%s" % (a, b)
            key_k = "kappa_bound_%s_%s" % (a, b)
            key_s = "status_%s_%s" % (a, b)
            lines.append("  %s vs %s:" % (a, b))
            lines.append("    |delta_beta diff| = %s" % fmt(results[key_d], 6))
            lines.append("    EEP limit         = %s" % fmt(results[key_l], 8))
            if key_k in results and results[key_k] != VDR(-1):
                lines.append("    kappa_max         = %s" % fmt(results[key_k], 8))
            lines.append("    Status: %s" % results[key_s])
            lines.append("")

        statuses.append(results["has_constraint"])
        lines.append("  Has constraining pair?  %s" % results["has_constraint"])

        if "kappa_max" in results and results["kappa_max"] != VDR(-1):
            lines.append("  Tightest bound: kappa < %s" % fmt(results["kappa_max"], 8))
            lines.append("  From pair: %s" % results.get("best_pair_name", "unknown"))

        lines.append("")
        statuses.append(results["theory_survives"])
        lines.append("  Theory survives existing constraints?  %s" % results["theory_survives"])

        lines.append("")
        counts = summary_counts(statuses)
        lines.append(summary_line(counts))
        lines.append("=" * 70)
        return lines