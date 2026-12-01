"""
Histograms of the directed real <-> twin distances behind HD95, one PDF page per session.

For each session the page has two panels:
  real -> twin: d(p, twin cut) for every voxel p removed in reality only (R = X minus Y)
  twin -> real: d(p, real cut) for every voxel p removed in the twin only (S = Y minus X)
with a dashed vertical line at the 95th percentile (the HD95 reported by
analyze_twin_hausdorff.py). Distances are recomputed exactly as there (same segmentation,
same largest-component filter, Euclidean distance between voxel centres), and each HD95 is
checked against the <base>_hausdorff.json next to the input when it exists.

Run:
  python plot_twin_hausdorff_hist.py <pilot_experiments> [--run replay_burr3.6_thr60_vgl]
      [--out <pilot_experiments>/results/digital_twin_hd_distributions.pdf]
"""

import argparse
import glob
import json
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.backends.backend_pdf import PdfPages  # noqa: E402
from scipy import ndimage as ndi  # noqa: E402

from analyze_digital_twin_acc import SegVolume  # noqa: E402
from analyze_twin_hausdorff import REAL, TWIN, largest_component  # noqa: E402

CONDITIONS = ("no-assistance", "with-assistance")
DIRECTIONS = (
    ("real_to_twin", "real → twin", "voxels removed in reality only: distance to the twin cut", "#257de0"),
    ("twin_to_real", "twin → real", "voxels removed in the twin only: distance to the real cut", "#f47230"),
)
INK, INK_2, GRID = "#1f1f1f", "#6b6b6b", "#e6e6e6"


def bin_edges(dmax, voxel_mm):
    """Bins half a voxel wide, starting at 0.75 voxel.

    Distances between voxel centres only take the values voxel * sqrt(k) (0.35, 0.49, 0.61,
    0.70 mm, ... for 0.35 mm voxels). Fixed-width bins finer than that spacing leave empty
    bins that look like gaps in the data; with these edges every bin holds at least one
    possible distance.
    """
    width = 0.5 * voxel_mm
    n = max(1, int(np.ceil((dmax - 0.75 * voxel_mm) / width)) + 1)
    return 0.75 * voxel_mm + width * np.arange(n + 1)


def distances(path, keep_all=False):
    """Directed distances (mm) for both directions, as in analyze_twin_hausdorff.analyze()."""
    seg = SegVolume(path)
    spacing = np.linalg.norm(seg.dirs, axis=1)
    real, twin = seg.mask(REAL), seg.mask(TWIN)
    if not keep_all:
        real, _ = largest_component(real)
        twin, _ = largest_component(twin)
    out = {}
    for key, only, target in (("real_to_twin", real & ~twin, twin), ("twin_to_real", twin & ~real, real)):
        out[key] = ndi.distance_transform_edt(~target, sampling=spacing)[only] if only.any() else np.array([])
    return out, float(np.prod(spacing)), float(spacing.min())


def style(ax):
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color(INK_2)
    ax.tick_params(colors=INK_2, labelcolor=INK, labelsize=9)
    ax.yaxis.grid(True, color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)


def page(pdf, title, dists, voxel_mm3, voxel_mm, reported):
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.6))
    for ax, (key, label, what, color) in zip(axes, DIRECTIONS):
        d = dists[key]
        style(ax)
        ax.set_xlabel("distance (mm)", color=INK, fontsize=10)
        ax.set_ylabel("voxels", color=INK, fontsize=10)
        ax.set_title(f"{label}\n{what}", color=INK, fontsize=10, loc="left")
        if not d.size:
            ax.text(0.5, 0.5, "no voxels in this direction", transform=ax.transAxes,
                    ha="center", va="center", color=INK_2, fontsize=10)
            continue
        edges = bin_edges(d.max(), voxel_mm)
        ax.set_xlim(0, edges[-1])
        counts, _, _ = ax.hist(d, bins=edges, color=color, edgecolor="white", linewidth=0.6)
        ax.set_ylim(0, counts.max() * 1.15)   # headroom for the HD95 label
        hd95 = float(np.percentile(d, 95))
        ax.axvline(hd95, color=INK, linestyle="--", linewidth=1.5)
        ax.annotate(f"HD95 {hd95:.2f} mm", xy=(hd95, 1), xycoords=("data", "axes fraction"),
                    xytext=(4, -4), textcoords="offset points", ha="left", va="top", color=INK, fontsize=9)
        stats = (f"{d.size} voxels ({d.size * voxel_mm3:.0f} mm³)\n"
                 f"mean {d.mean():.2f} mm, max {d.max():.2f} mm")
        ax.text(0.98, 0.80, stats, transform=ax.transAxes, ha="right", va="top", color=INK_2, fontsize=9,
                bbox=dict(facecolor="white", edgecolor="none", alpha=0.9, pad=2))
        ref = (reported or {}).get(key) or {}
        if "hd95_mm" in ref and abs(ref["hd95_mm"] - hd95) > 1e-6:
            print(f"WARNING {title} {key}: HD95 {hd95:.4f} differs from hausdorff.json {ref['hd95_mm']:.4f}")
    fig.suptitle(title, x=0.01, ha="left", color=INK, fontsize=12, fontweight="bold")
    fig.tight_layout()
    pdf.savefig(fig)
    plt.close(fig)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("root", help="pilot_experiments folder")
    ap.add_argument("--run", default="replay_burr3.6_thr60_vgl", help="Replay folder name under ambf_models")
    ap.add_argument("--out", default=None, help="Output PDF (default <root>/results/digital_twin_hd_distributions.pdf)")
    ap.add_argument("--keep-all-components", action="store_true", help="Disable the largest-component filter")
    a = ap.parse_args()

    root = os.path.abspath(a.root)
    out = a.out or os.path.join(root, "results", "digital_twin_hd_distributions.pdf")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    participants = sorted((p for p in os.listdir(root) if p.startswith("P") and p[1:].isdigit()), key=lambda p: int(p[1:]))
    n = 0
    with PdfPages(out) as pdf:
        for p in participants:
            for c in CONDITIONS:
                segs = glob.glob(os.path.join(root, p, c, "ambf_models", a.run, "*_vs_gt.seg.nrrd"))
                if not segs:
                    print(f"skip {p} {c}: no {a.run}/*_vs_gt.seg.nrrd")
                    continue
                dists, voxel_mm3, voxel_mm = distances(segs[0], a.keep_all_components)
                hj = segs[0].replace(".seg.nrrd", "_hausdorff.json")
                reported = json.load(open(hj)) if os.path.exists(hj) else None
                phantom = os.path.basename(segs[0]).split("_")[0]
                page(pdf, f"{p} {c} ({phantom})", dists, voxel_mm3, voxel_mm, reported)
                n += 1
                print(f"{p} {c}: real->twin {dists['real_to_twin'].size} voxels, twin->real {dists['twin_to_real'].size} voxels")
        info = pdf.infodict()
        info["Title"] = f"Digital twin vs real cut: directed distance distributions ({a.run})"
    print(f"wrote {out} ({n} pages)")


if __name__ == "__main__":
    main()
