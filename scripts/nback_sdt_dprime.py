#!/usr/bin/env python3
"""Zero-dependency Python 3 Signal-Detection Theory (Hautus 1995 log-linear d' and c) scorer for 2-Back CSVs.
Usage: python3 scripts/nback_sdt_dprime.py data/sample-n-back-trials.csv
"""
import csv, statistics, sys
from collections import Counter

REQ = ["trial_index", "letter", "is_target", "lure_type", "response", "rt_ms", "outcome"]

def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "data/sample-n-back-trials.csv"
    with open(path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        missing = [c for c in REQ if c not in (reader.fieldnames or [])]
        if missing:
            raise SystemExit(f"Missing required columns: {', '.join(missing)}")
        rows = list(reader)

    counts = Counter(r["outcome"].strip().lower() for r in rows)
    hits = counts["hit"]
    misses = counts["miss"]
    fas = counts["false_alarm"]
    crs = counts["correct_rejection"]

    n_sig = hits + misses
    n_noise = fas + crs
    # Hautus (1995) log-linear correction prevents +/-inf z-scores at 0% or 100%
    h_adj = (hits + 0.5) / (n_sig + 1.0)
    fa_adj = (fas + 0.5) / (n_noise + 1.0)
    norm = statistics.NormalDist()
    z_h = norm.inv_cdf(h_adj)
    z_fa = norm.inv_cdf(fa_adj)
    d_prime = z_h - z_fa
    criterion_c = -0.5 * (z_h + z_fa)

    lure_fas = Counter(r["lure_type"].strip() for r in rows if r["outcome"].strip().lower() == "false_alarm")
    hit_rts = [float(r["rt_ms"]) for r in rows if r["outcome"].strip().lower() == "hit" and float(r["rt_ms"]) > 0]

    print("=== 2-Back Working Memory SDT QA Summary ===")
    print(f"File: {path}")
    print(f"Trials={len(rows)} | Hits={hits}/{n_sig} ({100*hits/max(n_sig,1):.1f}%) | False Alarms={fas}/{n_noise} ({100*fas/max(n_noise,1):.1f}%)")
    print(f"Hautus log-linear d' = {d_prime:.3f} | Criterion c = {criterion_c:+.3f}")
    if hit_rts:
        print(f"Hit RT: mean={statistics.mean(hit_rts):.1f} ms | median={statistics.median(hit_rts):.1f} ms")
    if lure_fas:
        print("False-alarm breakdown by lure_type:", dict(lure_fas))

if __name__ == "__main__":
    main()
