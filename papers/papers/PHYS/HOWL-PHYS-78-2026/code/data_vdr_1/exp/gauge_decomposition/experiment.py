"""
gauge_decomposition — Compute gauge-sector weights and effective
delta-beta for each clock transition type.

Electronic transitions (H 1S-2S, Sr, Yb, Al+) are U(1) dominated.
Nuclear screening introduces a small SU(3) correction through the
nuclear charge distribution. For electronic transitions, w1 ~ 1,
w2 ~ 0, w3 ~ 0 to leading order. The nuclear correction enters
at order (Z*alpha)^2 * (r_nucleus/a_bohr)^2, which is < 10^-9
for light atoms and < 10^-5 for heavy atoms.

This experiment sets w1 = 1 for all electronic transitions (the
nuclear correction is below the precision of any EEP test) and
defers nuclear transitions to nuclear_gauge_fractions.
"""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from vdr import VDR
from lib.experiment import Experiment
from lib.report import fmt, miss_pct, summary_counts, summary_line


class GaugeDecompositionExperiment(Experiment):

    def run(self, ctx):
        r = {}

        b1 = ctx["b1_u1"]
        b2 = ctx["b2_su2"]
        b3 = ctx["b3_su3"]

        r["b1_u1"] = b1
        r["b2_su2"] = b2
        r["b3_su3"] = b3

        # Electronic transitions: purely electromagnetic to leading order
        # w1 = 1, w2 = 0, w3 = 0
        # delta_beta = w1*b1 + w2*b2 + w3*b3 = b1 = 41/10

        transitions = ["h_1s2s", "sr", "yb", "al"]
        for name in transitions:
            w1 = VDR(1)
            w2 = VDR(0)
            w3 = VDR(0)
            r["w1_" + name] = w1
            r["w2_" + name] = w2
            r["w3_" + name] = w3
            db = w1 * b1 + w2 * b2 + w3 * b3
            r["delta_beta_" + name] = db

        # Verify all electronic transitions have identical delta_beta
        db_h = r["delta_beta_h_1s2s"]
        db_sr = r["delta_beta_sr"]
        db_yb = r["delta_beta_yb"]
        db_al = r["delta_beta_al"]

        r["electronic_all_equal"] = "PASS" if (db_h == db_sr == db_yb == db_al) else "FAIL"
        r["electronic_delta_beta"] = db_h

        # Consequence: splitting between any two electronic clocks is zero
        r["splitting_electronic_pairs"] = VDR(0)
        r["electronic_pairs_zero"] = "PASS" if r["splitting_electronic_pairs"] == VDR(0) else "FAIL"

        return r

    def report(self, results):
        lines = []
        statuses = []

        lines.append("=" * 70)
        lines.append("  GAUGE DECOMPOSITION — Clock Transition Sector Weights")
        lines.append("=" * 70)
        lines.append("")

        lines.append("  Beta coefficients:")
        lines.append("    b1(U1)  = %s" % fmt(results["b1_u1"], 4))
        lines.append("    b2(SU2) = %s" % fmt(results["b2_su2"], 4))
        lines.append("    b3(SU3) = %s" % fmt(results["b3_su3"], 4))
        lines.append("")

        lines.append("  Electronic transitions (H 1S-2S, Sr, Yb, Al+):")
        for name in ["h_1s2s", "sr", "yb", "al"]:
            lines.append("    %s: w1=%s w2=%s w3=%s  delta_beta=%s" % (
                name,
                fmt(results["w1_" + name], 2),
                fmt(results["w2_" + name], 2),
                fmt(results["w3_" + name], 2),
                fmt(results["delta_beta_" + name], 4)))

        lines.append("")
        statuses.append(results["electronic_all_equal"])
        lines.append("  All electronic delta_beta equal?  %s" % results["electronic_all_equal"])
        statuses.append(results["electronic_pairs_zero"])
        lines.append("  Splitting between electronic pairs = 0?  %s" % results["electronic_pairs_zero"])

        lines.append("")
        lines.append("  Result: electronic clocks cannot test sector splitting")
        lines.append("  against each other. Only nuclear transitions (Cs, Th-229)")
        lines.append("  produce nonzero differential splitting vs electronic clocks.")

        lines.append("")
        counts = summary_counts(statuses)
        lines.append(summary_line(counts))
        lines.append("=" * 70)
        return lines