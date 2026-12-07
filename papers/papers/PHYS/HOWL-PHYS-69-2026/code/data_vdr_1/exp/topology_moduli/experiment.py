"""
Topology-specific moduli: K(k) and E(k) at k₈₁ and k₈₃ via VDR AGM.

Computes K/π ratios, complementary moduli, Legendre identity verification.
"""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from vdr import VDR
from lib.experiment import Experiment
from lib.elliptic import elliptic_k_agm, elliptic_e_series, vdr_sqrt
from lib.report import fmt


class TopologyModuliExperiment(Experiment):

    def run(self, ctx):
        pi = ctx["pi_num"]
        k81 = ctx["k81_extracted"]
        k83 = ctx["k83_extracted"]

        results = {}

        for label, k_val in [("81", k81), ("83", k83)]:
            k_sq = k_val * k_val
            results[f"k{label}"] = k_val
            results[f"k{label}_squared"] = k_sq
            results[f"one_minus_k{label}"] = VDR(1) - k_val

            # K(k) via AGM
            K_val, info = elliptic_k_agm(k_sq, pi, iterations=15)
            if K_val is not None:
                results[f"K_k{label}"] = K_val
                results[f"K_over_pi_k{label}"] = K_val / pi
            else:
                results[f"K_k{label}"] = f"ERROR: {info['error']}"

            # E(k) via series
            E_val, info = elliptic_e_series(k_sq, pi, terms=20)
            if E_val is not None:
                results[f"E_k{label}"] = E_val

            # Complementary modulus k' = sqrt(1 - k²)
            kp_sq = VDR(1) - k_sq
            kp = vdr_sqrt(kp_sq)
            if kp is not None:
                results[f"kprime_{label}"] = kp
                # K(k') via AGM
                kp_sq_val = kp * kp
                Kp_val, _ = elliptic_k_agm(kp_sq_val, pi, iterations=15)
                if Kp_val is not None:
                    results[f"Kprime_k{label}"] = Kp_val
                    # Torus aspect ratio K/K'
                    if K_val is not None:
                        results[f"aspect_ratio_k{label}"] = K_val / Kp_val

                # E(k')
                Ep_val, _ = elliptic_e_series(kp_sq_val, pi, terms=20)
                if Ep_val is not None:
                    results[f"Eprime_k{label}"] = Ep_val

            # K/E ratio
            if K_val is not None and E_val is not None:
                results[f"K_over_E_k{label}"] = K_val / E_val

            # Legendre identity verification: K*E' + K'*E - K*K' = pi/2
            if (K_val is not None and E_val is not None
                    and Kp_val is not None and Ep_val is not None):
                legendre_lhs = K_val * Ep_val + Kp_val * E_val - K_val * Kp_val
                legendre_rhs = pi / VDR(2)
                legendre_miss = (legendre_lhs - legendre_rhs) / legendre_rhs * VDR(100)
                results[f"legendre_lhs_k{label}"] = legendre_lhs
                results[f"legendre_rhs"] = legendre_rhs
                results[f"legendre_miss_pct_k{label}"] = legendre_miss

        # E/K = 2/3 modulus (from PHYS-50)
        # Find k where E(k)/K(k) = 2/3 by testing k = 0.7739
        k_23 = VDR(7739, 10000)
        k_23_sq = k_23 * k_23
        K_23, _ = elliptic_k_agm(k_23_sq, pi, iterations=15)
        E_23, _ = elliptic_e_series(k_23_sq, pi, terms=20)
        if K_23 is not None and E_23 is not None:
            e_over_k_23 = E_23 / K_23
            results["k_where_EoverK_is_23"] = k_23
            results["EoverK_at_k0p7739"] = e_over_k_23

        return results

    def report(self, results):
        lines = []
        lines.append("=" * 70)
        lines.append("  TOPOLOGY-SPECIFIC MODULI")
        lines.append("=" * 70)
        for label in ["81", "83"]:
            lines.append("")
            lines.append(f"  Topology {label}:")
            lines.append(f"    k         = {fmt(results.get(f'k{label}'))}")
            lines.append(f"    1-k       = {fmt(results.get(f'one_minus_k{label}'))}")
            K = results.get(f"K_k{label}")
            if isinstance(K, VDR):
                lines.append(f"    K(k)      = {fmt(K)}")
                lines.append(f"    K(k)/π    = {fmt(results.get(f'K_over_pi_k{label}'))}")
            lines.append(f"    E(k)      = {fmt(results.get(f'E_k{label}'))}")
            lines.append(f"    k'        = {fmt(results.get(f'kprime_{label}'))}")
            lines.append(f"    K(k')     = {fmt(results.get(f'Kprime_k{label}'))}")
            lines.append(f"    K/K'      = {fmt(results.get(f'aspect_ratio_k{label}'))}")
            lines.append(f"    K/E       = {fmt(results.get(f'K_over_E_k{label}'))}")
            lm = results.get(f"legendre_miss_pct_k{label}")
            if isinstance(lm, VDR):
                lines.append(f"    Legendre miss = {fmt(lm)}%")
        lines.append("")
        lines.append(f"  E/K = 2/3 at k = {fmt(results.get('k_where_EoverK_is_23'))}")
        lines.append(f"    E/K = {fmt(results.get('EoverK_at_k0p7739'))}")
        lines.append("=" * 70)
        return lines

