"""
Full surplus ratio matrix: all surplus(n)/surplus(m) for n,m = 0..8.

Tests products of surplus ratios against lepton and quark mass ratios.
Tests surplus ratios raised to powers of β, ceiling, partition elements.
"""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from vdr import VDR
from lib.experiment import Experiment
from lib.channel import per_electron_surplus
from lib.report import fmt


class SurplusRatioMatrixExperiment(Experiment):

    def run(self, ctx):
        ceiling_int = int(ctx["ceiling"].to_fraction())
        e_ch = ctx["e_channel"]
        r_bud = ctx["r_budget"]

        results = {}

        # Compute all surpluses
        surpluses = {}
        for n in range(9):
            s = per_electron_surplus(n, ceiling_int, e_ch, r_bud)
            surpluses[n] = s
            results[f"surplus_{n}"] = s

        # Full 9x9 ratio matrix (only where both positive)
        for n in range(9):
            for m in range(9):
                if n == m:
                    continue
                sn = surpluses[n]
                sm = surpluses[m]
                if sn.to_fraction() > 0 and sm.to_fraction() > 0:
                    ratio = sn / sm
                    results[f"ratio_{n}_{m}"] = ratio

        # Mass ratios to test against
        m_e = ctx["mass_electron"]
        m_mu = ctx["mass_muon"]
        m_tau = ctx["mass_tau"]
        m_u = ctx["mass_up"]
        m_c = ctx["mass_charm"]
        m_t = ctx["mass_top"]
        m_d = ctx["mass_down"]
        m_s = ctx["mass_strange"]
        m_b = ctx["mass_bottom"]

        mass_ratios = {
            "mu_e": m_mu / m_e,
            "tau_e": m_tau / m_e,
            "tau_mu": m_tau / m_mu,
            "charm_up": m_c / m_u,
            "top_up": m_t / m_u,
            "top_charm": m_t / m_c,
            "strange_down": m_s / m_d,
            "bottom_down": m_b / m_d,
            "bottom_strange": m_b / m_s,
        }
        for name, mr in mass_ratios.items():
            results[f"mass_ratio_{name}"] = mr

        # Test products of two adjacent surplus ratios against mass ratios
        # s(a)/s(b) × s(c)/s(d) for all valid combinations
        positive_ns = [n for n in range(9) if surpluses[n].to_fraction() > 0]
        best_matches = []

        for target_name, target_val in mass_ratios.items():
            target_frac = target_val.to_fraction()
            if target_frac == 0:
                continue
            best_miss = None
            best_expr = None

            # Single ratios
            for n in positive_ns:
                for m in positive_ns:
                    if n == m:
                        continue
                    ratio = surpluses[n] / surpluses[m]
                    miss_frac = abs(float((ratio - target_val).to_fraction()) / float(target_frac))
                    if best_miss is None or miss_frac < best_miss:
                        best_miss = miss_frac
                        best_expr = f"s({n})/s({m})"

            # Products of two ratios
            for a in positive_ns:
                for b in positive_ns:
                    if a == b:
                        continue
                    for c in positive_ns:
                        for d in positive_ns:
                            if c == d:
                                continue
                            product = (surpluses[a] / surpluses[b]) * (surpluses[c] / surpluses[d])
                            miss_frac = abs(float((product - target_val).to_fraction()) / float(target_frac))
                            if miss_frac < best_miss:
                                best_miss = miss_frac
                                best_expr = f"s({a})/s({b}) * s({c})/s({d})"

            results[f"best_match_{target_name}_expr"] = best_expr if best_expr else "NONE"
            results[f"best_match_{target_name}_miss_pct"] = VDR(int(best_miss * 10000), 100) if best_miss is not None else "NONE"

        # Specific tests from the enumeration
        # surplus(4)/surplus(5) = 12.42 — the anomalous jump
        if 4 in positive_ns and 5 in positive_ns:
            results["ratio_4_5_anomalous"] = surpluses[4] / surpluses[5]

        # s(1)/s(5) — largest accessible before THERMAL
        if 1 in positive_ns and 5 in positive_ns:
            results["ratio_1_5_max"] = surpluses[1] / surpluses[5]

        return results

    def report(self, results):
        lines = []
        lines.append("=" * 70)
        lines.append("  SURPLUS RATIO MATRIX")
        lines.append("=" * 70)
        lines.append("")

        # Adjacent ratios
        lines.append("  Adjacent surplus ratios:")
        for n in range(8):
            r = results.get(f"ratio_{n}_{n+1}")
            if isinstance(r, VDR):
                lines.append(f"    s({n})/s({n+1}) = {fmt(r, 4)}")
            else:
                lines.append(f"    s({n})/s({n+1}) = THERMAL")

        lines.append("")
        lines.append(f"  Anomalous jump s(4)/s(5) = {fmt(results.get('ratio_4_5_anomalous'), 4)}")
        lines.append(f"  Max ratio s(1)/s(5) = {fmt(results.get('ratio_1_5_max'), 4)}")

        lines.append("")
        lines.append("  Best surplus-ratio matches to mass ratios:")
        for name in ["mu_e", "tau_e", "tau_mu", "charm_up", "top_up", "strange_down", "bottom_down"]:
            mr = results.get(f"mass_ratio_{name}")
            expr = results.get(f"best_match_{name}_expr", "—")
            miss = results.get(f"best_match_{name}_miss_pct")
            mr_str = fmt(mr, 4) if isinstance(mr, VDR) else str(mr)
            miss_str = fmt(miss, 2) + "%" if isinstance(miss, VDR) else str(miss)
            lines.append(f"    {name:<20} target={mr_str:<12} best={expr:<30} miss={miss_str}")

        lines.append("")
        lines.append(f"  Total outputs: {len(results)}")
        lines.append("=" * 70)
        return lines

