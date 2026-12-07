"""
Ge host doping: compute spherical E_a, find k_host, validate against all dopants.
"""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from vdr import VDR
from lib.experiment import Experiment
from lib.channel import per_electron_surplus, activation_energy_thermal
from lib.elliptic import elliptic_k_agm, elliptic_e_series, vdr_sqrt
from lib.report import fmt, miss_pct


class GeDopingExperiment(Experiment):

    def run(self, ctx):
        bandgap = ctx["bandgap"]
        host_oe = 4
        beta_sq = ctx["beta_squared"]
        pi_vdr = ctx["pi_num"]
        ceiling = 6
        r_budget = ctx["r_budget"]
        e_ch = ctx["e_channel"]

        host_surplus = per_electron_surplus(host_oe, ceiling, e_ch, r_budget)

        dopants = [
            {"name": "P",  "outer_e": 5, "type": "donor",    "ea_meas": ctx["ea_p"]},
            {"name": "As", "outer_e": 5, "type": "donor",    "ea_meas": ctx["ea_as"]},
            {"name": "Sb", "outer_e": 5, "type": "donor",    "ea_meas": ctx["ea_sb"]},
            {"name": "B",  "outer_e": 3, "type": "acceptor", "ea_meas": ctx["ea_b"]},
            {"name": "Al", "outer_e": 3, "type": "acceptor", "ea_meas": ctx["ea_al"]},
            {"name": "Ga", "outer_e": 3, "type": "acceptor", "ea_meas": ctx["ea_ga"]},
        ]

        results = {}
        results["host_surplus"] = host_surplus
        results["bandgap"] = bandgap

        # Compute spherical E_a for each dopant
        for d in dopants:
            dop_surplus = per_electron_surplus(d["outer_e"], ceiling, e_ch, r_budget)
            if dop_surplus.to_fraction() < 0 or host_surplus.to_fraction() < 0:
                results[d["name"] + "_class"] = "THERMAL"
                continue

            k = dop_surplus / host_surplus
            k_frac = k.to_fraction()
            if abs(float(k_frac) - 1.0) < 1e-12:
                results[d["name"] + "_class"] = "NEUTRAL"
                continue

            ea_sph = activation_energy_thermal(bandgap, beta_sq)
            if k_frac < 1:
                delta_k = VDR(1) - k
            else:
                delta_k = k - VDR(1)
            ea_sph = ea_sph * delta_k

            results[d["name"] + "_k"] = k
            results[d["name"] + "_ea_sph"] = ea_sph
            results[d["name"] + "_ea_meas"] = d["ea_meas"]
            results[d["name"] + "_miss_sph"] = miss_pct(ea_sph, d["ea_meas"])
            results[d["name"] + "_class"] = d["type"]
            results[d["name"] + "_surplus"] = dop_surplus

        # Find k_host from P (shallowest donor)
        ea_p_sph = results.get("P_ea_sph")
        ea_p_meas = results.get("P_ea_meas")
        if ea_p_sph is not None and ea_p_meas is not None:
            target_ek = ea_p_meas / ea_p_sph
            results["target_ek_ratio"] = target_ek

            # Scan k_host
            best_k = VDR(0)
            best_miss = VDR(1000000)
            for ki in range(900, 1000):
                k_test = VDR(ki, 1000)
                k_sq = k_test * k_test
                e_val, _ee = elliptic_e_series(k_sq, pi_vdr)
                k_val, _ke = elliptic_k_agm(k_sq, pi_vdr)
                ek_ratio = e_val / k_val
                diff = ek_ratio - target_ek
                if diff.to_fraction() < 0:
                    abs_diff = VDR(0) - diff
                else:
                    abs_diff = diff
                if abs_diff.to_fraction() < best_miss.to_fraction():
                    best_miss = abs_diff
                    best_k = k_test

            results["k_host"] = best_k

            # Compute E/K at k_host
            k_host_sq = best_k * best_k
            e_host, _ee = elliptic_e_series(k_host_sq, pi_vdr)
            k_host_val, _ke = elliptic_k_agm(k_host_sq, pi_vdr)
            ek_host = e_host / k_host_val
            results["ek_host"] = ek_host

            # Validate against all dopants
            for d in dopants:
                ea_sph = results.get(d["name"] + "_ea_sph")
                ea_meas = results.get(d["name"] + "_ea_meas")
                if ea_sph is not None:
                    ea_corr = ea_sph * ek_host
                    results[d["name"] + "_ea_corr"] = ea_corr
                    results[d["name"] + "_miss_corr"] = miss_pct(ea_corr, ea_meas)

        return results

    def report(self, results):
        lines = []
        lines.append("=" * 70)
        lines.append("  Ge DOPING — HOST TOROIDAL MODULUS")
        lines.append("=" * 70)
        lines.append("")
        lines.append(f"  Bandgap: {fmt(results['bandgap'])} meV")
        lines.append(f"  Host surplus (outer_e=4): {fmt(results['host_surplus'])}")
        if "k_host" in results:
            lines.append(f"  k_host: {fmt(results['k_host'])}")
            lines.append(f"  E/K(k_host): {fmt(results['ek_host'])}")
        lines.append("")
        lines.append("  Dopant  Type       E_a sph    E_a corr   E_a meas   Miss sph   Miss corr")
        lines.append("  " + "─" * 68)
        for name in ["P", "As", "Sb", "B", "Al", "Ga"]:
            cls = results.get(name + "_class", "?")
            ea_s = results.get(name + "_ea_sph")
            ea_c = results.get(name + "_ea_corr")
            ea_m = results.get(name + "_ea_meas")
            ms = results.get(name + "_miss_sph")
            mc = results.get(name + "_miss_corr")
            if ea_s is not None:
                lines.append(f"  {name:<6} {cls:<10} {fmt(ea_s,1):>8}   {fmt(ea_c,1) if ea_c else '—':>8}   {fmt(ea_m,1):>8}   {fmt(ms,1) if ms else '—':>6}%   {fmt(mc,1) if mc else '—':>6}%")
        lines.append("")
        n = sum(1 for k in results if not k.startswith("_"))
        lines.append(f"  Total outputs: {n}")
        lines.append("=" * 70)
        return lines


