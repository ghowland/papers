#!/usr/bin/env python3
"""Coding difficulty analysis: validates JSON data and computes all derived tables."""

import json
import sys


def load_data(path):
    with open(path, "r") as f:
        return json.load(f)


def validate(data):
    errors = []

    # Build lookup maps
    projects = {p["id"]: p for p in data["project_types"]}
    languages = {l["id"]: l for l in data["languages"]}

    # Volume must sum to 100
    total_vol = sum(p["volume_percent"] for p in data["project_types"])
    if abs(total_vol - 100.0) > 0.01:
        errors.append(f"volume_percent sums to {total_vol}, expected 100.0")

    # All map entries must reference valid ids
    for entry in data["language_project_map"]:
        if entry["project_id"] not in projects:
            errors.append(f"unknown project_id: {entry['project_id']}")
        if entry["language_id"] not in languages:
            errors.append(f"unknown language_id: {entry['language_id']}")

    # Every project × language pair must appear exactly once
    seen = set()
    for entry in data["language_project_map"]:
        key = (entry["project_id"], entry["language_id"])
        if key in seen:
            errors.append(f"duplicate map entry: {key}")
        seen.add(key)

    for pid in projects:
        for lid in languages:
            if (pid, lid) not in seen:
                errors.append(f"missing map entry: ({pid}, {lid})")

    # Bands must cover 0 to 999 without gaps or overlaps
    bands = sorted(data["llm_performance_bands"], key=lambda b: b["score_min"])
    for i, band in enumerate(bands):
        if i == 0 and band["score_min"] != 0:
            errors.append(f"first band starts at {band['score_min']}, expected 0")
        if i > 0 and band["score_min"] != bands[i - 1]["score_max"]:
            errors.append(
                f"band gap or overlap between {bands[i-1]['score_max']} and {band['score_min']}"
            )

    # Base scores must be positive
    for p in data["project_types"]:
        if p["base_score"] <= 0:
            errors.append(f"non-positive base_score for {p['id']}: {p['base_score']}")

    # Multipliers must be positive
    for l in data["languages"]:
        if l["multiplier"] <= 0:
            errors.append(f"non-positive multiplier for {l['id']}: {l['multiplier']}")

    return errors


def compute_effective_scores(data):
    """Compute effective_score = base_score * multiplier for each existing pair."""
    projects = {p["id"]: p for p in data["project_types"]}
    languages = {l["id"]: l for l in data["languages"]}
    results = []
    for entry in data["language_project_map"]:
        if not entry["exists"]:
            continue
        base = projects[entry["project_id"]]["base_score"]
        mult = languages[entry["language_id"]]["multiplier"]
        effective = round(base * mult, 1)
        results.append({
            "project_id": entry["project_id"],
            "project_name": projects[entry["project_id"]]["name"],
            "language_id": entry["language_id"],
            "language_name": languages[entry["language_id"]]["name"],
            "base_score": base,
            "multiplier": mult,
            "effective_score": effective,
        })
    return results


def compute_weighted_difficulty(data):
    """Compute weighted_difficulty = base_score * volume_percent / 100 for each project type."""
    results = []
    for p in data["project_types"]:
        wd = round(p["base_score"] * p["volume_percent"] / 100.0, 2)
        results.append({
            "id": p["id"],
            "name": p["name"],
            "base_score": p["base_score"],
            "volume_percent": p["volume_percent"],
            "weighted_difficulty": wd,
        })
    return sorted(results, key=lambda r: r["base_score"])


def compute_band_summary(data):
    """Sum volume_percent within each LLM performance band."""
    bands = sorted(data["llm_performance_bands"], key=lambda b: b["score_min"])
    results = []
    for band in bands:
        vol = 0.0
        projects_in_band = []
        for p in data["project_types"]:
            if band["score_min"] <= p["base_score"] < band["score_max"]:
                vol += p["volume_percent"]
                projects_in_band.append(p["name"])
        results.append({
            "range": f"{band['score_min']}-{band['score_max']}",
            "estimated_success_pct": band["estimated_success_pct"],
            "volume_percent": round(vol, 1),
            "project_count": len(projects_in_band),
            "projects": projects_in_band,
        })
    return results


def compute_difficulty_distribution(weighted):
    """Compute what fraction of total weighted difficulty comes from each tier."""
    total_wd = sum(r["weighted_difficulty"] for r in weighted)
    results = []
    for r in weighted:
        pct = round(r["weighted_difficulty"] / total_wd * 100.0, 1) if total_wd > 0 else 0.0
        results.append({
            "name": r["name"],
            "base_score": r["base_score"],
            "volume_percent": r["volume_percent"],
            "weighted_difficulty": r["weighted_difficulty"],
            "pct_of_total_difficulty": pct,
        })
    return results, total_wd


def print_table(title, headers, rows, col_widths=None):
    """Print a formatted ASCII table."""
    print(f"\n{'=' * 80}")
    print(f"  {title}")
    print(f"{'=' * 80}")

    if col_widths is None:
        col_widths = []
        for i, h in enumerate(headers):
            w = len(h)
            for row in rows:
                w = max(w, len(str(row[i])))
            col_widths.append(w + 2)

    # Header
    line = ""
    for i, h in enumerate(headers):
        line += str(h).ljust(col_widths[i])
    print(line)
    print("-" * sum(col_widths))

    # Rows
    for row in rows:
        line = ""
        for i, val in enumerate(row):
            line += str(val).ljust(col_widths[i])
        print(line)


def print_cross_section(data, effective_scores):
    """Print the language x project cross-section table."""
    projects = data["project_types"]
    languages = data["languages"]

    # Build lookup: (project_id, language_id) -> effective_score
    lookup = {}
    for es in effective_scores:
        lookup[(es["project_id"], es["language_id"])] = es["effective_score"]

    lang_ids = [l["id"] for l in languages]
    lang_names = [l["name"][:8] for l in languages]

    headers = ["Project Type"] + lang_names
    rows = []
    for p in sorted(projects, key=lambda x: x["base_score"]):
        row = [p["name"][:30]]
        for lid in lang_ids:
            key = (p["id"], lid)
            if key in lookup:
                row.append(str(lookup[key]))
            else:
                row.append("--")
        rows.append(row)

    col_widths = [32] + [10] * len(lang_ids)
    print_table("LANGUAGE x PROJECT CROSS-SECTION (Effective Scores)", headers, rows, col_widths)


def main():
    if len(sys.argv) != 2:
        print(f"Usage: python3 -I {sys.argv[0]} <data.json>")
        return 1

    data = load_data(sys.argv[1])

    # Validate
    print("Validating data...")
    errors = validate(data)
    if errors:
        print(f"VALIDATION FAILED ({len(errors)} errors):")
        for e in errors:
            print(f"  - {e}")
        return 1
    print("Validation passed.")

    # 1. Weighted difficulty table
    weighted = compute_weighted_difficulty(data)
    headers = ["Project Type", "Base", "Volume%", "Weighted"]
    rows = []
    for r in weighted:
        rows.append([r["name"], r["base_score"], r["volume_percent"], r["weighted_difficulty"]])
    total_wd = sum(r["weighted_difficulty"] for r in weighted)
    rows.append(["TOTAL", "--", "100.0", round(total_wd, 2)])
    print_table("WEIGHTED DIFFICULTY BY PROJECT TYPE", headers, rows,
                [36, 8, 10, 10])

    # 2. Difficulty distribution (% of total difficulty)
    dist, total_wd = compute_difficulty_distribution(weighted)
    headers = ["Project Type", "Base", "Vol%", "WeightedD", "%TotalD"]
    rows = []
    cumulative = 0.0
    for r in dist:
        cumulative += r["pct_of_total_difficulty"]
        rows.append([
            r["name"], r["base_score"], r["volume_percent"],
            r["weighted_difficulty"], f"{r['pct_of_total_difficulty']}%"
        ])
    rows.append(["TOTAL", "--", "100.0", round(total_wd, 2), "100.0%"])
    print_table("DIFFICULTY DISTRIBUTION (% of total weighted difficulty)", headers, rows,
                [36, 8, 8, 10, 10])

    # 3. Band summary
    band_summary = compute_band_summary(data)
    headers = ["Score Range", "LLM Success%", "Code Vol%", "#Types", "Projects"]
    rows = []
    cumul_vol = 0.0
    for b in band_summary:
        cumul_vol += b["volume_percent"]
        proj_list = ", ".join(b["projects"][:3])
        if len(b["projects"]) > 3:
            proj_list += f" +{len(b['projects']) - 3} more"
        rows.append([
            b["range"], f"{b['estimated_success_pct']}%",
            f"{b['volume_percent']}%", b["project_count"], proj_list
        ])
    rows.append(["TOTAL", "--", f"{round(cumul_vol, 1)}%", "--", "--"])
    print_table("LLM PERFORMANCE BANDS vs CODE VOLUME", headers, rows,
                [14, 14, 10, 8, 50])

    # 4. Cumulative volume by difficulty
    print(f"\n{'=' * 80}")
    print("  CUMULATIVE CODE VOLUME BY DIFFICULTY THRESHOLD")
    print(f"{'=' * 80}")
    sorted_projects = sorted(data["project_types"], key=lambda p: p["base_score"])
    cumul = 0.0
    for p in sorted_projects:
        cumul += p["volume_percent"]
        bar = "#" * int(cumul)
        print(f"  <= {p['base_score']:>3}  ({p['name'][:28]:<28})  {cumul:>5.1f}%  {bar}")

    # 5. Cross-section table
    effective_scores = compute_effective_scores(data)
    print_cross_section(data, effective_scores)

    # 6. Summary statistics
    print(f"\n{'=' * 80}")
    print("  SUMMARY")
    print(f"{'=' * 80}")
    easy_vol = sum(p["volume_percent"] for p in data["project_types"] if p["base_score"] <= 30)
    mid_vol = sum(p["volume_percent"] for p in data["project_types"] if 30 < p["base_score"] <= 60)
    hard_vol = sum(p["volume_percent"] for p in data["project_types"] if 60 < p["base_score"] <= 90)
    extreme_vol = sum(p["volume_percent"] for p in data["project_types"] if p["base_score"] > 90)

    print(f"  Easy    (score <=30):  {easy_vol:>5.1f}% of all code")
    print(f"  Medium  (score 31-60): {mid_vol:>5.1f}% of all code")
    print(f"  Hard    (score 61-90): {hard_vol:>5.1f}% of all code")
    print(f"  Extreme (score >90):   {extreme_vol:>5.1f}% of all code")
    print()

    easy_wd = sum(r["weighted_difficulty"] for r in weighted if r["base_score"] <= 30)
    mid_wd = sum(r["weighted_difficulty"] for r in weighted if 30 < r["base_score"] <= 60)
    hard_wd = sum(r["weighted_difficulty"] for r in weighted if 60 < r["base_score"] <= 90)
    extreme_wd = sum(r["weighted_difficulty"] for r in weighted if r["base_score"] > 90)

    print(f"  Easy    weighted difficulty: {easy_wd:>6.2f}  ({easy_wd/total_wd*100:>4.1f}% of total)")
    print(f"  Medium  weighted difficulty: {mid_wd:>6.2f}  ({mid_wd/total_wd*100:>4.1f}% of total)")
    print(f"  Hard    weighted difficulty: {hard_wd:>6.2f}  ({hard_wd/total_wd*100:>4.1f}% of total)")
    print(f"  Extreme weighted difficulty: {extreme_wd:>6.2f}  ({extreme_wd/total_wd*100:>4.1f}% of total)")
    print()
    print(f"  Total weighted difficulty:   {total_wd:>6.2f}")
    print()

    # Key insight
    print(f"  KEY FINDING:")
    print(f"  {easy_vol + mid_vol:.0f}% of all code is at difficulty 60 or below (LLM success >70%).")
    print(f"  {extreme_vol:.1f}% of all code is at difficulty 90+ (LLM success <8%).")
    print(f"  That {extreme_vol:.1f}% is the infrastructure everything else runs on.")

    return 0


if __name__ == "__main__":
    sys.exit(main())

