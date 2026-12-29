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


class KoideFromOctahedronExperiment(Experiment):

    def run(self, ctx):
        import sys as _sys
        _sys.set_int_max_str_digits(1000000)
        r = {}
        D = ctx["dimension"]
        pi = ctx["pi_num"]
        beta = ctx["beta"]
        V = ctx["vertex_count"]
        me_raw = ctx["mass_electron_mev"]
        mmu_raw = ctx["mass_muon_mev"]
        mtau_raw = ctx["mass_tau_mev"]

        # Scale all masses to keV (multiply by 1000) for numerical stability
        # K is scale-invariant so the result is unaffected
        scale = VDR(1000000)  # work in eV
        me = me_raw * scale
        mmu = mmu_raw * scale
        mtau = mtau_raw * scale

        # Part A: K from CODATA masses
        sum_m = me + mmu + mtau
        r["sum_m"] = sum_m

        # Use Python float sqrt as initial guess, then refine with VDR Newton
        import math as _math
        def sqrt_vdr(val, depth=12):
            """sqrt via Newton with float-seeded initial guess for fast convergence."""
            fval = float(val.to_fraction())
            guess = VDR(int(_math.isqrt(int(fval * 10**12))), 1000000)
            x = guess
            for _ in range(depth):
                x = (x + val / x) / VDR(2)
            return x

        sqrt_me = sqrt_vdr(me)
        sqrt_mmu = sqrt_vdr(mmu)
        sqrt_mtau = sqrt_vdr(mtau)

        r["sqrt_me"] = sqrt_me
        r["sqrt_mmu"] = sqrt_mmu
        r["sqrt_mtau"] = sqrt_mtau

        sum_sqrt = sqrt_me + sqrt_mmu + sqrt_mtau
        r["sum_sqrt"] = sum_sqrt

        sum_sqrt_sq = sum_sqrt * sum_sqrt
        r["sum_sqrt_sq"] = sum_sqrt_sq

        K_meas = sum_m / sum_sqrt_sq
        r["K_measured"] = K_meas

        K_target = ctx["koide_target"]
        K_miss_ppm = (K_meas - K_target) / K_target * VDR(1000000)
        r["K_miss_ppm"] = K_miss_ppm
        r["K_within_100ppm"] = "PASS" if abs(K_miss_ppm.to_fraction()) < 100 else "FAIL"

        # Part B: a^2 from CODATA masses
        a_sq_meas = VDR(3) * K_meas
        r["a_sq_measured"] = a_sq_meas

        a_sq_target = ctx["amplitude_target"]
        a_sq_miss_ppm = (a_sq_meas - a_sq_target) / a_sq_target * VDR(1000000)
        r["a_sq_miss_ppm"] = a_sq_miss_ppm
        r["a_sq_within_100ppm"] = "PASS" if abs(a_sq_miss_ppm.to_fraction()) < 100 else "FAIL"

        # Part C: extract theta from CODATA masses
        # y_i = sqrt(m_i / sum_m * 3)
        # y_0 = (1/sqrt(3)) * (1 + sqrt(2) * cos(theta))
        # cos(theta) = (y_0 * sqrt(3) - 1) / sqrt(2)
        sqrt3 = sqrt_newton(VDR(3), depth=6)
        sqrt2 = sqrt_newton(VDR(2), depth=6)

        # Extract theta: a = sum_sqrt/3, then cos(theta) = (sqrt_mtau/a - 1)/sqrt2
        a_scale = sum_sqrt / VDR(3)
        y_tau = sqrt_mtau / a_scale
        r["y_tau"] = y_tau

        cos_theta = (y_tau - VDR(1)) / sqrt2
        r["cos_theta_extracted"] = cos_theta

        # theta = arccos(cos_theta) via series: arccos(x) = pi/2 - arcsin(x)
        # arcsin(x) = x + x^3/6 + 3x^5/40 + 15x^7/336 + ...
        # For small cos_theta ~ 0.975, theta ~ 0.22, cos(theta) ~ 0.975
        # arccos(x) = pi/2 - (x + x^3/6 + 3x^5/40 + 15x^7/336 + 105x^9/3456)
        x = cos_theta
        x3 = x * x * x
        x5 = x3 * x * x
        x7 = x5 * x * x
        x9 = x7 * x * x
        arcsin_x = x + x3 / VDR(6) + VDR(3) * x5 / VDR(40) + VDR(15) * x7 / VDR(336) + VDR(105) * x9 / VDR(3456)
        theta_extracted = pi / VDR(2) - arcsin_x
        r["theta_extracted"] = theta_extracted

        theta_target = ctx["theta_target"]  # 2/9
        theta_miss_pct = (theta_extracted - theta_target) / theta_target * VDR(100)
        r["theta_miss_pct"] = theta_miss_pct
        r["theta_within_1pct"] = "PASS" if abs(theta_miss_pct.to_fraction()) < 1.0 else "FAIL"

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
        # m_i = (1 + sqrt(2) * cos(theta + 2*pi*i/3))^2
        # Assignment: i=0 gives largest mass (tau), i=1 gives muon, i=2 gives electron
        # because cos(theta) is largest at i=0 for small theta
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

        ratio_mu_e_codata = mmu / me
        ratio_tau_e_codata = mtau / me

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
    