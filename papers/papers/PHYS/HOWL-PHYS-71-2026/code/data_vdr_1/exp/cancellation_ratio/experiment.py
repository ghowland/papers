"""
cancellation_ratio — Test whether the leakage ratio between loop orders
is a PCTRM structural constant from the integer alphabet.
"""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from vdr import VDR
from lib.experiment import Experiment
from lib.report import fmt, miss_pct, summary_counts, summary_line


class CancellationRatioExperiment(Experiment):

    def run(self, ctx):
        results = {}

        leak_a2 = ctx["leakage_pct_a2"]
        leak_a3 = ctx["leakage_pct_a3"]
        C = ctx["ceiling"]
        C1 = ctx["ceiling_plus_one"]
        beta = ctx["beta"]
        sin2 = ctx["sin2_pi8_num"]
        pi_vdr = ctx["pi_num"]

        results["leakage_a2_pct"] = leak_a2
        results["leakage_a3_pct"] = leak_a3

        # Leakage ratio: how much tighter the cancellation gets per loop
        # leak_a2 / leak_a3 — higher means faster convergence of cancellation
        leak_a3_frac = leak_a3.to_fraction()
        if leak_a3_frac != 0:
            leakage_ratio = leak_a2 / leak_a3
        else:
            leakage_ratio = VDR(0)
        results["leakage_ratio"] = leakage_ratio

        # Test candidates from integer alphabet
        candidates = {
            "C*(C+1)/2 = 21": C * C1 / VDR(2),
            "2*C+C+1 = 19": VDR(2) * C + C1,
            "C^2-C-1 = 29": C * C - C - VDR(1),
            "C*(C-1)/2 = 15": C * (C - VDR(1)) / VDR(2),
            "pi/beta = 4": pi_vdr / beta,
            "C+1 = 7": C1,
            "(C+1)^2/C = 49/6": C1 * C1 / C,
            "2*C = 12": VDR(2) * C,
            "C^2/2 = 18": C * C / VDR(2),
            "4*pi = 12.566": VDR(4) * pi_vdr,
            "C^2-1 = 35": C * C - VDR(1),
            "1/sin^2(pi/8) = 6.828": VDR(1) / sin2,
        }

        for name, val in candidates.items():
            m = miss_pct(leakage_ratio, val)
            safe_name = name.replace("/", "_").replace("^", "").replace("*", "x").replace(" ", "")
            results["cand_val_" + safe_name] = val
            results["cand_miss_" + safe_name] = m if m is not None else VDR(0)

        # Find best candidate
        best_name = None
        best_miss = VDR(1000000)
        for name, val in candidates.items():
            m = miss_pct(leakage_ratio, val)
            if m is not None:
                abs_m = m.to_fraction()
                abs_m_val = abs(abs_m)
                best_frac = best_miss.to_fraction()
                if abs_m_val < abs(best_frac):
                    best_miss = VDR(abs_m_val.numerator, abs_m_val.denominator)
                    best_name = name

        results["best_candidate"] = best_name if best_name else "NONE"
        results["best_miss_pct"] = best_miss

        return results

    def report(self, results):
        lines = []
        candidates_display = {
            "C*(C+1)/2 = 21": None,
            "2*C+C+1 = 19": None,
            "C^2-C-1 = 29": None,
            "C*(C-1)/2 = 15": None,
            "pi/beta = 4": None,
            "C+1 = 7": None,
            "(C+1)^2/C = 49/6": None,
            "2*C = 12": None,
            "C^2/2 = 18": None,
            "4*pi = 12.566": None,
            "C^2-1 = 35": None,
            "1/sin^2(pi/8) = 6.828": None,
        }

        lines.append("=" * 70)
        lines.append("  CANCELLATION RATIO BETWEEN LOOP ORDERS")
        lines.append("=" * 70)
        lines.append("")
        lines.append("  Leakage A2 (1 - cancel)        = %s %%" % fmt(results["leakage_a2_pct"], 4))
        lines.append("  Leakage A3 (1 - cancel)        = %s %%" % fmt(results["leakage_a3_pct"], 4))
        lines.append("  Leakage ratio (A2/A3)          = %s" % fmt(results["leakage_ratio"], 6))
        lines.append("")
        lines.append("  --- Integer Alphabet Candidates ---")

        for name, val in sorted(candidates_display.items()):
            safe_name = name.replace("/", "_").replace("^", "").replace("*", "x").replace(" ", "")
            val_key = "cand_val_" + safe_name
            miss_key = "cand_miss_" + safe_name
            if val_key in results:
                v = results[val_key]
                m = results.get(miss_key)
                lines.append("    %-25s = %s   miss = %s %%" % (name, fmt(v, 6), fmt(m, 4)))

        lines.append("")
        lines.append("  Best candidate: %s" % results.get("best_candidate", "?"))
        lines.append("  Best miss: %s %%" % fmt(results.get("best_miss_pct", VDR(0)), 4))
        lines.append("")
        lines.append("=" * 70)
        return lines
    