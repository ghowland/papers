"""
Derive Laporta moduli from PCTRM structural constants.

Systematic scan of expressions β^a × sin²(π/8)^b × ceiling^c / (ceiling+1)^d
for a,b ∈ 0..4, c,d ∈ -4..4 against 1-k₈₁ and 1-k₈₃.

Also tests: gauge costs, partition elements, surplus values, channel cost
combinations.
"""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from vdr import VDR
from lib.experiment import Experiment
from lib.channel import per_electron_surplus
from lib.report import fmt


class ModuliFromPctrmExperiment(Experiment):

    def run(self, ctx):
        beta = ctx["beta"]
        beta_sq = ctx["beta_squared"]
        sin2 = ctx["sin2_pi8"]
        ceiling = ctx["ceiling"]
        c7 = ctx["ceiling_plus_one"]
        pi = ctx["pi_num"]
        k81 = ctx["k81_extracted"]
        k83 = ctx["k83_extracted"]
        e_ch = ctx["e_channel"]
        r_bud = ctx["r_budget"]
        c_u1 = ctx["cost_u1"]
        c_su2 = ctx["cost_su2"]
        c_su3 = ctx["cost_su3"]
        p3 = ctx["partition_3"]
        p2 = ctx["partition_2"]
        p1 = ctx["partition_1"]

        ceiling_int = int(ceiling.to_fraction())

        results = {}

        one_minus_k81 = VDR(1) - k81
        one_minus_k83 = VDR(1) - k83
        results["one_minus_k81"] = one_minus_k81
        results["one_minus_k83"] = one_minus_k83
        target_81 = float(one_minus_k81.to_fraction())
        target_83 = float(one_minus_k83.to_fraction())

        # Build a dictionary of named PCTRM quantities
        named_vals = {
            "beta": beta, "beta_sq": beta_sq, "sin2": sin2,
            "C": ceiling, "C7": c7, "pi": pi,
            "e_ch": e_ch, "r_bud": r_bud,
            "c_u1": c_u1, "c_su2": c_su2, "c_su3": c_su3,
            "p3": p3, "p2": p2, "p1": p1,
        }

        # Add surpluses
        for n in range(9):
            s = per_electron_surplus(n, ceiling_int, e_ch, r_bud)
            named_vals[f"s{n}"] = s

        # Phase 1: β^a × sin²^b × C^c × 7^d scan (float precomputation)
        beta_f = float(beta.to_fraction())
        sin2_f = float(sin2.to_fraction())
        ceil_f = float(ceiling.to_fraction())
        c7_f = float(c7.to_fraction())

        bp = [1.0]
        sp = [1.0]
        cp = {0: 1.0}
        dp = {0: 1.0}
        for i in range(1, 5):
            bp.append(bp[-1] * beta_f)
            sp.append(sp[-1] * sin2_f)
            cp[i] = cp[i-1] * ceil_f
            cp[-i] = 1.0 / cp[i]
            dp[i] = dp[i-1] * c7_f
            dp[-i] = 1.0 / dp[i]

        for target_label, target_float in [("k81", target_81), ("k83", target_83)]:
            if target_float == 0:
                continue

            matches = []
            for a in range(5):
                for b in range(5):
                    for c in range(-4, 5):
                        for d in range(-4, 5):
                            if a == 0 and b == 0 and c == 0 and d == 0:
                                continue
                            val_float = bp[a] * sp[b] * cp[c] * dp[d]
                            if val_float <= 0:
                                continue
                            miss = abs((val_float - target_float) / target_float)
                            if miss < 0.05:
                                parts = []
                                if a > 0: parts.append(f"β^{a}")
                                if b > 0: parts.append(f"sin²^{b}")
                                if c != 0: parts.append(f"C^{c}")
                                if d != 0: parts.append(f"7^{d}")
                                # Only build VDR for matches
                                val = VDR(1)
                                for _ in range(a): val = val * beta
                                for _ in range(b): val = val * sin2
                                if c > 0:
                                    for _ in range(c): val = val * ceiling
                                elif c < 0:
                                    for _ in range(-c): val = val / ceiling
                                if d > 0:
                                    for _ in range(d): val = val * c7
                                elif d < 0:
                                    for _ in range(-d): val = val / c7
                                matches.append({
                                    "expr": " × ".join(parts),
                                    "miss_pct": miss * 100,
                                    "value": val,
                                    "a": a, "b": b, "c": c, "d": d,
                                })

            matches.sort(key=lambda x: x["miss_pct"])
            for i, m in enumerate(matches[:10]):
                results[f"scan1_{target_label}_match_{i}_expr"] = m["expr"]
                results[f"scan1_{target_label}_match_{i}_miss_pct"] = VDR(int(m["miss_pct"] * 1000), 1000)
                results[f"scan1_{target_label}_match_{i}_value"] = m["value"]

            results[f"scan1_{target_label}_total_matches"] = len(matches)

        # Phase 2: ratios of named PCTRM quantities (float comparison for speed)
        for target_label, target_float in [("k81", target_81), ("k83", target_83)]:
            if target_float == 0:
                continue
            ratio_matches = []
            names = list(named_vals.keys())
            float_vals = {n: float(named_vals[n].to_fraction()) for n in names}
            for na in names:
                va_float = float_vals[na]
                if va_float <= 0:
                    continue
                for nb in names:
                    vb_float = float_vals[nb]
                    if vb_float <= 0:
                        continue
                    ratio_float = va_float / vb_float
                    if ratio_float <= 0:
                        continue
                    miss = abs((ratio_float - target_float) / target_float)
                    if miss < 0.05:
                        ratio_matches.append({
                            "expr": f"{na}/{nb}",
                            "miss_pct": miss * 100,
                        })

            ratio_matches.sort(key=lambda x: x["miss_pct"])
            for i, m in enumerate(ratio_matches[:5]):
                results[f"scan2_{target_label}_ratio_{i}_expr"] = m["expr"]
                results[f"scan2_{target_label}_ratio_{i}_miss_pct"] = VDR(int(m["miss_pct"] * 1000), 1000)

        # Phase 3: gauge cost ratios
        # c_u1 / c_su3 = sin²/(1-sin²) test
        gauge_ratio_u1_su3 = c_u1 / c_su3
        results["gauge_ratio_u1_su3"] = gauge_ratio_u1_su3
        # c_su2 / c_su3
        gauge_ratio_su2_su3 = c_su2 / c_su3
        results["gauge_ratio_su2_su3"] = gauge_ratio_su2_su3

        # Test gauge ratios against 1-k values
        for target_label, target_val in [("k81", one_minus_k81), ("k83", one_minus_k83)]:
            for gr_name, gr_val in [("u1_su3", gauge_ratio_u1_su3),
                                     ("su2_su3", gauge_ratio_su2_su3)]:
                # Test powers
                for p in range(1, 5):
                    powered = gr_val
                    for _ in range(p - 1):
                        powered = powered * gr_val
                    miss_float = abs(float((powered - target_val).to_fraction()) / float(target_val.to_fraction()))
                    if miss_float < 0.1:
                        results[f"gauge_{gr_name}_pow{p}_vs_1minus{target_label}_miss_pct"] = VDR(int(miss_float * 10000), 100)

        return results

    def report(self, results):
        lines = []
        lines.append("=" * 70)
        lines.append("  MODULI FROM PCTRM STRUCTURAL CONSTANTS")
        lines.append("=" * 70)
        lines.append("")
        lines.append(f"  1-k₈₁ = {fmt(results.get('one_minus_k81'))}")
        lines.append(f"  1-k₈₃ = {fmt(results.get('one_minus_k83'))}")
        lines.append("")

        for target_label in ["k81", "k83"]:
            lines.append(f"  Scan 1 matches for 1-k_{target_label} (β^a×sin²^b×C^c×7^d):")
            total = results.get(f"scan1_{target_label}_total_matches", 0)
            lines.append(f"    Total within 5%: {total}")
            for i in range(10):
                expr = results.get(f"scan1_{target_label}_match_{i}_expr")
                miss = results.get(f"scan1_{target_label}_match_{i}_miss_pct")
                if expr:
                    lines.append(f"    {i+1}. {expr:<40} miss={fmt(miss)}%")
            lines.append("")

            lines.append(f"  Scan 2 ratio matches for 1-k_{target_label} (named_a/named_b):")
            for i in range(5):
                expr = results.get(f"scan2_{target_label}_ratio_{i}_expr")
                miss = results.get(f"scan2_{target_label}_ratio_{i}_miss_pct")
                if expr:
                    lines.append(f"    {i+1}. {expr:<40} miss={fmt(miss)}%")
            lines.append("")

        # Gauge cost results
        lines.append(f"  Gauge ratio U(1)/SU(3) = {fmt(results.get('gauge_ratio_u1_su3'))}")
        lines.append(f"  Gauge ratio SU(2)/SU(3) = {fmt(results.get('gauge_ratio_su2_su3'))}")

        for target_label in ["k81", "k83"]:
            for gr_name in ["u1_su3", "su2_su3"]:
                for p in range(1, 5):
                    key = f"gauge_{gr_name}_pow{p}_vs_1minus{target_label}_miss_pct"
                    miss = results.get(key)
                    if isinstance(miss, VDR):
                        lines.append(f"    ({gr_name})^{p} vs 1-k_{target_label}: miss={fmt(miss)}%")

        lines.append("")
        lines.append(f"  Total outputs: {len(results)}")
        lines.append("=" * 70)
        return lines

