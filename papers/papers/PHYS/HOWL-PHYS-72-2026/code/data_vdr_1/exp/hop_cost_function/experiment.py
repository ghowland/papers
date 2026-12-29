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
from vdr.math.transcendental import sin_series
import math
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
            arg = pi_num / C_p
            results["arg_" + label] = arg

            # sin(arg) via series — use depth 8 to keep denominators manageable
            sin_val = sin_series(arg, depth=8)
            results["sin_arg_" + label] = sin_val

            # min_cost = sin^2(pi / C_p)
            min_cost = sin_val * sin_val
            results["min_cost_" + label] = min_cost

            # ceiling = floor(1 / min_cost)
            mc_frac = min_cost.to_fraction()
            mc_float = float(mc_frac)
            if mc_float > 0:
                inv_mc = 1.0 / mc_float
                ceiling_val = int(math.floor(inv_mc))
            else:
                ceiling_val = 0
            results["ceiling_" + label] = VDR(ceiling_val)
            # Store inv as float to avoid huge VDR denominators
            results["inv_min_cost_float_" + label] = round(1.0 / mc_float, 6) if mc_float > 0 else 0

            # Match check
            results["match_ceiling_" + label] = "MATCH" if ceiling_val == 6 else "MISMATCH"

            # Also compute tree-level 1/alpha for this candidate
            # 1/alpha_tree = 3 / sin^4(pi/C_p) = 3 / min_cost^2
            sin4 = min_cost * min_cost
            if sin4 > VDR(0):
                alpha_tree_inv = VDR(3) / sin4
            else:
                alpha_tree_inv = VDR(0)
            results["alpha_tree_inv_" + label] = alpha_tree_inv

            # 48/49 correction using this candidate's ceiling
            if ceiling_val > 0:
                cp1 = VDR(ceiling_val + 1)
                correction = VDR(1) - VDR(1) / (cp1 * cp1)
                alpha_corrected = alpha_tree_inv * correction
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
    