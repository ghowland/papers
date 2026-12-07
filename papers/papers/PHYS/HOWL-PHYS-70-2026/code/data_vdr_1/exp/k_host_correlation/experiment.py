"""
k_host correlation: collect k_host from all host experiments,
plot against lattice constant to test PHYS-69 prediction 1.
Lattice constants in picometers (Angstroms * 1000).
"""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from vdr import VDR
from lib.experiment import Experiment
from lib.elliptic import elliptic_k_agm, elliptic_e_series
from lib.report import fmt, miss_pct


def find_k_host_from_target(target_ek, pi_vdr):
    best_k = VDR(0)
    best_miss = VDR(1000000)
    for ki in range(900, 1000):
        k_test = VDR(ki, 1000)
        k_sq = k_test * k_test
        e_val = elliptic_e_series(k_sq, pi_vdr)
        k_val = elliptic_k_agm(k_sq, pi_vdr)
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


class KHostCorrelationExperiment(Experiment):

    def run(self, ctx):
        pi_vdr = ctx["pi_num"]

        # Lattice constants in pm (angstrom * 1000 stored as integer pm)
        hosts = [
            {"name": "Si",      "lattice": ctx["lattice_si"],      "k_host": ctx["k_host_si"]},
        ]

        results = {}

        # Import k_host from other experiments if available
        # These come from the output of prior experiments via import resolution
        # Load k_host values directly from result files (optional)
        import json as _json
        exp_root = os.path.join(os.path.dirname(__file__), "..")
        imported_hosts = [
            ("Ge",      "lattice_ge",      "ge_doping",      "k_host"),
            ("GaAs",    "lattice_gaas",    "gaas_doping",    "k_host_ga"),
            ("GaN",     "lattice_gan",     "gan_doping",     "k_host_ga"),
            ("SiC",     "lattice_sic",     "sic_doping",     "k_host"),
            ("Diamond", "lattice_diamond", "diamond_doping", "k_host"),
            ("InP",     "lattice_inp",     "inp_doping",     "k_host_in"),
        ]

        for name, lat_key, exp_name, result_key in imported_hosts:
            lat = ctx.get(lat_key)
            if lat is None:
                continue
            result_path = os.path.join(exp_root, exp_name, "out", "results.json")
            if not os.path.exists(result_path):
                continue
            with open(result_path) as _f:
                rdata = _json.load(_f)
            raw = rdata.get(result_key)
            if raw is None:
                continue
            if isinstance(raw, dict):
                kh = VDR(raw["v"], raw["d"], raw.get("r", 0))
            else:
                continue
            hosts.append({"name": name, "lattice": lat, "k_host": kh})

        # Store all host data
        for h in hosts:
            prefix = h["name"] + "_"
            results[prefix + "lattice"] = h["lattice"]
            results[prefix + "k_host"] = h["k_host"]

            # Compute E/K at k_host
            k_sq = h["k_host"] * h["k_host"]
            e_val, _ee = elliptic_e_series(k_sq, pi_vdr)
            k_val, _ke = elliptic_k_agm(k_sq, pi_vdr)
            ek = e_val / k_val
            results[prefix + "ek"] = ek

        results["host_count"] = VDR(len(hosts))

        # Correlation test: does k_host increase with lattice constant?
        # Sort by lattice constant and check monotonicity
        if len(hosts) >= 3:
            sorted_hosts = sorted(hosts, key=lambda h: float(h["lattice"].to_fraction()))
            monotone_up = True
            monotone_down = True
            for i in range(1, len(sorted_hosts)):
                k_prev = float(sorted_hosts[i-1]["k_host"].to_fraction())
                k_curr = float(sorted_hosts[i]["k_host"].to_fraction())
                if k_curr < k_prev:
                    monotone_up = False
                if k_curr > k_prev:
                    monotone_down = False
            if monotone_up:
                results["correlation"] = "POSITIVE_MONOTONE"
            elif monotone_down:
                results["correlation"] = "NEGATIVE_MONOTONE"
            else:
                results["correlation"] = "NON_MONOTONE"

            # Store sorted order
            for i, h in enumerate(sorted_hosts):
                results[f"sorted_{i}_name"] = h["name"]
                results[f"sorted_{i}_lattice"] = h["lattice"]
                results[f"sorted_{i}_k_host"] = h["k_host"]

        # Ratio test: k_host(X) / k_host(Si) vs lattice(X) / lattice(Si)
        si_k = float(ctx["k_host_si"].to_fraction())
        si_lat = float(ctx["lattice_si"].to_fraction())
        for h in hosts:
            if h["name"] == "Si":
                continue
            prefix = h["name"] + "_"
            h_k = float(h["k_host"].to_fraction())
            h_lat = float(h["lattice"].to_fraction())
            k_ratio = h_k / si_k
            lat_ratio = h_lat / si_lat
            results[prefix + "k_ratio_to_si"] = VDR(int(k_ratio * 1000000), 1000000)
            results[prefix + "lat_ratio_to_si"] = VDR(int(lat_ratio * 1000000), 1000000)

        return results

    def report(self, results):
        lines = []
        lines.append("=" * 70)
        lines.append("  k_HOST CORRELATION WITH LATTICE CONSTANT")
        lines.append("=" * 70)
        lines.append("")
        hc = results.get("host_count")
        lines.append(f"  Hosts with k_host: {fmt(hc) if hc else '?'}")
        lines.append("")
        lines.append("  Host       Lattice (pm)  k_host    E/K(k_host)")
        lines.append("  " + "─" * 50)

        host_names = ["Si", "Ge", "GaAs", "GaN", "SiC", "Diamond", "InP"]
        for name in host_names:
            prefix = name + "_"
            lat = results.get(prefix + "lattice")
            kh = results.get(prefix + "k_host")
            ek = results.get(prefix + "ek")
            if lat is not None and kh is not None:
                lines.append(f"  {name:<10} {fmt(lat):>10}    {fmt(kh)}    {fmt(ek) if ek else '—'}")

        corr = results.get("correlation")
        if corr:
            lines.append("")
            lines.append(f"  Correlation: {corr}")

        lines.append("")
        lines.append("  Ratios to Si:")
        lines.append("  Host       k/k_Si        a/a_Si")
        lines.append("  " + "─" * 36)
        for name in host_names:
            if name == "Si":
                continue
            prefix = name + "_"
            kr = results.get(prefix + "k_ratio_to_si")
            lr = results.get(prefix + "lat_ratio_to_si")
            if kr is not None:
                lines.append(f"  {name:<10} {fmt(kr)}      {fmt(lr)}")

        lines.append("")
        n = sum(1 for k in results if not k.startswith("_"))
        lines.append(f"  Total outputs: {n}")
        lines.append("=" * 70)
        return lines

