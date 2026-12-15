"""
Cross-topology ratio analysis.

Computes all inter-integral ratios from the 6 Laporta integrals.
Tests each ratio against PCTRM structural numbers: ceiling, ceiling+1,
partition elements, β, sin²(π/8), and their products.

Key test: C81a/C83a ≈ 42 = 6×7 = ceiling × (ceiling+1).
"""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from vdr import VDR
from lib.experiment import Experiment
from lib.report import fmt


INTEGRALS = ["c81a", "c81b", "c81c", "c83a", "c83b", "c83c"]
SIGNS = {"c81a": 1, "c81b": -1, "c81c": -1, "c83a": 1, "c83b": -1, "c83c": -1}


class CrossTopologyRatiosExperiment(Experiment):

    def run(self, ctx):
        results = {}

        # Load signed integral values
        vals = {}
        for name in INTEGRALS:
            mag = ctx[f"laporta_{name}_magnitude"]
            vals[name] = mag * VDR(SIGNS[name])
            results[f"signed_{name}"] = vals[name]

        ceiling = ctx["ceiling"]
        c7 = ctx["ceiling_plus_one"]
        beta = ctx["beta"]
        sin2 = ctx["sin2_pi8"]
        pi = ctx["pi_num"]

        # All pairwise ratios (using magnitudes for unsigned ratios)
        for i, a in enumerate(INTEGRALS):
            for b in INTEGRALS[i+1:]:
                mag_a = ctx[f"laporta_{a}_magnitude"]
                mag_b = ctx[f"laporta_{b}_magnitude"]
                ratio = mag_a / mag_b
                results[f"ratio_{a}_{b}"] = ratio

                # Signed ratio
                signed_ratio = vals[a] / vals[b]
                results[f"signed_ratio_{a}_{b}"] = signed_ratio

        # Key ratio: C81a/C83a
        r_81a_83a = ctx["laporta_c81a_magnitude"] / ctx["laporta_c83a_magnitude"]
        results["ratio_c81a_c83a"] = r_81a_83a
        results["c_times_c7"] = ceiling * c7  # 6 × 7 = 42
        residual_42 = r_81a_83a - ceiling * c7
        results["residual_from_42"] = residual_42

        # Test residual against PCTRM quantities
        # residual ≈ 0.110
        for name, val in [
            ("beta_sq_over_ceiling", beta * beta / ceiling),
            ("sin2_pi8", sin2),
            ("1_over_ceiling", VDR(1) / ceiling),
            ("surplus_4_approx", VDR(164436, 1000000)),  # from prior computation
            ("beta_over_c7", beta / c7),
            ("sin2_over_2", sin2 / VDR(2)),
        ]:
            if val.to_fraction() != 0:
                miss = (residual_42 - val) / val * VDR(100)
                results[f"residual42_vs_{name}_miss_pct"] = miss

        # Within-topology ratios
        # Topology 81: a/b, b/c, a/c
        for topo, members in [("81", ["c81a","c81b","c81c"]), ("83", ["c83a","c83b","c83c"])]:
            a, b, c = members
            mag_a = ctx[f"laporta_{a}_magnitude"]
            mag_b = ctx[f"laporta_{b}_magnitude"]
            mag_c = ctx[f"laporta_{c}_magnitude"]
            results[f"topo{topo}_ab"] = vals[a] / vals[b]
            results[f"topo{topo}_bc"] = vals[b] / vals[c]
            results[f"topo{topo}_ac"] = vals[a] / vals[c]

        # Test within-topology ratios against simple fractions
        near_rationals = [
            ("topo81_ab", VDR(-40, 3)),
            ("topo81_bc", VDR(37, 1)),
            ("topo83_ab", VDR(-24, 7)),
            ("topo83_bc", VDR(13, 7)),
        ]
        for key, target in near_rationals:
            actual = results.get(key)
            if actual is not None:
                miss = (actual - target) / target * VDR(100)
                results[f"{key}_near_{int(target.to_fraction().numerator)}_{int(abs(target.to_fraction().denominator))}_miss_pct"] = miss

        # Ratio of ratios: (C81a/C81b) / (C83a/C83b)
        t81_ab = results.get("topo81_ab")
        t83_ab = results.get("topo83_ab")
        if t81_ab is not None and t83_ab is not None:
            rr_ab = t81_ab / t83_ab
            results["ratio_of_ratios_ab"] = rr_ab

        # Test 13/7 connection: 13 = SU(2) beta numerator, 7 = ceiling+1
        results["su2_beta_num"] = VDR(13)
        results["c83_bc_target_13_7"] = VDR(13, 7)

        return results

    def report(self, results):
        lines = []
        lines.append("=" * 70)
        lines.append("  CROSS-TOPOLOGY RATIO ANALYSIS")
        lines.append("=" * 70)
        lines.append("")

        # Key ratio
        lines.append(f"  C81a/C83a = {fmt(results.get('ratio_c81a_c83a'), 4)}")
        lines.append(f"  ceiling × (ceiling+1) = {fmt(results.get('c_times_c7'))}")
        lines.append(f"  Residual from 42 = {fmt(results.get('residual_from_42'), 4)}")
        lines.append("")

        # Residual tests
        lines.append("  Residual 0.110 tested against:")
        for name in ["beta_sq_over_ceiling", "sin2_pi8", "1_over_ceiling",
                      "surplus_4_approx", "beta_over_c7", "sin2_over_2"]:
            miss = results.get(f"residual42_vs_{name}_miss_pct")
            if isinstance(miss, VDR):
                lines.append(f"    {name:<30} miss={fmt(miss,1)}%")
        lines.append("")

        # Within-topology
        lines.append("  Within-topology ratios:")
        for topo in ["81", "83"]:
            ab = results.get(f"topo{topo}_ab")
            bc = results.get(f"topo{topo}_bc")
            ac = results.get(f"topo{topo}_ac")
            lines.append(f"    Topo {topo}: a/b={fmt(ab,4)}  b/c={fmt(bc,4)}  a/c={fmt(ac,4)}")

        lines.append("")
        lines.append("  Near-rational tests:")
        for key, num, den in [("topo81_ab", -40, 3), ("topo81_bc", 37, 1),
                               ("topo83_ab", -24, 7), ("topo83_bc", 13, 7)]:
            miss_key = f"{key}_near_{num}_{abs(den)}_miss_pct"
            miss = results.get(miss_key)
            if isinstance(miss, VDR):
                lines.append(f"    {key} vs {num}/{den}: miss={fmt(miss)}%")

        rr = results.get("ratio_of_ratios_ab")
        if rr is not None:
            lines.append(f"\n  Ratio of ratios (a/b)₈₁/(a/b)₈₃ = {fmt(rr, 4)}")

        lines.append("")
        lines.append(f"  Total outputs: {len(results)}")
        lines.append("=" * 70)
        return lines


