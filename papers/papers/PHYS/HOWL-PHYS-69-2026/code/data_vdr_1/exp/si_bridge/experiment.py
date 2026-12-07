"""
SI bridge experiment.

Tests whether PCTRM channel budget quantities can reproduce
SI-unit physical constants (α, Rydberg, electron mass).

α = e²/(4πε₀ℏc) decomposition into channel budget components.
Rydberg from surplus(2→3) × binding energy scale.
"""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from vdr import VDR
from lib.experiment import Experiment
from lib.channel import per_electron_surplus
from lib.report import fmt


class SiBridgeExperiment(Experiment):

    def run(self, ctx):
        ceiling_int = int(ctx["ceiling"].to_fraction())
        e_ch = ctx["e_channel"]
        r_bud = ctx["r_budget"]
        pi = ctx["pi_num"]
        beta = ctx["beta"]
        beta_sq = ctx["beta_squared"]
        sin2 = ctx["sin2_pi8"]
        alpha_inv = ctx["alpha_inv_codata"]
        alpha_tree = ctx["alpha_tree_inv"]
        ry = ctx["rydberg_ev"]
        m_e = ctx["mass_electron"]

        results = {}

        # α decomposition: 1/α_tree = 3/sin⁴(π/8)
        sin4 = sin2 * sin2
        three_over_sin4 = VDR(3) / sin4
        results["alpha_tree_computed"] = three_over_sin4
        results["alpha_tree_stored"] = alpha_tree
        miss = (three_over_sin4 - alpha_tree) / alpha_tree * VDR(100)
        results["alpha_tree_self_consistency_miss_pct"] = miss

        # Channel capacity at N=1 (U(1)): sin²(π/8)
        results["u1_channel_capacity"] = sin2
        # e² ∝ sin²(π/8) × (channel capacity)
        # In natural units: α = e²/(4π) ≈ 1/137
        # So e² = 4π × α = 4π/137
        # Channel model: e² = sin²(π/8) × (some scale)
        # Test: sin²(π/8) × what = 4π/α_codata?
        four_pi = VDR(4) * pi
        e_sq_natural = four_pi / alpha_inv
        scale_for_e = e_sq_natural / sin2
        results["e_squared_natural"] = e_sq_natural
        results["scale_factor_for_e"] = scale_for_e

        # Rydberg from surplus transition
        s2 = per_electron_surplus(2, ceiling_int, e_ch, r_bud)
        s3 = per_electron_surplus(3, ceiling_int, e_ch, r_bud)
        delta_s_23 = s2 - s3
        results["surplus_2"] = s2
        results["surplus_3"] = s3
        results["delta_surplus_2_3"] = delta_s_23

        # Rydberg = 13.606 eV
        # Test: Ry = delta_s × (some energy scale)
        # Energy scale = Ry / delta_s
        if delta_s_23.to_fraction() > 0:
            energy_scale = ry / delta_s_23
            results["energy_scale_from_rydberg"] = energy_scale

            # Test: energy_scale = m_e × c² × α² / 2 (in hydrogen model)
            # m_e = 0.511 MeV, α ≈ 1/137
            # m_e × α² / 2 = 0.511 × (1/137)² / 2 = 0.511 / 37538 = 1.361e-5 MeV = 13.6 eV
            alpha = VDR(1) / alpha_inv
            hydrogen_scale = m_e * alpha * alpha / VDR(2)  # in MeV
            hydrogen_scale_ev = hydrogen_scale * VDR(1000)  # keV... no
            # m_e is in MeV, so m_e × α²/2 = 0.511 × 5.33e-5 / 2 = 1.36e-5 MeV = 0.01360 eV... 
            # Actually Ry = m_e c² α² / 2 = 0.511e6 eV × (1/137)² / 2 = 13.6 eV
            # In our units m_e is MeV, so: m_e × 1e6 × α² / 2 gives eV? No.
            # m_e (MeV) × α² / 2 = 0.511 × 5.325e-5 / 2 = 1.361e-5 MeV = 13.61 eV
            ry_from_hydrogen = m_e * alpha * alpha / VDR(2)  # MeV
            ry_from_hydrogen_ev = ry_from_hydrogen * VDR(1000000)  # convert MeV to eV... no
            # 1 MeV = 1e6 eV, but Ry = 13.6 eV = 1.36e-5 MeV
            # So ry_from_hydrogen should be ~1.36e-5 MeV
            # Then ry_from_hydrogen × 1e6 = 13.6 eV? No, × 1e6 gives 13.6 eV from 1.36e-5 MeV? yes.
            # But our ry is stored as 13.60569 (eV), and m_e as 0.51099895 (MeV)
            # So: m_e × α² / 2 (MeV) × 1e6 = Ry (eV)? Let's check dimensions.
            # m_e c² = 0.511 MeV. α² = (1/137)² = 5.33e-5. /2 = 2.66e-5. 
            # 0.511 × 2.66e-5 = 1.359e-5 MeV = 13.59 eV. Close to 13.606.
            # Factor to convert: multiply by 1 (MeV to MeV). 
            # Ry in MeV = m_e × α²/2. Ry in eV = Ry_MeV × 1e6.
            # But we have Ry stored in eV. So compare:
            ry_computed_mev = m_e * alpha * alpha / VDR(2)
            ry_computed_ev = ry_computed_mev * VDR(1000000)
            results["rydberg_from_hydrogen_ev"] = ry_computed_ev
            miss_ry = (ry_computed_ev - ry) / ry * VDR(100)
            results["rydberg_hydrogen_miss_pct"] = miss_ry

            # Test: does delta_surplus × two_rydberg relate to channel gap?
            two_ry_mev = VDR(2) * ry * VDR(1000)  # 2 × 13.606 eV × 1000 = 27211 meV
            gap_pred = delta_s_23 * two_ry_mev
            results["gap_from_surplus_23"] = gap_pred

        # Tree-level structure constants
        # sin²θ_W = sin²(π/8) / (sin²(π/8) + 1/2)
        sin2_tw = sin2 / (sin2 + VDR(1, 2))
        results["sin2_theta_w_tree"] = sin2_tw
        results["sin2_theta_w_measured"] = VDR(23122, 100000)  # 0.23122
        miss_tw = (sin2_tw - VDR(23122, 100000)) / VDR(23122, 100000) * VDR(100)
        results["sin2_theta_w_miss_pct"] = miss_tw

        # Proton lattice factor C = 6β = 3π/2
        C_proton = VDR(6) * beta
        results["proton_lattice_C"] = C_proton
        three_pi_half = VDR(3) * pi / VDR(2)
        results["proton_lattice_3pi_2"] = three_pi_half
        miss_c = (C_proton - three_pi_half) / three_pi_half * VDR(100)
        results["proton_lattice_miss_pct"] = miss_c

        return results

    def report(self, results):
        lines = []
        lines.append("=" * 70)
        lines.append("  SI BRIDGE EXPERIMENT")
        lines.append("=" * 70)
        lines.append("")
        lines.append(f"  1/α_tree = 3/sin⁴(π/8) = {fmt(results.get('alpha_tree_computed'))}")
        lines.append(f"  Self-consistency miss: {fmt(results.get('alpha_tree_self_consistency_miss_pct'))}%")
        lines.append("")
        lines.append(f"  Rydberg from hydrogen model: {fmt(results.get('rydberg_from_hydrogen_ev'))} eV")
        lines.append(f"  Rydberg CODATA: {fmt(VDR(1360569, 100000))} eV")
        lines.append(f"  Hydrogen model miss: {fmt(results.get('rydberg_hydrogen_miss_pct'))}%")
        lines.append("")
        lines.append(f"  Surplus transition Δs(2→3) = {fmt(results.get('delta_surplus_2_3'))}")
        lines.append(f"  Gap from surplus(2→3) × 2Ry: {fmt(results.get('gap_from_surplus_23'),1)} meV")
        lines.append("")
        lines.append(f"  sin²θ_W (tree) = {fmt(results.get('sin2_theta_w_tree'))}")
        lines.append(f"  sin²θ_W (meas) = 0.23122")
        lines.append(f"  Miss: {fmt(results.get('sin2_theta_w_miss_pct'))}%")
        lines.append("")
        lines.append(f"  Proton C = 6β = {fmt(results.get('proton_lattice_C'))}")
        lines.append(f"  3π/2 = {fmt(results.get('proton_lattice_3pi_2'))}")
        lines.append(f"  Miss: {fmt(results.get('proton_lattice_miss_pct'))}%")
        lines.append("")
        lines.append(f"  U(1) channel capacity = {fmt(results.get('u1_channel_capacity'))}")
        lines.append(f"  e² (natural) = {fmt(results.get('e_squared_natural'))}")
        lines.append(f"  Scale for e from sin²(π/8): {fmt(results.get('scale_factor_for_e'))}")
        lines.append("")
        lines.append(f"  Total outputs: {len(results)}")
        lines.append("=" * 70)
        return lines

