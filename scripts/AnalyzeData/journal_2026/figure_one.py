#!/usr/bin/env python3
"""Figure 1 of the paper: quantitative drilling metrics (A) next to NASA-TLX workload (B).

A: forbidden stone (mL) and max excursion (mm) per participant + mean +/- SD row
   (plot_paper_compare.draw_compare, from metrics.csv).
B: NASA-TLX radar, mean (solid) and mean +/- SD (dashed, shaded) per condition, Performance
   inverted so lower = better on every axis (plot_nasa_tlx.draw_radar, from nasa_tlx.csv).

Writes figure_one.pdf (all participants) and figure_one_noP3P6.pdf to paper_figures/, each with a
.png preview.

    python figure_one.py
    python figure_one.py --exclude P3 P6 --labels names
"""
import argparse
import csv
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.gridspec import GridSpec

from plot_nasa_tlx import draw_radar
from plot_paper_compare import A, COLORS, EXP, INK, INK2, MARK, N, draw_compare


def figure(metrics, tlx, exclude, labels, out):
    tlx = [r for r in tlx if r["participant"] not in set(exclude)]
    fig = plt.figure(figsize=(12.5, 5.0))
    gs = GridSpec(1, 3, figure=fig, width_ratios=[1, 1, 1.35], wspace=0.12, left=0.075, right=0.97,
                  top=0.88, bottom=0.17)
    ax1 = fig.add_subplot(gs[0, 0])
    ax2 = fig.add_subplot(gs[0, 1], sharey=ax1)
    ax2.tick_params(labelleft=False)
    draw_compare([ax1, ax2], metrics, exclude, labels)

    axr = fig.add_subplot(gs[0, 2], projection="polar")
    draw_radar(axr, tlx, "workload", lw=1.8)
    axr.tick_params(axis="x", pad=14, labelsize=9)
    axr.set_title("NASA-TLX workload (0$-$100, lower is better)", fontsize=10, color=INK, pad=28)

    # panel letters
    fig.text(0.012, 0.95, "A", fontsize=14, fontweight="bold", color=INK)
    fig.text(axr.get_position().x0 - 0.035, 0.95, "B", fontsize=14, fontweight="bold", color=INK)

    h = [plt.Line2D([], [], marker=MARK[c][0], ms=7, color=COLORS[c], lw=1.8, label=c) for c in (A, N)]
    h.append(plt.Line2D([], [], ls="--", lw=0.9, color="0.4", label="mean $\\pm$ SD (B)"))
    sub = f"n = {len({r['participant'] for r in tlx})}" + (f", excluding {', '.join(exclude)}" if exclude else "")
    fig.legend(handles=h, loc="lower center", ncol=3, frameon=False, fontsize=9.5, labelcolor=INK2,
               title=sub, title_fontsize=8.5)
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out)
    fig.savefig(out.with_suffix(".png"), dpi=200)
    plt.close(fig)
    print(f"wrote {out} (+ .png)")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--metrics", type=Path, default=EXP / "metrics.csv")
    ap.add_argument("--tlx", type=Path, default=EXP / "nasa_tlx.csv")
    ap.add_argument("--out-dir", type=Path, default=EXP / "paper_figures")
    ap.add_argument("--exclude", nargs="*", help="make only this version (default: all, and without P3 P6)")
    ap.add_argument("--labels", choices=["names", "ids"], default="ids")
    args = ap.parse_args()

    metrics = list(csv.DictReader(open(args.metrics)))
    tlx = list(csv.DictReader(open(args.tlx)))
    for ex in ([[], ["P3", "P6"]] if args.exclude is None else [args.exclude]):
        figure(metrics, tlx, ex, args.labels,
               args.out_dir / ("figure_one" + ("_no" + "".join(ex) if ex else "") + ".pdf"))
    print("caption note: B, Performance is shown inverted (100 - rating), as on the standard TLX scale "
          "(0 = perfect, 100 = failure).")


if __name__ == "__main__":
    main()
