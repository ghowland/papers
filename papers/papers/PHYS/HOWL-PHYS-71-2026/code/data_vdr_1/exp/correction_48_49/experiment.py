"""
48/49 correction experiment.

Tests whether the PCTRM fine-structure constant correction 48/49 = (7²-1)/7²
can be expressed as a ratio of elliptic integrals K(k_α)/K(0) for some
derivable modulus k_α.

Also tests:
  - 1/α_CODATA − 1/α_tree against f(K(k₈₁), K(k₈₃), π)
  - E(k)/K(k) = 48/49 and finds the corresponding k
  - A₄ ≈ −(13/8) × K(k)/π scan near k = 0.995
"""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from vdr import VDR
from lib.experiment import Experiment
from lib.elliptic import elliptic_k_agm, elliptic_e_series, vdr_sqrt
from lib.report import fmt


class Correction4849Experiment(Experiment):

    def run(self, ctx):
        pi = ctx["pi_num"]
        alpha_tree = ctx["alpha_tree_inv"]
        alpha_codata = ctx["alpha_inv_codata"]
        corr = ctx["correction_48_49"]
        ceiling = ctx["ceiling"]
        c7 = ctx["ceiling_plus_one"]
        beta = ctx["beta"]
        beta_sq = ctx["beta_squared"]
        sin2 = ctx["sin2_pi8"]
        k81 = ctx["k81_extracted"]
        k83 = ctx["k83_extracted"]
        a4 = ctx["a4_total"]

        results = {}

        # Basic 48/49 check
        alpha_corrected = alpha_tree * corr
        results["alpha_tree_inv"] = alpha_tree
        results["alpha_corrected_48_49"] = alpha_corrected
        results["alpha_codata_inv"] = alpha_codata
        miss_from_codata = (alpha_corrected - alpha_codata) / alpha_codata * VDR(100)
        results["miss_from_codata_pct"] = miss_from_codata

        # The gap: 1/α_CODATA - 1/α_tree
        alpha_gap = alpha_codata - alpha_tree
        results["alpha_gap"] = alpha_gap

        # Test: 48/49 = K(k_α)/K(0) = K(k_α)/(π/2)
        # So K(k_α) = 48/49 × π/2 = 24π/49
        target_K = VDR(24) * pi / VDR(49)
        results["target_K_for_48_49"] = target_K

        # Find k_α by scanning: K(k) = target_K
        # K increases from π/2 at k=0 toward ∞ at k=1
        # target_K = 24π/49 ≈ 1.5391 < π/2 ≈ 1.5708
        # So target_K < K(0) — this means 48/49 < 1 and K(k_α) < K(0)
        # But K(k) ≥ π/2 for all k ∈ [0,1), minimum at k=0
        # So K(k_α)/K(0) ≥ 1 for all k, never less than 1
        # 48/49 < 1 → NO k exists where K(k)/K(0) = 48/49
        results["k_alpha_exists"] = "NO — K(k)/K(0) >= 1 for all k"
        results["k_alpha_reason"] = "K(k) is monotonically increasing from K(0)=pi/2, so K(k)/K(0) >= 1, but 48/49 < 1"

        # Alternative test: 48/49 = K(0)/K(k_α) = (π/2)/K(k_α)
        # K(k_α) = (π/2) × 49/48 = 49π/96
        target_K_inv = VDR(49) * pi / VDR(96)
        results["target_K_inv_for_48_49"] = target_K_inv

        # Scan k values to find where K(k) = 49π/96
        # Coarse scan: k from 0.05 to 0.45 step 0.05
        best_k = None
        best_miss = None
        for k_int in range(1, 10):
            k_test = VDR(k_int * 50, 1000)
            k_sq = k_test * k_test
            K_test, info = elliptic_k_agm(k_sq, pi)
            if K_test is None:
                continue
            diff = K_test - target_K_inv
            if diff.to_fraction() < 0:
                diff = VDR(0) - diff
            diff_frac = float(diff.to_fraction())
            if best_miss is None or diff_frac < best_miss:
                best_miss = diff_frac
                best_k = k_test

        # Fine scan around best
        if best_k is not None:
            center = int(best_k.to_fraction() * 1000)
            for k_int in range(max(1, center - 50), min(500, center + 50)):
                k_test = VDR(k_int, 1000)
                k_sq = k_test * k_test
                K_test, info = elliptic_k_agm(k_sq, pi)
                if K_test is None:
                    continue
                diff = K_test - target_K_inv
                if diff.to_fraction() < 0:
                    diff = VDR(0) - diff
                diff_frac = float(diff.to_fraction())
                if best_miss is None or diff_frac < best_miss:
                    best_miss = diff_frac
                    best_k = k_test


        if best_k is not None:
            results["k_alpha_inv_best"] = best_k
            k_sq = best_k * best_k
            K_at_best, _ = elliptic_k_agm(k_sq, pi, iterations=15)
            if K_at_best is not None:
                ratio = (pi / VDR(2)) / K_at_best
                results["K0_over_K_at_best"] = ratio
                miss = (ratio - corr) / corr * VDR(100)
                results["miss_from_48_49_pct"] = miss

        # Test: E(k)/K(k) = 48/49 — find k
        # E/K is monotonically decreasing from 1 at k=0, so binary-style search
        best_k_ek = None
        best_miss_ek = None
        # Coarse: step 0.05
        for k_int in range(1, 20):
            k_test = VDR(k_int * 50, 1000)
            k_sq = k_test * k_test
            K_test, _ = elliptic_k_agm(k_sq, pi)
            E_test, _ = elliptic_e_series(k_sq, pi)
            if K_test is None or E_test is None or K_test.to_fraction() == 0:
                continue
            ek_ratio = E_test / K_test
            diff = ek_ratio - corr
            if diff.to_fraction() < 0:
                diff = VDR(0) - diff
            diff_frac = float(diff.to_fraction())
            if best_miss_ek is None or diff_frac < best_miss_ek:
                best_miss_ek = diff_frac
                best_k_ek = k_test
        # Fine scan around best
        if best_k_ek is not None:
            center = int(best_k_ek.to_fraction() * 1000)
            for k_int in range(max(1, center - 50), min(999, center + 50)):
                k_test = VDR(k_int, 1000)
                k_sq = k_test * k_test
                K_test, _ = elliptic_k_agm(k_sq, pi)
                E_test, _ = elliptic_e_series(k_sq, pi)
                if K_test is None or E_test is None or K_test.to_fraction() == 0:
                    continue
                ek_ratio = E_test / K_test
                diff = ek_ratio - corr
                if diff.to_fraction() < 0:
                    diff = VDR(0) - diff
                diff_frac = float(diff.to_fraction())
                if diff_frac < best_miss_ek:
                    best_miss_ek = diff_frac
                    best_k_ek = k_test

        if best_k_ek is not None:
            results["k_where_EK_is_48_49"] = best_k_ek
            k_sq = best_k_ek * best_k_ek
            K_v, _ = elliptic_k_agm(k_sq, pi, iterations=15)
            E_v, _ = elliptic_e_series(k_sq, pi, terms=20)
            if K_v is not None and E_v is not None:
                results["EK_at_best_k"] = E_v / K_v
                miss_ek = (E_v / K_v - corr) / corr * VDR(100)
                results["EK_miss_from_48_49_pct"] = miss_ek

        # Test: alpha gap against K/E expressions
        # gap = alpha_codata - alpha_tree ≈ -2.847
        # Test gap = -n × K(k₈₁)/π for small n
        K81, _ = elliptic_k_agm(k81 * k81, pi)
        K83, _ = elliptic_k_agm(k83 * k83, pi)

        if K81 is not None:
            K81_over_pi = K81 / pi
            results["K81_over_pi"] = K81_over_pi
            for n_num, n_den in [(1,1),(2,1),(3,1),(1,2),(3,2),(5,2),(7,2),(13,8)]:
                n_vdr = VDR(n_num, n_den)
                candidate = VDR(0) - n_vdr * K81_over_pi
                miss = (candidate - alpha_gap) / alpha_gap * VDR(100)
                results[f"gap_test_K81_{n_num}_{n_den}_miss_pct"] = miss

        if K83 is not None:
            K83_over_pi = K83 / pi
            results["K83_over_pi"] = K83_over_pi
            for n_num, n_den in [(1,1),(2,1),(3,1),(1,2),(3,2),(5,2),(13,8)]:
                n_vdr = VDR(n_num, n_den)
                candidate = VDR(0) - n_vdr * K83_over_pi
                miss = (candidate - alpha_gap) / alpha_gap * VDR(100)
                results[f"gap_test_K83_{n_num}_{n_den}_miss_pct"] = miss

        # A₄ ≈ −(13/8) × K(k)/π scan
        # Scan k near 0.995 in steps of 0.001
        best_a4_k = None
        best_a4_miss = None
        gauge_frac = VDR(-13, 8)
        for k_int in range(990, 1000):
            k_test = VDR(k_int, 1000)
            k_sq = k_test * k_test
            K_test, _ = elliptic_k_agm(k_sq, pi, iterations=12)
            if K_test is None:
                continue
            candidate = gauge_frac * K_test / pi
            diff = candidate - a4
            if diff.to_fraction() < 0:
                diff = VDR(0) - diff
            diff_frac = float(diff.to_fraction())
            if best_a4_miss is None or diff_frac < best_a4_miss:
                best_a4_miss = diff_frac
                best_a4_k = k_test

        if best_a4_k is not None:
            results["a4_best_k"] = best_a4_k
            k_sq = best_a4_k * best_a4_k
            K_best, _ = elliptic_k_agm(k_sq, pi, iterations=15)
            if K_best is not None:
                a4_predicted = gauge_frac * K_best / pi
                results["a4_predicted"] = a4_predicted
                results["a4_measured"] = a4
                a4_miss = (a4_predicted - a4) / a4 * VDR(100)
                results["a4_miss_pct"] = a4_miss

        # Test structural expressions for 1 - k₈₁ and 1 - k₈₃
        one_minus_k81 = VDR(1) - k81
        one_minus_k83 = VDR(1) - k83
        results["one_minus_k81"] = one_minus_k81
        results["one_minus_k83"] = one_minus_k83

        # Precompute powers of β, sin², ceiling, 7
        c_int = int(ceiling.to_fraction())
        c7_int = int(c7.to_fraction())
        beta_float = float(beta.to_fraction())
        sin2_float = float(sin2.to_fraction())
        c_float = float(c_int)
        c7_float = float(c7_int)

        beta_pows = [1.0]
        sin2_pows = [1.0]
        c_pows = {0: 1.0}
        c7_pows = {0: 1.0}
        for i in range(1, 5):
            beta_pows.append(beta_pows[-1] * beta_float)
            sin2_pows.append(sin2_pows[-1] * sin2_float)
        for i in range(1, 5):
            c_pows[i] = c_pows[i-1] * c_float
            c_pows[-i] = 1.0 / c_pows[i]
            c7_pows[i] = c7_pows[i-1] * c7_float
            c7_pows[-i] = 1.0 / c7_pows[i]

        for target_label, target_val in [("k81", one_minus_k81), ("k83", one_minus_k83)]:
            best_expr_miss = None
            best_expr_name = None
            target_float = float(target_val.to_fraction())
            if target_float == 0:
                continue

            for a in range(5):
                for b in range(5):
                    for c in range(-4, 5):
                        for d in range(-4, 5):
                            if a == 0 and b == 0 and c == 0 and d == 0:
                                continue
                            val_float = beta_pows[a] * sin2_pows[b] * c_pows[c] * c7_pows[d]
                            if val_float == 0:
                                continue
                            miss_frac = abs((val_float - target_float) / target_float)
                            if miss_frac < 0.01:
                                name_parts = []
                                if a > 0: name_parts.append(f"β^{a}")
                                if b > 0: name_parts.append(f"sin²^{b}")
                                if c != 0: name_parts.append(f"C^{c}")
                                if d != 0: name_parts.append(f"7^{d}")
                                expr_name = " × ".join(name_parts)
                                if best_expr_miss is None or miss_frac < best_expr_miss:
                                    best_expr_miss = miss_frac
                                    best_expr_name = expr_name

            if best_expr_name is not None:
                results[f"structural_match_1_minus_{target_label}_expr"] = best_expr_name
                results[f"structural_match_1_minus_{target_label}_miss_pct"] = VDR(int(best_expr_miss * 100000), 1000)

        return results

    def report(self, results):
        lines = []
        lines.append("=" * 70)
        lines.append("  48/49 CORRECTION EXPERIMENT")
        lines.append("=" * 70)
        lines.append("")
        lines.append(f"  1/α_tree     = {fmt(results.get('alpha_tree_inv'))}")
        lines.append(f"  1/α_tree×48/49 = {fmt(results.get('alpha_corrected_48_49'))}")
        lines.append(f"  1/α_CODATA   = {fmt(results.get('alpha_codata_inv'))}")
        lines.append(f"  Miss from CODATA: {fmt(results.get('miss_from_codata_pct'))}%")
        lines.append("")
        lines.append(f"  K(k_α)/K(0) = 48/49: {results.get('k_alpha_exists')}")
        lines.append(f"  Reason: {results.get('k_alpha_reason')}")
        lines.append("")
        lines.append(f"  K(0)/K(k_α) = 48/49:")
        lines.append(f"    Best k = {fmt(results.get('k_alpha_inv_best'))}")
        lines.append(f"    K(0)/K(k) = {fmt(results.get('K0_over_K_at_best'))}")
        lines.append(f"    Miss: {fmt(results.get('miss_from_48_49_pct'))}%")
        lines.append("")
        lines.append(f"  E(k)/K(k) = 48/49:")
        lines.append(f"    Best k = {fmt(results.get('k_where_EK_is_48_49'))}")
        lines.append(f"    E/K = {fmt(results.get('EK_at_best_k'))}")
        lines.append(f"    Miss: {fmt(results.get('EK_miss_from_48_49_pct'))}%")
        lines.append("")
        lines.append(f"  A₄ ≈ −(13/8)×K(k)/π:")
        lines.append(f"    Best k = {fmt(results.get('a4_best_k'))}")
        lines.append(f"    Predicted = {fmt(results.get('a4_predicted'))}")
        lines.append(f"    Measured  = {fmt(results.get('a4_measured'))}")
        lines.append(f"    Miss: {fmt(results.get('a4_miss_pct'))}%")
        lines.append("")
        lines.append(f"  1-k₈₁ = {fmt(results.get('one_minus_k81'))}")
        lines.append(f"  1-k₈₃ = {fmt(results.get('one_minus_k83'))}")
        for label in ["k81", "k83"]:
            expr = results.get(f"structural_match_1_minus_{label}_expr")
            miss = results.get(f"structural_match_1_minus_{label}_miss_pct")
            if expr:
                lines.append(f"  Best structural match 1-k_{label}: {expr}  miss={fmt(miss)}%")
        lines.append("")

        # Alpha gap tests
        lines.append("  Alpha gap tests (gap = α_CODATA - α_tree):")
        lines.append(f"    gap = {fmt(results.get('alpha_gap'))}")
        for prefix in ["K81", "K83"]:
            for n_num, n_den in [(1,1),(2,1),(3,1),(1,2),(3,2),(5,2),(13,8)]:
                key = f"gap_test_{prefix}_{n_num}_{n_den}_miss_pct"
                miss = results.get(key)
                if isinstance(miss, VDR):
                    miss_float = float(miss.to_fraction())
                    if abs(miss_float) < 10:
                        lines.append(f"    -{n_num}/{n_den} × {prefix}/π: miss={fmt(miss)}%")

        lines.append("=" * 70)
        return lines

