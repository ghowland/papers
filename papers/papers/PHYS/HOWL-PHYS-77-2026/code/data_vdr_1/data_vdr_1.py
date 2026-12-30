#!/usr/bin/env python3
"""
data_vdr_1 — VDR experiment framework for PCTRM computations.

Usage:
  ./data_vdr_1.py list                List all experiments
  ./data_vdr_1.py run <name>          Run one experiment
  ./data_vdr_1.py runall              Run all experiments
  ./data_vdr_1.py program <name>      Run a program (ordered experiment list)
  ./data_vdr_1.py report <name>       Print report for one experiment
  ./data_vdr_1.py search <query>      Search across all outputs
  ./data_vdr_1.py info <name> <key>   Print one output value
"""

import sys
import os
import json
import importlib.util
from pathlib import Path

try:
    sys.set_int_max_str_digits(1000000)
except Exception:
    pass


ROOT = Path(__file__).parent
EXP_DIR = ROOT / "exp"
PROGRAM_DIR = ROOT / "program"


def discover_experiments():
    """Find all experiments by scanning exp/ subdirectories."""
    experiments = []
    if not EXP_DIR.exists():
        return experiments
    for d in sorted(EXP_DIR.iterdir()):
        if d.is_dir() and (d / "experiment.py").exists():
            experiments.append(d.name)
    return experiments


def load_experiment(name):
    """Load an experiment class from its module."""
    mod_path = EXP_DIR / name / "experiment.py"
    if not mod_path.exists():
        print(f"ERROR: Experiment '{name}' not found at {mod_path}")
        sys.exit(1)

    spec = importlib.util.spec_from_file_location(f"exp_{name}", mod_path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)

    # Find the Experiment subclass
    for attr_name in dir(mod):
        obj = getattr(mod, attr_name)
        if (isinstance(obj, type)
                and hasattr(obj, 'run')
                and hasattr(obj, 'report')
                and attr_name != 'Experiment'
                and obj.__module__ == mod.__name__):
            return obj(name, str(EXP_DIR))

    print(f"ERROR: No Experiment subclass found in {mod_path}")
    sys.exit(1)


def cmd_list():
    """List all experiments."""
    experiments = discover_experiments()
    print("=" * 70)
    print(f"  EXPERIMENTS: {len(experiments)} found")
    print("=" * 70)
    for name in experiments:
        out_path = EXP_DIR / name / "out" / "results.json"
        status = "  [done]" if out_path.exists() else "  [    ]"
        in_dir = EXP_DIR / name / "in"
        in_count = len(list(in_dir.glob("*.json"))) if in_dir.exists() else 0
        print(f"  {status} {name:<40} ({in_count} input files)")
    print("=" * 70)


def cmd_run(name):
    """Run one experiment."""
    exp = load_experiment(name)
    print(f"Running {name}...")
    results, lines, out_path = exp.execute()
    for line in lines:
        print(line)
    print(f"\n  Output: {out_path}")
    print(f"  Values: {len(results)}")


def cmd_runall():
    """Run all experiments in discovery order."""
    for name in discover_experiments():
        cmd_run(name)
        print()


def cmd_program(prog_name):
    """Run experiments in program-specified order."""
    prog_path = PROGRAM_DIR / f"{prog_name}.json"
    if not prog_path.exists():
        print(f"ERROR: Program '{prog_name}' not found at {prog_path}")
        sys.exit(1)

    # print("Open: %s" % prog_path)
    with open(prog_path, "r") as f:
        prog = json.load(f)

    print(f"Running program: {prog.get('name', prog_name)}")
    print(f"  {prog.get('description', '')}")
    print(f"  {len(prog['experiments'])} experiments")
    print()

    for name in prog["experiments"]:
        cmd_run(name)
        print()

    print("Program complete.")


def cmd_report(name):
    """Print report for an experiment from saved results."""
    out_path = EXP_DIR / name / "out" / "results.json"
    if not out_path.exists():
        print(f"ERROR: No results for '{name}'. Run it first.")
        sys.exit(1)

    exp = load_experiment(name)
    with open(out_path, "r") as f:
        raw = json.load(f)

    # Reconstruct VDR values for report
    from lib.experiment import vdr_from_json
    results = {}
    for k, v in raw.items():
        if isinstance(v, dict) and "v" in v and "d" in v:
            results[k] = vdr_from_json(v)
        else:
            results[k] = v

    lines = exp.report(results)
    for line in lines:
        print(line)


def cmd_search(query):
    """Search across all experiment outputs."""
    query_lower = query.lower()
    print("=" * 70)
    print(f"  SEARCH: '{query}'")
    print("=" * 70)

    matches = 0
    for name in discover_experiments():
        out_path = EXP_DIR / name / "out" / "results.json"
        if not out_path.exists():
            continue
        with open(out_path, "r") as f:
            raw = json.load(f)
        for k, v in raw.items():
            if query_lower in k.lower():
                if isinstance(v, dict) and "v" in v:
                    frac_v = v["v"]
                    frac_d = v["d"]
                    if frac_d == 1:
                        val_str = str(frac_v)
                    else:
                        val_str = f"{frac_v}/{frac_d} = {frac_v/frac_d:.10g}"
                else:
                    val_str = str(v)
                print(f"  [{name:<30}] {k:<40} {val_str}")
                matches += 1

    print(f"\n  {matches} matches")
    print("=" * 70)


def cmd_info(name, key):
    """Print detailed info for one output value."""
    out_path = EXP_DIR / name / "out" / "results.json"
    if not out_path.exists():
        print(f"ERROR: No results for '{name}'.")
        sys.exit(1)
    with open(out_path, "r") as f:
        raw = json.load(f)
    if key not in raw:
        print(f"ERROR: Key '{key}' not found in {name}/out/results.json")
        sys.exit(1)

    v = raw[key]
    print("=" * 70)
    print(f"  {name} / {key}")
    print("=" * 70)
    if isinstance(v, dict) and "v" in v:
        print(f"  v = {v['v']}")
        print(f"  d = {v['d']}")
        print(f"  r = {v.get('r', 0)}")
        if v['d'] != 0:
            print(f"  float = {v['v'] / v['d']:.15g}")
    else:
        print(f"  value = {v}")
    print("=" * 70)


def main():
    if len(sys.argv) < 2:
        print("data_vdr_1 CLI v1.0")
        print()
        print("Usage: ./data_vdr_1.py <command> [args]")
        print()
        print("Commands:")
        print("  list                  List all experiments")
        print("  run <experiment>      Run one experiment")
        print("  runall                Run all experiments")
        print("  program <name>        Run a program (ordered experiment list)")
        print("  report <experiment>   Print report for one experiment")
        print("  search <query>        Search across all outputs")
        print("  info <exp> <key>      Print one output value")
        sys.exit(0)

    cmd = sys.argv[1]

    if cmd == "list":
        cmd_list()
    elif cmd == "run":
        if len(sys.argv) < 3:
            print("Usage: ./data_vdr_1.py run <experiment>")
            sys.exit(1)
        cmd_run(sys.argv[2])
    elif cmd == "runall":
        cmd_runall()
    elif cmd == "program":
        if len(sys.argv) < 3:
            print("Usage: ./data_vdr_1.py program <name>")
            sys.exit(1)
        cmd_program(sys.argv[2])
    elif cmd == "report":
        if len(sys.argv) < 3:
            print("Usage: ./data_vdr_1.py report <experiment>")
            sys.exit(1)
        cmd_report(sys.argv[2])
    elif cmd == "search":
        if len(sys.argv) < 3:
            print("Usage: ./data_vdr_1.py search <query>")
            sys.exit(1)
        cmd_search(sys.argv[2])
    elif cmd == "info":
        if len(sys.argv) < 4:
            print("Usage: ./data_vdr_1.py info <experiment> <key>")
            sys.exit(1)
        cmd_info(sys.argv[2], sys.argv[3])
    else:
        print(f"Unknown command: {cmd}")
        sys.exit(1)


if __name__ == "__main__":
    main()

