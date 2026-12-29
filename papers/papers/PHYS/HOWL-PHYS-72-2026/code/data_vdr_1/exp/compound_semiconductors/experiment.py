"""
Site-specific classification for compound semiconductors.

GaAs: Ga site (outer_e=3), As site (outer_e=5).
A dopant substituting on the Ga site uses host_outer=3.
A dopant substituting on the As site uses host_outer=5.

Computes surplus, boundary modulus, and activation energy for all
dopant outer_e values at each site of each compound host.
"""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from vdr import VDR
from lib.experiment import Experiment
from lib.channel import per_electron_surplus, boundary_modulus, activation_energy, activation_energy_thermal
from lib.report import fmt


COMPOUNDS = [
    ("GaAs", "gaas", "gaas_site_ga_outer", "gaas_site_as_outer", "bandgap_gaas"),
    ("GaN", "gan", "gan_site_ga_outer", "gan_site_n_outer", "bandgap_gan"),
    ("InP", "inp", "inp_site_in_outer", "inp_site_p_outer", "bandgap_inp"),
]

II_VI_COMPOUNDS = [
    ("ZnSe", "znse", "znse_site_zn_outer", "znse_site_se_outer", None),
    ("CdTe", "cdte", "cdte_site_cd_outer", "cdte_site_te_outer", None),
]


class CompoundSemiconductorsExperiment(Experiment):

    def run(self, ctx):
        ceiling_int = int(ctx["ceiling"].to_fraction())
        e_ch = ctx["e_channel"]
        r_bud = ctx["r_budget"]
        beta_sq = ctx["beta_squared"]

        results = {}

        all_compounds = COMPOUNDS + II_VI_COMPOUNDS

        for name, prefix, site_a_key, site_b_key, gap_key in all_compounds:
            site_a = int(ctx[site_a_key].to_fraction())
            site_b = int(ctx[site_b_key].to_fraction())
            results[f"{prefix}_site_a_outer"] = VDR(site_a)
            results[f"{prefix}_site_b_outer"] = VDR(site_b)

            gap = ctx[gap_key] if gap_key and gap_key in ctx else None

            # Surplus at each site
            s_a = per_electron_surplus(site_a, ceiling_int, e_ch, r_bud)
            s_b = per_electron_surplus(site_b, ceiling_int, e_ch, r_bud)
            results[f"{prefix}_surplus_site_a"] = s_a
            results[f"{prefix}_surplus_site_b"] = s_b

            # For each dopant outer_e (1-8), classify at each site
            for dop_e in range(1, 9):
                s_dop = per_electron_surplus(dop_e, ceiling_int, e_ch, r_bud)

                # At site A
                bm_a = boundary_modulus(s_dop, s_a)
                if bm_a["k"] is not None:
                    k_frac = bm_a["k"].to_fraction()
                    if k_frac > 1:
                        dtype_a = "ACCEPTOR"
                    elif k_frac < 1:
                        dtype_a = "DONOR"
                    else:
                        dtype_a = "NEUTRAL"
                    results[f"{prefix}_siteA_dop{dop_e}_k"] = bm_a["k"]
                    results[f"{prefix}_siteA_dop{dop_e}_type"] = dtype_a
                    if gap is not None:
                        ea = activation_energy(bm_a["k"], gap, site_a, beta_sq)
                        results[f"{prefix}_siteA_dop{dop_e}_ea"] = ea
                else:
                    results[f"{prefix}_siteA_dop{dop_e}_type"] = "THERMAL"
                    if gap is not None:
                        ea = activation_energy_thermal(gap, beta_sq)
                        results[f"{prefix}_siteA_dop{dop_e}_ea"] = ea

                # At site B
                bm_b = boundary_modulus(s_dop, s_b)
                if bm_b["k"] is not None:
                    k_frac = bm_b["k"].to_fraction()
                    if k_frac > 1:
                        dtype_b = "ACCEPTOR"
                    elif k_frac < 1:
                        dtype_b = "DONOR"
                    else:
                        dtype_b = "NEUTRAL"
                    results[f"{prefix}_siteB_dop{dop_e}_k"] = bm_b["k"]
                    results[f"{prefix}_siteB_dop{dop_e}_type"] = dtype_b
                    if gap is not None:
                        ea = activation_energy(bm_b["k"], gap, site_b, beta_sq)
                        results[f"{prefix}_siteB_dop{dop_e}_ea"] = ea
                else:
                    results[f"{prefix}_siteB_dop{dop_e}_type"] = "THERMAL"
                    if gap is not None:
                        ea = activation_energy_thermal(gap, beta_sq)
                        results[f"{prefix}_siteB_dop{dop_e}_ea"] = ea

            # Key prediction: Si (outer_e=4) doping GaAs
            # Si on Ga site (host=3): Δe=+1, donor
            # Si on As site (host=5): Δe=-1, acceptor
            results[f"{prefix}_si_on_siteA_type"] = results.get(f"{prefix}_siteA_dop4_type", "—")
            results[f"{prefix}_si_on_siteB_type"] = results.get(f"{prefix}_siteB_dop4_type", "—")

        return results

    def report(self, results):
        lines = []
        lines.append("=" * 70)
        lines.append("  COMPOUND SEMICONDUCTOR SITE-SPECIFIC CLASSIFICATION")
        lines.append("=" * 70)

        all_compounds = COMPOUNDS + II_VI_COMPOUNDS

        for name, prefix, _, _, _ in all_compounds:
            lines.append("")
            lines.append(f"  {name}:")
            sa = results.get(f"{prefix}_site_a_outer")
            sb = results.get(f"{prefix}_site_b_outer")
            lines.append(f"    Site A outer_e={fmt(sa,0)}  surplus={fmt(results.get(f'{prefix}_surplus_site_a'))}")
            lines.append(f"    Site B outer_e={fmt(sb,0)}  surplus={fmt(results.get(f'{prefix}_surplus_site_b'))}")
            lines.append(f"    Si on site A: {results.get(f'{prefix}_si_on_siteA_type', '—')}")
            lines.append(f"    Si on site B: {results.get(f'{prefix}_si_on_siteB_type', '—')}")

            # Show dopant classification table for first compound only
            if prefix == "gaas":
                lines.append(f"    {'dop_e':<6} {'SiteA type':<12} {'SiteA k':<10} {'SiteB type':<12} {'SiteB k'}")
                for dop_e in range(1, 9):
                    ta = results.get(f"{prefix}_siteA_dop{dop_e}_type", "—")
                    ka = results.get(f"{prefix}_siteA_dop{dop_e}_k")
                    tb = results.get(f"{prefix}_siteB_dop{dop_e}_type", "—")
                    kb = results.get(f"{prefix}_siteB_dop{dop_e}_k")
                    lines.append(f"    {dop_e:<6} {ta:<12} {fmt(ka,4) if ka else '—':<10} {tb:<12} {fmt(kb,4) if kb else '—'}")

        lines.append("")
        lines.append(f"  Total outputs: {len(results)}")
        lines.append("=" * 70)
        return lines


