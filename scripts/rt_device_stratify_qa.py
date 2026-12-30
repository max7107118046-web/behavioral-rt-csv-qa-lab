#!/usr/bin/env python3
"""Zero-dependency Python 3 QA script for reaction-time device stratification and false-start screening.
Usage: python3 scripts/rt_device_stratify_qa.py data/sample-reaction-time-trials.csv
"""
import csv, statistics, sys
from collections import defaultdict

REQ = ["attempt_index", "trial_index", "foreperiod_ms", "response_device", "rt_ms", "outcome", "valid_rt"]

def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "data/sample-reaction-time-trials.csv"
    with open(path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        missing = [c for c in REQ if c not in (reader.fieldnames or [])]
        if missing:
            raise SystemExit(f"Missing required columns: {', '.join(missing)}")
        rows = list(reader)

    by_dev = defaultdict(list)
    fast = 0
    invalid = 0
    for r in rows:
        rt = float(r["rt_ms"])
        valid = str(r["valid_rt"]).strip().lower() in ("1", "true", "yes")
        if rt < 150:
            fast += 1
        if not valid or rt < 150 or rt > 2000:
            invalid += 1
            continue
        by_dev[r["response_device"].strip()].append(rt)

    print("=== Reaction-Time Preregistered QA & Device Stratification ===")
    print(f"File: {path}")
    print(f"Total rows: {len(rows)} | <150ms anticipations: {fast} | Excluded total: {invalid}")
    for dev, vals in sorted(by_dev.items()):
        sd = statistics.stdev(vals) if len(vals) >= 2 else 0.0
        print(f"  device={dev:<10} n={len(vals):<3} mean={statistics.mean(vals):6.1f} ms | median={statistics.median(vals):6.1f} ms | SD={sd:5.1f} ms")
    if "keyboard" in by_dev and "pointer" in by_dev:
        diff = statistics.median(by_dev["pointer"]) - statistics.median(by_dev["keyboard"])
        print(f"Cross-device offset (pointer - keyboard median): {diff:+.1f} ms")

if __name__ == "__main__":
    main()
