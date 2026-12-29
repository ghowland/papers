"""
koide_from_octahedron — Test whether K=2/3, a^2=2, theta=2/9 are all
determined by D=3, and whether the resulting mass ratios match CODATA.
"""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from vdr import VDR
from lib.experiment import Experiment
from lib.report import fmt, miss_pct, summary_counts, summary_line
from vdr.math.transcendental import sqrt_newton, sin_series, cos_series
from fractions import Fraction
import math


def _frac_isqrt(frac, prec=10**24):
    """Integer-sqrt based exact-rational square root to ~24 digits."""
    # sqrt(a/b) = sqrt(a*b*prec^2) / (b*prec)
    a = frac.numerator
    b = frac.denominator
    num_scaled = a * b * prec * prec
    s = math.isqrt(num_scaled)
    return Fraction(s, b * prec)


class KoideFromOctahedronExperiment(Experiment):

    def run(self, ctx):
        r = {}
        D = ctx["dimension"]
        pi = ctx["pi_num"]
        beta = ctx["beta"]
        V = ctx["vertex_count"]
        me_raw = ctx["mass_electron_mev"]
        mmu_raw = ctx["mass_muon_mev"]
        mtau_raw = ctx["mass_tau_mev"]

        # --- Parts A, B, C: use Python Fraction for speed ---
        me_f = me_raw.to_fraction()
        mmu_f = mmu_raw.to_fraction()
        mtau_f = mtau_raw.to_fraction()

        sum_m_f = me_f + mmu_f + mtau_f

        sqrt_me_f = _frac_isqrt(me_f)
        sqrt_mmu_f = _frac_isqrt(mmu_f)
        sqrt_mtau_f = _frac_isqrt(mtau_f)

        sum_sqrt_f = sqrt_me_f + sqrt_mmu_f + sqrt_mtau_f
        sum_sqrt_sq_f = sum_sqrt_f * sum_sqrt_f

        K_meas_f = sum_m_f / sum_sqrt_sq_f

        r["sum_m"] = VDR.from_fraction(sum_m_f)
        r["sqrt_me"] = VDR.from_fraction(sqrt_me_f)
        r["sqrt_mmu"] = VDR.from_fraction(sqrt_mmu_f)
        r["sqrt_mtau"] = VDR.from_fraction(sqrt_mtau_f)
        r["sum_sqrt"] = VDR.from_fraction(sum_sqrt_f)
        r["sum_sqrt_sq"] = VDR.from_fraction(sum_sqrt_sq_f)

        K_meas = VDR.from_fraction(K_meas_f)
        r["K_measured"] = K_meas

        # Part A check
        K_target = ctx["koide_target"]
        K_target_f = K_target.to_fraction()
        K_miss_ppm_f = (K_meas_f - K_target_f) / K_target_f * 1000000
        r["K_miss_ppm"] = VDR.from_fraction(Fraction(K_miss_ppm_f).limit_denominator(10**15))
        r["K_within_100ppm"] = "PASS" if abs(K_miss_ppm_f) < 100 else "FAIL"

        # Part B: a^2
        a_sq_meas_f = 3 * K_meas_f
        r["a_sq_measured"] = VDR.from_fraction(a_sq_meas_f)
        a_sq_target = ctx["amplitude_target"]
        a_sq_target_f = a_sq_target.to_fraction()
        a_sq_miss_ppm_f = (a_sq_meas_f - a_sq_target_f) / a_sq_target_f * 1000000
        r["a_sq_miss_ppm"] = VDR.from_fraction(Fraction(a_sq_miss_ppm_f).limit_denominator(10**15))
        r["a_sq_within_100ppm"] = "PASS" if abs(a_sq_miss_ppm_f) < 100 else "FAIL"

        # Part C: extract theta
        # a = sum_sqrt / 3, y_tau = sqrt_mtau / a, cos_theta = (y_tau - 1) / sqrt2
        a_scale_f = sum_sqrt_f / 3
        y_tau_f = sqrt_mtau_f / a_scale_f
        sqrt2_f = _frac_isqrt(Fraction(2))
        cos_theta_f = (y_tau_f - 1) / sqrt2_f

        r["y_tau"] = VDR.from_fraction(Fraction(y_tau_f).limit_denominator(10**18))
        r["cos_theta_extracted"] = VDR.from_fraction(Fraction(cos_theta_f).limit_denominator(10**18))

        # arccos via math.acos on float (sufficient precision for 1% check)
        theta_float = math.acos(float(cos_theta_f))
        theta_extracted_f = Fraction(theta_float).limit_denominator(10**15)
        r["theta_extracted"] = VDR.from_fraction(theta_extracted_f)

        theta_target = ctx["theta_target"]  # 2/9
        theta_target_f = theta_target.to_fraction()
        theta_miss_pct_f = (theta_extracted_f - theta_target_f) / theta_target_f * 100
        r["theta_miss_pct"] = VDR.from_fraction(Fraction(theta_miss_pct_f).limit_denominator(10**15))
        r["theta_within_1pct"] = "PASS" if abs(float(theta_miss_pct_f)) < 1.0 else "FAIL"

        # --- Parts D-G: pure VDR (small integers, no explosion) ---

        # Part D: D=3 derivation of parameters
        K_from_D = (D - VDR(1)) / D
        r["K_from_D"] = K_from_D
        r["K_from_D_eq_2_3"] = "PASS" if K_from_D == K_target else "FAIL"

        a_sq_from_D = D - VDR(1)
        r["a_sq_from_D"] = a_sq_from_D
        r["a_sq_from_D_eq_2"] = "PASS" if a_sq_from_D == a_sq_target else "FAIL"

        theta_from_D = (D - VDR(1)) / (D * D)
        r["theta_from_D"] = theta_from_D
        r["theta_from_D_eq_2_9"] = "PASS" if theta_from_D == theta_target else "FAIL"

        theta_from_K_D = K_from_D / D
        r["theta_from_K_D"] = theta_from_K_D
        r["theta_KD_eq_2_9"] = "PASS" if theta_from_K_D == theta_target else "FAIL"

        # Part E: reconstruct mass ratios
        sqrt2 = sqrt_newton(VDR(2), depth=6)
        two_pi_3 = VDR(2) * pi / VDR(3)
        four_pi_3 = VDR(4) * pi / VDR(3)

        cos0 = cos_series(theta_target, depth=16)
        cos1 = cos_series(theta_target + two_pi_3, depth=16)
        cos2 = cos_series(theta_target + four_pi_3, depth=16)

        f0 = VDR(1) + sqrt2 * cos0
        f1 = VDR(1) + sqrt2 * cos1
        f2 = VDR(1) + sqrt2 * cos2

        m_tau_unnorm = f0 * f0   # i=0, largest
        m_mu_unnorm = f2 * f2    # i=2, middle
        m_e_unnorm = f1 * f1     # i=1, smallest

        r["m_tau_unnorm"] = m_tau_unnorm
        r["m_mu_unnorm"] = m_mu_unnorm
        r["m_e_unnorm"] = m_e_unnorm

        # Ratios (all relative to electron = smallest)
        ratio_mu_e_predicted = m_mu_unnorm / m_e_unnorm
        ratio_tau_e_predicted = m_tau_unnorm / m_e_unnorm

        # Use raw masses for CODATA ratios (scale cancels)
        ratio_mu_e_codata = mmu_raw / me_raw
        ratio_tau_e_codata = mtau_raw / me_raw

        r["ratio_mu_e_predicted"] = ratio_mu_e_predicted
        r["ratio_mu_e_codata"] = ratio_mu_e_codata
        miss_mu_e = miss_pct(ratio_mu_e_predicted, ratio_mu_e_codata)
        r["ratio_mu_e_miss_pct"] = miss_mu_e

        r["ratio_tau_e_predicted"] = ratio_tau_e_predicted
        r["ratio_tau_e_codata"] = ratio_tau_e_codata
        miss_tau_e = miss_pct(ratio_tau_e_predicted, ratio_tau_e_codata)
        r["ratio_tau_e_miss_pct"] = miss_tau_e

        r["mu_e_within_1pct"] = "PASS" if miss_mu_e is not None and abs(miss_mu_e.to_fraction()) < 1.0 else "FAIL"
        r["tau_e_within_1pct"] = "PASS" if miss_tau_e is not None and abs(miss_tau_e.to_fraction()) < 1.0 else "FAIL"

        # Part F: octahedral connections
        v_minus_2_over_v = (V - VDR(2)) / V
        r["V_minus_2_over_V"] = v_minus_2_over_v
        r["V2V_eq_K"] = "PASS" if v_minus_2_over_v == K_target else "FAIL"

        d_minus_1_over_d = (D - VDR(1)) / D
        r["D1D_eq_K"] = "PASS" if d_minus_1_over_d == K_target else "FAIL"

        # Part G: semiconductor cross-check
        ea_b = ctx["ea_si_b"]
        ea_al = ctx["ea_si_al"]
        ea_ga = ctx["ea_si_ga"]

        sum_ea = ea_b + ea_al + ea_ga
        sqrt_ea_b = sqrt_newton(ea_b, depth=6)
        sqrt_ea_al = sqrt_newton(ea_al, depth=6)
        sqrt_ea_ga = sqrt_newton(ea_ga, depth=6)
        sum_sqrt_ea = sqrt_ea_b + sqrt_ea_al + sqrt_ea_ga
        K_acceptor = sum_ea / (sum_sqrt_ea * sum_sqrt_ea)
        r["K_acceptor"] = K_acceptor

        K_acc_miss = miss_pct(K_acceptor, K_target)
        r["K_acceptor_miss_pct"] = K_acc_miss
        r["K_acceptor_not_2_3"] = "PASS" if K_acc_miss is not None and abs(K_acc_miss.to_fraction()) > 10 else "FAIL"

        return r

    def report(self, results):
        lines = []
        statuses = []

        lines.append("=" * 70)
        lines.append("  KOIDE FROM OCTAHEDRON — K, a^2, theta from D=3")
        lines.append("=" * 70)
        lines.append("")

        lines.append("  Part A: K = 2/3 from CODATA lepton masses")
        lines.append("    K measured        = %s" % fmt(results["K_measured"], 8))
        lines.append("    Miss from 2/3     = %s ppm" % fmt(results["K_miss_ppm"], 2))
        statuses.append(results["K_within_100ppm"])
        lines.append("    Within 100 ppm?    %s" % results["K_within_100ppm"])

        lines.append("")
        lines.append("  Part B: a^2 = 2 from CODATA lepton masses")
        lines.append("    a^2 measured      = %s" % fmt(results["a_sq_measured"], 8))
        lines.append("    Miss from 2       = %s ppm" % fmt(results["a_sq_miss_ppm"], 2))
        statuses.append(results["a_sq_within_100ppm"])
        lines.append("    Within 100 ppm?    %s" % results["a_sq_within_100ppm"])

        lines.append("")
        lines.append("  Part C: theta extracted from CODATA")
        lines.append("    cos(theta)        = %s" % fmt(results["cos_theta_extracted"], 8))
        lines.append("    theta extracted   = %s" % fmt(results["theta_extracted"], 8))
        lines.append("    theta target 2/9  = %s" % fmt(VDR(2, 9), 8))
        lines.append("    Miss from 2/9     = %s %%" % fmt(results["theta_miss_pct"], 4))
        statuses.append(results["theta_within_1pct"])
        lines.append("    Within 1%%?         %s  *** KEY TEST ***" % results["theta_within_1pct"])

        lines.append("")
        lines.append("  Part D: D=3 derivation")
        lines.append("    K = (D-1)/D       = %s" % fmt(results["K_from_D"], 8))
        statuses.append(results["K_from_D_eq_2_3"])
        lines.append("    == 2/3?            %s" % results["K_from_D_eq_2_3"])

        lines.append("    a^2 = D-1         = %s" % fmt(results["a_sq_from_D"], 0))
        statuses.append(results["a_sq_from_D_eq_2"])
        lines.append("    == 2?              %s" % results["a_sq_from_D_eq_2"])

        lines.append("    theta = (D-1)/D^2 = %s" % fmt(results["theta_from_D"], 8))
        statuses.append(results["theta_from_D_eq_2_9"])
        lines.append("    == 2/9?            %s" % results["theta_from_D_eq_2_9"])

        lines.append("    theta = K/D       = %s" % fmt(results["theta_from_K_D"], 8))
        statuses.append(results["theta_KD_eq_2_9"])
        lines.append("    == 2/9?            %s" % results["theta_KD_eq_2_9"])

        lines.append("")
        lines.append("  Part E: mass ratios from K=2/3, a^2=2, theta=2/9")
        lines.append("    m_mu/m_e predicted = %s" % fmt(results["ratio_mu_e_predicted"], 4))
        lines.append("    m_mu/m_e CODATA    = %s" % fmt(results["ratio_mu_e_codata"], 4))
        lines.append("    Miss               = %s %%" % fmt(results["ratio_mu_e_miss_pct"], 4))
        statuses.append(results["mu_e_within_1pct"])
        lines.append("    Within 1%%?          %s" % results["mu_e_within_1pct"])

        lines.append("    m_tau/m_e predicted = %s" % fmt(results["ratio_tau_e_predicted"], 4))
        lines.append("    m_tau/m_e CODATA    = %s" % fmt(results["ratio_tau_e_codata"], 4))
        lines.append("    Miss               = %s %%" % fmt(results["ratio_tau_e_miss_pct"], 4))
        statuses.append(results["tau_e_within_1pct"])
        lines.append("    Within 1%%?          %s" % results["tau_e_within_1pct"])

        lines.append("")
        lines.append("  Part F: octahedral connections")
        lines.append("    (V-2)/V = 4/6     = %s" % fmt(results["V_minus_2_over_V"], 8))
        statuses.append(results["V2V_eq_K"])
        lines.append("    == K = 2/3?        %s" % results["V2V_eq_K"])
        statuses.append(results["D1D_eq_K"])
        lines.append("    (D-1)/D = 2/3?     %s" % results["D1D_eq_K"])

        lines.append("")
        lines.append("  Part G: semiconductor cross-check")
        lines.append("    K(B,Al,Ga)        = %s" % fmt(results["K_acceptor"], 6))
        lines.append("    Miss from 2/3     = %s %%" % fmt(results["K_acceptor_miss_pct"], 2))
        statuses.append(results["K_acceptor_not_2_3"])
        lines.append("    NOT 2/3 (>10%%)?    %s" % results["K_acceptor_not_2_3"])

        lines.append("")
        counts = summary_counts(statuses)
        lines.append(summary_line(counts))
        lines.append("=" * 70)
        return lines
    