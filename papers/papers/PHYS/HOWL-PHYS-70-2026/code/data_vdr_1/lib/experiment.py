"""
Base Experiment class for data_vdr_1.

Every experiment is a Python class that:
  1. Loads inputs from in/*.json (local data + imports from other experiments)
  2. Runs computation in run()
  3. Writes results to out/results.json
  4. Reports via report()

All constants come from input JSON. Nothing is hard-coded.
"""

import json
import os
from pathlib import Path
from vdr import VDR
from vdr.linalg import vdr_to_dict, vdr_from_dict


def vdr_to_json(v):
    """Convert VDR to JSON-serializable dict with v/d/r integer fields."""
    return {"v": v.v, "d": v.d, "r": v.r.base if v.r.is_atomic else 0}


def vdr_from_json(d):
    """Reconstruct VDR from JSON dict with v/d/r integer fields."""
    return VDR(int(d["v"]), int(d["d"]), int(d.get("r", 0)))


def load_input_file(path):
    """Load a single input JSON file, return dict of name -> VDR."""
    with open(path, "r") as f:
        raw = json.load(f)
    result = {}
    if "data" in raw:
        for name, triple in raw["data"].items():
            result[name] = vdr_from_json(triple)
    return result, raw.get("import", {})


def resolve_imports(imports, exp_root):
    """Resolve import references to other experiments' in/ or out/ data."""
    result = {}
    for local_name, ref in imports.items():
        exp_name = ref["exp"]
        ref_type = ref["type"]  # "in" or "out"
        ref_name = ref["name"]

        if ref_type == "in":
            # Load from another experiment's input files
            in_dir = exp_root / exp_name / "in"
            for json_file in sorted(in_dir.glob("*.json")):
                data, _ = load_input_file(json_file)
                if ref_name in data:
                    result[local_name] = data[ref_name]
                    break
            else:
                raise KeyError(
                    f"Import {local_name}: {ref_name} not found in {exp_name}/in/"
                )
        elif ref_type == "out":
            # Load from another experiment's output
            out_path = exp_root / exp_name / "out" / "results.json"
            if not out_path.exists():
                raise FileNotFoundError(
                    f"Import {local_name}: {exp_name}/out/results.json not found. "
                    f"Run {exp_name} first."
                )
            with open(out_path, "r") as f:
                out_data = json.load(f)
            if ref_name not in out_data:
                raise KeyError(
                    f"Import {local_name}: {ref_name} not found in {exp_name}/out/results.json"
                )
            val = out_data[ref_name]
            if isinstance(val, dict) and "v" in val:
                result[local_name] = vdr_from_json(val)
            else:
                # Non-VDR value (string, number, etc.)
                result[local_name] = val
        else:
            raise ValueError(f"Import type must be 'in' or 'out', got '{ref_type}'")

    return result


class Experiment:
    """
    Base class for all experiments.

    Subclass must implement:
        run(ctx) -> dict of name -> value
        report(results) -> list of strings

    ctx is a flat dict of all input variables (local + imported),
    keyed by the name given in the input JSON files.
    """

    def __init__(self, name, exp_root):
        self.name = name
        self.exp_root = Path(exp_root)
        self.exp_dir = self.exp_root / name
        self.in_dir = self.exp_dir / "in"
        self.out_dir = self.exp_dir / "out"

    def load_context(self):
        """Load all inputs: local data + resolved imports."""
        ctx = {}
        all_imports = {}

        if self.in_dir.exists():
            for json_file in sorted(self.in_dir.glob("*.json")):
                data, imports = load_input_file(json_file)
                ctx.update(data)
                all_imports.update(imports)

        if all_imports:
            resolved = resolve_imports(all_imports, self.exp_root)
            ctx.update(resolved)

        return ctx

    def save_results(self, results):
        """Write results to out/results.json."""
        self.out_dir.mkdir(parents=True, exist_ok=True)
        out_path = self.out_dir / "results.json"

        serializable = {}
        for k, v in results.items():
            if isinstance(v, VDR):
                serializable[k] = vdr_to_json(v)
            elif isinstance(v, (int, float, str, bool)):
                serializable[k] = v
            elif isinstance(v, list):
                serializable[k] = [
                    vdr_to_json(x) if isinstance(x, VDR) else x
                    for x in v
                ]
            elif isinstance(v, dict):
                serializable[k] = {
                    kk: vdr_to_json(vv) if isinstance(vv, VDR) else vv
                    for kk, vv in v.items()
                }
            else:
                serializable[k] = str(v)

        with open(out_path, "w") as f:
            json.dump(serializable, f, indent=2)

        return out_path

    def run(self, ctx):
        """Override: compute results from context. Return dict."""
        raise NotImplementedError

    def report(self, results):
        """Override: return list of report lines."""
        raise NotImplementedError

    def execute(self):
        """Full pipeline: load -> run -> save -> report."""
        ctx = self.load_context()
        results = self.run(ctx)
        out_path = self.save_results(results)
        lines = self.report(results)
        return results, lines, out_path

