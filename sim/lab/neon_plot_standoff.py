"""Generate publication-grade side-by-side comparison PNGs (Non-Contact Standoff vs Ground Truth).
Times font, white background, strong colours, nothing touching.
"""
import os, sys, json, importlib
os.environ["HARD"] = "1"
sys.path[:0] = ["sim", "sim/lab"]

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import numpy as np

plt.rcParams.update({
    "font.family": "serif",
    "font.serif": ["Times New Roman", "Times", "DejaVu Serif"],
    "axes.edgecolor": "#222222",
    "axes.linewidth": 0.9,
})

def draw_villa_side_by_side(results_json, villa, floor_idx, out_png, title_extra=""):
    res = json.load(open(results_json))
    vrec = res["villas"][villa]
    os.environ["VILLA"] = villa; os.environ["SIDE"] = "west"
    import villa as V; importlib.reload(V)
    Dp = float(V.OUT["depth"])
    z_test = 1.0 if floor_idx == 0 else 4.5
    fkey = "gf" if floor_idx == 0 else "uf"
    mw = vrec[f"{fkey}_walls"]
    sure = vrec[f"{fkey}_sure"]
    likely = vrec[f"{fkey}_likely"]
    unseen = vrec.get(f"{fkey}_unseen", [])
    df = vrec.get(f"{fkey}_doors_furn")

    fig, axes = plt.subplots(1, 2, figsize=(11.5, 5.2), dpi=180, facecolor="white")
    for ax in axes:
        ax.set_facecolor("#faf8f4")
        ax.set_xlim(-0.6, 15.6); ax.set_ylim(-0.6, Dp + 0.6)
        ax.set_aspect("equal")
        ax.set_xlabel("x along street (m)", fontsize=10)
        ax.set_ylabel("y into villa (m)", fontsize=10)
        # Outer shell outline
        ax.add_patch(patches.Rectangle((0, 0), 15.0, Dp, fill=False, edgecolor="#666666", lw=2.0, zorder=2))

    # LEFT: Ground Truth
    ax = axes[0]
    fl_lbl = "Ground Floor" if floor_idx == 0 else "Upper Floor"
    ax.set_title(f"{villa} {fl_lbl} — True Layout (Simulated)", fontsize=11.5, fontweight="bold", pad=10)
    for w in V.WALLS:
        if not (w["z"][0] <= z_test <= w["z"][1] and w.get("grp") == "in"): continue
        # Draw wall pieces with doorway gaps
        doors = sorted(w.get("doors", []))
        cur = w["a"]
        for d0, d1 in doors:
            if d0 > cur:
                if w["axis"] == "x": ax.plot([cur, d0], [w["at"], w["at"]], color="#1b365d", lw=3.0, zorder=4)
                else: ax.plot([w["at"], w["at"]], [cur, d0], color="#1b365d", lw=3.0, zorder=4)
            # Mark doorway
            if w["axis"] == "x": ax.plot([d0, d1], [w["at"], w["at"]], color="#d97706", lw=2.2, ls=":", zorder=5)
            else: ax.plot([w["at"], w["at"]], [d0, d1], color="#d97706", lw=2.2, ls=":", zorder=5)
            cur = max(cur, d1)
        if cur < w["b"]:
            if w["axis"] == "x": ax.plot([cur, w["b"]], [w["at"], w["at"]], color="#1b365d", lw=3.0, zorder=4)
            else: ax.plot([w["at"], w["at"]], [cur, w["b"]], color="#1b365d", lw=3.0, zorder=4)
    # Furniture
    for f in V.FURNITURE:
        bx = f["box"]
        if f["name"].startswith(("door_", "gate_")): continue
        if bx[0] < 0 or bx[1] > 15 or bx[2] < 0 or bx[3] > Dp: continue
        if not (bx[4] < z_test + 2.0 and bx[5] > 0.35 and ((floor_idx == 0 and bx[4] < 3.0) or (floor_idx == 1 and bx[4] >= 3.0))): continue
        ax.add_patch(patches.Rectangle((bx[0], bx[2]), bx[1]-bx[0], bx[3]-bx[2],
                                       facecolor="#93c5fd", edgecolor="#2563eb", alpha=0.45, lw=0.8, zorder=3))
    # People
    for p in V.PEOPLE:
        bx = p["box"]
        if not ((floor_idx == 0 and bx[4] < 3.0) or (floor_idx == 1 and bx[4] >= 3.0)): continue
        cx, cy = 0.5*(bx[0]+bx[1]), 0.5*(bx[2]+bx[3])
        col = "#dc2626" if p.get("cls") == "human" else "#16a34a"
        ax.scatter([cx], [cy], s=48, c=col, edgecolor="white", lw=0.8, zorder=6)

    # RIGHT: Non-Contact Standoff Radar Reconstruction (zero wall contact, zero shell!)
    ax = axes[1]
    fs = mw["frozen_sure"]
    ax.set_title(
        f"{villa} {fl_lbl} — Non-Contact Standoff Radar {title_extra}\n"
        f"Sure walls: {fs['shown']*100:.1f}% shown, {fs['wrong_frac']*100:.1f}% wrong (mv ctrl {fs['mv25_shown']*100:.1f}%)",
        fontsize=10.5, fontweight="bold", pad=10
    )
    # Unseen hatched strips
    for x0, x1, y0, y1 in unseen:
        ax.add_patch(patches.Rectangle((x0, y0), x1-x0, y1-y0, facecolor="#e5e0d5", edgecolor="none", hatch="///", alpha=0.6, zorder=1))
    # Faint true walls underneath for visual audit? No! Keep radar panel pure radar, draw faint light-gray reference? Better: pure radar + legend!
    # Detected furniture boxes (likely)
    if df:
        for b in df.get("boxes", []):
            ax.add_patch(patches.Rectangle((b[0], b[2]), b[1]-b[0], b[3]-b[2],
                                           facecolor="#fbbf24", edgecolor="#b45309", alpha=0.45, lw=1.0, zorder=3))
    # Likely walls (dashed)
    for axis in ("x", "y"):
        for at, a, b in likely[axis]:
            if axis == "x": ax.plot([a, b], [at, at], color="#78716c", lw=2.0, ls="--", zorder=4)
            else: ax.plot([at, at], [a, b], color="#78716c", lw=2.0, ls="--", zorder=4)
    # Sure walls (solid dark crimson/ink)
    for axis in ("x", "y"):
        for at, a, b in sure[axis]:
            if axis == "x": ax.plot([a, b], [at, at], color="#b91c1c", lw=3.2, zorder=5)
            else: ax.plot([at, at], [a, b], color="#b91c1c", lw=3.2, zorder=5)
    # Detected doors
    if df:
        for d in df.get("doors_det", []):
            axis, at, a, b, kind = d[:5]
            col = "#059669" if kind == "open" else "#7c3aed"
            if axis == "x": ax.plot([a, b], [at, at], color=col, lw=4.2, zorder=6)
            else: ax.plot([at, at], [a, b], color=col, lw=4.2, zorder=6)

    # Clean legend below both plots
    handles = [
        plt.Line2D([0], [0], color="#1b365d", lw=3, label="True inner wall"),
        plt.Line2D([0], [0], color="#b91c1c", lw=3.2, label="Radar wall (sure)"),
        plt.Line2D([0], [0], color="#78716c", lw=2, ls="--", label="Radar wall (likely)"),
        plt.Line2D([0], [0], color="#059669", lw=4, label="Radar open door"),
        plt.Line2D([0], [0], color="#7c3aed", lw=4, label="Radar shut door"),
        patches.Patch(facecolor="#fbbf24", edgecolor="#b45309", alpha=0.5, label="Radar furniture"),
        patches.Patch(facecolor="#e5e0d5", edgecolor="#666", hatch="///", label="Unseen / masked"),
    ]
    fig.legend(handles=handles, loc="lower center", ncol=4, frameon=False, fontsize=9, bbox_to_anchor=(0.5, 0.01))
    fig.tight_layout(rect=[0, 0.08, 1, 1])
    fig.savefig(out_png, dpi=180, facecolor="white")
    plt.close(fig)
    print(f"Saved {out_png}", flush=True)

if __name__ == "__main__":
    draw_villa_side_by_side(sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4], sys.argv[5] if len(sys.argv) > 5 else "")
