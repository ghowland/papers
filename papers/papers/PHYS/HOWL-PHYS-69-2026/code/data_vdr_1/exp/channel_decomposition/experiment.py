"""
Per-channel-type modulus decomposition.

Decomposes the boundary modulus into its channel-type components:
  k_screen = screening(dop) / screening(host)
  k_boundary = boundary(dop) / boundary(host) = n_host / n_dop
  k_compound = k_screen × k_boundary

Tests whether k_compound correlates better with measured activation
energies than the single surplus modulus k = surplus(dop)/surplus(host).
"""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from vdr import VDR
from lib.experiment import Experiment
from lib.channel import per_electron_surplus, boundary_modulus, activation_energy
from lib.report import fmt, miss_pct


DOPANTS = [
    ("P", 5, "ea_si_p"), ("As", 5, "ea_si_as"), ("Sb", 5, "ea_si_sb"),
    ("Bi", 5, "ea_si_bi"), ("B", 3, "ea_si_b"), ("Al", 3, "ea_si_al"),
    ("Ga", 3, "ea_si_ga"), ("In", 3, "ea_si_in"),
]


class ChannelDecompositionExperiment(Experiment):

    def run(self, ctx):
        ceiling_int = int(ctx["ceiling"].to_fraction())
        e_ch = ctx["e_channel"]
        r_bud = ctx["r_budget"]
        beta_sq = ctx["beta_squared"]
        si_gap = ctx["bandgap_si"]
        host_e = 4

        results = {}

        # Host channel components
        host_screen = min(host_e - 1, ceiling_int - 1)
        host_boundary_inv = host_e  # 1/boundary = n
        results["host_screening"] = VDR(host_screen)
        results["host_boundary_inv"] = VDR(host_boundary_inv)

        s_host = per_electron_surplus(host_e, ceiling_int, e_ch, r_bud)
        results["host_surplus"] = s_host

        for name, dop_e, ea_key in DOPANTS:
            # Channel components for dopant
            dop_screen = min(dop_e - 1, ceiling_int - 1) if dop_e > 0 else 0
            dop_boundary_inv = dop_e if dop_e > 0 else 1

            # Per-channel moduli
            if host_screen > 0:
                k_screen = VDR(dop_screen) / VDR(host_screen)
            else:
                k_screen = VDR(1)
            k_boundary = VDR(host_e) / VDR(dop_e) if dop_e > 0 else VDR(0)
            k_compound = k_screen * k_boundary

            results[f"k_screen_{name}"] = k_screen
            results[f"k_boundary_{name}"] = k_boundary
            results[f"k_compound_{name}"] = k_compound

            # Surplus modulus for comparison
            s_dop = per_electron_surplus(dop_e, ceiling_int, e_ch, r_bud)
            bm = boundary_modulus(s_dop, s_host)
            if bm["k"] is not None:
                results[f"k_surplus_{name}"] = bm["k"]

            # Activation energies from each modulus
            ea_measured = ctx[ea_key]
            results[f"ea_measured_{name}"] = ea_measured

            # From surplus modulus (standard)
            if bm["k"] is not None:
                ea_surplus = activation_energy(bm["k"], si_gap, host_e, beta_sq)
                results[f"ea_surplus_{name}"] = ea_surplus
                results[f"miss_surplus_{name}_pct"] = miss_pct(ea_surplus, ea_measured)

            # From compound modulus
            k_c_frac = k_compound.to_fraction()
            if k_c_frac != 0:
                if k_c_frac > 1:
                    mismatch_c = k_compound - VDR(1)
                elif k_c_frac < 1:
                    mismatch_c = VDR(1) - k_compound
                else:
                    mismatch_c = VDR(0)
                ea_compound = si_gap * mismatch_c * beta_sq / VDR(host_e)
                results[f"ea_compound_{name}"] = ea_compound
                results[f"miss_compound_{name}_pct"] = miss_pct(ea_compound, ea_measured)

            # From screen modulus only
            k_s_frac = k_screen.to_fraction()
            if k_s_frac > 1:
                mismatch_s = k_screen - VDR(1)
            elif k_s_frac < 1:
                mismatch_s = VDR(1) - k_screen
            else:
                mismatch_s = VDR(0)
            ea_screen = si_gap * mismatch_s * beta_sq / VDR(host_e)
            results[f"ea_screen_{name}"] = ea_screen
            results[f"miss_screen_{name}_pct"] = miss_pct(ea_screen, ea_measured)

        # Note: k_screen for acceptors (outer_e=3) in Si (outer_e=4):
        # screening(3) = min(2, 5) = 2, screening(4) = min(3, 5) = 3
        # k_screen = 2/3 = Koide K
        results["koide_connection_k_screen_acceptor"] = VDR(2, 3)

        return results

    def report(self, results):
        lines = []
        lines.append("=" * 70)
        lines.append("  CHANNEL DECOMPOSITION EXPERIMENT")
        lines.append("=" * 70)
        lines.append("")
        lines.append(f"  Note: k_screen for acceptors (outer_e=3) in Si = 2/3 = Koide K")
        lines.append("")

        lines.append(f"  {'Dopant':<6} {'k_scr':<8} {'k_bnd':<8} {'k_cmp':<8} {'k_sur':<8} "
                     f"{'Ea_sur':<8} {'Ea_cmp':<8} {'Ea_meas':<8} {'miss_s':<8} {'miss_c'}")
        lines.append("  " + "─" * 78)

        for name, dop_e, ea_key in DOPANTS:
            ks = results.get(f"k_screen_{name}")
            kb = results.get(f"k_boundary_{name}")
            kc = results.get(f"k_compound_{name}")
            ksr = results.get(f"k_surplus_{name}")
            ea_s = results.get(f"ea_surplus_{name}")
            ea_c = results.get(f"ea_compound_{name}")
            ea_m = results.get(f"ea_measured_{name}")
            ms = results.get(f"miss_surplus_{name}_pct")
            mc = results.get(f"miss_compound_{name}_pct")
            lines.append(
                f"  {name:<6} {fmt(ks,3):<8} {fmt(kb,3):<8} {fmt(kc,3):<8} {fmt(ksr,3):<8} "
                f"{fmt(ea_s,1):<8} {fmt(ea_c,1):<8} {fmt(ea_m,0):<8} "
                f"{fmt(ms,0)+'%' if ms else '—':<8} {fmt(mc,0)+'%' if mc else '—'}"
            )

        lines.append("")
        lines.append(f"  Total outputs: {len(results)}")
        lines.append("=" * 70)
        return lines

