"""
InP host doping: site-specific, find k_host from Si on In site.
"""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from vdr import VDR
from lib.experiment import Experiment
from lib.channel import per_electron_surplus, activation_energy_thermal
from lib.elliptic import elliptic_k_agm, elliptic_e_series
from lib.k_host_scan import find_k_host, ek_at_k
from lib.report import fmt, miss_pct


def find_k_host(target_ek, pi_vdr):
    best_k = VDR(0)
    best_miss = VDR(1000000)
    for ki in range(900, 1000):
        k_test = VDR(ki, 1000)
        k_sq = k_test * k_test
        e_val, _ee = elliptic_e_series(k_sq, pi_vdr)
        k_val, _ke = elliptic_k_agm(k_sq, pi_vdr)
        ek = e_val / k_val
        diff = ek - target_ek
        if diff.to_fraction() < 0:
            abs_diff = VDR(0) - diff
        else:
            abs_diff = diff
        if abs_diff.to_fraction() < best_miss.to_fraction():
            best_miss = abs_diff
            best_k = k_test
    return best_k


class InPDopingExperiment(Experiment):

    def run(self, ctx):
        bandgap = ctx["bandgap"]
        beta_sq = ctx["beta_squared"]
        pi_vdr = ctx["pi_num"]
        ceiling = 6
        r_budget = ctx["r_budget"]
        e_ch = ctx["e_channel"]

        site_a_oe = 3  # In
        site_b_oe = 5  # P

        surplus_a = per_electron_surplus(site_a_oe, ceiling, e_ch, r_budget)
        surplus_b = per_electron_surplus(site_b_oe, ceiling, e_ch, r_budget)

        results = {}
        results["bandgap"] = bandgap
        results["surplus_in"] = surplus_a
        results["surplus_p"] = surplus_b

        in_site_dopants = [
            {"name": "Si", "outer_e": 4, "ea_meas": ctx["ea_si_in"]},
            {"name": "Zn", "outer_e": 2, "ea_meas": ctx["ea_zn_in"]},
            {"name": "Mg", "outer_e": 2, "ea_meas": ctx["ea_mg_in"]},
            {"name": "Cd", "outer_e": 2, "ea_meas": ctx["ea_cd_in"]},
        ]

        for d in in_site_dopants:
            prefix = d["name"] + "_in_"
            dop_surplus = per_electron_surplus(d["outer_e"], ceiling, e_ch, r_budget)
            results[prefix + "surplus"] = dop_surplus

            if dop_surplus.to_fraction() < 0:
                results[prefix + "class"] = "DEEP"
                continue

            k = dop_surplus / surplus_a
            results[prefix + "k"] = k
            k_frac = float(k.to_fraction())
            if abs(k_frac - 1.0) < 1e-12:
                results[prefix + "class"] = "NEUTRAL"
                continue
            elif k_frac < 1:
                results[prefix + "class"] = "DONOR"
                delta_k = VDR(1) - k
            else:
                results[prefix + "class"] = "ACCEPTOR"
                delta_k = k - VDR(1)

            ea_sph = activation_energy_thermal(bandgap, beta_sq) * delta_k
            results[prefix + "ea_sph"] = ea_sph
            results[prefix + "ea_meas"] = d["ea_meas"]
            results[prefix + "miss_sph"] = miss_pct(ea_sph, d["ea_meas"])

        # Find k_host from Si on In site
        si_ea_sph = results.get("Si_in_ea_sph")
        si_ea_meas = results.get("Si_in_ea_meas")
        if si_ea_sph is not None and si_ea_meas is not None:
            target_ek = si_ea_meas / si_ea_sph
            results["target_ek_in"] = target_ek
            k_host = find_k_host(target_ek, pi_vdr)
            results["k_host_in"] = k_host

            k_host_sq = k_host * k_host
            e_h, _ee = elliptic_e_series(k_host_sq, pi_vdr)
            k_h, _ke = elliptic_k_agm(k_host_sq, pi_vdr)
            ek_host = e_h / k_h
            results["ek_host_in"] = ek_host

            for d in in_site_dopants:
                prefix = d["name"] + "_in_"
                ea_sph = results.get(prefix + "ea_sph")
                ea_meas = results.get(prefix + "ea_meas")
                if ea_sph is not None:
                    ea_corr = ea_sph * ek_host
                    results[prefix + "ea_corr"] = ea_corr
                    results[prefix + "miss_corr"] = miss_pct(ea_corr, ea_meas)

        return results

    def report(self, results):
        lines = []
        lines.append("=" * 70)
        lines.append("  InP DOPING — SITE-SPECIFIC HOST TOROIDAL MODULUS")
        lines.append("=" * 70)
        lines.append("")
        lines.append(f"  Bandgap: {fmt(results['bandgap'])} meV")
        lines.append(f"  In site surplus (outer_e=3): {fmt(results['surplus_in'])}")
        lines.append(f"  P site surplus (outer_e=5): {fmt(results['surplus_p'])}")
        if "k_host_in" in results:
            lines.append(f"  k_host (In site): {fmt(results['k_host_in'])}")
            lines.append(f"  E/K(k_host): {fmt(results['ek_host_in'])}")
        lines.append("")
        lines.append("  Dopant  Site  Class      E_a sph    E_a corr   E_a meas   Miss sph   Miss corr")
        lines.append("  " + "─" * 72)
        for name in ["Si", "Zn", "Mg", "Cd"]:
            prefix = name + "_in_"
            cls = results.get(prefix + "class", "?")
            ea_s = results.get(prefix + "ea_sph")
            ea_c = results.get(prefix + "ea_corr")
            ea_m = results.get(prefix + "ea_meas")
            ms = results.get(prefix + "miss_sph")
            mc = results.get(prefix + "miss_corr")
            ea_s_str = fmt(ea_s, 1) if ea_s else "—"
            ea_c_str = fmt(ea_c, 1) if ea_c else "—"
            ea_m_str = fmt(ea_m, 1) if ea_m else "—"
            ms_str = (fmt(ms, 1) + "%") if ms else "—"
            mc_str = (fmt(mc, 1) + "%") if mc else "—"
            lines.append(f"  {name:<6} IN    {cls:<10} {ea_s_str:>8}   {ea_c_str:>8}   {ea_m_str:>8}   {ms_str:>8}   {mc_str:>8}")
        lines.append("")
        n = sum(1 for k in results if not k.startswith("_"))
        lines.append(f"  Total outputs: {n}")
        lines.append("=" * 70)
        return lines


