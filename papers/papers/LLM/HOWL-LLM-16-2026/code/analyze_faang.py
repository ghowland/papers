#!/usr/bin/env python3
"""FAANG coding difficulty analysis: validates JSON data and computes all derived tables."""

import json
import sys


def load_data(path):
    with open(path, "r") as f:
        return json.load(f)


def validate(data):
    errors = []

    # Fractal correction
    fc = data["fractal_correction"]
    if not (0.0 < fc["hard_core_fraction"] < 1.0):
        errors.append(f"hard_core_fraction out of range: {fc['hard_core_fraction']}")
    if fc["infra_threshold_score"] <= 0:
        errors.append(f"infra_threshold_score must be positive: {fc['infra_threshold_score']}")

    # Companies
    for company in data["companies"]:
        name = company["name"]
        if company["estimated_total_loc"] <= 0:
            errors.append(f"{name}: estimated_total_loc must be positive")

        total_pct = sum(c["percent_of_codebase"] for c in company["categories"])
        if abs(total_pct - 100.0) > 0.01:
            errors.append(f"{name}: category percents sum to {total_pct}, expected 100.0")

        for cat in company["categories"]:
            if cat["score_min"] >= cat["score_max"]:
                errors.append(f"{name}/{cat['name']}: score_min {cat['score_min']} >= score_max {cat['score_max']}")
            if cat["percent_of_codebase"] < 0:
                errors.append(f"{name}/{cat['name']}: negative percent")

    # Global bands
    bands = sorted(data["global_distribution"]["bands"], key=lambda b: b["score_min"])
    for i, band in enumerate(bands):
        if i == 0 and band["score_min"] != 0:
            errors.append(f"first global band starts at {band['score_min']}, expected 0")
        if i > 0 and band["score_min"] != bands[i - 1]["score_max"]:
            errors.append(f"global band gap/overlap between {bands[i-1]['score_max']} and {band['score_min']}")

    total_band_vol = sum(b["volume_percent"] for b in bands)
    if abs(total_band_vol - 100.0) > 0.01:
        errors.append(f"global band volumes sum to {total_band_vol}, expected 100.0")

    # Code type summary
    total_summary = sum(s["volume_percent"] for s in data["code_type_summary"])
    if abs(total_summary - 100.0) > 0.01:
        errors.append(f"code_type_summary volumes sum to {total_summary}, expected 100.0")

    return errors


def category_midpoint(cat):
    return (cat["score_min"] + cat["score_max"]) / 2.0


def compute_company_bands(company, band_edges):
    """Compute percent of codebase in each difficulty band."""
    results = []
    for lo, hi, label in band_edges:
        vol = 0.0
        cats_in_band = []
        for cat in company["categories"]:
            mid = category_midpoint(cat)
            if lo <= mid < hi:
                vol += cat["percent_of_codebase"]
                cats_in_band.append(cat["name"])
        results.append({
            "label": label,
            "lo": lo,
            "hi": hi,
            "volume_percent": round(vol, 1),
            "categories": cats_in_band,
        })
    return results


def compute_company_metrics(company, fractal):
    """Compute infra percent, fractal-corrected hard core, absolute LOC."""
    threshold = fractal["infra_threshold_score"]
    fraction = fractal["hard_core_fraction"]
    total_loc = company["estimated_total_loc"]

    infra_pct = 0.0
    infra_cats = []
    for cat in company["categories"]:
        mid = category_midpoint(cat)
        if mid >= threshold:
            infra_pct += cat["percent_of_codebase"]
            infra_cats.append(cat["name"])

    hard_core_pct = infra_pct * fraction
    infra_loc = int(total_loc * infra_pct / 100.0)
    hard_core_loc = int(total_loc * hard_core_pct / 100.0)

    # Weighted average difficulty
    weighted_sum = 0.0
    for cat in company["categories"]:
        weighted_sum += category_midpoint(cat) * cat["percent_of_codebase"]
    weighted_avg = round(weighted_sum / 100.0, 1)

    return {
        "name": company["name"],
        "total_loc": total_loc,
        "infra_pct": round(infra_pct, 1),
        "infra_cats": infra_cats,
        "hard_core_pct": round(hard_core_pct, 2),
        "infra_loc": infra_loc,
        "hard_core_loc": hard_core_loc,
        "weighted_avg_difficulty": weighted_avg,
    }


def print_table(title, headers, rows, col_widths=None):
    print(f"\n{'=' * 90}")
    print(f"  {title}")
    print(f"{'=' * 90}")

    if col_widths is None:
        col_widths = []
        for i, h in enumerate(headers):
            w = len(h)
            for row in rows:
                w = max(w, len(str(row[i])))
            col_widths.append(w + 2)

    line = ""
    for i, h in enumerate(headers):
        line += str(h).ljust(col_widths[i])
    print(line)
    print("-" * sum(col_widths))

    for row in rows:
        line = ""
        for i, val in enumerate(row):
            line += str(val).ljust(col_widths[i])
        print(line)


def format_loc(n):
    if n >= 1_000_000_000:
        return f"{n / 1_000_000_000:.1f}B"
    if n >= 1_000_000:
        return f"{n / 1_000_000:.1f}M"
    if n >= 1_000:
        return f"{n / 1_000:.0f}K"
    return str(n)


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

    fractal = data["fractal_correction"]
    band_edges = [
        (0, 30, "Easy (≤30)"),
        (30, 60, "Medium (31-60)"),
        (60, 90, "Hard (61-90)"),
        (90, 999, "Extreme (91+)"),
    ]

    # 1. Per-company difficulty band breakdown
    for company in data["companies"]:
        bands = compute_company_bands(company, band_edges)
        headers = ["Band", "Volume%", "Categories"]
        rows = []
        for b in bands:
            cat_str = ", ".join(b["categories"][:3])
            if len(b["categories"]) > 3:
                cat_str += f" +{len(b['categories']) - 3}"
            rows.append([b["label"], f"{b['volume_percent']}%", cat_str])
        print_table(
            f"DIFFICULTY BANDS: {company['name']} ({format_loc(company['estimated_total_loc'])} LOC)",
            headers, rows, [18, 10, 60]
        )

    # 2. Per-company fractal-corrected hard core
    all_metrics = []
    for company in data["companies"]:
        m = compute_company_metrics(company, fractal)
        all_metrics.append(m)

    headers = ["Company", "Total LOC", "Infra%", "Hard Core%", "Infra LOC", "Hard Core LOC", "Avg Difficulty"]
    rows = []
    for m in all_metrics:
        rows.append([
            m["name"],
            format_loc(m["total_loc"]),
            f"{m['infra_pct']}%",
            f"{m['hard_core_pct']}%",
            format_loc(m["infra_loc"]),
            format_loc(m["hard_core_loc"]),
            m["weighted_avg_difficulty"],
        ])
    print_table("FRACTAL-CORRECTED HARD CORE BY COMPANY", headers, rows,
                [10, 12, 10, 12, 12, 14, 16])

    # 3. Cross-company comparison
    infra_pcts = [m["infra_pct"] for m in all_metrics]
    core_pcts = [m["hard_core_pct"] for m in all_metrics]
    avg_diffs = [m["weighted_avg_difficulty"] for m in all_metrics]

    print(f"\n{'=' * 90}")
    print("  CROSS-COMPANY COMPARISON")
    print(f"{'=' * 90}")
    print(f"  Infrastructure code (score 90+):")
    print(f"    Min:  {min(infra_pcts)}%  ({all_metrics[infra_pcts.index(min(infra_pcts))]['name']})")
    print(f"    Max:  {max(infra_pcts)}%  ({all_metrics[infra_pcts.index(max(infra_pcts))]['name']})")
    print(f"    Avg:  {round(sum(infra_pcts) / len(infra_pcts), 1)}%")
    print()
    print(f"  Genuine hard core (fractal-corrected at {fractal['hard_core_fraction']*100:.0f}%):")
    print(f"    Min:  {min(core_pcts)}%  ({all_metrics[core_pcts.index(min(core_pcts))]['name']})")
    print(f"    Max:  {max(core_pcts)}%  ({all_metrics[core_pcts.index(max(core_pcts))]['name']})")
    print(f"    Avg:  {round(sum(core_pcts) / len(core_pcts), 2)}%")
    print()
    print(f"  Weighted average difficulty:")
    print(f"    Min:  {min(avg_diffs)}  ({all_metrics[avg_diffs.index(min(avg_diffs))]['name']})")
    print(f"    Max:  {max(avg_diffs)}  ({all_metrics[avg_diffs.index(max(avg_diffs))]['name']})")
    print(f"    Avg:  {round(sum(avg_diffs) / len(avg_diffs), 1)}")

    # 4. Infrastructure category detail per company
    headers = ["Company", "Infrastructure Category", "Score Range", "% of Codebase", "Languages"]
    rows = []
    threshold = fractal["infra_threshold_score"]
    for company in data["companies"]:
        for cat in company["categories"]:
            mid = category_midpoint(cat)
            if mid >= threshold:
                rows.append([
                    company["name"],
                    cat["name"][:40],
                    f"{cat['score_min']}-{cat['score_max']}",
                    f"{cat['percent_of_codebase']}%",
                    ", ".join(cat["languages"]),
                ])
    print_table("INFRASTRUCTURE CATEGORIES (score 90+)", headers, rows,
                [10, 42, 14, 14, 20])

    # 5. Code type summary table
    headers = ["Code Type", "Volume%", "LLM Useful?", "Written By"]
    rows = []
    for s in data["code_type_summary"]:
        useful_label = {
            "yes": "Yes, fully",
            "yes_with_review": "Yes, with review",
            "partial": "Partially",
            "marginal": "Marginally",
            "no": "No",
        }.get(s["llm_useful"], s["llm_useful"])
        rows.append([s["name"], f"{s['volume_percent']}%", useful_label, s["who_writes_it"]])
    print_table("CODE TYPE SUMMARY (global)", headers, rows,
                [46, 10, 20, 24])

    # 6. Consistency check: company averages vs global model
    print(f"\n{'=' * 90}")
    print("  CONSISTENCY CHECK: COMPANIES vs GLOBAL MODEL")
    print(f"{'=' * 90}")

    global_bands = sorted(data["global_distribution"]["bands"], key=lambda b: b["score_min"])
    for lo, hi, label in band_edges:
        # Find matching global band(s)
        global_vol = 0.0
        for gb in global_bands:
            # Band overlaps if gb.min < hi and gb.max > lo
            overlap_lo = max(lo, gb["score_min"])
            overlap_hi = min(hi, gb["score_max"])
            if overlap_lo < overlap_hi:
                band_width = gb["score_max"] - gb["score_min"]
                overlap_width = overlap_hi - overlap_lo
                global_vol += gb["volume_percent"] * overlap_width / band_width

        company_vols = []
        for company in data["companies"]:
            bands_result = compute_company_bands(company, band_edges)
            for b in bands_result:
                if b["label"] == label:
                    company_vols.append(b["volume_percent"])

        avg_company = round(sum(company_vols) / len(company_vols), 1) if company_vols else 0.0
        delta = round(avg_company - global_vol, 1)
        flag = " <-- DIVERGENCE" if abs(delta) > 15.0 else ""
        print(f"  {label:<20}  Global: {global_vol:>5.1f}%  FAANG avg: {avg_company:>5.1f}%  Delta: {delta:>+5.1f}%{flag}")

    # 7. Key finding
    total_hard_core_loc = sum(m["hard_core_loc"] for m in all_metrics)
    total_loc = sum(m["total_loc"] for m in all_metrics)
    overall_hard_pct = round(total_hard_core_loc / total_loc * 100.0, 3)

    print(f"\n{'=' * 90}")
    print("  KEY FINDINGS")
    print(f"{'=' * 90}")
    print(f"  Across {len(all_metrics)} FAANG companies ({format_loc(total_loc)} total LOC):")
    print(f"  - {format_loc(total_hard_core_loc)} lines ({overall_hard_pct}%) are genuine hard core code")
    print(f"  - That {overall_hard_pct}% is the scheduling, consensus, crash recovery,")
    print(f"    hardware abstraction, and compiler logic everything else runs on")
    print()

    avg_easy = round(sum(
        sum(c["percent_of_codebase"] for c in co["categories"] if category_midpoint(c) < 30)
        for co in data["companies"]
    ) / len(data["companies"]), 1)

    avg_infra = round(sum(m["infra_pct"] for m in all_metrics) / len(all_metrics), 1)

    print(f"  - Average FAANG easy code (score <30): {avg_easy}%")
    print(f"  - Average FAANG infrastructure (score 90+): {avg_infra}%")
    print(f"  - Apple is the outlier at {all_metrics[4]['infra_pct']}% infrastructure")
    print(f"    because it owns the OS, compiler, GPU driver, and secure enclave")
    print()
    print(f"  LLMs can produce the {100.0 - avg_infra:.0f}%. They cannot produce the {avg_infra:.0f}%.")
    print(f"  Within that {avg_infra:.0f}%, only {fractal['hard_core_fraction']*100:.0f}% is the irreducible core.")
    print(f"  The rest is support code the LLM could assist with under expert review.")

    return 0


if __name__ == "__main__":
    sys.exit(main())

