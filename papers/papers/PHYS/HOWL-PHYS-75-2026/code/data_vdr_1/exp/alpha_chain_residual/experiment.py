"""
alpha_chain_residual — Characterise the 0.006% residual between
137.028 and CODATA 137.036. Test candidate expressions.
"""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from vdr import VDR
from lib.experiment import Experiment
from lib.report import fmt, miss_pct, summary_counts, summary_line


class AlphaChainResidualExperiment(Experiment):

    def run(self, ctx):
        r = {}
        pi = ctx["pi_num"]
        beta = ctx["beta"]
        sin2 = ctx["sin2_pi8_num"]
        ceiling = ctx["ceiling"]
        ceil_p1 = ctx["ceiling_plus_one"]
        tree = ctx["R1_tree"]
        corrected = ctx["R1_corrected"]
        codata = ctx["codata_alpha_inv"]
        a1 = ctx["a1_schwinger"]

        # Basic residual
        residual = codata - corrected
        r["residual"] = residual
        residual_pct = residual / codata * VDR(100)
        r["residual_pct"] = residual_pct

        # 1/49 as percentage vs measured K
        one_over_49_pct = VDR(100) / VDR(49)
        K_measured_pct = (tree - codata) / codata * VDR(100)
        gap_pct = K_measured_pct - one_over_49_pct
        r["one_over_49_pct"] = one_over_49_pct
        r["K_measured_pct"] = K_measured_pct
        r["K_vs_49_gap_pct"] = gap_pct

        # Exact K correction fraction
        K_exact = VDR(1) - codata / tree
        r["K_exact_fraction"] = K_exact

        one_over_49 = VDR(1) / VDR(49)
        r["one_over_49_fraction"] = one_over_49

        K_vs_49_miss = (K_exact - one_over_49) / one_over_49 * VDR(100)
        r["K_vs_49_miss_pct"] = K_vs_49_miss

        # Candidate 1: residual ~ A1 * (alpha_corrected / pi)
        alpha_corr = VDR(1) / corrected
        schwinger_shift = a1 * alpha_corr / pi
        r["cand1_schwinger_shift"] = schwinger_shift
        r["cand1_vs_residual_ratio"] = residual / (schwinger_shift * codata) if schwinger_shift > VDR(0) else VDR(0)

        # Candidate 2: residual ~ beta * sin^2(pi/8)
        cand2 = beta * sin2
        r["cand2_beta_sin2"] = cand2
        m2 = miss_pct(residual, cand2)
        r["cand2_miss_pct"] = m2

        # Candidate 3: residual ~ 1/(ceiling * ceiling_plus_one) = 1/42
        cand3 = VDR(1) / (ceiling * ceil_p1)
        r["cand3_one_over_42"] = cand3
        m3 = miss_pct(residual, cand3)
        r["cand3_miss_pct"] = m3

        # Candidate 4: residual / tree = how much of tree is the gap
        gap_fraction = residual / tree
        r["gap_fraction_of_tree"] = gap_fraction

        # Candidate 5: residual ~ beta^2 / ceiling
        cand5 = beta * beta / ceiling
        r["cand5_beta2_over_ceil"] = cand5
        m5 = miss_pct(residual, cand5)
        r["cand5_miss_pct"] = m5

        # Candidate 6: residual in units of 1/alpha
        r["residual_in_alpha_inv_units"] = residual

        # Summary: how precise is 48/49
        r["precision_48_49_pct"] = K_vs_49_miss

        return r

    def report(self, results):
        lines = []
        statuses = []

        lines.append("=" * 70)
        lines.append("  ALPHA CHAIN — Residual Analysis")
        lines.append("=" * 70)
        lines.append("")
        lines.append("  Corrected 1/alpha vs CODATA:")
        lines.append("    Residual (CODATA - corrected) = %s" % fmt(results["residual"], 6))
        lines.append("    Residual %%                    = %s %%" % fmt(results["residual_pct"], 4))
        lines.append("")
        lines.append("  1/49 vs measured K correction:")
        lines.append("    1/49 as %%                     = %s %%" % fmt(results["one_over_49_pct"], 4))
        lines.append("    Measured K %%                  = %s %%" % fmt(results["K_measured_pct"], 4))
        lines.append("    Gap                           = %s %%" % fmt(results["K_vs_49_gap_pct"], 4))
        lines.append("")
        lines.append("  Precision of 48/49:")
        lines.append("    K_exact fraction              = %s" % fmt(results["K_exact_fraction"], 8))
        lines.append("    1/49 fraction                 = %s" % fmt(results["one_over_49_fraction"], 8))
        lines.append("    Miss (K_exact vs 1/49)        = %s %%" % fmt(results["K_vs_49_miss_pct"], 4))

        # The 48/49 precision test
        kvm = results["K_vs_49_miss_pct"]
        s = "PASS" if kvm is not None and abs(kvm.to_fraction()) < 1.0 else "FAIL"
        statuses.append(s)
        lines.append("    48/49 within 1%% of exact K?   %s" % s)

        lines.append("")
        lines.append("  Candidate expressions for residual:")
        lines.append("    A1*(alpha/pi)                 = %s" % fmt(results["cand1_schwinger_shift"], 8))
        lines.append("    beta*sin^2(pi/8)              = %s" % fmt(results["cand2_beta_sin2"], 8))
        lines.append("    1/42                          = %s" % fmt(results["cand3_one_over_42"], 8))
        lines.append("    beta^2/ceiling                = %s" % fmt(results["cand5_beta2_over_ceil"], 8))
        lines.append("    Residual                      = %s" % fmt(results["residual"], 8))

        lines.append("")
        lines.append("  Residual status: OPEN (no candidate matches)")

        lines.append("")
        counts = summary_counts(statuses)
        lines.append(summary_line(counts))
        lines.append("=" * 70)
        return lines
    