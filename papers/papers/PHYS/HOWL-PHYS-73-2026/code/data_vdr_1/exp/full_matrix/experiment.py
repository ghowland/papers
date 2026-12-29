"""
Full matrix: all dopant outer_e (1-8) × all hosts × 6 quantities.

Outputs: surplus, k_total, k_screen, k_boundary, E_a_spherical, type.
Total: 8 dopants × 7 hosts × 6 quantities = 336 values.
"""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from vdr import VDR
from lib.experiment import Experiment
from lib.channel import per_electron_surplus, boundary_modulus, activation_energy, activation_energy_thermal
from lib.report import fmt


HOSTS = [
    ("Si", "bandgap_si", 4),
    ("Ge", "bandgap_ge", 4),
    ("GaAs", "bandgap_gaas", 4),
    ("GaN", "bandgap_gan", 4),
    ("SiC_4H", "bandgap_sic4h", 4),
    ("Diamond", "bandgap_diamond", 4),
    ("InP", "bandgap_inp", 4),
]


class FullMatrixExperiment(Experiment):

    def run(self, ctx):
        ceiling_int = int(ctx["ceiling"].to_fraction())
        e_ch = ctx["e_channel"]
        r_bud = ctx["r_budget"]
        beta_sq = ctx["beta_squared"]

        results = {}
        count = 0

        for host_name, gap_key, host_e in HOSTS:
            gap = ctx[gap_key]
            s_host = per_electron_surplus(host_e, ceiling_int, e_ch, r_bud)

            for dop_e in range(1, 9):
                s_dop = per_electron_surplus(dop_e, ceiling_int, e_ch, r_bud)
                prefix = f"{host_name}_dop{dop_e}"

                results[f"{prefix}_surplus"] = s_dop

                # Surplus modulus
                bm = boundary_modulus(s_dop, s_host)
                if bm["k"] is not None:
                    k = bm["k"]
                    results[f"{prefix}_k"] = k
                    k_frac = k.to_fraction()
                    if k_frac > 1:
                        dtype = "ACCEPTOR"
                    elif k_frac < 1:
                        dtype = "DONOR"
                    else:
                        dtype = "NEUTRAL"
                    results[f"{prefix}_type"] = dtype

                    ea = activation_energy(k, gap, host_e, beta_sq)
                    results[f"{prefix}_ea"] = ea
                else:
                    results[f"{prefix}_k"] = "THERMAL"
                    results[f"{prefix}_type"] = "DEEP"
                    ea = activation_energy_thermal(gap, beta_sq)
                    results[f"{prefix}_ea"] = ea

                # Screening modulus
                dop_screen = min(dop_e - 1, ceiling_int - 1) if dop_e > 0 else 0
                host_screen = min(host_e - 1, ceiling_int - 1)
                if host_screen > 0:
                    k_screen = VDR(dop_screen) / VDR(host_screen)
                else:
                    k_screen = VDR(1)
                results[f"{prefix}_k_screen"] = k_screen

                # Boundary modulus
                k_boundary = VDR(host_e) / VDR(dop_e) if dop_e > 0 else VDR(0)
                results[f"{prefix}_k_boundary"] = k_boundary

                count += 1

        results["total_pairs"] = count
        results["total_values"] = count * 6

        return results

    def report(self, results):
        lines = []
        lines.append("=" * 70)
        lines.append("  FULL DOPANT-HOST MATRIX")
        lines.append("=" * 70)
        lines.append("")
        lines.append(f"  Total pairs: {results.get('total_pairs')}")
        lines.append(f"  Total values: {results.get('total_values')}")
        lines.append("")

        # Summary table for Si only
        lines.append("  Si host summary:")
        lines.append(f"  {'dop_e':<6} {'type':<10} {'k':<12} {'k_scr':<8} {'k_bnd':<8} {'E_a meV'}")
        lines.append("  " + "─" * 54)
        for dop_e in range(1, 9):
            prefix = f"Si_dop{dop_e}"
            dtype = results.get(f"{prefix}_type", "—")
            k = results.get(f"{prefix}_k")
            ks = results.get(f"{prefix}_k_screen")
            kb = results.get(f"{prefix}_k_boundary")
            ea = results.get(f"{prefix}_ea")
            k_str = fmt(k, 4) if isinstance(k, VDR) else str(k)
            lines.append(f"  {dop_e:<6} {dtype:<10} {k_str:<12} {fmt(ks,3):<8} {fmt(kb,3):<8} {fmt(ea,1)}")

        lines.append("")

        # Count by type across all hosts
        donors = 0
        acceptors = 0
        neutral = 0
        deep = 0
        for key, val in results.items():
            if key.endswith("_type"):
                if val == "DONOR":
                    donors += 1
                elif val == "ACCEPTOR":
                    acceptors += 1
                elif val == "NEUTRAL":
                    neutral += 1
                elif val == "DEEP":
                    deep += 1

        lines.append(f"  Classification totals (all hosts):")
        lines.append(f"    DONOR:    {donors}")
        lines.append(f"    ACCEPTOR: {acceptors}")
        lines.append(f"    NEUTRAL:  {neutral}")
        lines.append(f"    DEEP:     {deep}")

        lines.append("")
        lines.append(f"  Total outputs: {len(results)}")
        lines.append("=" * 70)
        return lines

