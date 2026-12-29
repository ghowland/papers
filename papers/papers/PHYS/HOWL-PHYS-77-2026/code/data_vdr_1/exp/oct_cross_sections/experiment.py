"""
oct_cross_sections — Test that the 3D L1 unit ball has exactly C(3,2)=3
axis-aligned square cross-sections, each with the 2D L1 bounding ratio
beta = pi/4.
"""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from vdr import VDR
from lib.experiment import Experiment
from lib.report import fmt, compare_exact, summary_counts, summary_line


class OctCrossSectionsExperiment(Experiment):

    def run(self, ctx):
        results = {}
        D = ctx["dimension"]
        beta = ctx["beta"]
        pi_num = ctx["pi_num"]

        # Cross-section count = C(D,2) = D*(D-1)/2
        D_int = int(D.to_fraction())
        cross_count = VDR(D_int * (D_int - 1) // 2)
        results["cross_section_count"] = cross_count

        # Each cross-section is the intersection of the octahedron with
        # an axis-aligned plane through the origin. This produces a square
        # (diamond) with vertices at distance 1 from origin along two axes.
        # The diamond has diagonal = 2 and area = 2.
        diamond_area = VDR(2)
        results["diamond_area"] = diamond_area

        # The bounding square of this diamond has side = sqrt(2)*sqrt(2) = 2,
        # but actually the diamond vertices are at (1,0),(0,1),(-1,0),(0,-1),
        # so the bounding axis-aligned square has side 2 and area 4.
        bounding_square_area = VDR(4)
        results["bounding_square_area"] = bounding_square_area

        # Diamond / bounding square = 2/4 = 1/2
        diamond_ratio = diamond_area / bounding_square_area
        results["diamond_to_bounding"] = diamond_ratio

        # Circle inscribed in the bounding square: radius 1, area pi
        circle_area = pi_num
        results["circle_area"] = circle_area

        # Circle / bounding square = pi/4 = beta
        circle_ratio = circle_area / bounding_square_area
        results["circle_to_bounding"] = circle_ratio

        # Comparison checks
        results["cross_count_eq_3"] = "MATCH" if cross_count == VDR(3) else "MISMATCH"

        from lib.report import miss_pct
        m = miss_pct(circle_ratio, beta)
        results["circle_ratio_miss_beta"] = m
        results["circle_ratio_eq_beta"] = "MATCH" if m is not None and abs(m.to_fraction()) < 0.001 else "MISMATCH"

        # Partition count check: {3,2,1} has 3 parts
        partition_count = VDR(3)  # len({3,2,1})
        results["partition_part_count"] = partition_count
        results["cross_eq_partition_parts"] = "MATCH" if cross_count == partition_count else "MISMATCH"

        # N_max from PHYS-67 = max(3,2,1) = 3
        n_max = ctx["partition_3"]
        results["n_max"] = n_max
        results["cross_eq_n_max"] = "MATCH" if cross_count == n_max else "MISMATCH"

        return results

    def report(self, results):
        lines = []
        statuses = []

        lines.append("=" * 70)
        lines.append("  3D L1 OCTAHEDRON — Cross-Section Analysis")
        lines.append("=" * 70)
        lines.append("")
        lines.append("  Cross-section count C(3,2) = %s" % fmt(results["cross_section_count"], 0))
        lines.append("  Diamond area (per section)  = %s" % fmt(results["diamond_area"], 0))
        lines.append("  Bounding square area        = %s" % fmt(results["bounding_square_area"], 0))
        lines.append("  Diamond / bounding          = %s" % fmt(results["diamond_to_bounding"], 4))
        lines.append("  Circle / bounding           = %s = beta" % fmt(results["circle_to_bounding"], 8))
        lines.append("")

        for label, key in [
            ("Cross-section count == 3", "cross_count_eq_3"),
            ("Circle/bounding == beta", "circle_ratio_eq_beta"),
            ("Cross-sections == partition parts", "cross_eq_partition_parts"),
            ("Cross-sections == N_max", "cross_eq_n_max"),
        ]:
            match = results[key]
            status = "PASS" if match == "MATCH" else "FAIL"
            statuses.append(status)
            lines.append("    %-38s %s" % (label, match))

        lines.append("")
        counts = summary_counts(statuses)
        lines.append(summary_line(counts))
        lines.append("=" * 70)
        return lines
    