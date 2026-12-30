import marimo

__generated_with = "0.10.0"
app = marimo.App(width="medium")


@app.cell
def _():
    import csv
    import io
    import math
    import statistics
    from collections import Counter
    from pathlib import Path
    import marimo as mo

    return Counter, Path, csv, io, math, mo, statistics


@app.cell
def _(mo):
    mo.md(
        """
        # 2-Back Lure False Alarms vs Omission Misses (SDT Explorer)

        Raw percent accuracy in 2-Back working-memory tasks conflates two distinct failure modes:
        **omission misses** on target trials (`is_target == 1`) and **lure false alarms** on recent
        `1back_lure` or `3back_lure` foils (`is_target == 0`). This reactive notebook separates both
        error classes and computes Hautus (1995) log-linear sensitivity `d'` and response criterion `c`.

        Generate a fresh 16-trial 2-Back CSV with `lure_type` tags in any browser (no signup,
        maintained by DOPSYCHO):
        <https://www.dopsycho.com/demos/n-back-working-memory-test?utm_source=github_marimo&utm_medium=show_and_tell&utm_campaign=r26_20261230_2351&utm_content=marimo_2back_lure_sdt>
        """
    )
    return


@app.cell
def _(mo):
    upload = mo.ui.file(filetypes=[".csv"], label="Upload n-back-trials.csv (leave empty for bundled 16-trial sample)")
    hautus_toggle = mo.ui.checkbox(value=True, label="Apply Hautus (1995) log-linear +0.5/+1 correction")
    min_rt_slider = mo.ui.slider(start=0, stop=300, step=25, value=150, label="Fast-RT screening cutoff (ms)")
    mo.vstack([upload, hautus_toggle, min_rt_slider])
    return hautus_toggle, min_rt_slider, upload


@app.cell
def _(Counter, Path, csv, hautus_toggle, io, math, min_rt_slider, mo, statistics, upload):
    def inv_norm_cdf(p: float) -> float:
        p = min(max(p, 1e-6), 1.0 - 1e-6)
        a = [-3.969683028665376e01, 2.209460984245205e02, -2.759285104469687e02,
             1.383577518672690e02, -3.066479806614716e01, 2.506628277459239e00]
        b = [-5.447609879822406e01, 1.615858368580409e02, -1.556989798598866e02,
             6.680131188771972e01, -1.328068155288572e01]
        c = [-7.784894002430293e-03, -3.223964580411365e-01, -2.400758277161838e00,
             -2.549732539343734e00, 4.374664141464968e00, 2.938163982698783e00]
        d = [7.784695709041462e-03, 3.224671290700398e-01, 2.445134137142996e00,
             3.754408661907416e00]
        plow, phigh = 0.02425, 1.0 - 0.02425
        if p < plow:
            q = math.sqrt(-2.0 * math.log(p))
            return (((((c[0]*q+c[1])*q+c[2])*q+c[3])*q+c[4])*q+c[5]) / ((((d[0]*q+d[1])*q+d[2])*q+d[3])*q+1.0)
        if p <= phigh:
            q = p - 0.5
            r = q * q
            return (((((a[0]*r+a[1])*r+a[2])*r+a[3])*r+a[4])*r+a[5])*q / (((((b[0]*r+b[1])*r+b[2])*r+b[3])*r+b[4])*r+1.0)
        q = math.sqrt(-2.0 * math.log(1.0 - p))
        return -(((((c[0]*q+c[1])*q+c[2])*q+c[3])*q+c[4])*q+c[5]) / ((((d[0]*q+d[1])*q+d[2])*q+d[3])*q+1.0)

    def summarize_nback(rows, use_hautus: bool = True, min_rt: int = 150):
        targets = [r for r in rows if str(r["is_target"]).strip().lower() in {"1", "true", "yes"}]
        foils = [r for r in rows if str(r["is_target"]).strip().lower() not in {"1", "true", "yes"}]
        hits = [r for r in targets if r["outcome"].strip().lower() == "hit"]
        misses = [r for r in targets if r["outcome"].strip().lower() == "miss"]
        fas = [r for r in foils if r["outcome"].strip().lower() in {"false_alarm", "fa"}]
        crs = [r for r in foils if r["outcome"].strip().lower() in {"correct_rejection", "cr"}]
        lure_fa_counts = Counter((r.get("lure_type") or "non_lure").strip() for r in fas)
        lure_foil_counts = Counter((r.get("lure_type") or "non_lure").strip() for r in foils)
        if use_hautus:
            h_rate = (len(hits) + 0.5) / (len(targets) + 1.0)
            fa_rate = (len(fas) + 0.5) / (len(foils) + 1.0)
        else:
            h_rate = len(hits) / max(len(targets), 1)
            fa_rate = len(fas) / max(len(foils), 1)
        z_h, z_fa = inv_norm_cdf(h_rate), inv_norm_cdf(fa_rate)
        d_prime = z_h - z_fa
        criterion_c = -0.5 * (z_h + z_fa)
        hit_rts = [float(r["rt_ms"]) for r in hits if r.get("rt_ms") and float(r["rt_ms"]) >= min_rt]
        fa_rts = [float(r["rt_ms"]) for r in fas if r.get("rt_ms") and float(r["rt_ms"]) >= min_rt]
        return {
            "total_trials": len(rows),
            "raw_accuracy_pct": (len(hits) + len(crs)) / max(len(rows), 1) * 100.0,
            "hits": len(hits),
            "targets": len(targets),
            "misses": len(misses),
            "false_alarms": len(fas),
            "foils": len(foils),
            "correct_rejections": len(crs),
            "d_prime": d_prime,
            "criterion_c": criterion_c,
            "lure_fa_counts": dict(lure_fa_counts),
            "lure_foil_counts": dict(lure_foil_counts),
            "hit_rt_median": statistics.median(hit_rts) if hit_rts else float("nan"),
            "fa_rt_median": statistics.median(fa_rts) if fa_rts else float("nan"),
        }

    if upload.value:
        text = upload.value[0].contents.decode("utf-8")
        source_label = upload.value[0].name
        rows = list(csv.DictReader(io.StringIO(text)))
    else:
        sample_path = Path(__file__).resolve().parent.parent / "data" / "sample-n-back-trials.csv"
        source_label = str(sample_path.name)
        with sample_path.open("r", encoding="utf-8", newline="") as fh:
            rows = list(csv.DictReader(fh))

    summary = summarize_nback(rows, use_hautus=hautus_toggle.value, min_rt=min_rt_slider.value)
    mo.md(
        f"""
        ### Decomposed SDT Summary (`{source_label}`)

        | Metric | Value | Interpretation |
        |---|---:|---|
        | Raw accuracy | `{summary["raw_accuracy_pct"]:.1f}%` (`{summary["hits"] + summary["correct_rejections"]}/{summary["total_trials"]}`) | Hides error asymmetry when misses and lure FAs trade off |
        | Target Hits / Omission Misses | `{summary["hits"]}/{summary["targets"]}` hits · `{summary["misses"]}/{summary["targets"]}` misses | Lapses in active maintenance |
        | Foil False Alarms / Correct Rejections | `{summary["false_alarms"]}/{summary["foils"]}` FAs · `{summary["correct_rejections"]}/{summary["foils"]}` CRs | Familiarity-driven interference |
        | False-Alarm Breakdown by `lure_type` | `{summary["lure_fa_counts"]}` (foils: `{summary["lure_foil_counts"]}`) | Distinguishes `1back_lure` / `3back_lure` capture from random guessing |
        | Sensitivity `d'` & Criterion `c` | `d' = {summary["d_prime"]:.3f}` · `c = {summary["criterion_c"]:+.3f}` | Positive `c` = conservative (more misses); negative `c` = liberal (more FAs) |
        | Median RT (Hits vs False Alarms) | Hit `{summary["hit_rt_median"]:.1f} ms` · FA `{summary["fa_rt_median"]:.1f} ms` | Fast lure FAs indicate premature familiarity responding |
        """
    )
    return inv_norm_cdf, rows, source_label, summarize_nback, summary


if __name__ == "__main__":
    app.run()
