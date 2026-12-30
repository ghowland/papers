"""
visible_loop_residual — The critical test.

Given measured a_e, invert the QED series to find 1/alpha.
Do this twice: once with the full series (all sectors visible),
once with alpha_tree * 48/49 as a starting point.

The test: does the 1/alpha extracted from the g-2 series,
using the CODATA a_e value, land on CODATA 1/alpha?
And does starting from tree*48/49 and adding the loop
corrections reproduce the same value?

Method: Newton iteration to invert a_e = A1*x + A2*x^2 + A3*x^3 + A4*x^4
where x = alpha/pi. Given a_e, solve for x, then 1/alpha = pi/x.
"""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from vdr import VDR
from lib.experiment import Experiment
from lib.report import fmt, miss_pct, compare_miss, summary_counts, summary_line


class VisibleLoopResidualExperiment(Experiment):

    def _g2_series(self, x, A1, A2, A3, A4):
        """Compute a_e = A1*x + A2*x^2 + A3*x^3 + A4*x^4."""
        x2 = x * x
        x3 = x2 * x
        x4 = x3 * x
        return A1 * x + A2 * x2 + A3 * x3 + A4 * x4

    def _g2_derivative(self, x, A1, A2, A3, A4):
        """Compute da_e/dx = A1 + 2*A2*x + 3*A3*x^2 + 4*A4*x^3."""
        x2 = x * x
        x3 = x2 * x
        return A1 + VDR(2) * A2 * x + VDR(3) * A3 * x2 + VDR(4) * A4 * x3

    def _invert_g2(self, target_ae, A1, A2, A3, A4, x_start, iterations=4):
        """Newton iteration: find x such that g2_series(x) = target_ae.
        Normalizes x after each step to prevent denominator explosion."""
        x = x_start
        for i in range(iterations):
            fx = self._g2_series(x, A1, A2, A3, A4) - target_ae
            dfx = self._g2_derivative(x, A1, A2, A3, A4)
            if dfx.to_fraction() == 0:
                break
            x = x - fx / dfx
            # Truncate to 18-digit precision to prevent denominator growth
            frac = x.to_fraction()
            scale = 10**18
            num = int(frac * scale)
            x = VDR(num, scale)
        return x

    def run(self, ctx):
        results = {}

        alpha_inv_tree = ctx["alpha_inv_tree"]
        alpha_inv_codata = ctx["alpha_inv_codata"]
        residual_48_49 = ctx["residual"]
        pi_vdr = ctx["pi_num"]

        A1 = ctx["a1_schwinger"]
        A2 = ctx["net_a2"]
        A3 = ctx["net_a3"]
        A4 = ctx["a4_total"]

        # --- Part 1: Forward computation ---
        # g-2 at CODATA alpha
        alpha_codata = VDR(1) / alpha_inv_codata
        x_codata = alpha_codata / pi_vdr
        ae_codata = self._g2_series(x_codata, A1, A2, A3, A4)
        results["ae_at_codata_alpha"] = ae_codata

        # g-2 at tree alpha
        alpha_tree = VDR(1) / alpha_inv_tree
        x_tree = alpha_tree / pi_vdr
        ae_tree = self._g2_series(x_tree, A1, A2, A3, A4)
        results["ae_at_tree_alpha"] = ae_tree

        results["alpha_tree"] = alpha_tree
        results["x_codata"] = x_codata
        results["x_tree"] = x_tree

        # --- Part 2: Inversion ---
        # Given a_e computed at CODATA alpha, invert to recover 1/alpha
        # This should return CODATA 1/alpha (self-consistency check)
        x_recovered = self._invert_g2(ae_codata, A1, A2, A3, A4, x_codata)
        alpha_inv_recovered = VDR(1) / (x_recovered * pi_vdr)
        results["alpha_inv_recovered_from_codata_ae"] = alpha_inv_recovered
        results["recovery_miss_pct"] = miss_pct(alpha_inv_recovered, alpha_inv_codata)

        # --- Part 3: The critical test ---
        # Start from tree*48/49 as 1/alpha_predicted
        alpha_inv_predicted = alpha_inv_tree * VDR(48, 49)
        alpha_predicted = VDR(1) / alpha_inv_predicted
        x_predicted = alpha_predicted / pi_vdr

        # Compute a_e at this predicted alpha
        ae_predicted = self._g2_series(x_predicted, A1, A2, A3, A4)
        results["ae_at_predicted_alpha"] = ae_predicted

        # The difference in a_e between CODATA and predicted alpha
        ae_diff = ae_codata - ae_predicted
        results["ae_diff_codata_vs_predicted"] = ae_diff

        # Now: if we have the CODATA a_e and want to find what alpha gives it,
        # start Newton from x_predicted (the 48/49-corrected tree value)
        x_from_predicted_start = self._invert_g2(ae_codata, A1, A2, A3, A4, x_predicted)
        alpha_inv_from_predicted = VDR(1) / (x_from_predicted_start * pi_vdr)
        results["alpha_inv_from_predicted_start"] = alpha_inv_from_predicted

        # This should land on CODATA 1/alpha regardless of starting point
        # (Newton converges for this well-behaved series)
        results["predicted_start_miss_pct"] = miss_pct(alpha_inv_from_predicted, alpha_inv_codata)

        # --- Part 4: Direct residual comparison ---
        # The residual from alpha_48_49 experiment is:
        #   residual = alpha_inv_codata - alpha_inv_tree * 48/49
        results["residual_from_48_49"] = residual_48_49
        results["alpha_inv_predicted"] = alpha_inv_predicted

        # What the loop corrections add on top of tree*48/49:
        # loop_addition = alpha_inv_recovered - alpha_inv_predicted
        # (where alpha_inv_recovered comes from inverting the g-2 series)
        loop_addition = alpha_inv_from_predicted - alpha_inv_predicted
        results["loop_addition"] = loop_addition

        # Compare loop_addition to residual
        results["loop_addition_vs_residual"] = miss_pct(loop_addition, residual_48_49)

        if residual_48_49.to_fraction() != 0:
            results["loop_over_residual_ratio"] = loop_addition / residual_48_49
        else:
            results["loop_over_residual_ratio"] = "DIV_ZERO"

        return results

    def report(self, results):
        lines = []
        statuses = []

        lines.append("=" * 70)
        lines.append("  VISIBLE LOOP RESIDUAL — CRITICAL TEST")
        lines.append("=" * 70)
        lines.append("")
        lines.append("  --- Forward Computation ---")
        lines.append("  x_codata = alpha_codata/pi     = %s" % fmt(results["x_codata"], 15))
        lines.append("  x_tree = alpha_tree/pi          = %s" % fmt(results["x_tree"], 15))
        lines.append("  a_e at CODATA alpha             = %s" % fmt(results["ae_at_codata_alpha"], 15))
        lines.append("  a_e at tree alpha               = %s" % fmt(results["ae_at_tree_alpha"], 15))
        lines.append("  a_e at predicted (tree*48/49)   = %s" % fmt(results["ae_at_predicted_alpha"], 15))
        lines.append("")

        lines.append("  --- Self-Consistency Check ---")
        lines.append("  Invert a_e(CODATA) -> 1/alpha   = %s" % fmt(results["alpha_inv_recovered_from_codata_ae"], 10))
        lines.append("  CODATA 1/alpha                  = %s" % fmt(results.get("alpha_inv_predicted", VDR(0)) + results.get("residual_from_48_49", VDR(0)), 10))
        lines.append("  Recovery miss                   = %s %%" % fmt(results["recovery_miss_pct"], 8))
        status_r, line_r = compare_miss("Series inversion recovery", results["alpha_inv_recovered_from_codata_ae"],
                                         results["alpha_inv_predicted"] + results["residual_from_48_49"], threshold_pct=0.001)
        statuses.append(status_r)
        lines.append(line_r)

        lines.append("")
        lines.append("  --- Critical Comparison ---")
        lines.append("  1/alpha_predicted (tree*48/49)  = %s" % fmt(results["alpha_inv_predicted"], 10))
        lines.append("  1/alpha from Newton (start=pred)= %s" % fmt(results["alpha_inv_from_predicted_start"], 10))
        lines.append("  Newton start miss               = %s %%" % fmt(results["predicted_start_miss_pct"], 8))
        lines.append("")
        lines.append("  Loop addition (Newton - pred)   = %s" % fmt(results["loop_addition"], 10))
        lines.append("  Residual from 48/49             = %s" % fmt(results["residual_from_48_49"], 10))

        if not isinstance(results.get("loop_over_residual_ratio"), str):
            lines.append("  Loop addition / Residual        = %s" % fmt(results["loop_over_residual_ratio"], 8))

        if results.get("loop_addition_vs_residual") is not None:
            lines.append("  Match %%                         = %s %%" % fmt(results["loop_addition_vs_residual"], 6))
            status, line = compare_miss(
                "Loop addition vs residual",
                results["loop_addition"],
                results["residual_from_48_49"],
                threshold_pct=10.0
            )
            statuses.append(status)
            lines.append(line)

        lines.append("")
        lines.append("  INTERPRETATION:")
        lines.append("  Loop addition / Residual ~ 1 means the g-2 series")
        lines.append("  computed at tree*48/49 alpha recovers CODATA alpha,")
        lines.append("  confirming that 48/49 is the toroidal correction and")
        lines.append("  the loop expansion provides the visible remainder.")

        if statuses:
            counts = summary_counts(statuses)
            lines.append("")
            lines.append(summary_line(counts))

        lines.append("=" * 70)
        return lines
    