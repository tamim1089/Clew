"""Cut-paper drawing helpers for Clew figures (object first, data laid on the object).

Concrete: warm grey with seeded 45 degree hand hatching. Brick: a second fill, hatched the other way.
People, trucks and antennas: small ink shapes. Axes only as rulers with units.
"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import figstyle as S
import building as B
from matplotlib.collections import LineCollection
from matplotlib.patches import Rectangle, Ellipse, Circle

CONCRETE, BRICK, HATCH = "#C8C8C8", "#E8A33D", "#000000"
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
INPUTS = os.path.join(ROOT, "results", "figures", "inputs")


def hatch(ax, x0, x1, y0, y1, slope=1.0, sign=1, step=0.15, seed=3, lw=0.35, color=HATCH, z=2):
    """Seeded hand hatching inside a rectangle, clipped exactly (no clip paths). slope = data dy/dx that
    looks like 45 degrees on screen; sign -1 hatches the other way. Strokes wobble a little in angle and spacing."""
    rng = np.random.default_rng(seed)
    h = y1 - y0; segs = []
    for xs in np.arange(x0 - h / slope - step, x1 + step, step):
        xs += rng.normal(0, step * 0.12); k = slope * (1 + rng.normal(0, 0.03))
        # stroke: x(y) = xs + (y - y0)/k (sign +1) or xs + (y1 - y)/k (sign -1); keep the part with x0 <= x <= x1
        ya, yb = (y0 + (x0 - xs) * k, y0 + (x1 - xs) * k) if sign > 0 else (y1 - (x0 - xs) * k, y1 - (x1 - xs) * k)
        lo, hi = max(min(ya, yb), y0), min(max(ya, yb), y1)
        if hi <= lo:
            continue
        fx = (lambda y: xs + (y - y0) / k) if sign > 0 else (lambda y: xs + (y1 - y) / k)
        segs.append([(fx(lo), lo), (fx(hi), hi)])
    ax.add_collection(LineCollection(segs, colors=color, linewidths=lw, zorder=z, capstyle="round"))


def slab(ax, x0, x1, y0, y1, mat="concrete", slope=1.0, step=0.15, seed=3, z=1):
    ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fc=CONCRETE if mat == "concrete" else BRICK, ec="none", zorder=z))
    hatch(ax, x0, x1, y0, y1, slope=slope, sign=1 if mat == "concrete" else -1, step=step, seed=seed, z=z + 0.5,
          lw=0.35)


def wall_boxes(z):
    return [b for b in B.boxes() if b["name"] not in ("slab1", "roof") and b["min"][2] <= z <= b["max"][2]]


def plan(ax, z, missed=None, step=0.16, seed=1):
    """Floor plan at height z. missed(x, y) -> True marks a 20 cm stretch as missed: drawn as a dashed outline."""
    for i, b in enumerate(wall_boxes(z)):
        x0, y0 = b["min"][:2]; x1, y1 = b["max"][:2]
        if missed is None:
            slab(ax, x0, x1, y0, y1, b["mat"], step=step, seed=seed + i)
            continue
        along_x = (x1 - x0) >= (y1 - y0)
        L0, L1 = (x0, x1) if along_x else (y0, y1)
        n = max(int(round((L1 - L0) / 0.2)), 1); edges = np.linspace(L0, L1, n + 1)
        flags = []
        for a, c in zip(edges[:-1], edges[1:]):
            m = (a + c) / 2
            flags.append(bool(missed(m, (y0 + y1) / 2) if along_x else missed((x0 + x1) / 2, m)))
        k = 0
        while k < n:                                   # merge runs of equal state into one shape
            j = k
            while j + 1 < n and flags[j + 1] == flags[k]:
                j += 1
            a, c = edges[k], edges[j + 1]
            r = (a, y0, c, y1) if along_x else (x0, a, x1, c)
            if flags[k]:
                ax.add_patch(Rectangle((r[0], r[1]), r[2] - r[0], r[3] - r[1], fc="none", ec=S.INK, lw=0.6,
                                       ls=(0, (2.0, 1.4)), zorder=3))
            else:
                slab(ax, r[0], r[2], r[1], r[3], b["mat"], step=step, seed=seed + i, z=1)
            k = j + 1


def person(ax, p, side="left", z=6, fs=9, gap=0.3, label=True):
    """A person from building.PEOPLE, top view: a solid black block at its true size (0.40 x 0.25 m),
    labelled with its id (P1, P2) on the given side."""
    x0, x1, y0, y1 = p["box"][:4]
    ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fc=S.INK, ec="none", zorder=z))
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    if not label:
        return None
    at = dict(left=(x0 - gap, cy, "right", "center"), right=(x1 + gap, cy, "left", "center"),
              above=(cx, y1 + gap, "center", "bottom"), below=(cx, y0 - gap, "center", "top"))[side]
    return ax.text(at[0], at[1], p["name"][:2], ha=at[2], va=at[3], fontsize=fs, zorder=z)


def trucks(ax, sides=(0, 1, 2, 3), standoff=3.0, color=S.INK, dots=True, lw=0.8):
    """Truck antenna rows 3 m outside each side (sim/e3_scene.truck_rows): receivers every 5 cm drawn as a line,
    transmitters every 1 m as dots."""
    s = standoff
    rows = {0: ((-s, -s), (12 + s, -s)), 1: ((12 + s, -s + 1), (12 + s, 8 + s - 1)),
            2: ((12 + s, 8 + s), (-s, 8 + s)), 3: ((-s, 8 + s - 1), (-s, -s + 1))}
    for k in sides:
        a, b = np.array(rows[k][0], float), np.array(rows[k][1], float)
        ax.plot([a[0], b[0]], [a[1], b[1]], c=color, lw=lw, solid_capstyle="butt", zorder=4)
        if dots:
            L = np.linalg.norm(b - a); u = (b - a) / L
            p = np.array([a + t * u for t in np.arange(0, L + 1e-9, 1.0)])
            ax.plot(p[:, 0], p[:, 1], "o", c=color, ms=1.6, zorder=4)


def ruler(ax, x=True, y=False, xlabel=None, ylabel=None):
    """Axes only as rulers: no box, no grid; keep the bottom (and left) scale with units."""
    for sname in ("top", "right"):
        ax.spines[sname].set_visible(False)
    ax.spines["bottom"].set_visible(x); ax.spines["left"].set_visible(y)
    if not x:
        ax.set_xticks([])
    if not y:
        ax.set_yticks([])
    if xlabel:
        ax.set_xlabel(xlabel)
    if ylabel:
        ax.set_ylabel(ylabel)


def title(fig, text, sub=None, x=0.01, y=0.99, dy=0.06):
    """Finding as the title (11 pt) and an optional key line (9 pt). figstyle.settle() places them above the content."""
    fig._clew_title = text
    t = fig.text(x, y, text, fontsize=11, color=S.INK, va="top")
    u = fig.text(x, y - dy, sub, fontsize=9, color=S.INK, va="top") if sub else None
    fig._clew_head = [t, u]


def foot(fig, text, x=0.01, y=0.0):
    """Source and status line (9 pt). figstyle.settle() places it below the content."""
    fig._clew_foot = fig.text(x, y, text, fontsize=9, color=S.INK, va="bottom")


def lab(ax, text, xy, xytext, **kw):
    """Small label at xytext with a thin black leader to the part at xy. The leader stops at the label's edge.
    Label and leader are separate artists so the layout checks see the text box alone."""
    kw.setdefault("fontsize", 9)
    t = ax.text(*xytext, text, color=S.INK, zorder=9, bbox=dict(boxstyle="square,pad=0.15", fc="none", ec="none"), **kw)
    a = ax.annotate("", xy=xy, xytext=xytext, zorder=9,
                    arrowprops=dict(arrowstyle="-", color=S.INK, lw=0.6, shrinkA=1, shrinkB=1, patchA=t.get_bbox_patch()))
    a._clew_label = t
    return t


def step_for(ax, inches=0.03):
    """Hatching step in data units that gives about `inches` between strokes at printed size (equal aspect)."""
    fig = ax.figure; bb = ax.get_position(); W, H = fig.get_size_inches()
    xr = abs(ax.get_xlim()[1] - ax.get_xlim()[0]); yr = abs(ax.get_ylim()[1] - ax.get_ylim()[0])
    return inches / min(bb.width * W / xr, bb.height * H / yr)
