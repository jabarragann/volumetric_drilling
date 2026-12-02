#!/usr/bin/env python3
"""Radar plot of the pilot NASA-TLX scores: mean per condition (solid line) and mean +/- SD
(dashed edges, shaded band).

Reads experiments/pilot_study_analysis/nasa_tlx.csv (made by NASA-TLX/nasa_tlx_extract.py, kept with the forms).

The standard NASA-TLX Performance scale runs Good (0) -> Poor (100), so that on all six scales
lower = less workload = better. On our form it was printed Low -> High for "how successful", so it
is drawn inverted by default (100 - rating, column performance_workload), as the standard scale
would have recorded it. Say so in the caption. --perf marked draws the rating as marked instead.

    python plot_nasa_tlx.py
    python plot_nasa_tlx.py --exclude P3 P6 --out tlx_radar_noP3P6.png
"""
import argparse
import csv
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[4]
EXP = ROOT / "experiments" / "pilot_study_analysis"

# axis order as in the reference figure: Mental demand at 0 deg, counter-clockwise
AXES = [("mental", "Mental\ndemand"), ("physical", "Physical\ndemand"), ("temporal", "Temporal\ndemand"),
        ("performance", "Performance"), ("effort", "Effort"), ("frustration", "Frustration")]
CONDITIONS = [("no assistance", "No assistance", "#eb6834"), ("assistance", "Assistance", "#2a78d6")]   # as analyze_pilot.py

plt.rcParams.update({"font.family": "serif", "font.serif": ["CMU Serif", "Computer Modern Roman", "Times New Roman",
                                                             "DejaVu Serif"],
                     "mathtext.fontset": "cm", "font.size": 10})


def draw_radar(ax, rows, perf="workload", rmax=100, lw=1.6):
    """Mean (solid) and mean +/- SD (dashed, shaded) per condition on a polar axis; returns legend handles."""
    keys = [k if not (k == "performance" and perf == "workload") else "performance_workload" for k, _ in AXES]
    labels = [lab for _, lab in AXES]
    if perf == "marked":
        labels[3] = "Performance\n(success)"
    theta = np.linspace(0, 2 * np.pi, len(AXES), endpoint=False)
    tc = np.append(theta, theta[0])                     # closed loop
    handles = []
    for cond, name, col in CONDITIONS:
        v = np.array([[float(r[k]) for k in keys] for r in rows if r["condition"] == cond])
        mu, sd = v.mean(0), v.std(0, ddof=1)
        hi, lo = np.append(mu + sd, mu[0] + sd[0]), np.clip(np.append(mu - sd, mu[0] - sd[0]), 0, None)
        # SD band: ring between mean - SD and mean + SD
        ax.fill(np.concatenate([tc, tc[::-1]]), np.concatenate([hi, lo[::-1]]), color=col, alpha=0.10, lw=0)
        ax.plot(tc, hi, ls="--", lw=0.7, color=col, alpha=0.8)
        ax.plot(tc, lo, ls="--", lw=0.7, color=col, alpha=0.8)
        h, = ax.plot(tc, np.append(mu, mu[0]), lw=lw, color=col, label=f"{name}, mean (n={len(v)})")
        handles.append(h)
    sd_proxy, = ax.plot([], [], ls="--", lw=0.8, color="0.4", label="mean $\\pm$ SD")
    handles.append(sd_proxy)
    ax.set_xticks(theta)
    ax.set_xticklabels(labels)
    ax.tick_params(axis="x", pad=18)
    ax.set_ylim(0, rmax)
    ax.set_rgrids(np.arange(20, rmax + 1, 20), angle=15, fontsize=7)
    ax.grid(color="0.75", lw=0.6)
    ax.spines["polar"].set_linewidth(1.0)
    return handles


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--csv", type=Path, default=EXP / "nasa_tlx.csv")
    ap.add_argument("--exclude", nargs="*", default=[], help="participants to leave out, e.g. P3 P6")
    ap.add_argument("--perf", choices=["marked", "workload"], default="workload")
    ap.add_argument("--rmax", type=float, default=100)
    ap.add_argument("--out", type=Path, help="default: <csv dir>/nasa_tlx_radar[ _no<P..>].png (+ .pdf)")
    args = ap.parse_args()

    rows = [r for r in csv.DictReader(open(args.csv)) if r["participant"] not in set(args.exclude)]
    fig = plt.figure(figsize=(5.6, 4.8))
    ax = fig.add_subplot(projection="polar")
    handles = draw_radar(ax, rows, args.perf, args.rmax)
    title = "Condition" + (f" (excluding {', '.join(args.exclude)})" if args.exclude else "")
    ax.legend(handles=handles, title=title, loc="upper left", bbox_to_anchor=(-0.45, 1.13), fontsize=8,
              title_fontsize=8, frameon=True)

    out = args.out or args.csv.with_name("nasa_tlx_radar" + ("_no" + "".join(args.exclude) if args.exclude else "")
                                         + ("_perfmarked" if args.perf == "marked" else "") + ".png")
    if args.perf == "workload":
        print("caption: Performance is shown inverted (100 - rating), as on the standard TLX scale "
              "(0 = perfect, 100 = failure); lower is better on every axis.")
    fig.savefig(out, dpi=300, bbox_inches="tight")
    fig.savefig(out.with_suffix(".pdf"), bbox_inches="tight")
    print(f"wrote {out} (+ .pdf)")


if __name__ == "__main__":
    main()
