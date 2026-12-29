"""
oct_cancellation_21 — Test whether the QED cancellation ratio C(7,2)=21
connects to the 3D L1 octahedron through the pairwise count of
vertices + hierarchy direction.
"""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from vdr import VDR
from lib.experiment import Experiment
from lib.report import fmt, miss_pct, summary_counts, summary_line


class OctCancellation21Experiment(Experiment):

    def run(self, ctx):
        results = {}
        ceiling = ctx["ceiling"]
        ceil_p1 = ctx["ceiling_plus_one"]
        vertex_count = ctx["vertex_count"]
        face_count = ctx["face_count"]
        edge_count = ctx["edge_count"]
        measured_ratio = ctx["measured_leakage_ratio"]

        # C(vertex_count + 1, 2) = C(7, 2) = 21
        v_plus_1 = vertex_count + VDR(1)
        c_v_plus_1 = v_plus_1 * (v_plus_1 - VDR(1)) / VDR(2)
        results["c_vertex_plus_1_2"] = c_v_plus_1

        # C(vertex_count, 2) = C(6, 2) = 15 (control — should NOT match)
        c_v = vertex_count * (vertex_count - VDR(1)) / VDR(2)
        results["c_vertex_2"] = c_v

        # C(face_count, 2) = C(8, 2) = 28 (control — should NOT match)
        c_f = face_count * (face_count - VDR(1)) / VDR(2)
        results["c_face_2"] = c_f

        # Edge count = 12 (control)
        results["edge_count"] = edge_count

        # C(ceiling + 1, 2) = C(7, 2) = 21 (should match, same as c_v_plus_1)
        c_ceil_p1 = ceil_p1 * (ceil_p1 - VDR(1)) / VDR(2)
        results["c_ceiling_plus_1_2"] = c_ceil_p1

        # Consistency: vertex-based and ceiling-based give same result
        results["vertex_ceiling_agree"] = "MATCH" if c_v_plus_1 == c_ceil_p1 else "MISMATCH"

        # Miss from measured leakage ratio
        m_21 = miss_pct(c_v_plus_1, measured_ratio)
        results["c21_vs_measured_miss_pct"] = m_21

        m_15 = miss_pct(c_v, measured_ratio)
        results["c15_vs_measured_miss_pct"] = m_15

        m_28 = miss_pct(c_f, measured_ratio)
        results["c28_vs_measured_miss_pct"] = m_28

        m_12 = miss_pct(edge_count, measured_ratio)
        results["edges_vs_measured_miss_pct"] = m_12

        # Best match determination
        candidates = [
            ("C(V+1,2)=21", c_v_plus_1, m_21),
            ("C(V,2)=15", c_v, m_15),
            ("C(F,2)=28", c_f, m_28),
            ("edges=12", edge_count, m_12),
        ]

        for name, val, miss in candidates:
            safe_name = name.replace("(", "").replace(")", "").replace(",", "_").replace("=", "_").replace("+", "p")
            results["cand_" + safe_name + "_value"] = val
            results["cand_" + safe_name + "_miss"] = miss

        return results

    def report(self, results):
        lines = []
        statuses = []

        lines.append("=" * 70)
        lines.append("  3D L1 OCTAHEDRON — Cancellation Ratio C(7,2) = 21")
        lines.append("=" * 70)
        lines.append("")
        lines.append("  Measured leakage ratio A2->A3 = 21.67")
        lines.append("")
        lines.append("  Candidates from octahedron:")
        lines.append("    C(V+1, 2) = C(7,2) = %s   miss = %s %%" % (
            fmt(results["c_vertex_plus_1_2"], 0),
            fmt(results["c21_vs_measured_miss_pct"], 2)))
        lines.append("    C(V, 2)   = C(6,2) = %s   miss = %s %%" % (
            fmt(results["c_vertex_2"], 0),
            fmt(results["c15_vs_measured_miss_pct"], 2)))
        lines.append("    C(F, 2)   = C(8,2) = %s   miss = %s %%" % (
            fmt(results["c_face_2"], 0),
            fmt(results["c28_vs_measured_miss_pct"], 2)))
        lines.append("    Edges             = %s   miss = %s %%" % (
            fmt(results["edge_count"], 0),
            fmt(results["edges_vs_measured_miss_pct"], 2)))
        lines.append("")

        # C(7,2) should be closest
        m21 = results["c21_vs_measured_miss_pct"]
        s_best = "PASS" if m21 is not None and abs(m21.to_fraction()) < 5.0 else "FAIL"
        statuses.append(s_best)
        lines.append("    C(7,2) = 21 within 5%% of measured?   %s" % s_best)

        # Controls should be worse
        m15 = results["c15_vs_measured_miss_pct"]
        s_c15 = "PASS" if m15 is not None and abs(m15.to_fraction()) > abs(m21.to_fraction()) else "FAIL"
        statuses.append(s_c15)
        lines.append("    C(6,2) = 15 worse than C(7,2)?        %s" % s_c15)

        m28 = results["c28_vs_measured_miss_pct"]
        s_c28 = "PASS" if m28 is not None and abs(m28.to_fraction()) > abs(m21.to_fraction()) else "FAIL"
        statuses.append(s_c28)
        lines.append("    C(8,2) = 28 worse than C(7,2)?        %s" % s_c28)

        m12 = results["edges_vs_measured_miss_pct"]
        s_e12 = "PASS" if m12 is not None and abs(m12.to_fraction()) > abs(m21.to_fraction()) else "FAIL"
        statuses.append(s_e12)
        lines.append("    Edges = 12 worse than C(7,2)?         %s" % s_e12)

        lines.append("")
        lines.append("  Vertex/ceiling consistency:")
        s_vc = "PASS" if results["vertex_ceiling_agree"] == "MATCH" else "FAIL"
        statuses.append(s_vc)
        lines.append("    Vertex-based == ceiling-based?        %s" % s_vc)

        lines.append("")
        counts = summary_counts(statuses)
        lines.append(summary_line(counts))
        lines.append("=" * 70)
        return lines
    