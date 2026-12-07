"""
CODATA experiment: source of all constants.

This experiment has no computation. It loads all constants from
its input JSON files and exports them for other experiments to import.
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from lib.experiment import Experiment


class CodataExperiment(Experiment):

    def run(self, ctx):
        """No computation. Just pass through all loaded constants."""
        return dict(ctx)

    def report(self, results):
        lines = []
        lines.append("=" * 70)
        lines.append("  CODATA CONSTANTS VAULT")
        lines.append(f"  {len(results)} constants loaded")
        lines.append("=" * 70)
        for name in sorted(results.keys()):
            v = results[name]
            if hasattr(v, 'to_fraction'):
                frac = v.to_fraction()
                lines.append(f"  {name:<50} {float(frac):.10g}")
            else:
                lines.append(f"  {name:<50} {v}")
        return lines

