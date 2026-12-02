#!/usr/bin/env python3
"""Paired t-tests, assistance vs no assistance, on the pilot study metrics.

Each participant drilled one phantom with assistance and one without, so the test is
paired by participant (scipy.stats.ttest_rel, two-sided). A Wilcoxon signed-rank p-value is
printed next to it as a check, since n is small.

Reads metrics.csv written by analyze_pilot.py.

    python pilot_ttest.py
    python pilot_ttest.py --metrics path/to/metrics.csv --exclude P3 P6 --out ttest.csv
"""
import argparse
import csv
from pathlib import Path

import numpy as np
from scipy import stats

ROOT = Path(__file__).resolve().parents[4]
DEFAULT_METRICS = ROOT / "experiments" / "pilot_study_analysis" / "metrics.csv"

METRICS = [("forbidden_mL", "Forbidden stone (mL)"), ("excursion_max_mm", "Max excursion (mm)")]
SUBSETS = [("all participants", []), ("excluding P3, P6", ["P3", "P6"])]
A, N = "assistance", "no assistance"


def paired(rows, key, exclude):
    by = {}
    for r in rows:
        if r["participant"] not in exclude:
            by.setdefault(r["participant"], {})[r["condition"]] = float(r[key])
    parts = sorted((p for p, d in by.items() if A in d and N in d), key=lambda p: int(p[1:]))
    return parts, np.array([by[p][A] for p in parts]), np.array([by[p][N] for p in parts])


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--metrics", type=Path, default=DEFAULT_METRICS)
    ap.add_argument("--exclude", nargs="*", help="run only all vs. excluding these participants (e.g. P3 P6)")
    ap.add_argument("--out", type=Path, help="also write the results to this CSV")
    args = ap.parse_args()

    rows = list(csv.DictReader(open(args.metrics)))
    subsets = SUBSETS if args.exclude is None else [("all participants", []),
                                                    ("excluding " + ", ".join(args.exclude), args.exclude)]
    out = []
    for label, excl in subsets:
        print(f"\n== {label} ==")
        for key, name in METRICS:
            parts, a, n = paired(rows, key, set(excl))
            d = a - n
            t, p = stats.ttest_rel(a, n)
            w = stats.wilcoxon(a, n).pvalue if len(d) >= 2 and np.any(d) else float("nan")
            dz = d.mean() / d.std(ddof=1)
            print(f"{name:22s} n={len(parts)}  assist {a.mean():.3f}±{a.std(ddof=1):.3f}  "
                  f"no-assist {n.mean():.3f}±{n.std(ddof=1):.3f}  diff {d.mean():+.3f}  "
                  f"t({len(d) - 1})={t:.2f}  p={p:.4f}  (Wilcoxon p={w:.4f}, dz={dz:.2f})")
            out.append({"subset": label, "metric": key, "n": len(parts), "participants": " ".join(parts),
                        "mean_assist": a.mean(), "sd_assist": a.std(ddof=1),
                        "mean_no_assist": n.mean(), "sd_no_assist": n.std(ddof=1),
                        "mean_diff": d.mean(), "t": t, "df": len(d) - 1, "p_ttest_paired": p,
                        "p_wilcoxon": w, "cohen_dz": dz})
    if args.out:
        with open(args.out, "w", newline="") as f:
            wr = csv.DictWriter(f, fieldnames=list(out[0]))
            wr.writeheader()
            wr.writerows(out)
        print(f"\nwrote {args.out}")


if __name__ == "__main__":
    main()
