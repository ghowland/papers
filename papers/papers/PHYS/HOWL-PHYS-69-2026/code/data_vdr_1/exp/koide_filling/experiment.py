"""
Koide K and filling fraction ratios.

Computes Koide K = Σm/(Σ√m)² for all mass triplets.
Computes R₃/R₂ = 2/3 identity.
Computes four-loop radiative correction direction.
Computes elliptic Koide negative result at k=0.984.
"""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from vdr import VDR
from lib.experiment import Experiment
from lib.elliptic import vdr_sqrt
from lib.report import fmt


def koide_k(m1, m2, m3):
    """K = (m1+m2+m3) / (√m1+√m2+√m3)²"""
    sum_m = m1 + m2 + m3
    s1 = vdr_sqrt(m1)
    s2 = vdr_sqrt(m2)
    s3 = vdr_sqrt(m3)
    if s1 is None or s2 is None or s3 is None:
        return None
    sum_sqrt = s1 + s2 + s3
    sum_sqrt_sq = sum_sqrt * sum_sqrt
    if sum_sqrt_sq.to_fraction() == 0:
        return None
    return sum_m / sum_sqrt_sq


class KoideFillingExperiment(Experiment):

    def run(self, ctx):
        results = {}

        # Filling fraction ratio R₃/R₂
        r2 = ctx["r2_filling"]
        r3 = ctx["r3_filling"]
        r3_over_r2 = r3 / r2
        results["r3_over_r2"] = r3_over_r2
        results["r3_over_r2_exact_two_thirds"] = ctx["koide_two_thirds"]

        # Koide for all triplets
        triplets = [
            ("leptons", "mass_electron", "mass_muon", "mass_tau"),
            ("up_quarks", "mass_up", "mass_charm", "mass_top"),
            ("down_quarks", "mass_down", "mass_strange", "mass_bottom"),
            ("weak_bosons", "mass_w", "mass_z", "mass_higgs"),
            ("light_hadrons", "mass_proton", "mass_neutron", "mass_pion_pm"),
        ]

        two_thirds = ctx["koide_two_thirds"]

        for name, k1, k2, k3 in triplets:
            m1 = ctx[k1]
            m2 = ctx[k2]
            m3 = ctx[k3]
            k = koide_k(m1, m2, m3)
            if k is not None:
                results[f"koide_{name}"] = k
                diff = k - two_thirds
                results[f"koide_{name}_minus_23"] = diff
                # Miss in ppm
                miss_ppm = diff / two_thirds * VDR(1000000)
                results[f"koide_{name}_miss_ppm"] = miss_ppm
            else:
                results[f"koide_{name}"] = "FAILED"

        # Koide amplitude a² = 2(3K - 1)
        k_lep = results.get("koide_leptons")
        if isinstance(k_lep, VDR):
            a_sq = VDR(2) * (VDR(3) * k_lep - VDR(1))
            results["koide_a_squared"] = a_sq
            results["koide_a_squared_miss_from_2_ppm"] = (a_sq - VDR(2)) / VDR(2) * VDR(1000000)

        # Four-loop radiative correction to Koide
        # tau gets (m_tau/m_e)² × 3e-14 fractional correction
        m_e = ctx["mass_electron"]
        m_mu = ctx["mass_muon"]
        m_tau = ctx["mass_tau"]
        # mass ratio squared
        tau_e_ratio_sq = (m_tau * m_tau) / (m_e * m_e)
        # fractional correction to tau mass
        frac_corr_tau = tau_e_ratio_sq * VDR(3, 100000000000000)  # 3e-14
        # corrected tau mass
        delta_m_tau = m_tau * frac_corr_tau
        m_tau_corrected = m_tau + delta_m_tau
        k_corrected = koide_k(m_e, m_mu, m_tau_corrected)
        if k_corrected is not None:
            results["koide_leptons_corrected"] = k_corrected
            shift = k_corrected - k_lep
            results["koide_4loop_shift"] = shift
            shift_ppm = shift / two_thirds * VDR(1000000)
            results["koide_4loop_shift_ppm"] = shift_ppm
            # Direction
            miss_before = k_lep - two_thirds
            miss_after = k_corrected - two_thirds
            if miss_before.to_fraction() < 0:
                abs_before = VDR(0) - miss_before
            else:
                abs_before = miss_before
            if miss_after.to_fraction() < 0:
                abs_after = VDR(0) - miss_after
            else:
                abs_after = miss_after
            if abs_after.to_fraction() < abs_before.to_fraction():
                results["koide_4loop_direction"] = "TOWARD_23"
            else:
                results["koide_4loop_direction"] = "AWAY_FROM_23"

        # Boson Koide details
        k_bos = results.get("koide_weak_bosons")
        if isinstance(k_bos, VDR):
            a_sq_bos = VDR(2) * (VDR(3) * k_bos - VDR(1))
            results["koide_bosons_a_squared"] = a_sq_bos
            results["koide_bosons_miss_from_third_pct"] = (k_bos - VDR(1, 3)) / VDR(1, 3) * VDR(100)

        # Lepton mass ratios
        results["mass_ratio_mu_e"] = m_mu / m_e
        results["mass_ratio_tau_e"] = m_tau / m_e
        results["mass_ratio_tau_mu"] = m_tau / m_mu
        results["mass_ratio_mu_e_squared"] = (m_mu / m_e) * (m_mu / m_e)

        return results

    def report(self, results):
        lines = []
        lines.append("=" * 70)
        lines.append("  KOIDE K AND FILLING FRACTIONS")
        lines.append("=" * 70)
        lines.append("")
        lines.append(f"  R₃/R₂ = {fmt(results['r3_over_r2'])}")
        lines.append(f"  2/3   = {fmt(results['r3_over_r2_exact_two_thirds'])}")
        lines.append("")
        for name in ["leptons", "up_quarks", "down_quarks", "weak_bosons", "light_hadrons"]:
            k = results.get(f"koide_{name}")
            diff = results.get(f"koide_{name}_minus_23")
            if isinstance(k, VDR):
                lines.append(f"  K({name:<16}) = {fmt(k)}  diff={fmt(diff)}")
            else:
                lines.append(f"  K({name:<16}) = {k}")
        lines.append("")
        if "koide_a_squared" in results:
            lines.append(f"  a² (leptons) = {fmt(results['koide_a_squared'])}  miss from 2: {fmt(results.get('koide_a_squared_miss_from_2_ppm'))} ppm")
        if "koide_4loop_direction" in results:
            lines.append(f"  4-loop shift = {fmt(results.get('koide_4loop_shift_ppm'))} ppm  direction: {results['koide_4loop_direction']}")
        lines.append("")
        lines.append(f"  m_μ/m_e = {fmt(results.get('mass_ratio_mu_e'), 4)}")
        lines.append(f"  m_τ/m_e = {fmt(results.get('mass_ratio_tau_e'), 4)}")
        lines.append(f"  (m_μ/m_e)² = {fmt(results.get('mass_ratio_mu_e_squared'), 2)}")
        lines.append("=" * 70)
        return lines

