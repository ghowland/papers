"""
GaAs host doping: site-specific classification, find k_host per site.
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
    """Scan k: coarse 0.900-0.990 step 0.01, fine 0.990-0.9999 step 0.0001."""
    best_k = VDR(0)
    best_miss = VDR(1000000)
    # Coarse scan
    for ki in range(900, 990, 10):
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
    # Fine scan
    for ki in range(9900, 10000):
        k_test = VDR(ki, 10000)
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


class GaAsDopingExperiment(Experiment):

    def run(self, ctx):
        bandgap = ctx["bandgap"]
        beta_sq = ctx["beta_squared"]
        pi_vdr = ctx["pi_num"]
        ceiling = 6
        r_budget = ctx["r_budget"]
        e_ch = ctx["e_channel"]

        site_a_oe = 3  # Ga
        site_b_oe = 5  # As

        surplus_a = per_electron_surplus(site_a_oe, ceiling, e_ch, r_budget)
        surplus_b = per_electron_surplus(site_b_oe, ceiling, e_ch, r_budget)

        results = {}
        results["bandgap"] = bandgap
        results["surplus_ga"] = surplus_a
        results["surplus_as"] = surplus_b

        # Dopants on Ga site (donors have outer_e > 3, acceptors < 3)
        ga_site_dopants = [
            {"name": "Si", "outer_e": 4, "ea_meas": ctx["ea_si_ga"]},
            {"name": "Be", "outer_e": 2, "ea_meas": ctx["ea_be_ga"]},
            {"name": "Zn", "outer_e": 2, "ea_meas": ctx["ea_zn_ga"]},
            {"name": "Mg", "outer_e": 2, "ea_meas": ctx["ea_mg_ga"]},
        ]

        # Dopants on As site
        as_site_dopants = [
            {"name": "C", "outer_e": 4, "ea_meas": ctx["ea_c_as"]},
        ]

        # Process Ga site
        for d in ga_site_dopants:
            prefix = d["name"] + "_ga_"
            dop_surplus = per_electron_surplus(d["outer_e"], ceiling, e_ch, r_budget)
            results[prefix + "surplus"] = dop_surplus

            if dop_surplus.to_fraction() < 0:
                results[prefix + "class"] = "DEEP"
                continue

            k = dop_surplus / surplus_a
            results[prefix + "k"] = k
            k_frac = float(k.to_fraction())
            if k_frac < 1:
                results[prefix + "class"] = "DONOR"
                delta_k = VDR(1) - k
            elif abs(k_frac - 1.0) < 1e-12:
                results[prefix + "class"] = "NEUTRAL"
                continue
            else:
                results[prefix + "class"] = "ACCEPTOR"
                delta_k = k - VDR(1)

            ea_sph = activation_energy_thermal(bandgap, beta_sq) * delta_k
            results[prefix + "ea_sph"] = ea_sph
            results[prefix + "ea_meas"] = d["ea_meas"]
            results[prefix + "miss_sph"] = miss_pct(ea_sph, d["ea_meas"])

        # Process As site
        for d in as_site_dopants:
            prefix = d["name"] + "_as_"
            dop_surplus = per_electron_surplus(d["outer_e"], ceiling, e_ch, r_budget)
            results[prefix + "surplus"] = dop_surplus

            if surplus_b.to_fraction() <= 0:
                results[prefix + "class"] = "DEEP"
                continue

            k = dop_surplus / surplus_b
            results[prefix + "k"] = k
            k_frac = float(k.to_fraction())
            if k_frac < 1:
                results[prefix + "class"] = "DONOR"
                delta_k = VDR(1) - k
            elif abs(k_frac - 1.0) < 1e-12:
                results[prefix + "class"] = "NEUTRAL"
                continue
            else:
                results[prefix + "class"] = "ACCEPTOR"
                delta_k = k - VDR(1)

            ea_sph = activation_energy_thermal(bandgap, beta_sq) * delta_k
            results[prefix + "ea_sph"] = ea_sph
            results[prefix + "ea_meas"] = d["ea_meas"]
            results[prefix + "miss_sph"] = miss_pct(ea_sph, d["ea_meas"])

        # Find k_host from Si on Ga site (shallowest donor)
        si_ea_sph = results.get("Si_ga_ea_sph")
        si_ea_meas = results.get("Si_ga_ea_meas")
        if si_ea_sph is not None and si_ea_meas is not None:
            target_ek = si_ea_meas / si_ea_sph
            results["target_ek_ga"] = target_ek
            k_host = find_k_host(target_ek, pi_vdr)
            results["k_host_ga"] = k_host

            ek_host = ek_at_k(k_host, pi_vdr)
            results["ek_host_ga"] = ek_host

            # Validate against all Ga-site dopants
            for d in ga_site_dopants:
                prefix = d["name"] + "_ga_"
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
        lines.append("  GaAs DOPING — SITE-SPECIFIC HOST TOROIDAL MODULUS")
        lines.append("=" * 70)
        lines.append("")
        lines.append(f"  Bandgap: {fmt(results['bandgap'])} meV")
        lines.append(f"  Ga site surplus (outer_e=3): {fmt(results['surplus_ga'])}")
        lines.append(f"  As site surplus (outer_e=5): {fmt(results['surplus_as'])}")
        if "k_host_ga" in results:
            lines.append(f"  k_host (Ga site): {fmt(results['k_host_ga'])}")
            lines.append(f"  E/K(k_host): {fmt(results['ek_host_ga'])}")
        lines.append("")
        lines.append("  Dopant  Site  Class      E_a sph    E_a corr   E_a meas   Miss sph   Miss corr")
        lines.append("  " + "─" * 72)
        for name, site in [("Si", "ga"), ("Be", "ga"), ("Zn", "ga"), ("Mg", "ga"), ("C", "as")]:
            prefix = name + "_" + site + "_"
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
            lines.append(f"  {name:<6} {site.upper():<5} {cls:<10} {ea_s_str:>8}   {ea_c_str:>8}   {ea_m_str:>8}   {ms_str:>8}   {mc_str:>8}")
        lines.append("")
        n = sum(1 for k in results if not k.startswith("_"))
        lines.append(f"  Total outputs: {n}")
        lines.append("=" * 70)
        return lines

