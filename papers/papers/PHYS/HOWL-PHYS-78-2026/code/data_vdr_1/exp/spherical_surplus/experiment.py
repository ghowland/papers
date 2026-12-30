"""
Spherical surplus experiment: computes per-electron surplus, boundary moduli,
activation energies, bandgaps, and effective masses for all outer_e values
across all standard semiconductor hosts.

All constants from imports. Nothing hard-coded.
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from vdr import VDR
from lib.experiment import Experiment
from lib.channel import per_electron_surplus, boundary_modulus, activation_energy, activation_energy_thermal
from lib.report import fmt, miss_pct


class SphericalSurplusExperiment(Experiment):

    def run(self, ctx):
        ceiling_int = int(ctx["ceiling"].to_fraction())
        e_ch = ctx["e_channel"]
        r_bud = ctx["r_budget"]
        beta_sq = ctx["beta_squared"]
        beta = ctx["beta"]

        results = {}

        # Section 1: Surplus for all outer_e 0-8
        for n in range(9):
            s = per_electron_surplus(n, ceiling_int, e_ch, r_bud)
            results[f"surplus_outer_{n}"] = s

        # Section 2: Boundary moduli for all dopant outer_e vs host outer_e=4 (Si)
        host_e = 4
        s_host = results["surplus_outer_4"]
        for dop_e in range(9):
            s_dop = results[f"surplus_outer_{dop_e}"]
            bm = boundary_modulus(s_dop, s_host)
            if bm["k"] is not None:
                results[f"k_dop{dop_e}_host{host_e}"] = bm["k"]
                k_frac = bm["k"].to_fraction()
                if k_frac > 1:
                    mismatch = bm["k"] - VDR(1)
                    results[f"type_dop{dop_e}_host{host_e}"] = "ACCEPTOR"
                elif k_frac < 1:
                    mismatch = VDR(1) - bm["k"]
                    results[f"type_dop{dop_e}_host{host_e}"] = "DONOR"
                else:
                    mismatch = VDR(0)
                    results[f"type_dop{dop_e}_host{host_e}"] = "NEUTRAL"
                results[f"mismatch_dop{dop_e}_host{host_e}"] = mismatch
            else:
                results[f"k_dop{dop_e}_host{host_e}"] = "THERMAL"
                results[f"type_dop{dop_e}_host{host_e}"] = "DEEP"

        # Section 3: Activation energies in Si for known dopants
        hosts = {
            "si": ("bandgap_si", 4),
            "ge": ("bandgap_ge", 4),
            "gaas": ("bandgap_gaas", 4),
            "gan": ("bandgap_gan", 4),
            "sic4h": ("bandgap_sic4h", 4),
            "diamond": ("bandgap_diamond", 4),
            "inp": ("bandgap_inp", 4),
        }

        dopants_si = [
            ("P", 5, "donor"), ("As", 5, "donor"), ("Sb", 5, "donor"),
            ("Bi", 5, "donor"), ("B", 3, "acceptor"), ("Al", 3, "acceptor"),
            ("Ga", 3, "acceptor"), ("In", 3, "acceptor"),
            ("N", 5, "donor"), ("Se", 6, "donor"),
        ]

        si_gap = ctx["bandgap_si"]
        for name, out_e, dtype in dopants_si:
            s_dop = results[f"surplus_outer_{out_e}"]
            bm = boundary_modulus(s_dop, s_host)
            if bm["k"] is not None:
                ea = activation_energy(bm["k"], si_gap, 4, beta_sq)
                results[f"ea_pred_si_{name.lower()}"] = ea
            else:
                ea = activation_energy_thermal(si_gap, beta_sq)
                results[f"ea_pred_si_{name.lower()}"] = ea

        # Section 4: Cross-host activation energies for Δe=±1
        for host_name, (gap_key, host_outer) in hosts.items():
            gap = ctx[gap_key]
            for delta_label, dop_outer in [("donor5", 5), ("acceptor3", 3)]:
                s_dop = results[f"surplus_outer_{dop_outer}"]
                bm = boundary_modulus(s_dop, s_host)
                if bm["k"] is not None:
                    ea = activation_energy(bm["k"], gap, host_outer, beta_sq)
                    results[f"ea_{host_name}_{delta_label}"] = ea

        # Section 5: Bandgap from channel budget
        for n in range(1, 8):
            s_n = results[f"surplus_outer_{n}"]
            s_n1 = results.get(f"surplus_outer_{n+1}")
            if s_n1 is not None:
                delta = s_n - s_n1
                if delta.to_fraction() < 0:
                    delta = VDR(0) - delta
                two_ry_mev = VDR(2) * ctx["rydberg_ev"] * VDR(1000)
                gap_pred = delta * two_ry_mev
                results[f"bandgap_pred_outer_{n}"] = gap_pred

        # Section 6: Effective mass ratio m*/m_e = 1/(k * N * beta)
        for dop_e in range(9):
            k_key = f"k_dop{dop_e}_host{host_e}"
            if k_key in results and isinstance(results[k_key], VDR):
                k_val = results[k_key]
                if k_val.to_fraction() > 0:
                    m_star = VDR(1) / (k_val * VDR(host_e) * beta)
                    results[f"effmass_dop{dop_e}_host{host_e}"] = m_star

        # Section 7: Surplus ratios between adjacent classes
        for n in range(1, 8):
            s_n = results[f"surplus_outer_{n}"]
            s_n1 = results.get(f"surplus_outer_{n+1}")
            if s_n1 is not None and s_n1.to_fraction() > 0:
                ratio = s_n / s_n1
                results[f"surplus_ratio_{n}_{n+1}"] = ratio

        return results

    def report(self, results):
        lines = []
        lines.append("=" * 70)
        lines.append("  SPHERICAL SURPLUS EXPERIMENT")
        lines.append("=" * 70)
        lines.append("")

        # Surplus table
        lines.append("  Surplus by outer_e:")
        for n in range(9):
            s = results.get(f"surplus_outer_{n}")
            lines.append(f"    outer_e={n}: {fmt(s)}")
        lines.append("")

        # Boundary moduli
        lines.append("  Boundary moduli (host outer_e=4):")
        for dop_e in range(9):
            k = results.get(f"k_dop{dop_e}_host4")
            t = results.get(f"type_dop{dop_e}_host4", "")
            k_str = fmt(k) if isinstance(k, VDR) else str(k)
            lines.append(f"    dop_e={dop_e}: k={k_str:<14} type={t}")
        lines.append("")

        # Si activation energies
        lines.append("  Activation energies in Si (predicted):")
        for name in ["p", "as", "sb", "bi", "b", "al", "ga", "in", "n", "se"]:
            ea = results.get(f"ea_pred_si_{name}")
            lines.append(f"    {name.upper():<4}: {fmt(ea, 1)} meV")
        lines.append("")

        # Surplus ratios
        lines.append("  Surplus ratios (adjacent):")
        for n in range(1, 8):
            r = results.get(f"surplus_ratio_{n}_{n+1}")
            if r is not None:
                lines.append(f"    s({n})/s({n+1}) = {fmt(r, 4)}")
            else:
                lines.append(f"    s({n})/s({n+1}) = THERMAL boundary")

        lines.append("")
        lines.append(f"  Total outputs: {len(results)}")
        lines.append("=" * 70)
        return lines

