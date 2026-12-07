"""
Common reporting utilities for data_vdr_1 experiments.

Provides formatting, comparison, PASS/FAIL/INFO output matching
the data7 format, and paper-ready markdown table export.
"""

from vdr import VDR


def fmt(v, digits=6):
    """Format VDR as decimal string."""
    if v is None:
        return "N/A"
    if isinstance(v, str):
        return v
    if isinstance(v, (int, float)):
        if isinstance(v, int):
            return str(v)
        return f"{v:.{digits}f}"
    f = v.to_fraction()
    if f.denominator == 1:
        return str(f.numerator)
    sign = "-" if (f.numerator < 0) != (f.denominator < 0) else ""
    num = abs(f.numerator)
    den = abs(f.denominator)
    integer_part = num // den
    remainder = num % den
    decimals = []
    for _ in range(digits):
        remainder *= 10
        digit = remainder // den
        remainder = remainder % den
        decimals.append(str(int(digit)))
    return f"{sign}{integer_part}.{''.join(decimals)}"


def miss_pct(predicted, measured):
    """Compute (predicted - measured) / measured * 100 as VDR."""
    if measured is None or predicted is None:
        return None
    if isinstance(measured, str) or isinstance(predicted, str):
        return None
    m_frac = measured.to_fraction()
    if m_frac == 0:
        return None
    return (predicted - measured) / measured * VDR(100)


def compare_exact(label, got, expected):
    """Compare two values for exact match. Return (status, line)."""
    if got == expected:
        return "PASS", f"  [PASS] {label}: got={got} expected={expected}"
    return "FAIL", f"  [FAIL] {label}: got={got} expected={expected}"


def compare_range(label, got, lo, hi):
    """Compare value against a range. Return (status, line)."""
    if isinstance(got, VDR):
        val = float(got.to_fraction())
    elif isinstance(got, (int, float)):
        val = float(got)
    else:
        return "FAIL", f"  [FAIL] {label}: got={got} (not numeric)"

    if lo <= val <= hi:
        return "PASS", f"  [PASS] {label}: got={val:.6g} range=[{lo}, {hi}]"
    return "FAIL", f"  [FAIL] {label}: got={val:.6g} range=[{lo}, {hi}]"


def compare_miss(label, predicted, measured, threshold_pct=10.0):
    """Compare predicted vs measured, PASS if miss < threshold. Return (status, line)."""
    if predicted is None or measured is None:
        return "SKIP", f"  [SKIP] {label}: missing value"
    if isinstance(predicted, str) or isinstance(measured, str):
        return "SKIP", f"  [SKIP] {label}: non-numeric"

    m = miss_pct(predicted, measured)
    if m is None:
        return "SKIP", f"  [SKIP] {label}: measured is zero"

    miss_val = float(m.to_fraction())
    abs_miss = abs(miss_val)

    status = "PASS" if abs_miss < threshold_pct else "INFO"
    line = f"  [{status}] {label}: pred={fmt(predicted)} meas={fmt(measured)} miss={miss_val:.4f}%"
    return status, line


def comparison_table(label, predicted, measured, digits=4):
    """Return a formatted comparison line for tables."""
    pred_str = fmt(predicted, digits)
    meas_str = fmt(measured, digits)
    m = miss_pct(predicted, measured)
    m_str = fmt(m, 2) + "%" if m is not None else "—"
    return f"  {label:<30} pred={pred_str:<14} meas={meas_str:<14} miss={m_str}"


def summary_counts(statuses):
    """Count PASS/FAIL/INFO/SKIP from a list of status strings."""
    counts = {"PASS": 0, "FAIL": 0, "INFO": 0, "SKIP": 0}
    for s in statuses:
        if s in counts:
            counts[s] += 1
    return counts


def summary_line(counts):
    """Format summary counts as a single line."""
    parts = []
    for key in ["PASS", "FAIL", "INFO", "SKIP"]:
        if counts[key] > 0:
            parts.append(f"{key}: {counts[key]}")
    return "  " + "  ".join(parts)


def markdown_table(headers, rows):
    """Generate a markdown table from headers and rows of strings."""
    lines = []
    lines.append("| " + " | ".join(headers) + " |")
    lines.append("| " + " | ".join(["---"] * len(headers)) + " |")
    for row in rows:
        lines.append("| " + " | ".join(str(x) for x in row) + " |")
    return "\n".join(lines)

