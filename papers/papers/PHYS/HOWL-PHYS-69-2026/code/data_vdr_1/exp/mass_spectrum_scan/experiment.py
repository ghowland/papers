"""
Mass spectrum scan: compound expressions from K₈₁/π, K₈₃/π, and surplus
ratios tested against lepton and quark mass ratios.

Tests (K₈₁/π)^a × (K₈₃/π)^b × (surplus ratios)^c for small integers.
Tests Koide phase angle δ from elliptic parameters.
"""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from vdr import VDR
from lib.experiment import Experiment
from lib.channel import per_electron_surplus
from lib.elliptic import elliptic_k_agm
from lib.report import fmt


class MassSpectrumScanExperiment(Experiment):

    def run(self, ctx):
        pi = ctx["pi_num"]
        k81 = ctx["k81_extracted"]
        k83 = ctx["k83_extracted"]
        ceiling_int = int(ctx["ceiling"].to_fraction())
        e_ch = ctx["e_channel"]
        r_bud = ctx["r_budget"]
        beta = ctx["beta"]

        results = {}

        # Compute K/π at both moduli
        K81, _ = elliptic_k_agm(k81 * k81, pi, iterations=15)
        K83, _ = elliptic_k_agm(k83 * k83, pi, iterations=15)

        if K81 is None or K83 is None:
            results["error"] = "Failed to compute K at extracted moduli"
            return results

        kpi81 = K81 / pi
        kpi83 = K83 / pi
        results["K81_over_pi"] = kpi81
        results["K83_over_pi"] = kpi83
        results["K81_x_K83_over_pi2"] = kpi81 * kpi83

        # Surplus ratios
        surpluses = {}
        for n in range(6):
            s = per_electron_surplus(n, ceiling_int, e_ch, r_bud)
            surpluses[n] = s
        # Key surplus ratios
        sr_1_5 = surpluses[1] / surpluses[5] if surpluses[5].to_fraction() > 0 else None
        sr_4_5 = surpluses[4] / surpluses[5] if surpluses[5].to_fraction() > 0 else None
        sr_1_4 = surpluses[1] / surpluses[4]
        sr_2_4 = surpluses[2] / surpluses[4]

        # Mass ratios to match
        m_e = ctx["mass_electron"]
        m_mu = ctx["mass_muon"]
        m_tau = ctx["mass_tau"]
        m_u = ctx["mass_up"]
        m_c = ctx["mass_charm"]
        m_t = ctx["mass_top"]

        targets = {
            "mu_e": m_mu / m_e,
            "tau_e": m_tau / m_e,
            "tau_mu": m_tau / m_mu,
            "charm_up": m_c / m_u,
            "top_up": m_t / m_u,
            "top_charm": m_t / m_c,
        }

        for tname, tval in targets.items():
            results[f"target_{tname}"] = tval

        # Scan: (kpi81)^a × (kpi83)^b for a,b ∈ -4..4
        for tname, tval in targets.items():
            t_float = float(tval.to_fraction())
            if t_float <= 0:
                continue
            best_miss = None
            best_expr = None
            best_val = None

            for a in range(-4, 5):
                for b in range(-4, 5):
                    if a == 0 and b == 0:
                        continue
                    val = VDR(1)
                    if a > 0:
                        for _ in range(a):
                            val = val * kpi81
                    elif a < 0:
                        for _ in range(-a):
                            val = val / kpi81
                    if b > 0:
                        for _ in range(b):
                            val = val * kpi83
                    elif b < 0:
                        for _ in range(-b):
                            val = val / kpi83

                    v_float = float(val.to_fraction())
                    if v_float <= 0:
                        continue
                    miss = abs((v_float - t_float) / t_float)
                    if best_miss is None or miss < best_miss:
                        best_miss = miss
                        best_expr = f"(K81/π)^{a} × (K83/π)^{b}"
                        best_val = val

            if best_expr is not None:
                results[f"kpi_scan_{tname}_expr"] = best_expr
                results[f"kpi_scan_{tname}_miss_pct"] = VDR(int(best_miss * 10000), 100)
                results[f"kpi_scan_{tname}_value"] = best_val

        # Extended scan: add surplus ratio multiplier
        named_surplus_ratios = []
        if sr_1_5 is not None:
            named_surplus_ratios.append(("s1/s5", sr_1_5))
        if sr_4_5 is not None:
            named_surplus_ratios.append(("s4/s5", sr_4_5))
        named_surplus_ratios.append(("s1/s4", sr_1_4))
        named_surplus_ratios.append(("s2/s4", sr_2_4))

        for tname, tval in targets.items():
            t_float = float(tval.to_fraction())
            if t_float <= 0:
                continue
            best_miss = None
            best_expr = None

            for a in range(-3, 4):
                for b in range(-3, 4):
                    base = VDR(1)
                    if a > 0:
                        for _ in range(a):
                            base = base * kpi81
                    elif a < 0:
                        for _ in range(-a):
                            base = base / kpi81
                    if b > 0:
                        for _ in range(b):
                            base = base * kpi83
                    elif b < 0:
                        for _ in range(-b):
                            base = base / kpi83

                    for sr_name, sr_val in named_surplus_ratios:
                        for c in range(1, 5):
                            val = base
                            for _ in range(c):
                                val = val * sr_val

                            v_float = float(val.to_fraction())
                            if v_float <= 0:
                                continue
                            miss = abs((v_float - t_float) / t_float)
                            if miss < 0.05:
                                expr = f"(K81/π)^{a}×(K83/π)^{b}×({sr_name})^{c}"
                                if best_miss is None or miss < best_miss:
                                    best_miss = miss
                                    best_expr = expr

            if best_expr is not None:
                results[f"extended_scan_{tname}_expr"] = best_expr
                results[f"extended_scan_{tname}_miss_pct"] = VDR(int(best_miss * 10000), 100)

        # Koide phase angle δ = 0.2222 ≈ 2/9
        # Test: δ = f(k₈₁, k₈₃, β, surplus)
        delta_target = VDR(2, 9)
        results["koide_delta_target"] = delta_target

        test_exprs = {
            "sin2/r2": ctx.get("sin2_pi8", VDR(1464, 10000)) / (pi / VDR(4)),
            "s4/s1": surpluses[4] / surpluses[1] if surpluses[1].to_fraction() > 0 else None,
            "s5/s3": surpluses[5] / surpluses[3] if surpluses[3].to_fraction() > 0 else None,
            "beta_over_pi": beta / pi,
            "1_over_ceiling_minus_1": VDR(1) / (ctx["ceiling"] - VDR(1)),
        }

        for expr_name, expr_val in test_exprs.items():
            if expr_val is not None and delta_target.to_fraction() != 0:
                miss = (expr_val - delta_target) / delta_target * VDR(100)
                results[f"delta_test_{expr_name}_miss_pct"] = miss
                results[f"delta_test_{expr_name}_value"] = expr_val

        return results

    def report(self, results):
        lines = []
        lines.append("=" * 70)
        lines.append("  MASS SPECTRUM SCAN")
        lines.append("=" * 70)
        lines.append("")
        lines.append(f"  K₈₁/π = {fmt(results.get('K81_over_pi'))}")
        lines.append(f"  K₈₃/π = {fmt(results.get('K83_over_pi'))}")
        lines.append("")
        lines.append("  K/π power scan (best match per mass ratio):")
        for tname in ["mu_e", "tau_e", "tau_mu", "charm_up", "top_up", "top_charm"]:
            target = results.get(f"target_{tname}")
            expr = results.get(f"kpi_scan_{tname}_expr", "—")
            miss = results.get(f"kpi_scan_{tname}_miss_pct")
            lines.append(f"    {tname:<14} target={fmt(target,2):<10} {expr:<30} miss={fmt(miss)+'%' if miss else '—'}")
        lines.append("")
        lines.append("  Extended scan (K/π × surplus ratios, within 5%):")
        for tname in ["mu_e", "tau_e", "tau_mu", "charm_up", "top_up", "top_charm"]:
            expr = results.get(f"extended_scan_{tname}_expr")
            miss = results.get(f"extended_scan_{tname}_miss_pct")
            if expr:
                lines.append(f"    {tname:<14} {expr}  miss={fmt(miss)}%")
        lines.append("")
        lines.append(f"  Koide δ = 2/9 = {fmt(results.get('koide_delta_target'))}")
        for expr_name in ["sin2/r2", "s4/s1", "s5/s3", "beta_over_pi", "1_over_ceiling_minus_1"]:
            val = results.get(f"delta_test_{expr_name}_value")
            miss = results.get(f"delta_test_{expr_name}_miss_pct")
            if val is not None:
                lines.append(f"    {expr_name:<25} = {fmt(val)}  miss={fmt(miss)}%")
        lines.append("")
        lines.append(f"  Total outputs: {len(results)}")
        lines.append("=" * 70)
        return lines

