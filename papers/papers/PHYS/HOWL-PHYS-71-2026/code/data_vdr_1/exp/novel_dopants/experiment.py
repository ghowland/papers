"""
Novel dopant candidates: scan all hosts for dopant-host pairs that are
DONOR or ACCEPTOR (not DEEP) with corrected E_a < 100 meV.
Report candidates that are not standard dopants.
"""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from vdr import VDR
from lib.experiment import Experiment
from lib.channel import per_electron_surplus, activation_energy_thermal
from lib.elliptic import elliptic_k_agm, elliptic_e_series
from lib.report import fmt


STANDARD_DOPANTS = {
    "Si":      {5: "P/As/Sb", 3: "B/Al/Ga/In"},
    "Ge":      {5: "P/As/Sb", 3: "B/Al/Ga"},
    "GaAs_Ga": {4: "Si/Ge/Sn", 2: "Be/Zn/Mg"},
    "GaAs_As": {4: "C", 6: "S/Se/Te"},
    "GaN_Ga":  {4: "Si", 2: "Mg/Be/Zn"},
    "GaN_N":   {6: "O/S/Te"},
    "SiC":     {5: "N/P", 3: "Al/B"},
    "Diamond": {5: "P/N", 3: "B"},
    "InP_In":  {4: "Si/Sn", 2: "Zn/Mg/Cd/Be"},
    "InP_P":   {6: "S/Se/Te"},
}


class NovelDopantsExperiment(Experiment):

    def run(self, ctx):
        beta_sq = ctx["beta_squared"]
        pi_vdr = ctx["pi_num"]
        ceiling = 6
        r_budget = ctx["r_budget"]
        e_ch = ctx["e_channel"]
        threshold = ctx["ea_threshold_shallow"]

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
            {"name": "Si",      "bandgap": ctx["bandgap_si"],      "outer_e": 4, "k_host": VDR(995, 1000)},
            {"name": "Ge",      "bandgap": ctx["bandgap_ge"],      "outer_e": 4, "k_host": _load_k_host("ge_doping", "k_host")},
            {"name": "GaAs_Ga", "bandgap": ctx["bandgap_gaas"],    "outer_e": 3, "k_host": _load_k_host("gaas_doping", "k_host_ga")},
            {"name": "GaAs_As", "bandgap": ctx["bandgap_gaas"],    "outer_e": 5, "k_host": None},
            {"name": "GaN_Ga",  "bandgap": ctx["bandgap_gan"],     "outer_e": 3, "k_host": _load_k_host("gan_doping", "k_host_ga")},
            {"name": "GaN_N",   "bandgap": ctx["bandgap_gan"],     "outer_e": 5, "k_host": None},
            {"name": "SiC",     "bandgap": ctx["bandgap_sic4h"],   "outer_e": 4, "k_host": _load_k_host("sic_doping", "k_host")},
            {"name": "Diamond", "bandgap": ctx["bandgap_diamond"], "outer_e": 4, "k_host": None},
            {"name": "InP_In",  "bandgap": ctx["bandgap_inp"],     "outer_e": 3, "k_host": _load_k_host("inp_doping", "k_host_in")},
            {"name": "InP_P",   "bandgap": ctx["bandgap_inp"],     "outer_e": 5, "k_host": None},
        ]

        results = {}
        candidates = []
        candidate_idx = 0

        for h in hosts:
            host_surplus = per_electron_surplus(h["outer_e"], ceiling, e_ch, r_budget)
            if host_surplus.to_fraction() <= 0:
                continue

            ek_host = None
            if h["k_host"] is not None:
                k_sq = h["k_host"] * h["k_host"]
                e_val, _ee = elliptic_e_series(k_sq, pi_vdr)
                k_val, _ke = elliptic_k_agm(k_sq, pi_vdr)
                ek_host = e_val / k_val

            standard = STANDARD_DOPANTS.get(h["name"], {})

            for dop_oe in range(0, 9):
                dop_surplus = per_electron_surplus(dop_oe, ceiling, e_ch, r_budget)
                if dop_surplus.to_fraction() < 0:
                    continue

                k = dop_surplus / host_surplus
                k_frac = float(k.to_fraction())
                if abs(k_frac - 1.0) < 1e-12:
                    continue

                if k_frac < 1:
                    cls = "DONOR"
                    delta_k = VDR(1) - k
                else:
                    cls = "ACCEPTOR"
                    delta_k = k - VDR(1)

                ea_sph = activation_energy_thermal(h["bandgap"], beta_sq) * delta_k

                # Apply correction if available
                if ek_host is not None:
                    ea_final = ea_sph * ek_host
                else:
                    ea_final = ea_sph

                ea_val = float(ea_final.to_fraction())
                thresh_val = float(threshold.to_fraction())

                if ea_val < thresh_val and ea_val > 0:
                    is_standard = dop_oe in standard
                    if not is_standard:
                        prefix = f"cand_{candidate_idx}_"
                        results[prefix + "host"] = h["name"]
                        results[prefix + "dop_oe"] = VDR(dop_oe)
                        results[prefix + "class"] = cls
                        results[prefix + "ea_corr"] = ea_final
                        results[prefix + "ea_sph"] = ea_sph
                        results[prefix + "k"] = k
                        results[prefix + "has_correction"] = VDR(1) if ek_host else VDR(0)
                        candidate_idx = candidate_idx + 1

        results["candidate_count"] = VDR(candidate_idx)
        return results

    def report(self, results):
        lines = []
        lines.append("=" * 70)
        lines.append("  NOVEL DOPANT CANDIDATES — E_a < 100 meV, NON-STANDARD")
        lines.append("=" * 70)
        lines.append("")
        cc = results.get("candidate_count", VDR(0))
        lines.append(f"  Candidates found: {fmt(cc)}")
        lines.append("")
        lines.append("  Host        dop_e  Class      E_a corr   E_a sph    k          Corrected?")
        lines.append("  " + "─" * 68)
        count = int(float(cc.to_fraction()))
        for i in range(count):
            prefix = f"cand_{i}_"
            host = results.get(prefix + "host", "?")
            doe = results.get(prefix + "dop_oe")
            cls = results.get(prefix + "class", "?")
            ea_c = results.get(prefix + "ea_corr")
            ea_s = results.get(prefix + "ea_sph")
            k = results.get(prefix + "k")
            hc = results.get(prefix + "has_correction")
            doe_str = fmt(doe) if doe else "?"
            ea_c_str = fmt(ea_c, 1) if ea_c else "—"
            ea_s_str = fmt(ea_s, 1) if ea_s else "—"
            k_str = fmt(k) if k else "—"
            hc_str = "YES" if hc and float(hc.to_fraction()) > 0 else "NO"
            lines.append(f"  {host:<12} {doe_str:>3}    {cls:<10} {ea_c_str:>8}   {ea_s_str:>8}   {k_str:>10} {hc_str:>6}")
        lines.append("")
        n = sum(1 for k in results if not k.startswith("_"))
        lines.append(f"  Total outputs: {n}")
        lines.append("=" * 70)
        return lines

