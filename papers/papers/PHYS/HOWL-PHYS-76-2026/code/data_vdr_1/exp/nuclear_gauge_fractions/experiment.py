"""
nuclear_gauge_fractions — Compute gauge-sector weights for caesium
hyperfine and thorium-229 nuclear isomer transitions.

Cs hyperfine: the transition depends on the nuclear magnetic moment.
The proton anomalous magnetic moment is ~64% of total (from QCD).
The hyperfine coupling scales as alpha^4, which is purely U(1).
The gauge decomposition weights the alpha^4 factor (U(1)) against
the nuclear moment's QCD content (SU(3)).

Th-229: the 8.3 eV isomer transition. The energy split comes from
nuclear shape change. Estimated 90% strong (nucleon rearrangement),
10% Coulomb (proton redistribution).
"""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from vdr import VDR
from lib.experiment import Experiment
from lib.report import fmt, miss_pct, summary_counts, summary_line


class NuclearGaugeFractionsExperiment(Experiment):

    def run(self, ctx):
        r = {}

        b1 = ctx["b1_u1"]
        b2 = ctx["b2_su2"]
        b3 = ctx["b3_su3"]

        # --- Caesium hyperfine ---
        # The hyperfine splitting A_hf ~ alpha^4 * m_e^3 * mu_I / m_p
        # alpha^4 is purely U(1) electromagnetic
        # mu_I (nuclear magnetic moment) is mixed:
        #   - Dirac moment (1 n.m.) is U(1)
        #   - Anomalous moment (~1.79 n.m.) is QCD (SU(3))
        #   - Weak corrections to quark spin are SU(2), ~0.1% level
        #
        # The transition frequency depends on BOTH alpha^4 AND mu_I.
        # Relative sensitivity: d(ln f)/d(ln alpha) = 4 (from alpha^4)
        # Relative sensitivity: d(ln f)/d(ln mu_I) = 1 (linear in mu_I)
        # Total weight denominator = 4 + 1 = 5
        # U(1) weight from alpha^4: 4/5 of the EM part
        # Nuclear moment decomposition:
        #   mu_p = 2.793 n.m., Dirac = 1.000 n.m.
        #   anomalous fraction = (2.793 - 1.000) / 2.793 = 0.642
        #   Dirac fraction = 1.000 / 2.793 = 0.358

        mu_p = ctx["proton_mag_moment_nm"]
        mu_dirac = ctx["proton_dirac_moment_nm"]
        anomalous_frac = (mu_p - mu_dirac) / mu_p
        dirac_frac = mu_dirac / mu_p

        r["proton_anomalous_fraction"] = anomalous_frac
        r["proton_dirac_fraction"] = dirac_frac

        # alpha^4 contributes weight 4 (all U(1))
        # mu_I contributes weight 1, split as:
        #   dirac_frac -> U(1)
        #   anomalous_frac -> SU(3) (QCD binding)
        #   weak correction -> SU(2), ~0.001 level, set to 0
        alpha_weight = VDR(4)
        mu_weight = VDR(1)
        total_weight = alpha_weight + mu_weight  # = 5

        w1_cs = (alpha_weight + mu_weight * dirac_frac) / total_weight
        w2_cs = VDR(0)  # weak correction negligible
        w3_cs = (mu_weight * anomalous_frac) / total_weight

        r["w1_cs"] = w1_cs
        r["w2_cs"] = w2_cs
        r["w3_cs"] = w3_cs

        # Verify closure
        w_sum_cs = w1_cs + w2_cs + w3_cs
        r["w_sum_cs"] = w_sum_cs
        r["cs_closure"] = "PASS" if w_sum_cs == VDR(1) else "FAIL"

        delta_beta_cs = w1_cs * b1 + w2_cs * b2 + w3_cs * b3
        r["delta_beta_cs"] = delta_beta_cs

        # --- Thorium-229 nuclear isomer ---
        # Energy decomposition from nuclear models:
        #   ~90% strong (nucleon rearrangement)
        #   ~10% Coulomb (proton redistribution)
        #   SU(2) weak: negligible for nuclear shape change

        w1_th = ctx["th229_coulomb_fraction"]  # 1/10
        w2_th = VDR(0)
        w3_th = ctx["th229_strong_fraction"]  # 9/10

        r["w1_th229"] = w1_th
        r["w2_th229"] = w2_th
        r["w3_th229"] = w3_th

        w_sum_th = w1_th + w2_th + w3_th
        r["w_sum_th229"] = w_sum_th
        r["th229_closure"] = "PASS" if w_sum_th == VDR(1) else "FAIL"

        delta_beta_th = w1_th * b1 + w2_th * b2 + w3_th * b3
        r["delta_beta_th229"] = delta_beta_th

        # --- Key differences ---
        # Electronic clocks: delta_beta = b1 = 41/10 = 4.1
        # Cs: delta_beta is between b1 and b3, weighted
        # Th-229: delta_beta is dominated by b3 = -7

        r["delta_beta_spread"] = delta_beta_cs - delta_beta_th
        r["spread_nonzero"] = "PASS" if delta_beta_cs != delta_beta_th else "FAIL"

        return r

    def report(self, results):
        lines = []
        statuses = []

        lines.append("=" * 70)
        lines.append("  NUCLEAR GAUGE FRACTIONS — Cs Hyperfine and Th-229")
        lines.append("=" * 70)
        lines.append("")

        lines.append("  Proton magnetic moment decomposition:")
        lines.append("    Anomalous fraction = %s" % fmt(results["proton_anomalous_fraction"], 4))
        lines.append("    Dirac fraction     = %s" % fmt(results["proton_dirac_fraction"], 4))
        lines.append("")

        lines.append("  Caesium hyperfine (alpha^4 * mu_I):")
        lines.append("    w1(U1)  = %s" % fmt(results["w1_cs"], 6))
        lines.append("    w2(SU2) = %s" % fmt(results["w2_cs"], 6))
        lines.append("    w3(SU3) = %s" % fmt(results["w3_cs"], 6))
        statuses.append(results["cs_closure"])
        lines.append("    Closure = %s" % results["cs_closure"])
        lines.append("    delta_beta(Cs) = %s" % fmt(results["delta_beta_cs"], 6))
        lines.append("")

        lines.append("  Thorium-229 nuclear isomer:")
        lines.append("    w1(U1)  = %s" % fmt(results["w1_th229"], 6))
        lines.append("    w2(SU2) = %s" % fmt(results["w2_th229"], 6))
        lines.append("    w3(SU3) = %s" % fmt(results["w3_th229"], 6))
        statuses.append(results["th229_closure"])
        lines.append("    Closure = %s" % results["th229_closure"])
        lines.append("    delta_beta(Th-229) = %s" % fmt(results["delta_beta_th229"], 6))
        lines.append("")

        lines.append("  Spread (Cs - Th229) = %s" % fmt(results["delta_beta_spread"], 6))
        statuses.append(results["spread_nonzero"])
        lines.append("  Spread nonzero?  %s" % results["spread_nonzero"])

        lines.append("")
        counts = summary_counts(statuses)
        lines.append(summary_line(counts))
        lines.append("=" * 70)
        return lines