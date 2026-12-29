"""
hop_cost_function — Compute the channel cost function, minimum cost, and
ceiling for each candidate hop arithmetic.

The cost function is sin^2(N * pi / C_p) where C_p is the Lp circumference.
The minimum cost is sin^2(pi / C_p) at N=1.
The ceiling is floor(1 / min_cost).

Only L1 (C_p = 8) produces ceiling = 6.
"""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from vdr import VDR
from lib.experiment import Experiment
from lib.report import fmt, summary_counts, summary_line
import sys


class HopCostFunctionExperiment(Experiment):

    def run(self, ctx):
        sys.set_int_max_str_digits(10000)
        results = {}
        pi_num = ctx["pi_num"]
        target_ceiling = ctx["target_ceiling"]

        candidates = {
            "L1": ctx["C_L1"],
            "L2": ctx["C_L2"],
            "Linf": ctx["C_Linf"],
            "hex": ctx["C_hex"],
            "tri": ctx["C_tri"],
        }

        for label, C_p in candidates.items():
            # cost argument for N=1: pi / C_p
            # Compute sin^2(pi/C_p) as a float, then store as rational with limited digits
            C_p_float = float(C_p.to_fraction())
            pi_float = float(pi_num.to_fraction())
            arg_float = pi_float / C_p_float

            import math as _math
            sin_float = _math.sin(arg_float)
            mc_float = sin_float * sin_float

            # Store as rational with 15-digit precision
            mc_int = round(mc_float * 10**15)
            min_cost = VDR(mc_int, 10**15)
            results["min_cost_" + label] = min_cost
            results["min_cost_float_" + label] = round(mc_float, 10)

            # ceiling = floor(1 / min_cost)
            if mc_float > 0:
                inv_mc = 1.0 / mc_float
                ceiling_val = int(_math.floor(inv_mc))
            else:
                ceiling_val = 0
            results["ceiling_" + label] = VDR(ceiling_val)
            results["inv_min_cost_float_" + label] = round(inv_mc, 6) if mc_float > 0 else 0

            # Match check
            results["match_ceiling_" + label] = "MATCH" if ceiling_val == 6 else "MISMATCH"

            # Tree-level 1/alpha for this candidate: 3 / sin^4(pi/C_p)
            sin4_float = mc_float * mc_float
            if sin4_float > 0:
                alpha_tree_float = 3.0 / sin4_float
            else:
                alpha_tree_float = 0.0
            at_int = round(alpha_tree_float * 10**6)
            alpha_tree_inv = VDR(at_int, 10**6)
            results["alpha_tree_inv_" + label] = alpha_tree_inv

            # 48/49 correction using this candidate's ceiling
            if ceiling_val > 0:
                cp1 = VDR(ceiling_val + 1)
                correction = VDR(1) - VDR(1) / (cp1 * cp1)
                ac_int = round(alpha_tree_float * float(correction.to_fraction()) * 10**6)
                alpha_corrected = VDR(ac_int, 10**6)
            else:
                correction = VDR(0)
                alpha_corrected = VDR(0)
            results["correction_" + label] = correction
            results["alpha_corrected_" + label] = alpha_corrected

        return results

    def report(self, results):
        lines = []
        statuses = []

        lines.append("=" * 70)
        lines.append("  HOP COST FUNCTION — Channel Ceiling from Hop Arithmetic")
        lines.append("=" * 70)
        lines.append("")
        lines.append("  Candidate        C_p      sin^2(pi/Cp)   1/sin^2   Ceil  Status")
        lines.append("  " + "-" * 66)

        for label in ["L1", "L2", "Linf", "hex", "tri"]:
            mc = fmt(results["min_cost_" + label], 6)
            inv_val = results.get("inv_min_cost_float_" + label, "N/A")
            inv = str(inv_val) if not isinstance(inv_val, str) else inv_val
            ceil_val = fmt(results["ceiling_" + label], 0)
            match = results["match_ceiling_" + label]
            status = "PASS" if match == "MATCH" else "FAIL"
            statuses.append(status)

            name = {"L1": "L1 (rectilinear)", "L2": "L2 (Euclidean)",
                    "Linf": "L-inf (Chebyshev)", "hex": "Hexagonal (60°)",
                    "tri": "Triangular (120°)"}[label]
            lines.append("  %-20s          %s  %s   %s  %s" % (name, mc, inv, ceil_val, match))

        lines.append("")
        lines.append("  Tree-level 1/alpha per candidate:")
        for label in ["L1", "L2", "Linf", "hex", "tri"]:
            lines.append("    %-18s 1/alpha_tree = %s    corrected = %s" % (
                label,
                fmt(results["alpha_tree_inv_" + label], 6),
                fmt(results["alpha_corrected_" + label], 6)
            ))

        lines.append("")
        counts = summary_counts(statuses)
        lines.append(summary_line(counts))
        lines.append("=" * 70)
        return lines
    