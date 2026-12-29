"""
Gauge-weighted surplus for SM particles.

Each particle has N_max assigning its gauge index:
  N=1 → U(1) cost = sin²(π/8)
  N=2 → SU(2) cost = 1/2
  N=3 → SU(3) cost = 1 - sin²(π/8)

Computes gauge-specific surplus, gauge-weighted boundary moduli
between all particle pairs, and partition-weighted surplus (3:2:1).
"""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from vdr import VDR
from lib.experiment import Experiment
from lib.report import fmt


PARTICLES = [
    "electron", "muon", "tau",
    "up", "down", "strange", "charm", "bottom", "top",
    "w", "z", "higgs",
]


class GaugeWeightedSurplusExperiment(Experiment):

    def run(self, ctx):
        ceiling = ctx["ceiling"]
        e_ch = ctx["e_channel"]
        r_bud = ctx["r_budget"]
        c_u1 = ctx["cost_u1"]
        c_su2 = ctx["cost_su2"]
        c_su3 = ctx["cost_su3"]
        p3 = ctx["partition_3"]
        p2 = ctx["partition_2"]
        p1 = ctx["partition_1"]
        beta = ctx["beta"]

        gauge_costs = {1: c_u1, 2: c_su2, 3: c_su3}

        results = {}

        # Per-particle gauge surplus
        particle_surplus = {}
        for p in PARTICLES:
            nmax_key = f"{p}_nmax"
            nmax = int(ctx[nmax_key].to_fraction())
            cost = gauge_costs.get(nmax, c_su2)

            # Gauge-specific surplus: R_budget - N_max × gauge_cost × e_channel
            gauge_surplus = r_bud - VDR(nmax) * cost * e_ch
            particle_surplus[p] = gauge_surplus
            results[f"gauge_surplus_{p}"] = gauge_surplus
            results[f"nmax_{p}"] = VDR(nmax)

        # Partition-weighted surplus: (3×s_SU3 + 2×s_SU2 + 1×s_U1) / 6
        s_u1 = r_bud - VDR(1) * c_u1 * e_ch
        s_su2 = r_bud - VDR(2) * c_su2 * e_ch
        s_su3 = r_bud - VDR(3) * c_su3 * e_ch
        results["surplus_u1"] = s_u1
        results["surplus_su2"] = s_su2
        results["surplus_su3"] = s_su3

        weighted = (p3 * s_su3 + p2 * s_su2 + p1 * s_u1) / VDR(6)
        results["partition_weighted_surplus"] = weighted

        # Gauge-weighted boundary moduli between all particle pairs
        for i, pa in enumerate(PARTICLES):
            sa = particle_surplus[pa]
            sa_frac = sa.to_fraction()
            if sa_frac <= 0:
                continue
            for pb in PARTICLES[i+1:]:
                sb = particle_surplus[pb]
                sb_frac = sb.to_fraction()
                if sb_frac <= 0:
                    continue
                k_ab = sa / sb
                k_ba = sb / sa
                results[f"k_gauge_{pa}_{pb}"] = k_ab
                results[f"k_gauge_{pb}_{pa}"] = k_ba

                # Compare to mass ratio
                mass_a_key = f"mass_{pa}"
                mass_b_key = f"mass_{pb}"
                if mass_a_key in ctx and mass_b_key in ctx:
                    ma = ctx[mass_a_key]
                    mb = ctx[mass_b_key]
                    if mb.to_fraction() > 0:
                        mass_ratio = ma / mb
                        results[f"mass_ratio_{pa}_{pb}"] = mass_ratio

        # Specific tests: electron/muon gauge modulus vs mass ratio
        if "electron" in particle_surplus and "muon" in particle_surplus:
            se = particle_surplus["electron"]
            sm = particle_surplus["muon"]
            if se.to_fraction() > 0 and sm.to_fraction() > 0:
                # Both are N_max=2, same gauge cost, so k_gauge = 1
                # This confirms: gauge surplus alone cannot distinguish
                # particles with the same N_max
                results["electron_muon_same_nmax"] = "YES"
                results["electron_muon_k_gauge"] = se / sm

        # Test: does k_gauge × some power match mass ratios?
        # For particles with DIFFERENT N_max (e.g., electron vs up quark)
        if "electron" in particle_surplus and "up" in particle_surplus:
            se = particle_surplus["electron"]
            su = particle_surplus["up"]
            if se.to_fraction() > 0 and su.to_fraction() > 0:
                k_e_u = se / su
                results["k_gauge_electron_up"] = k_e_u
                # mass_up/mass_electron
                mr = ctx["mass_up"] / ctx["mass_electron"]
                results["mass_ratio_up_electron"] = mr
                # Test k^n vs mass ratio for n = 1..8
                k_power = k_e_u
                for n in range(1, 9):
                    miss_frac = abs(float((k_power - mr).to_fraction()) / float(mr.to_fraction()))
                    if miss_frac < 0.5:
                        results[f"k_gauge_e_u_pow{n}_miss_pct"] = VDR(int(miss_frac * 10000), 100)
                    k_power = k_power * k_e_u

        return results

    def report(self, results):
        lines = []
        lines.append("=" * 70)
        lines.append("  GAUGE-WEIGHTED SURPLUS")
        lines.append("=" * 70)
        lines.append("")
        lines.append("  Per-gauge-index surplus:")
        lines.append(f"    U(1):  {fmt(results.get('surplus_u1'))}")
        lines.append(f"    SU(2): {fmt(results.get('surplus_su2'))}")
        lines.append(f"    SU(3): {fmt(results.get('surplus_su3'))}")
        lines.append(f"    Partition-weighted (3:2:1): {fmt(results.get('partition_weighted_surplus'))}")
        lines.append("")
        lines.append("  Per-particle gauge surplus:")
        for p in PARTICLES:
            s = results.get(f"gauge_surplus_{p}")
            n = results.get(f"nmax_{p}")
            lines.append(f"    {p:<12} N_max={fmt(n,0)}  surplus={fmt(s)}")
        lines.append("")
        lines.append(f"  e/μ same N_max: {results.get('electron_muon_same_nmax', '—')}")
        lines.append(f"  e/μ k_gauge: {fmt(results.get('electron_muon_k_gauge'))}")
        lines.append(f"  e/u k_gauge: {fmt(results.get('k_gauge_electron_up'))}")
        lines.append(f"  m_u/m_e: {fmt(results.get('mass_ratio_up_electron'))}")
        lines.append("")
        lines.append(f"  Total outputs: {len(results)}")
        lines.append("=" * 70)
        return lines

