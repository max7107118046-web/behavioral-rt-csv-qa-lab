#!/usr/bin/env python3
"""Zero-dependency Stroop trial-level CSV QA & congruency interference check.

Computes per-condition accuracy, trimmed median/mean RT (excluding errors,
anticipation responses < 150 ms, and lapsing responses > 2500 ms), input_mode
breakdown, and the incongruent minus congruent Stroop interference effect.

Usage:
    python3 scripts/stroop_interference_qa.py data/sample-stroop-trials.csv
"""

import csv
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path


def parse_flag(value: str) -> bool:
    return str(value).strip().lower() in {"true", "1", "yes", "t"}


def main() -> None:
    csv_path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("data/sample-stroop-trials.csv")
    with csv_path.open("r", encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))

    if not rows:
        raise SystemExit("Input CSV contains zero trial rows.")

    required = {"trial_index", "congruent", "correct", "rt_ms", "input_mode"}
    missing = required - set(rows[0].keys())
    if missing:
        raise SystemExit(f"Missing required columns: {sorted(missing)}")

    total = len(rows)
    by_cond_all = defaultdict(list)
    by_cond_clean = defaultdict(list)
    input_modes = Counter()
    fast_flags = 0
    slow_flags = 0

    for row in rows:
        cond = "congruent" if parse_flag(row["congruent"]) else "incongruent"
        rt = float(row["rt_ms"])
        ok = parse_flag(row["correct"])
        mode = (row.get("input_mode") or "unknown").strip().lower()
        input_modes[mode] += 1
        by_cond_all[cond].append((rt, ok))
        if rt < 150:
            fast_flags += 1
        if rt > 2500:
            slow_flags += 1
        if ok and 150 <= rt <= 2500:
            by_cond_clean[cond].append(rt)

    print(f"File: {csv_path}")
    print(f"Total trials: {total} | Fast (<150 ms): {fast_flags} | Slow (>2500 ms): {slow_flags}")
    print(f"Input modes: {dict(input_modes)}")
    print("-" * 74)

    summary = {}
    for cond in ("congruent", "incongruent"):
        items = by_cond_all.get(cond, [])
        if not items:
            continue
        acc = sum(1 for _, ok in items if ok) / len(items) * 100.0
        clean = by_cond_clean[cond]
        med = statistics.median(clean) if clean else float("nan")
        mean = statistics.mean(clean) if clean else float("nan")
        summary[cond] = (med, mean, acc, len(clean), len(items))
        print(
            f"{cond:12s} | n={len(items):3d} | acc={acc:5.1f}% | "
            f"clean_n={len(clean):3d} | median_rt={med:6.1f} ms | mean_rt={mean:6.1f} ms"
        )

    if "incongruent" in summary and "congruent" in summary:
        diff_med = summary["incongruent"][0] - summary["congruent"][0]
        diff_mean = summary["incongruent"][1] - summary["congruent"][1]
        print("-" * 74)
        print(
            f"Stroop interference (incongruent - congruent): "
            f"median {diff_med:+.1f} ms | mean {diff_mean:+.1f} ms"
        )


if __name__ == "__main__":
    main()
