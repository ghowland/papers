"""
Toroidal activation energy correction experiment.

Tests E_a_corrected = E_a_spherical × E(k)/K(k) for various correction forms.
If E(k₈₃)/K(k₈₃) ≈ 0.272 brings P-in-Si from 158.8 → 43.2 meV (measured 45),
that is a zero-parameter correction connecting semiconductors to 4-loop QED.

Also scans for per-host modulus k_host where the corrected E_a matches measured.
Tests alternative correction forms: K(k')/K(k), π/(2K), 1-E/K.
"""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from vdr import VDR
from lib.experiment import Experiment
from lib.channel import per_electron_surplus, boundary_modulus, activation_energy
from lib.elliptic import elliptic_k_agm, elliptic_e_series, vdr_sqrt
from lib.report import fmt, miss_pct


DOPANTS_SI = [
    ("P",  5, "ea_si_p"),
    ("As", 5, "ea_si_as"),
    ("Sb", 5, "ea_si_sb"),
    ("Bi", 5, "ea_si_bi"),
    ("B",  3, "ea_si_b"),
    ("Al", 3, "ea_si_al"),
    ("Ga", 3, "ea_si_ga"),
    ("In", 3, "ea_si_in"),
    ("N",  5, "ea_si_n_shallow"),
]


class ToroidalActivationExperiment(Experiment):

    def run(self, ctx):
        pi = ctx["pi_num"]
        ceiling_int = int(ctx["ceiling"].to_fraction())
        e_ch = ctx["e_channel"]
        r_bud = ctx["r_budget"]
        beta_sq = ctx["beta_squared"]
        k81 = ctx["k81_extracted"]
        k83 = ctx["k83_extracted"]
        si_gap = ctx["bandgap_si"]

        results = {}

        # Compute K and E at k₈₁ and k₈₃
        for label, k_val in [("81", k81), ("83", k83)]:
            k_sq = k_val * k_val
            K_v, _ = elliptic_k_agm(k_sq, pi, iterations=15)
            E_v, _ = elliptic_e_series(k_sq, pi, terms=20)
            if K_v is not None and E_v is not None:
                e_over_k = E_v / K_v
                results[f"E_over_K_k{label}"] = e_over_k
                results[f"K_k{label}"] = K_v
                results[f"E_k{label}"] = E_v
                # Complementary
                kp_sq = VDR(1) - k_sq
                kp = vdr_sqrt(kp_sq)
                if kp is not None:
                    Kp, _ = elliptic_k_agm(kp * kp, pi, iterations=15)
                    if Kp is not None:
                        results[f"Kprime_over_K_k{label}"] = Kp / K_v
                        results[f"pi_over_2K_k{label}"] = pi / (VDR(2) * K_v)

        # Surplus for Si host
        s_host = per_electron_surplus(4, ceiling_int, e_ch, r_bud)

        # Test all correction forms against measured activation energies
        correction_forms = {}
        for label in ["81", "83"]:
            ek = results.get(f"E_over_K_k{label}")
            kpk = results.get(f"Kprime_over_K_k{label}")
            pi2k = results.get(f"pi_over_2K_k{label}")
            if ek is not None:
                correction_forms[f"E/K_k{label}"] = ek
                correction_forms[f"1-E/K_k{label}"] = VDR(1) - ek
            if kpk is not None:
                correction_forms[f"K'/K_k{label}"] = kpk
            if pi2k is not None:
                correction_forms[f"pi/2K_k{label}"] = pi2k

        for name, out_e, ea_key in DOPANTS_SI:
            s_dop = per_electron_surplus(out_e, ceiling_int, e_ch, r_bud)
            bm = boundary_modulus(s_dop, s_host)
            if bm["k"] is None:
                continue

            ea_spherical = activation_energy(bm["k"], si_gap, 4, beta_sq)
            ea_measured = ctx[ea_key]
            results[f"ea_spherical_{name}"] = ea_spherical
            results[f"ea_measured_{name}"] = ea_measured

            if ea_spherical is not None:
                miss_sph = miss_pct(ea_spherical, ea_measured)
                results[f"miss_spherical_{name}_pct"] = miss_sph

                # Apply each correction form
                for form_name, factor in correction_forms.items():
                    ea_corrected = ea_spherical * factor
                    results[f"ea_corrected_{name}_{form_name}"] = ea_corrected
                    miss_corr = miss_pct(ea_corrected, ea_measured)
                    results[f"miss_corrected_{name}_{form_name}_pct"] = miss_corr

        # Find best correction form per dopant
        for name, out_e, ea_key in DOPANTS_SI:
            ea_measured = ctx[ea_key]
            best_form = None
            best_miss_abs = None
            for form_name in correction_forms:
                miss_key = f"miss_corrected_{name}_{form_name}_pct"
                miss_val = results.get(miss_key)
                if isinstance(miss_val, VDR):
                    miss_abs = abs(float(miss_val.to_fraction()))
                    if best_miss_abs is None or miss_abs < best_miss_abs:
                        best_miss_abs = miss_abs
                        best_form = form_name
            if best_form is not None:
                results[f"best_form_{name}"] = best_form
                results[f"best_miss_{name}_pct"] = VDR(int(best_miss_abs * 100), 100)

        # Scan for per-host modulus k_host where E(k)/K(k) correction matches
        # For Si, find k where E_a_spherical × E(k)/K(k) = E_a_measured for P
        ea_sph_p = results.get("ea_spherical_P")
        ea_meas_p = ctx["ea_si_p"]
        if ea_sph_p is not None and ea_sph_p.to_fraction() != 0:
            target_ratio = ea_meas_p / ea_sph_p  # E/K we need
            results["target_EK_ratio_si_P"] = target_ratio

            # Coarse scan: k from 0.05 to 0.95 step 0.05
            best_k_host = None
            best_k_miss = None
            for k_int in range(1, 20):
                k_test = VDR(k_int * 50, 1000)  # 0.05, 0.10, ... 0.95
                k_sq = k_test * k_test
                K_t, _ = elliptic_k_agm(k_sq, pi)
                E_t, _ = elliptic_e_series(k_sq, pi)
                if K_t is None or E_t is None or K_t.to_fraction() == 0:
                    continue
                ek = E_t / K_t
                diff = ek - target_ratio
                if diff.to_fraction() < 0:
                    diff = VDR(0) - diff
                d_float = float(diff.to_fraction())
                if best_k_miss is None or d_float < best_k_miss:
                    best_k_miss = d_float
                    best_k_host = k_test

            # Fine scan around best coarse result
            if best_k_host is not None:
                center = int(best_k_host.to_fraction() * 1000)
                for k_int in range(max(1, center - 50), min(999, center + 50)):
                    k_test = VDR(k_int, 1000)
                    k_sq = k_test * k_test
                    K_t, _ = elliptic_k_agm(k_sq, pi)
                    E_t, _ = elliptic_e_series(k_sq, pi)
                    if K_t is None or E_t is None or K_t.to_fraction() == 0:
                        continue
                    ek = E_t / K_t
                    diff = ek - target_ratio
                    if diff.to_fraction() < 0:
                        diff = VDR(0) - diff
                    d_float = float(diff.to_fraction())
                    if d_float < best_k_miss:
                        best_k_miss = d_float
                        best_k_host = k_test

            if best_k_host is not None:
                results["k_host_si_from_P"] = best_k_host
                # Verify: does same k_host work for B?
                ea_sph_b = results.get("ea_spherical_B")
                ea_meas_b = ctx["ea_si_b"]
                if ea_sph_b is not None:
                    k_sq = best_k_host * best_k_host
                    K_h, _ = elliptic_k_agm(k_sq, pi, iterations=12)
                    E_h, _ = elliptic_e_series(k_sq, pi, terms=15)
                    if K_h is not None and E_h is not None and K_h.to_fraction() != 0:
                        ea_b_corrected = ea_sph_b * E_h / K_h
                        results["ea_b_at_k_host_si"] = ea_b_corrected
                        miss_b = miss_pct(ea_b_corrected, ea_meas_b)
                        results["miss_b_at_k_host_si_pct"] = miss_b
                        results["k_host_si_works_for_B"] = "YES" if abs(float(miss_b.to_fraction())) < 10 else "NO"

        return results

    def report(self, results):
        lines = []
        lines.append("=" * 70)
        lines.append("  TOROIDAL ACTIVATION ENERGY CORRECTION")
        lines.append("=" * 70)
        lines.append("")

        # E/K values at extracted moduli
        for label in ["81", "83"]:
            ek = results.get(f"E_over_K_k{label}")
            lines.append(f"  E/K at k₈{label[-1]} = {fmt(ek)}")
        lines.append("")

        # Comparison table: spherical vs best correction
        lines.append(f"  {'Dopant':<6} {'E_a sph':<10} {'E_a meas':<10} {'Miss sph':<10} {'Best form':<16} {'E_a corr':<10} {'Miss corr'}")
        lines.append("  " + "─" * 72)

        for name, out_e, ea_key in DOPANTS_SI:
            ea_s = results.get(f"ea_spherical_{name}")
            ea_m = results.get(f"ea_measured_{name}")
            miss_s = results.get(f"miss_spherical_{name}_pct")
            best_f = results.get(f"best_form_{name}", "—")
            best_m = results.get(f"best_miss_{name}_pct")
            ea_c = results.get(f"ea_corrected_{name}_{best_f}") if best_f != "—" else None

            lines.append(
                f"  {name:<6} {fmt(ea_s,1):<10} {fmt(ea_m,0):<10} "
                f"{fmt(miss_s,1)+'%' if miss_s else '—':<10} "
                f"{best_f:<16} {fmt(ea_c,1) if ea_c else '—':<10} "
                f"{fmt(best_m,1)+'%' if best_m else '—'}"
            )

        lines.append("")
        lines.append(f"  Per-host modulus k_host(Si) from P: {fmt(results.get('k_host_si_from_P'))}")
        lines.append(f"  Target E/K ratio: {fmt(results.get('target_EK_ratio_si_P'))}")
        lines.append(f"  Same k works for B? {results.get('k_host_si_works_for_B', '—')}")
        miss_b = results.get("miss_b_at_k_host_si_pct")
        if isinstance(miss_b, VDR):
            lines.append(f"  B miss at k_host: {fmt(miss_b)}%")
        lines.append("")
        lines.append(f"  Total outputs: {len(results)}")
        lines.append("=" * 70)
        return lines

