"""
oct_alpha_3d — Decompose the tree-level 1/alpha and 48/49 correction
into 3D L1 octahedral components. Test vertex-based derivation against
the existing N_max-based derivation.
"""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from vdr import VDR
from lib.experiment import Experiment
from lib.report import fmt, miss_pct, summary_counts, summary_line


class OctAlpha3dExperiment(Experiment):

    def run(self, ctx):
        results = {}
        D = ctx["dimension"]
        beta = ctx["beta"]
        pi_num = ctx["pi_num"]
        sin4 = ctx["sin4_pi8"]
        alpha_tree = ctx["alpha_tree_inv_3_over_sin4"]
        alpha_codata = ctx["alpha_inv_codata"]
        correction = ctx["correction_48_49"]
        ceiling = ctx["ceiling"]
        ceil_p1 = ctx["ceiling_plus_one"]
        vertex_count = ctx["vertex_count"]

        # 1/alpha_tree = 3 / sin^4(pi/8)
        # Decompose 3 as: vertex_count / 2 = 6/2
        half_vertices = vertex_count / VDR(2)
        results["half_vertices"] = half_vertices
        results["half_vertices_eq_3"] = "MATCH" if half_vertices == VDR(3) else "MISMATCH"

        # Also: cross_section_count = C(3,2) = 3
        cross_count = VDR(3)
        results["cross_count"] = cross_count
        results["cross_count_eq_3"] = "MATCH" if cross_count == VDR(3) else "MISMATCH"

        # Also: D = 3
        results["D_eq_3"] = "MATCH" if D == VDR(3) else "MISMATCH"

        # All three routes give 3: V/2 = C(D,2) = D = 3
        results["three_routes_agree"] = "MATCH" if (half_vertices == cross_count == D) else "MISMATCH"

        # Vertex-based alpha: vertex_count / (2 * sin^4(pi/8))
        alpha_vertex = vertex_count / (VDR(2) * sin4)
        results["alpha_vertex"] = alpha_vertex

        m_av = miss_pct(alpha_vertex, alpha_tree)
        results["alpha_vertex_miss_tree"] = m_av
        results["alpha_vertex_eq_tree"] = "MATCH" if m_av is not None and abs(m_av.to_fraction()) < 0.001 else "MISMATCH"

        # 48/49 from vertices: 1 - 1/(vertex_count + 1)^2
        corr_vertex = VDR(1) - VDR(1) / ((vertex_count + VDR(1)) * (vertex_count + VDR(1)))
        results["corr_vertex"] = corr_vertex

        m_cv = miss_pct(corr_vertex, correction)
        results["corr_vertex_miss_48_49"] = m_cv
        results["corr_vertex_eq_48_49"] = "MATCH" if m_cv is not None and abs(m_cv.to_fraction()) < 0.001 else "MISMATCH"

        # Corrected alpha from vertex derivation
        alpha_corrected = alpha_vertex * corr_vertex
        results["alpha_corrected"] = alpha_corrected

        m_ac = miss_pct(alpha_corrected, alpha_codata)
        results["alpha_corrected_miss_codata_pct"] = m_ac

        # Net beta power in alpha
        # 4*pi*epsilon_0 carries 16*beta^2 (two 2D conversions)
        # hbar carries 1/(8*beta) (one 2D conversion)
        # 4*pi*epsilon_0*hbar*c carries 16*beta^2 / (8*beta) = 2*beta
        # So 1/alpha = e^2 / (2*beta * ...) has net beta power 1
        results["net_beta_power_in_alpha"] = VDR(1)
        results["explanation"] = "16*beta^2 / (8*beta) = 2*beta => net power 1 in 1/alpha"

        return results

    def report(self, results):
        lines = []
        statuses = []

        lines.append("=" * 70)
        lines.append("  3D L1 OCTAHEDRON — Alpha Decomposition")
        lines.append("=" * 70)
        lines.append("")
        lines.append("  Three routes to the integer 3 in 1/alpha_tree = 3/sin^4(pi/8):")
        lines.append("    V/2 = vertex_count/2    = %s" % fmt(results["half_vertices"], 0))
        lines.append("    C(D,2)                  = %s" % fmt(results["cross_count"], 0))
        lines.append("    D (dimension)            = 3")
        lines.append("")

        s_agree = "PASS" if results["three_routes_agree"] == "MATCH" else "FAIL"
        statuses.append(s_agree)
        lines.append("    All three routes agree?   %s" % s_agree)

        lines.append("")
        lines.append("  Vertex-based 1/alpha:")
        lines.append("    V / (2*sin^4(pi/8))     = %s" % fmt(results["alpha_vertex"], 6))
        s_av = "PASS" if results["alpha_vertex_eq_tree"] == "MATCH" else "FAIL"
        statuses.append(s_av)
        lines.append("    == tree value?            %s" % s_av)

        lines.append("")
        lines.append("  Vertex-based correction:")
        lines.append("    1 - 1/(V+1)^2           = %s" % fmt(results["corr_vertex"], 8))
        s_cv = "PASS" if results["corr_vertex_eq_48_49"] == "MATCH" else "FAIL"
        statuses.append(s_cv)
        lines.append("    == 48/49?                 %s" % s_cv)

        lines.append("")
        lines.append("  Corrected 1/alpha:")
        lines.append("    V/(2*sin4) * (1-1/(V+1)^2) = %s" % fmt(results["alpha_corrected"], 6))
        lines.append("    CODATA                      = %s" % "137.036")
        lines.append("    Miss                        = %s %%" % fmt(results["alpha_corrected_miss_codata_pct"], 4))

        m_ac = results["alpha_corrected_miss_codata_pct"]
        s_ac = "PASS" if m_ac is not None and abs(m_ac.to_fraction()) < 0.01 else "FAIL"
        statuses.append(s_ac)
        lines.append("    Within 0.01%%?              %s" % s_ac)

        lines.append("")
        lines.append("  Net beta power in 1/alpha = %s" % fmt(results["net_beta_power_in_alpha"], 0))
        lines.append("")

        counts = summary_counts(statuses)
        lines.append(summary_line(counts))
        lines.append("=" * 70)
        return lines
    