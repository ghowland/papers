"""
A₄ toroidal decomposition experiment.

Tests A₄ = −(13/8) × K(k)/π at various k values.
Tests alternative gauge integers.
Scans k at fine resolution near 0.995.
"""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from vdr import VDR
from lib.experiment import Experiment
from lib.elliptic import elliptic_k_agm
from lib.report import fmt


GAUGE_CANDIDATES = [
    ("13/8", VDR(-13, 8)),
    ("13/6", VDR(-13, 6)),
    ("26/13", VDR(-26, 13)),
    ("3/2", VDR(-3, 2)),
    ("7/4", VDR(-7, 4)),
    ("2/1", VDR(-2, 1)),
    ("1/1", VDR(-1, 1)),
    ("6/1", VDR(-6, 1)),
    ("7/1", VDR(-7, 1)),
    ("42/1", VDR(-42, 1)),
]


class A4ToroidalExperiment(Experiment):

    def run(self, ctx):
        a4 = ctx["a4_total"]
        pi = ctx["pi_num"]
        k81 = ctx["k81_extracted"]
        k83 = ctx["k83_extracted"]
        ceiling = ctx["ceiling"]
        c7 = ctx["ceiling_plus_one"]

        results = {}
        results["a4_measured"] = a4

        # For each gauge candidate, find best k
        for gauge_name, gauge_val in GAUGE_CANDIDATES:
            best_k = None
            best_miss = None

            # Coarse scan: k from 0.900 to 0.999 step 0.001
            for k_int in range(900, 1000):
                k_test = VDR(k_int, 1000)
                k_sq = k_test * k_test
                K_v, _ = elliptic_k_agm(k_sq, pi, iterations=10)
                if K_v is None:
                    continue
                candidate = gauge_val * K_v / pi
                diff = candidate - a4
                if diff.to_fraction() < 0:
                    diff = VDR(0) - diff
                d_float = float(diff.to_fraction())
                if best_miss is None or d_float < best_miss:
                    best_miss = d_float
                    best_k = k_test

            if best_k is not None:
                # Fine scan around best_k
                best_k_int = int(best_k.to_fraction() * 1000)
                for k_fine in range(max(1, best_k_int * 10 - 50), min(10000, best_k_int * 10 + 50)):
                    k_test = VDR(k_fine, 10000)
                    k_sq = k_test * k_test
                    K_v, _ = elliptic_k_agm(k_sq, pi, iterations=12)
                    if K_v is None:
                        continue
                    candidate = gauge_val * K_v / pi
                    diff = candidate - a4
                    if diff.to_fraction() < 0:
                        diff = VDR(0) - diff
                    d_float = float(diff.to_fraction())
                    if d_float < best_miss:
                        best_miss = d_float
                        best_k = k_test

                # Compute final result at best_k
                k_sq = best_k * best_k
                K_final, _ = elliptic_k_agm(k_sq, pi, iterations=15)
                if K_final is not None:
                    a4_pred = gauge_val * K_final / pi
                    miss_pct = (a4_pred - a4) / a4 * VDR(100)
                    results[f"gauge_{gauge_name}_best_k"] = best_k
                    results[f"gauge_{gauge_name}_a4_pred"] = a4_pred
                    results[f"gauge_{gauge_name}_miss_pct"] = miss_pct
                    results[f"gauge_{gauge_name}_K_at_k"] = K_final

        # Test at the extracted topology moduli directly
        for label, k_val in [("k81", k81), ("k83", k83)]:
            k_sq = k_val * k_val
            K_v, _ = elliptic_k_agm(k_sq, pi, iterations=15)
            if K_v is not None:
                for gauge_name, gauge_val in GAUGE_CANDIDATES[:3]:
                    candidate = gauge_val * K_v / pi
                    miss = (candidate - a4) / a4 * VDR(100)
                    results[f"a4_at_{label}_{gauge_name}_pred"] = candidate
                    results[f"a4_at_{label}_{gauge_name}_miss_pct"] = miss

        return results

    def report(self, results):
        lines = []
        lines.append("=" * 70)
        lines.append("  A₄ TOROIDAL DECOMPOSITION")
        lines.append("=" * 70)
        lines.append("")
        lines.append(f"  A₄ measured = {fmt(results.get('a4_measured'))}")
        lines.append("")
        lines.append(f"  {'Gauge':<10} {'Best k':<10} {'A₄ pred':<14} {'Miss %'}")
        lines.append("  " + "─" * 44)

        for gauge_name, _ in GAUGE_CANDIDATES:
            k = results.get(f"gauge_{gauge_name}_best_k")
            pred = results.get(f"gauge_{gauge_name}_a4_pred")
            miss = results.get(f"gauge_{gauge_name}_miss_pct")
            if k is not None:
                lines.append(f"  {gauge_name:<10} {fmt(k,4):<10} {fmt(pred):<14} {fmt(miss)}%")

        lines.append("")
        lines.append("  At extracted topology moduli:")
        for label in ["k81", "k83"]:
            for gauge_name, _ in GAUGE_CANDIDATES[:3]:
                pred = results.get(f"a4_at_{label}_{gauge_name}_pred")
                miss = results.get(f"a4_at_{label}_{gauge_name}_miss_pct")
                if pred is not None:
                    lines.append(f"    {gauge_name} at {label}: pred={fmt(pred)}  miss={fmt(miss)}%")

        lines.append("")
        lines.append(f"  Total outputs: {len(results)}")
        lines.append("=" * 70)
        return lines

