#!/usr/bin/env python3
"""Paper figure: forbidden stone (mL) and max excursion (mm) per participant, assistance vs no
assistance, in the style of pilot_compare.png. Two panels share one y axis (participants); the
last row is the mean +/- SD per condition, with the paired t-test p-value.

Writes two versions by default: all participants, and without P3 and P6.

    python plot_paper_compare.py
    python plot_paper_compare.py --exclude P3 P6 --labels names   # one version, "P1 (name)" labels
"""
import argparse
import csv
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from scipy import stats

ROOT = Path(__file__).resolve().parents[4]
EXP = ROOT / "experiments" / "pilot_study_analysis"

METRICS = [("forbidden_mL", "Forbidden stone (mL)"), ("excursion_max_mm", "Max excursion (mm)")]
A, N = "assistance", "no assistance"
COLORS = {A: "#2a78d6", N: "#eb6834"}          # as analyze_pilot.py
MARK = {A: ("o", 60), N: ("s", 52)}
INK, INK2, LINE, GRID = "#0b0b0b", "#52514e", "#c9c8c2", "#e8e7e2"

plt.rcParams.update({"font.family": "serif", "font.serif": ["CMU Serif", "Computer Modern Roman", "Times New Roman",
                                                             "DejaVu Serif"],
                     "mathtext.fontset": "cm", "font.size": 9})


def p_text(p):
    return "p < 0.001" if p < 0.001 else f"p = {p:.3f}"


def draw_compare(axs, rows, exclude=(), labels="ids", show_p=True):
    """One panel per metric on axs (sharing y): per-participant dumbbells + a mean +/- SD row."""
    parts = sorted({r["participant"] for r in rows} - set(exclude), key=lambda p: int(p[1:]))
    val = {(r["participant"], r["condition"], k): float(r[k]) for r in rows for k, _ in METRICS}
    op = {r["participant"]: r["operator"] for r in rows}
    n = len(parts)
    ymean = n + 0.55                                  # mean row, a little apart from the participants

    for ax, (k, title) in zip(axs, METRICS):
        for i, p in enumerate(parts):
            a, b = val[(p, A, k)], val[(p, N, k)]
            ax.plot([a, b], [i, i], color=LINE, lw=2, zorder=1, solid_capstyle="round")
            for c, v in ((N, b), (A, a)):
                ax.scatter(v, i, s=MARK[c][1], marker=MARK[c][0], color=COLORS[c], edgecolor="white", lw=1.5, zorder=2)

        a = np.array([val[(p, A, k)] for p in parts])
        b = np.array([val[(p, N, k)] for p in parts])
        ax.axhline(n - 0.3, color=INK2, lw=0.6)
        for c, v, dy in ((N, b, 0.17), (A, a, -0.17)):
            ax.errorbar(v.mean(), ymean + dy, xerr=v.std(ddof=1), fmt="none", ecolor=COLORS[c], elinewidth=1.4,
                        capsize=3, zorder=2)
            ax.scatter(v.mean(), ymean + dy, s=MARK[c][1], marker=MARK[c][0], color=COLORS[c], edgecolor="white",
                       lw=1.5, zorder=3)
        p = stats.ttest_rel(a, b).pvalue
        if show_p:
            ax.text(1.0, n - 0.22, f"paired t-test, {p_text(p)}", transform=ax.get_yaxis_transform(),
                    ha="right", va="top", fontsize=10, color=INK2)

        ax.set_title(title, loc="center", fontsize=12.5, color=INK)
        ax.set_xlim(left=0, right=max(a.max(), b.max(), (b.mean() + b.std(ddof=1))) * 1.08)
        ax.grid(axis="x", color=GRID, lw=0.8)
        ax.set_axisbelow(True)
        ax.tick_params(colors=INK2, length=0)
        for sp in ax.spines.values():
            sp.set_visible(False)

    names = [p if labels == "ids" else f"{p} ({op[p]})" for p in parts]
    axs[0].set_yticks(list(range(n)) + [ymean], names + ["Mean $\\pm$ SD"])
    axs[0].get_yticklabels()[-1].set_fontweight("bold")
    axs[0].set_ylim(ymean + 0.75, -0.6)               # inverted: P1 on top, mean at the bottom


def legend_handles():
    return [plt.Line2D([], [], marker=MARK[c][0], ls="", color=COLORS[c], ms=7, label=c) for c in (A, N)]


def plot(rows, exclude, labels, out):
    n = len({r["participant"] for r in rows} - set(exclude))
    fig, axs = plt.subplots(1, len(METRICS), figsize=(7.0, 0.42 * n + 1.5), sharey=True)
    draw_compare(axs, rows, exclude, labels)
    fig.legend(handles=legend_handles(), loc="lower center", ncol=2, frameon=False, fontsize=9, labelcolor=INK2)
    fig.tight_layout(rect=(0, 0.06, 1, 1))
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out, dpi=300)
    fig.savefig(out.with_suffix(".pdf"))
    plt.close(fig)
    print(f"wrote {out} (+ .pdf)  n={n}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--metrics", type=Path, default=EXP / "metrics.csv")
    ap.add_argument("--out-dir", type=Path, default=EXP / "paper_figures")
    ap.add_argument("--exclude", nargs="*", help="make only this version (default: all, and without P3 P6)")
    ap.add_argument("--labels", choices=["names", "ids"], default="ids", help="'P1 (name)' or just 'P1'")
    args = ap.parse_args()

    rows = list(csv.DictReader(open(args.metrics)))
    versions = [[], ["P3", "P6"]] if args.exclude is None else [args.exclude]
    for ex in versions:
        name = "compare_forbidden_excursion" + ("_no" + "".join(ex) if ex else "") + ".png"
        plot(rows, ex, args.labels, args.out_dir / name)


if __name__ == "__main__":
    main()
