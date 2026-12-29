"""
oct_vertex_ceiling — Test whether the 3D L1 unit ball (octahedron)
vertex count equals the channel ceiling, face count equals the 2D L1
circumference, and Euler's formula holds.
"""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from vdr import VDR
from lib.experiment import Experiment
from lib.report import fmt, compare_exact, summary_counts, summary_line


class OctVertexCeilingExperiment(Experiment):

    def run(self, ctx):
        results = {}
        D = ctx["dimension"]
        ceiling = ctx["ceiling"]
        C_L1 = ctx["C_L1"]

        # 3D L1 unit ball (cross-polytope) properties
        # Vertices: 2*D (one per axis direction, positive and negative)
        vertex_count = VDR(2) * D
        results["vertex_count"] = vertex_count

        # Faces: 2^D (one per orthant)
        face_count = VDR(2 ** int(D.to_fraction()))
        results["face_count"] = face_count

        # Edges: 2*D*(D-1)
        edge_count = VDR(2) * D * (D - VDR(1))
        results["edge_count"] = edge_count

        # Euler characteristic: V - E + F = 2
        euler = vertex_count - edge_count + face_count
        results["euler"] = euler

        # Comparisons
        results["vertex_eq_ceiling"] = "MATCH" if vertex_count == ceiling else "MISMATCH"
        results["face_eq_C_L1"] = "MATCH" if face_count == C_L1 else "MISMATCH"
        results["edge_eq_2ceiling"] = "MATCH" if edge_count == VDR(2) * ceiling else "MISMATCH"
        results["euler_eq_2"] = "MATCH" if euler == VDR(2) else "MISMATCH"

        # Derived: ceiling + 1 from vertices
        results["vertex_plus_hierarchy"] = vertex_count + VDR(1)
        results["hierarchy_squared"] = (vertex_count + VDR(1)) * (vertex_count + VDR(1))

        return results

    def report(self, results):
        lines = []
        statuses = []

        lines.append("=" * 70)
        lines.append("  3D L1 OCTAHEDRON — Vertex/Ceiling Comparison")
        lines.append("=" * 70)
        lines.append("")
        lines.append("  Octahedron properties (D=3):")
        lines.append("    Vertices (2D)     = %s" % fmt(results["vertex_count"], 0))
        lines.append("    Faces (2^D)       = %s" % fmt(results["face_count"], 0))
        lines.append("    Edges (2D(D-1))   = %s" % fmt(results["edge_count"], 0))
        lines.append("    Euler (V-E+F)     = %s" % fmt(results["euler"], 0))
        lines.append("")
        lines.append("  Comparisons:")

        for label, key in [
            ("Vertices == Ceiling (6)", "vertex_eq_ceiling"),
            ("Faces == L1 circumference (8)", "face_eq_C_L1"),
            ("Edges == 2 × Ceiling (12)", "edge_eq_2ceiling"),
            ("Euler == 2", "euler_eq_2"),
        ]:
            match = results[key]
            status = "PASS" if match == "MATCH" else "FAIL"
            statuses.append(status)
            lines.append("    %-38s %s" % (label, match))

        lines.append("")
        lines.append("  Derived:")
        lines.append("    Vertices + 1 (hierarchy) = %s" % fmt(results["vertex_plus_hierarchy"], 0))
        lines.append("    (V+1)^2                  = %s" % fmt(results["hierarchy_squared"], 0))
        lines.append("")

        counts = summary_counts(statuses)
        lines.append(summary_line(counts))
        lines.append("=" * 70)
        return lines
    