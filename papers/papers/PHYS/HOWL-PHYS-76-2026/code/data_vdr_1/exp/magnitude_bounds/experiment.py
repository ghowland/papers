"""
magnitude_bounds — Using kappa_max from EEP constraints, compute
the predicted splitting magnitude for key pairs at specific
gravitational potentials.
"""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from vdr import VDR
from lib.experiment import Experiment
from lib.report import fmt, miss_pct, summary_counts, summary_line


class MagnitudeBoundsExperiment(Experiment):

    def run(self, ctx):
        r = {}

        kappa_max = ctx["kappa_max"]
        r["kappa_max"] = kappa_max

        db_sr = ctx["delta_beta_sr"]
        db_cs = ctx["delta_beta_cs"]
        db_th = ctx["delta_beta_th229"]

        # Key pair differences
        diff_sr_cs = db_sr - db_cs
        if diff_sr_cs < VDR(0):
            diff_sr_cs = VDR(0) - diff_sr_cs
        diff_th_sr = db_th - db_sr
        if diff_th_sr < VDR(0):
            diff_th_sr = VDR(0) - diff_th_sr
        diff_th_cs = db_th - db_cs
        if diff_th_cs < VDR(0):
            diff_th_cs = VDR(0) - diff_th_cs

        r["diff_sr_cs"] = diff_sr_cs
        r["diff_th_sr"] = diff_th_sr
        r["diff_th_cs"] = diff_th_cs

        # Gravitational potentials
        dphi_skytree = ctx["skytree_delta_phi_c2"]  # 5e-14
        dphi_gpa = ctx["gpa_delta_phi_c2"]  # 4.3e-11

        # Predicted epsilon at kappa_max for each pair and scenario
        pairs = [
            ("sr_vs_cs", diff_sr_cs),
            ("th_vs_sr", diff_th_sr),
            ("th_vs_cs", diff_th_cs),
        ]
        scenarios = [
            ("skytree", dphi_skytree),
            ("gpa", dphi_gpa),
        ]

        for pname, diff in pairs:
            for sname, dphi in scenarios:
                eps = kappa_max * diff * dphi
                key = "epsilon_%s_%s" % (pname, sname)
                r[key] = eps

        # Compare to current optical precision (1e-18)
        optical_precision = VDR(1, 1000000000000000000)

        for pname, diff in pairs:
            for sname, dphi in scenarios:
                eps = r["epsilon_%s_%s" % (pname, sname)]
                if eps > VDR(0):
                    ratio = eps / optical_precision
                    r["ratio_%s_%s" % (pname, sname)] = ratio
                else:
                    r["ratio_%s_%s" % (pname, sname)] = VDR(0)

        r["bounds_computed"] = "PASS"

        return r

    def report(self, results):
        lines = []
        statuses = []

        lines.append("=" * 70)
        lines.append("  MAGNITUDE BOUNDS — Predicted Splitting at Kappa_max")
        lines.append("=" * 70)
        lines.append("")

        lines.append("  kappa_max = %s" % fmt(results["kappa_max"], 8))
        lines.append("")

        lines.append("  Pairwise |delta_beta| differences:")
        lines.append("    Sr vs Cs   = %s" % fmt(results["diff_sr_cs"], 6))
        lines.append("    Th vs Sr   = %s" % fmt(results["diff_th_sr"], 6))
        lines.append("    Th vs Cs   = %s" % fmt(results["diff_th_cs"], 6))
        lines.append("")

        lines.append("  Predicted epsilon (fractional frequency shift):")
        lines.append("  %-15s  %-15s  %-15s" % ("Pair", "Skytree(450m)", "GPA(10000km)"))
        lines.append("  " + "-" * 50)
        for pname in ["sr_vs_cs", "th_vs_sr", "th_vs_cs"]:
            e_sky = fmt(results.get("epsilon_%s_skytree" % pname, VDR(0)), 25)
            e_gpa = fmt(results.get("epsilon_%s_gpa" % pname, VDR(0)), 25)
            lines.append("  %-15s  %-15s  %-15s" % (pname, e_sky, e_gpa))

        lines.append("")
        lines.append("  Ratio to optical clock precision (1e-18):")
        for pname in ["sr_vs_cs", "th_vs_sr", "th_vs_cs"]:
            for sname in ["skytree", "gpa"]:
                key = "ratio_%s_%s" % (pname, sname)
                if key in results:
                    lines.append("    %s @ %s: %s x precision" % (pname, sname, fmt(results[key], 4)))

        lines.append("")
        statuses.append(results["bounds_computed"])
        lines.append("  Bounds computed?  %s" % results["bounds_computed"])

        lines.append("")
        counts = summary_counts(statuses)
        lines.append(summary_line(counts))
        lines.append("=" * 70)
        return lines