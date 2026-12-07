"""
Diamond host doping: all dopants deep, test prediction that k₈₁ corrections preferred.
"""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from vdr import VDR
from lib.experiment import Experiment
from lib.channel import per_electron_surplus, activation_energy_thermal
from lib.elliptic import elliptic_k_agm, elliptic_e_series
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


class DiamondDopingExperiment(Experiment):

    def run(self, ctx):
        bandgap = ctx["bandgap"]
        host_oe = 4
        beta_sq = ctx["beta_squared"]
        pi_vdr = ctx["pi_num"]
        ceiling = 6
        r_budget = ctx["r_budget"]
        e_ch = ctx["e_channel"]

        host_surplus = per_electron_surplus(host_oe, ceiling, e_ch, r_budget)

        results = {}
        results["bandgap"] = bandgap
        results["host_surplus"] = host_surplus

        dopants = [
            {"name": "B", "outer_e": 3, "type": "acceptor", "ea_meas": ctx["ea_b"]},
            {"name": "P", "outer_e": 5, "type": "donor",    "ea_meas": ctx["ea_p"]},
            {"name": "N", "outer_e": 5, "type": "donor",    "ea_meas": ctx["ea_n"]},
        ]

        for d in dopants:
            dop_surplus = per_electron_surplus(d["outer_e"], ceiling, e_ch, r_budget)
            if dop_surplus.to_fraction() < 0:
                results[d["name"] + "_class"] = "DEEP"
                continue

            k = dop_surplus / host_surplus
            k_frac = float(k.to_fraction())
            if abs(k_frac - 1.0) < 1e-12:
                results[d["name"] + "_class"] = "NEUTRAL"
                continue

            if k_frac < 1:
                delta_k = VDR(1) - k
            else:
                delta_k = k - VDR(1)

            ea_sph = activation_energy_thermal(bandgap, beta_sq) * delta_k
            results[d["name"] + "_k"] = k
            results[d["name"] + "_ea_sph"] = ea_sph
            results[d["name"] + "_ea_meas"] = d["ea_meas"]
            results[d["name"] + "_miss_sph"] = miss_pct(ea_sph, d["ea_meas"])
            results[d["name"] + "_class"] = d["type"]
            results[d["name"] + "_surplus"] = dop_surplus

        # Find k_host from B (shallowest dopant in diamond)
        ea_b_sph = results.get("B_ea_sph")
        ea_b_meas = results.get("B_ea_meas")
        if ea_b_sph is not None and ea_b_meas is not None:
            target_ek = ea_b_meas / ea_b_sph
            results["target_ek_ratio"] = target_ek

            # Check if target_ek > 1 (would mean correction amplifies, not reduces)
            target_frac = float(target_ek.to_fraction())
            if target_frac < 1.0:
                k_host = find_k_host(target_ek, pi_vdr)
                results["k_host"] = k_host
                k_host_sq = k_host * k_host
                e_h, _ee = elliptic_e_series(k_host_sq, pi_vdr)
                k_h, _ke = elliptic_k_agm(k_host_sq, pi_vdr)
                ek_host = e_h / k_h
                results["ek_host"] = ek_host

                for d in dopants:
                    ea_sph = results.get(d["name"] + "_ea_sph")
                    ea_meas = results.get(d["name"] + "_ea_meas")
                    if ea_sph is not None:
                        ea_corr = ea_sph * ek_host
                        results[d["name"] + "_ea_corr"] = ea_corr
                        results[d["name"] + "_miss_corr"] = miss_pct(ea_corr, ea_meas)
            else:
                results["k_host_note"] = "target_ek > 1: spherical E_a undershoots measured, no E/K correction applicable"

        # Also test k₈₁ and k₈₃ corrections
        k81 = ctx["k81_extracted"]
        k83 = ctx["k83_extracted"]
        for k_name, k_val in [("k81", k81), ("k83", k83)]:
            k_sq = k_val * k_val
            e_val, _ee = elliptic_e_series(k_sq, pi_vdr)
            k_ell, _ke = elliptic_k_agm(k_sq, pi_vdr)
            ek = e_val / k_ell
            results["ek_" + k_name] = ek
            for d in dopants:
                ea_sph = results.get(d["name"] + "_ea_sph")
                ea_meas = results.get(d["name"] + "_ea_meas")
                if ea_sph is not None:
                    ea_corr = ea_sph * ek
                    results[d["name"] + "_ea_" + k_name] = ea_corr
                    results[d["name"] + "_miss_" + k_name] = miss_pct(ea_corr, ea_meas)

        return results

    def report(self, results):
        lines = []
        lines.append("=" * 70)
        lines.append("  DIAMOND DOPING — ALL DEEP, TOPOLOGY TEST")
        lines.append("=" * 70)
        lines.append("")
        lines.append(f"  Bandgap: {fmt(results['bandgap'])} meV")
        lines.append(f"  Host surplus (outer_e=4): {fmt(results['host_surplus'])}")
        if "k_host" in results:
            lines.append(f"  k_host: {fmt(results['k_host'])}")
            lines.append(f"  E/K(k_host): {fmt(results['ek_host'])}")
        if "k_host_note" in results:
            lines.append(f"  Note: {results['k_host_note']}")
        lines.append("")
        lines.append("  Spherical predictions:")
        lines.append("  Dopant  Type       E_a sph    E_a meas   Miss sph")
        lines.append("  " + "─" * 50)
        for name in ["B", "P", "N"]:
            cls = results.get(name + "_class", "?")
            ea_s = results.get(name + "_ea_sph")
            ea_m = results.get(name + "_ea_meas")
            ms = results.get(name + "_miss_sph")
            if ea_s is not None:
                lines.append(f"  {name:<6} {cls:<10} {fmt(ea_s,1):>8}   {fmt(ea_m,1):>8}   {fmt(ms,1):>6}%")
        lines.append("")
        lines.append("  Topology corrections (PHYS-69 prediction 2: diamond prefers k₈₁):")
        for k_name in ["k81", "k83"]:
            ek = results.get("ek_" + k_name)
            if ek:
                lines.append(f"  E/K at {k_name}: {fmt(ek)}")
        lines.append("  Dopant  E/K×k₈₁    Miss k₈₁   E/K×k₈₃    Miss k₈₃")
        lines.append("  " + "─" * 55)
        for name in ["B", "P", "N"]:
            ea_81 = results.get(name + "_ea_k81")
            ms_81 = results.get(name + "_miss_k81")
            ea_83 = results.get(name + "_ea_k83")
            ms_83 = results.get(name + "_miss_k83")
            ea81_str = fmt(ea_81, 1) if ea_81 else "—"
            ms81_str = (fmt(ms_81, 1) + "%") if ms_81 else "—"
            ea83_str = fmt(ea_83, 1) if ea_83 else "—"
            ms83_str = (fmt(ms_83, 1) + "%") if ms_83 else "—"
            lines.append(f"  {name:<6} {ea81_str:>8}   {ms81_str:>8}   {ea83_str:>8}   {ms83_str:>8}")
        lines.append("")
        n = sum(1 for k in results if not k.startswith("_"))
        lines.append(f"  Total outputs: {n}")
        lines.append("=" * 70)
        return lines

