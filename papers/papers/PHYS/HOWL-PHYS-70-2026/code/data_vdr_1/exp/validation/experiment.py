"""
Validation experiment: checks that computed values match the
existing hierarchy moduli script and doping script outputs.

Compares framework results against known-good values to verify
reproducibility.
"""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from vdr import VDR
from lib.experiment import Experiment
from lib.report import fmt, compare_miss, summary_counts, summary_line


CHECKS = [
    ("surplus_4", "expected_surplus_4", "Surplus at outer_e=4", 1.0),
    ("surplus_5", "expected_surplus_5", "Surplus at outer_e=5", 1.0),
    ("k_donor", "expected_k_donor_5_in_4", "k(donor 5, host 4)", 1.0),
    ("k_acceptor", "expected_k_acceptor_3_in_4", "k(acceptor 3, host 4)", 1.0),
    ("ea_si_donor", "expected_ea_si_donor", "E_a P in Si (meV)", 5.0),
    ("ea_si_acceptor", "expected_ea_si_acceptor", "E_a B in Si (meV)", 5.0),
    ("koide_leptons", "expected_koide_leptons", "Koide K leptons", 0.1),
    ("bandgap_pred_4", "expected_bandgap_pred_4", "Bandgap pred outer_e=4 (meV)", 5.0),
    ("alpha_corrected", "expected_alpha_corrected", "1/α × 48/49", 0.1),
]


class ValidationExperiment(Experiment):

    def run(self, ctx):
        results = {}
        statuses = []

        for computed_key, expected_key, label, threshold in CHECKS:
            computed = ctx.get(computed_key)
            expected = ctx.get(expected_key)

            if computed is None:
                results[f"check_{label}_status"] = "SKIP"
                results[f"check_{label}_reason"] = f"computed value '{computed_key}' not available"
                statuses.append("SKIP")
                continue

            if expected is None:
                results[f"check_{label}_status"] = "SKIP"
                results[f"check_{label}_reason"] = f"expected value '{expected_key}' not available"
                statuses.append("SKIP")
                continue

            if isinstance(computed, VDR) and isinstance(expected, VDR):
                c_float = float(computed.to_fraction())
                e_float = float(expected.to_fraction())
                if e_float != 0:
                    miss_pct = abs((c_float - e_float) / e_float) * 100
                else:
                    miss_pct = abs(c_float) * 100

                if miss_pct < threshold:
                    status = "PASS"
                else:
                    status = "FAIL"

                results[f"check_{label}_status"] = status
                results[f"check_{label}_computed"] = computed
                results[f"check_{label}_expected"] = expected
                results[f"check_{label}_miss_pct"] = VDR(int(miss_pct * 1000), 1000)
                statuses.append(status)
            else:
                results[f"check_{label}_status"] = "SKIP"
                results[f"check_{label}_reason"] = "non-VDR comparison"
                statuses.append("SKIP")

        counts = summary_counts(statuses)
        results["total_checks"] = len(CHECKS)
        results["pass_count"] = counts["PASS"]
        results["fail_count"] = counts["FAIL"]
        results["skip_count"] = counts["SKIP"]
        results["all_passed"] = counts["FAIL"] == 0

        return results

    def report(self, results):
        lines = []
        lines.append("=" * 70)
        lines.append("  VALIDATION AGAINST KNOWN-GOOD VALUES")
        lines.append("=" * 70)
        lines.append("")

        for _, _, label, threshold in CHECKS:
            status = results.get(f"check_{label}_status", "?")
            computed = results.get(f"check_{label}_computed")
            expected = results.get(f"check_{label}_expected")
            miss = results.get(f"check_{label}_miss_pct")
            reason = results.get(f"check_{label}_reason")

            if status == "SKIP":
                lines.append(f"  [SKIP] {label}: {reason}")
            else:
                lines.append(
                    f"  [{status}] {label}: "
                    f"computed={fmt(computed)} expected={fmt(expected)} "
                    f"miss={fmt(miss)}% (threshold={threshold}%)"
                )

        lines.append("")
        lines.append(f"  PASS: {results.get('pass_count')}  "
                     f"FAIL: {results.get('fail_count')}  "
                     f"SKIP: {results.get('skip_count')}")
        lines.append(f"  ALL PASSED: {results.get('all_passed')}")
        lines.append("=" * 70)
        return lines

