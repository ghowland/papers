"""
Depth threshold fix: host_surplus vs host_surplus/2.
Recompute which Si dopants change classification at each threshold.
"""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from vdr import VDR
from lib.experiment import Experiment
from lib.channel import per_electron_surplus
from lib.report import fmt


class DepthThresholdExperiment(Experiment):

    def run(self, ctx):
        ceiling = 6
        r_budget = ctx["r_budget"]
        e_ch = ctx["e_channel"]

        host_oe = 4
        host_surplus = per_electron_surplus(host_oe, ceiling, e_ch, r_budget)

        results = {}
        results["host_surplus"] = host_surplus

        threshold_old = host_surplus / VDR(2)
        threshold_new = host_surplus
        results["threshold_old"] = threshold_old
        results["threshold_new"] = threshold_new

        changed = []
        for dop_oe in range(0, 9):
            dop_surplus = per_electron_surplus(dop_oe, ceiling, e_ch, r_budget)
            if dop_surplus.to_fraction() < 0:
                results[f"dop_{dop_oe}_class_old"] = "DEEP"
                results[f"dop_{dop_oe}_class_new"] = "DEEP"
                continue

            k = dop_surplus / host_surplus
            k_frac = float(k.to_fraction())

            if abs(k_frac - 1.0) < 1e-12:
                results[f"dop_{dop_oe}_class_old"] = "NEUTRAL"
                results[f"dop_{dop_oe}_class_new"] = "NEUTRAL"
                continue

            if k_frac < 1:
                base_class = "DONOR"
            else:
                base_class = "ACCEPTOR"

            # Old threshold: deep if |1-k| * host_surplus > host_surplus/2
            delta_k_abs = abs(k_frac - 1.0)
            depth_metric = float(host_surplus.to_fraction()) * delta_k_abs

            old_thresh_val = float(threshold_old.to_fraction())
            new_thresh_val = float(threshold_new.to_fraction())

            if depth_metric > old_thresh_val:
                class_old = "DEEP"
            else:
                class_old = base_class

            if depth_metric > new_thresh_val:
                class_new = "DEEP"
            else:
                class_new = base_class

            results[f"dop_{dop_oe}_k"] = k
            results[f"dop_{dop_oe}_surplus"] = dop_surplus
            results[f"dop_{dop_oe}_class_old"] = class_old
            results[f"dop_{dop_oe}_class_new"] = class_new
            results[f"dop_{dop_oe}_depth_metric"] = VDR(int(depth_metric * 1000000), 1000000)

            if class_old != class_new:
                changed.append(dop_oe)

        results["changed_count"] = VDR(len(changed))
        for i, oe in enumerate(changed):
            results[f"changed_{i}"] = VDR(oe)

        return results

    def report(self, results):
        lines = []
        lines.append("=" * 70)
        lines.append("  DEPTH THRESHOLD FIX")
        lines.append("=" * 70)
        lines.append("")
        lines.append(f"  Host surplus (outer_e=4): {fmt(results['host_surplus'])}")
        lines.append(f"  Old threshold (surplus/2): {fmt(results['threshold_old'])}")
        lines.append(f"  New threshold (surplus):   {fmt(results['threshold_new'])}")
        lines.append("")
        lines.append("  outer_e  Old class    New class    Changed")
        lines.append("  " + "─" * 42)
        for oe in range(0, 9):
            c_old = results.get(f"dop_{oe}_class_old", "?")
            c_new = results.get(f"dop_{oe}_class_new", "?")
            flag = " <<<" if c_old != c_new else ""
            lines.append(f"  {oe}        {c_old:<12} {c_new:<12}{flag}")
        lines.append("")
        cc = results.get("changed_count")
        lines.append(f"  Classifications changed: {fmt(cc) if cc else '0'}")
        lines.append("")
        n = sum(1 for k in results if not k.startswith("_"))
        lines.append(f"  Total outputs: {n}")
        lines.append("=" * 70)
        return lines

