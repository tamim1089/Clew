"""One Matplotlib style for every Clew figure: IEEE journal look (user, 10 Dec 2026).

Times New Roman, black text, white background, thin black lines, strong colours.
Our result = strong red, other trials = strong blue, baseline or prediction = black dashed.
Figures are drawn at printed size (double column 7.16 in) so 8 to 10 pt type reads as printed.
Call save(fig, name) to write PNG (300 dpi) and SVG into results/figures/.
"""
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap

PAPER = "#FFFFFF"           # background
INK = "#000000"             # text, outlines, rulers
ACCENT = "#D62728"          # our result / chosen method (strong red)
SOFT = "#1F5BD6"            # other trials, second series (strong blue)
BASE = "#000000"            # baseline or prediction: black, always dashed
MODEL = BASE
WALL = "#808080"            # true walls: solid mid grey
OK = dict(orange="#FF8C00", sky="#56B4E9", green="#009E73", yellow="#F0E442",
          blue="#1F5BD6", vermillion="#D62728", purple="#9467BD")
CATS = [ACCENT, SOFT, OK["green"], OK["purple"], OK["orange"], OK["sky"]]
IMG = LinearSegmentedColormap.from_list("clew", ["#FFFFFF", "#F4A582", ACCENT, "#67000D", "#000000"])
COL1, COL2 = 3.5, 7.16      # IEEE column widths (in)

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "results", "figures")

plt.rcParams.update({
    "font.family": "serif",
    "font.serif": ["Times New Roman", "TeX Gyre Termes", "Nimbus Roman", "DejaVu Serif"],
    "mathtext.fontset": "stix",
    "font.size": 9, "font.weight": "normal",
    "axes.titlesize": 10, "axes.titleweight": "normal", "axes.titlelocation": "left", "axes.titlepad": 6,
    "axes.labelsize": 9, "axes.labelcolor": INK,
    "xtick.labelsize": 9, "ytick.labelsize": 9, "xtick.color": INK, "ytick.color": INK,
    "xtick.major.width": 0.8, "ytick.major.width": 0.8, "xtick.major.size": 3, "ytick.major.size": 3,
    "text.color": INK, "axes.edgecolor": INK,
    "axes.facecolor": PAPER, "figure.facecolor": PAPER, "savefig.facecolor": PAPER,
    "axes.spines.top": False, "axes.spines.right": False,
    "axes.linewidth": 0.8, "lines.linewidth": 1.0, "lines.markersize": 4,
    "patch.linewidth": 0.8, "hatch.linewidth": 0.4,
    "legend.frameon": False, "legend.fontsize": 9,
    "axes.grid": False,
    "figure.dpi": 100, "savefig.dpi": 300, "savefig.bbox": "tight", "savefig.pad_inches": 0.04,
    "svg.fonttype": "none",
})


GAP_PT = 3.0          # clear space every label keeps from other labels and from drawn marks (points)


def crowding(fig):
    """List every label that touches another label or a drawn mark (line, patch, line collection).
    Images, spines, annotation leaders and colour bars are not checked."""
    from matplotlib.text import Text
    from matplotlib.lines import Line2D
    from matplotlib.patches import Patch, FancyArrowPatch
    from matplotlib.collections import LineCollection
    from matplotlib.spines import Spine
    fig.canvas.draw(); r = fig.canvas.get_renderer(); pad = GAP_PT * fig.dpi / 72
    texts = []
    import figcheck                                  # its text list skips tick labels past the axis limits (never drawn)
    for t in figcheck._texts(fig):
        if not getattr(t, "_clew_ok", False):
            bb = Text.get_window_extent(t, r)          # text only (an Annotation would add its leader)
            if bb.width > 0:
                texts.append((t, bb))
    out = []
    for i in range(len(texts)):
        for j in range(i + 1, len(texts)):
            if texts[i][1].padded(pad / 2).overlaps(texts[j][1].padded(pad / 2)):   # GAP_PT between two labels
                out.append(f"text '{texts[i][0].get_text()[:28]}' x text '{texts[j][0].get_text()[:28]}'")
    for ax in fig.axes:                              # leaders (paper.lab) must not cross other labels
        for a in ax.texts:
            own = getattr(a, "_clew_label", None)
            if own is None or a.arrow_patch is None:
                continue
            for t, bb in texts:
                if t is not own and any(q.intersects_bbox(bb.padded(pad), filled=False) for q in a.arrow_patch._get_path_in_displaycoord()[0]):
                    out.append(f"leader of '{own.get_text()[:28]}' x text '{t.get_text()[:28]}'")
    for a in fig.artists + fig.patches:              # figure-level connectors must not cross any label
        if isinstance(a, FancyArrowPatch) and a.get_visible():
            for t, bb in texts:
                if any(q.intersects_bbox(bb.padded(pad), filled=False) for q in a._get_path_in_displaycoord()[0]):
                    out.append(f"connector x text '{t.get_text()[:28]}'")
    for ax in fig.axes:
        if ax.get_label() == "<colorbar>":
            continue
        for a in ax.get_children():
            if not a.get_visible() or a is ax.patch or isinstance(a, (Spine, FancyArrowPatch)) or getattr(a, "_clew_ok", False):
                continue
            if isinstance(a, Line2D):
                paths = [(a.get_transform().transform_path(a.get_path()), False)] if a.get_linestyle() not in ("None", "", " ") else []
                if a.get_marker() not in (None, "None", "", " "):
                    xy = a.get_transform().transform(a.get_xydata()); h = a.get_markersize() * fig.dpi / 72 / 2
                    from matplotlib.path import Path
                    paths += [(Path([[x - h, y - h], [x + h, y - h], [x + h, y + h], [x - h, y + h], [x - h, y - h]]), True) for x, y in xy]
            elif isinstance(a, Patch):
                filled = a.get_fill() and a.get_facecolor()[3] > 0
                paths = [(a.get_transform().transform_path(a.get_path()), filled)]
            elif isinstance(a, LineCollection):
                tr = a.get_transform(); paths = [(tr.transform_path(q), False) for q in a.get_paths()]
            else:
                continue
            for t, bb in texts:
                bp = bb.padded(pad)                          # GAP_PT between a label and a mark
                if a.get_clip_on() and not bp.overlaps(ax.bbox):
                    continue
                if any(q.intersects_bbox(bp, filled=f) for q, f in paths):
                    where = ""
                    if isinstance(a, Line2D) and len(a.get_xydata()):
                        where = f" at {np.round(a.get_xydata()[0], 2).tolist()}"
                    elif isinstance(a, Patch):
                        where = f" {a.get_label() or ''}".rstrip()
                    m = f"text '{t.get_text()[:28]}' x {type(a).__name__}{where}"
                    if m not in out:
                        out.append(m)
    return out


def settle(fig, margin=0.03, gap=0.10, line_gap=0.06):
    """Put the title block (fig._clew_head) above everything else and the footer (fig._clew_foot) below it,
    a fixed gap away, by growing the page height. Axes and other figure texts keep their size in inches."""
    head = [t for t in getattr(fig, "_clew_head", []) if t is not None]
    foot = getattr(fig, "_clew_foot", None)
    if not head and foot is None:
        return
    fig.canvas.draw(); r = fig.canvas.get_renderer(); dpi = fig.dpi
    mine = set(head) | ({foot} if foot is not None else set())
    boxes = [ax.get_tightbbox(r) for ax in fig.axes if ax.get_visible()]
    boxes += [t.get_window_extent(r) for t in fig.texts if t not in mine and t.get_visible() and t.get_text().strip()]
    boxes = [b for b in boxes if b is not None and b.height > 0]
    lo = min(b.y0 for b in boxes) / dpi; hi = max(b.y1 for b in boxes) / dpi
    hh = [t.get_window_extent(r).height / dpi for t in head]
    h_head = sum(hh) + line_gap * max(len(hh) - 1, 0)
    h_foot = foot.get_window_extent(r).height / dpi if foot is not None else 0.0
    W, H = fig.get_size_inches()
    bottom = margin + (h_foot + gap if foot is not None else 0.0)
    H2 = bottom + (hi - lo) + (gap + h_head if head else 0.0) + margin
    d = bottom - lo
    for ax in fig.axes:
        b = ax.get_position(original=True)
        ax.set_position([b.x0, (b.y0 * H + d) / H2, b.width, b.height * H / H2])
    for t in fig.texts:
        if t not in mine and t.get_transform() == fig.transFigure:
            x, y = t.get_position(); t.set_position((x, (y * H + d) / H2))
    fig.set_size_inches(W, H2)
    y = H2 - margin
    for t, h in zip(head, hh):
        t.set_va("top"); t.set_position((t.get_position()[0], y / H2)); y -= h + line_gap
    if foot is not None:
        foot.set_va("bottom"); foot.set_position((foot.get_position()[0], margin / H2))


def save(fig, name):
    os.makedirs(OUT, exist_ok=True)
    settle(fig)
    import figcheck                                  # sim/figcheck.py: text on text, lines through labels, off the page
    probs = figcheck.check(fig) + crowding(fig)      # crowding adds: labels on filled shapes, hatching, cubes
    if probs:
        plt.close(fig)
        raise RuntimeError(f"{name}: {len(probs)} layout problems, not saved\n  " + "\n  ".join(probs))
    t = getattr(fig, "_clew_title", None) or (fig._suptitle.get_text() if fig._suptitle else fig.axes[0].get_title(loc="left"))
    if len(t) > 62:
        print(f"WARNING {name}: title is {len(t)} characters (limit 62): {t}")
    fig.savefig(os.path.join(OUT, name + ".png"))
    fig.savefig(os.path.join(OUT, name + ".svg"))
    plt.close(fig)
    return os.path.join(OUT, name + ".png")


def note(ax, text, loc=(0.0, -0.2)):
    ax.text(loc[0], loc[1], text, transform=ax.transAxes, fontsize=9, color=INK, va="top")
