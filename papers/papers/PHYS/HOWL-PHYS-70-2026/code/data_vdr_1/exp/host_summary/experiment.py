"""
Host summary: master table of all hosts with surplus, bandgap, k_host, E/K,
and full 0-8 dopant classification per host.
Generates the data for PHYS-70 Section V master table.
"""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from vdr import VDR
from lib.experiment import Experiment
from lib.channel import per_electron_surplus, activation_energy_thermal
from lib.elliptic import elliptic_k_agm, elliptic_e_series
from lib.k_host_scan import find_k_host, ek_at_k
from lib.report import fmt, miss_pct


class HostSummaryExperiment(Experiment):

    def run(self, ctx):
        beta_sq = ctx["beta_squared"]
        pi_vdr = ctx["pi_num"]
        ceiling = 6
        r_budget = ctx["r_budget"]
        e_ch = ctx["e_channel"]

        results = {}

        # Load k_host values from result files
        import json as _json
        exp_root = os.path.join(os.path.dirname(__file__), "..")
        def _load_k_host(exp_name, key):
            rpath = os.path.join(exp_root, exp_name, "out", "results.json")
            if not os.path.exists(rpath):
                return None
            with open(rpath) as _f:
                rdata = _json.load(_f)
            raw = rdata.get(key)
            if raw is None or not isinstance(raw, dict):
                return None
            return VDR(raw["v"], raw["d"], raw.get("r", 0))

        hosts = [
            {"name": "Si",      "bandgap": ctx["bandgap_si"],      "outer_e": 4, "k_host": VDR(995, 1000),                        "compound": False},
            {"name": "Ge",      "bandgap": ctx["bandgap_ge"],      "outer_e": 4, "k_host": _load_k_host("ge_doping", "k_host"),    "compound": False},
            {"name": "GaAs_Ga", "bandgap": ctx["bandgap_gaas"],    "outer_e": 3, "k_host": _load_k_host("gaas_doping", "k_host_ga"), "compound": True},
            {"name": "GaAs_As", "bandgap": ctx["bandgap_gaas"],    "outer_e": 5, "k_host": None,                                   "compound": True},
            {"name": "GaN_Ga",  "bandgap": ctx["bandgap_gan"],     "outer_e": 3, "k_host": _load_k_host("gan_doping", "k_host_ga"), "compound": True},
            {"name": "GaN_N",   "bandgap": ctx["bandgap_gan"],     "outer_e": 5, "k_host": None,                                   "compound": True},
            {"name": "SiC",     "bandgap": ctx["bandgap_sic4h"],   "outer_e": 4, "k_host": _load_k_host("sic_doping", "k_host"),   "compound": False},
            {"name": "Diamond", "bandgap": ctx["bandgap_diamond"], "outer_e": 4, "k_host": _load_k_host("diamond_doping", "k_host"), "compound": False},
            {"name": "InP_In",  "bandgap": ctx["bandgap_inp"],     "outer_e": 3, "k_host": _load_k_host("inp_doping", "k_host_in"), "compound": True},
            {"name": "InP_P",   "bandgap": ctx["bandgap_inp"],     "outer_e": 5, "k_host": None,                                   "compound": True},
        ]

        total_pairs = 0

        for h in hosts:
            prefix = h["name"] + "_"
            host_surplus = per_electron_surplus(h["outer_e"], ceiling, e_ch, r_budget)
            results[prefix + "surplus"] = host_surplus
            results[prefix + "bandgap"] = h["bandgap"]
            results[prefix + "outer_e"] = VDR(h["outer_e"])

            # Compute E/K if k_host available
            ek_host = None
            if h["k_host"] is not None:
                results[prefix + "k_host"] = h["k_host"]
                k_sq = h["k_host"] * h["k_host"]
                e_val, _ee = elliptic_e_series(k_sq, pi_vdr)
                k_val, _ke = elliptic_k_agm(k_sq, pi_vdr)
                ek_host = e_val / k_val
                results[prefix + "ek_host"] = ek_host

            # Classify all dopant outer_e 0-8
            for dop_oe in range(0, 9):
                dpfx = prefix + f"dop{dop_oe}_"
                dop_surplus = per_electron_surplus(dop_oe, ceiling, e_ch, r_budget)

                if dop_surplus.to_fraction() < 0 or host_surplus.to_fraction() <= 0:
                    results[dpfx + "class"] = "DEEP"
                    total_pairs = total_pairs + 1
                    continue

                k = dop_surplus / host_surplus
                k_frac = float(k.to_fraction())
                results[dpfx + "k"] = k

                if abs(k_frac - 1.0) < 1e-12:
                    results[dpfx + "class"] = "NEUTRAL"
                    total_pairs = total_pairs + 1
                    continue

                if k_frac < 1:
                    results[dpfx + "class"] = "DONOR"
                    delta_k = VDR(1) - k
                else:
                    results[dpfx + "class"] = "ACCEPTOR"
                    delta_k = k - VDR(1)

                ea_sph = activation_energy_thermal(h["bandgap"], beta_sq) * delta_k
                results[dpfx + "ea_sph"] = ea_sph

                if ek_host is not None:
                    ea_corr = ea_sph * ek_host
                    results[dpfx + "ea_corr"] = ea_corr

                total_pairs = total_pairs + 1

        results["total_pairs"] = VDR(total_pairs)

        # Count classifications
        donor_count = 0
        acceptor_count = 0
        neutral_count = 0
        deep_count = 0
        for k, v in results.items():
            if k.endswith("_class"):
                if v == "DONOR":
                    donor_count = donor_count + 1
                elif v == "ACCEPTOR":
                    acceptor_count = acceptor_count + 1
                elif v == "NEUTRAL":
                    neutral_count = neutral_count + 1
                elif v == "DEEP":
                    deep_count = deep_count + 1

        results["count_donor"] = VDR(donor_count)
        results["count_acceptor"] = VDR(acceptor_count)
        results["count_neutral"] = VDR(neutral_count)
        results["count_deep"] = VDR(deep_count)

        return results

    def report(self, results):
        lines = []
        lines.append("=" * 70)
        lines.append("  HOST SUMMARY — MASTER TABLE FOR PHYS-70")
        lines.append("=" * 70)
        lines.append("")

        host_names = ["Si", "Ge", "GaAs_Ga", "GaAs_As", "GaN_Ga", "GaN_N",
                       "SiC", "Diamond", "InP_In", "InP_P"]

        lines.append("  Host        outer_e  Surplus    Bandgap  k_host    E/K")
        lines.append("  " + "─" * 62)
        for name in host_names:
            prefix = name + "_"
            oe = results.get(prefix + "outer_e")
            sur = results.get(prefix + "surplus")
            bg = results.get(prefix + "bandgap")
            kh = results.get(prefix + "k_host")
            ek = results.get(prefix + "ek_host")
            oe_str = fmt(oe) if oe else "?"
            sur_str = fmt(sur) if sur else "—"
            bg_str = fmt(bg) if bg else "—"
            kh_str = fmt(kh) if kh else "—"
            ek_str = fmt(ek) if ek else "—"
            lines.append(f"  {name:<12} {oe_str:>4}     {sur_str:>8}   {bg_str:>6}   {kh_str:>6}   {ek_str:>6}")

        lines.append("")
        lines.append("  Classification counts:")
        lines.append(f"    DONOR:    {fmt(results.get('count_donor', VDR(0)))}")
        lines.append(f"    ACCEPTOR: {fmt(results.get('count_acceptor', VDR(0)))}")
        lines.append(f"    NEUTRAL:  {fmt(results.get('count_neutral', VDR(0)))}")
        lines.append(f"    DEEP:     {fmt(results.get('count_deep', VDR(0)))}")
        lines.append(f"    Total:    {fmt(results.get('total_pairs', VDR(0)))}")

        # Print Si dopant table as example
        lines.append("")
        lines.append("  Si dopant table (corrected E_a):")
        lines.append("  dop_e  Class      k          E_a sph    E_a corr")
        lines.append("  " + "─" * 50)
        for dop_oe in range(0, 9):
            dpfx = "Si_" + f"dop{dop_oe}_"
            cls = results.get(dpfx + "class", "?")
            k = results.get(dpfx + "k")
            ea_s = results.get(dpfx + "ea_sph")
            ea_c = results.get(dpfx + "ea_corr")
            k_str = fmt(k) if k else "—"
            ea_s_str = fmt(ea_s, 1) if ea_s else "—"
            ea_c_str = fmt(ea_c, 1) if ea_c else "—"
            lines.append(f"  {dop_oe}      {cls:<10} {k_str:>10} {ea_s_str:>10} {ea_c_str:>10}")

        lines.append("")
        n = sum(1 for k in results if not k.startswith("_"))
        lines.append(f"  Total outputs: {n}")
        lines.append("=" * 70)
        return lines

