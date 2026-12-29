"""
pctrm_kappa_candidates — Enumerate candidate expressions for kappa
from the PCTRM integer alphabet. Test each against kappa_max.
"""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from vdr import VDR
from lib.experiment import Experiment
from lib.report import fmt, miss_pct, summary_counts, summary_line


class PctrmKappaCandidatesExperiment(Experiment):

    def run(self, ctx):
        r = {}

        alpha_inv = ctx["alpha_inv_codata"]
        sin2 = ctx["sin2_pi8_num"]
        sin4 = ctx["sin4_pi8"]
        beta = ctx["beta"]
        C = ctx["ceiling"]
        pi = ctx["pi_num"]
        kappa_max = ctx["kappa_max"]
        best_db = ctx["best_delta_beta"]

        alpha = VDR(1) / alpha_inv

        candidates = [
            ("alpha_em", alpha),
            ("alpha_em_sq", alpha * alpha),
            ("alpha_em_cu", alpha * alpha * alpha),
            ("sin2_pi8", sin2),
            ("alpha_sin2", alpha * sin2),
            ("alpha_sq_sin2", alpha * alpha * sin2),
            ("1_over_ceiling", VDR(1) / C),
            ("1_over_49", VDR(1, 49)),
            ("alpha_over_pi", alpha / pi),
            ("beta_sq_over_C", beta * beta / C),
            ("sin4_pi8", sin4),
            ("alpha_beta", alpha * beta),
            ("alpha_sq_beta", alpha * alpha * beta),
            ("alpha_sq_over_pi", alpha * alpha / pi),
        ]

        surviving = []
        for name, value in candidates:
            r["kappa_" + name] = value
            if kappa_max > VDR(0) and value > VDR(0):
                survives = value < kappa_max or value == kappa_max
                r["survives_" + name] = "PASS" if survives else "FAIL"
                if survives:
                    surviving.append(name)
            else:
                r["survives_" + name] = "SKIP"

        r["num_surviving"] = VDR(len(surviving))
        r["has_survivors"] = "PASS" if len(surviving) > 0 else "FAIL"

        # Store the list of surviving kappa names as a count
        # (VDR cannot store strings, so we store the values)
        r["surviving_kappas"] = VDR(len(surviving))

        # For each survivor, compute predicted epsilon for Th-229 vs Sr at Skytree
        # This gives the target measurement precision
        db_th_sr = best_db  # use the best-constrained pair's delta_beta
        dphi_skytree = VDR(5, 100000000000000)

        for name, value in candidates:
            if r.get("survives_" + name) == "PASS":
                eps = value * db_th_sr * dphi_skytree
                r["eps_skytree_" + name] = eps

        return r

    def report(self, results):
        lines = []
        statuses = []

        lines.append("=" * 70)
        lines.append("  PCTRM KAPPA CANDIDATES — Integer Alphabet Expressions")
        lines.append("=" * 70)
        lines.append("")

        names = ["alpha_em", "alpha_em_sq", "alpha_em_cu", "sin2_pi8",
                 "alpha_sin2", "alpha_sq_sin2", "1_over_ceiling", "1_over_49",
                 "alpha_over_pi", "beta_sq_over_C", "sin4_pi8", "alpha_beta",
                 "alpha_sq_beta", "alpha_sq_over_pi"]

        lines.append("  %-20s  %-15s  %-10s" % ("Candidate", "Value", "Survives"))
        lines.append("  " + "-" * 50)
        for name in names:
            key_v = "kappa_" + name
            key_s = "survives_" + name
            if key_v in results:
                lines.append("  %-20s  %-15s  %-10s" % (
                    name,
                    fmt(results[key_v], 8),
                    results.get(key_s, "?")))

        lines.append("")
        statuses.append(results["has_survivors"])
        lines.append("  Surviving candidates: %s" % fmt(results["num_surviving"], 0))
        lines.append("  Has survivors?  %s" % results["has_survivors"])

        lines.append("")
        lines.append("  Predicted epsilon at Skytree for survivors:")
        for name in names:
            key_e = "eps_skytree_" + name
            if key_e in results:
                lines.append("    %-20s  eps = %s" % (name, fmt(results[key_e], 6)))

        lines.append("")
        counts = summary_counts(statuses)
        lines.append(summary_line(counts))
        lines.append("=" * 70)
        return lines