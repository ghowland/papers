"""
DAG structural feature moduli.

Three DAG features: edge (U(1), N=1), soliton-state (SU(2), N=2),
sibling-structure (SU(3), N=3).

Computes:
  k_edge = R₂/R₁ = π/4
  k_soliton = surplus(N=2) / surplus(N=1)
  k_sibling = surplus(N=3) / surplus(N=2)
  Product of DAG moduli
  Three plane moduli from C(D,2) = 3

Tests products against K₈₁/π and K₈₃/π.
"""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from vdr import VDR
from lib.experiment import Experiment
from lib.channel import per_electron_surplus
from lib.elliptic import elliptic_k_agm
from lib.report import fmt


class DagModuliExperiment(Experiment):

    def run(self, ctx):
        ceiling_int = int(ctx["ceiling"].to_fraction())
        e_ch = ctx["e_channel"]
        r_bud = ctx["r_budget"]
        r2 = ctx["r2_filling"]
        r3 = ctx["r3_filling"]
        r4 = ctx["r4_filling"]
        pi = ctx["pi_num"]
        k81 = ctx["k81_extracted"]
        k83 = ctx["k83_extracted"]

        results = {}

        # DAG feature moduli
        # k_edge = R₂/R₁ = π/4 / 1 = π/4
        k_edge = r2  # R₂ = π/4, R₁ = 1
        results["k_edge"] = k_edge
        results["k_edge_note"] = "R₂/R₁ = π/4 = β"

        # Surpluses at gauge indices
        s1 = per_electron_surplus(1, ceiling_int, e_ch, r_bud)
        s2 = per_electron_surplus(2, ceiling_int, e_ch, r_bud)
        s3 = per_electron_surplus(3, ceiling_int, e_ch, r_bud)
        results["surplus_N1"] = s1
        results["surplus_N2"] = s2
        results["surplus_N3"] = s3

        # k_soliton = s(2)/s(1)
        k_soliton = s2 / s1
        results["k_soliton"] = k_soliton

        # k_sibling = s(3)/s(2)
        k_sibling = s3 / s2
        results["k_sibling"] = k_sibling

        # Product of all three
        k_product = k_edge * k_soliton * k_sibling
        results["k_product_all"] = k_product

        # Pairwise products
        results["k_edge_x_soliton"] = k_edge * k_soliton
        results["k_edge_x_sibling"] = k_edge * k_sibling
        results["k_soliton_x_sibling"] = k_soliton * k_sibling

        # Compare to K₈₁/π and K₈₃/π
        K81, _ = elliptic_k_agm(k81 * k81, pi, iterations=15)
        K83, _ = elliptic_k_agm(k83 * k83, pi, iterations=15)

        if K81 is not None:
            K81_pi = K81 / pi
            results["K81_over_pi"] = K81_pi

            # Test products against K81/π
            for name, val in [("k_product_all", k_product),
                              ("k_edge_x_soliton", k_edge * k_soliton),
                              ("k_soliton_x_sibling", k_soliton * k_sibling),
                              ("k_edge", k_edge),
                              ("k_soliton", k_soliton),
                              ("k_sibling", k_sibling)]:
                if K81_pi.to_fraction() != 0:
                    miss = (val - K81_pi) / K81_pi * VDR(100)
                    results[f"{name}_vs_K81pi_miss_pct"] = miss

        if K83 is not None:
            K83_pi = K83 / pi
            results["K83_over_pi"] = K83_pi

            for name, val in [("k_product_all", k_product),
                              ("k_edge_x_soliton", k_edge * k_soliton),
                              ("k_soliton_x_sibling", k_soliton * k_sibling),
                              ("k_edge", k_edge),
                              ("k_soliton", k_soliton),
                              ("k_sibling", k_sibling)]:
                if K83_pi.to_fraction() != 0:
                    miss = (val - K83_pi) / K83_pi * VDR(100)
                    results[f"{name}_vs_K83pi_miss_pct"] = miss

        # Three plane moduli from C(D,2) = 3
        # Each plane corresponds to a partition element {3,2,1}
        # Plane modulus = surplus at that partition level / total surplus
        s_total = s1 + s2 + s3
        if s_total.to_fraction() > 0:
            results["plane_modulus_N3"] = s3 / s_total
            results["plane_modulus_N2"] = s2 / s_total
            results["plane_modulus_N1"] = s1 / s_total

        # Filling fraction ratios as moduli
        results["r3_over_r2"] = r3 / r2  # = 2/3
        results["r4_over_r3"] = r4 / r3  # = 3π/16 / (π/6) = 9/8... no, computed
        results["r4_over_r2"] = r4 / r2

        return results

    def report(self, results):
        lines = []
        lines.append("=" * 70)
        lines.append("  DAG STRUCTURAL FEATURE MODULI")
        lines.append("=" * 70)
        lines.append("")
        lines.append(f"  k_edge (R₂/R₁ = β):  {fmt(results.get('k_edge'))}")
        lines.append(f"  k_soliton (s2/s1):    {fmt(results.get('k_soliton'))}")
        lines.append(f"  k_sibling (s3/s2):    {fmt(results.get('k_sibling'))}")
        lines.append(f"  Product (all three):  {fmt(results.get('k_product_all'))}")
        lines.append("")
        lines.append(f"  K₈₁/π = {fmt(results.get('K81_over_pi'))}")
        lines.append(f"  K₈₃/π = {fmt(results.get('K83_over_pi'))}")
        lines.append("")
        lines.append("  DAG products vs topology K/π:")
        for name in ["k_product_all", "k_edge_x_soliton", "k_soliton_x_sibling",
                      "k_edge", "k_soliton", "k_sibling"]:
            m81 = results.get(f"{name}_vs_K81pi_miss_pct")
            m83 = results.get(f"{name}_vs_K83pi_miss_pct")
            lines.append(f"    {name:<25} vs K81/π: {fmt(m81,1)+'%' if m81 else '—':<10} vs K83/π: {fmt(m83,1)+'%' if m83 else '—'}")
        lines.append("")
        lines.append("  Plane moduli (from C(3,2)=3 planes):")
        lines.append(f"    N=3: {fmt(results.get('plane_modulus_N3'))}")
        lines.append(f"    N=2: {fmt(results.get('plane_modulus_N2'))}")
        lines.append(f"    N=1: {fmt(results.get('plane_modulus_N1'))}")
        lines.append("")
        lines.append(f"  R₃/R₂ = {fmt(results.get('r3_over_r2'))}")
        lines.append(f"  R₄/R₃ = {fmt(results.get('r4_over_r3'))}")
        lines.append(f"  R₄/R₂ = {fmt(results.get('r4_over_r2'))}")
        lines.append("")
        lines.append(f"  Total outputs: {len(results)}")
        lines.append("=" * 70)
        return lines


