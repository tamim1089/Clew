"""Publication-quality side-by-side comparison of reconstructed villa vs truth.
Style: Times font, white background, strong colours, nothing touching, real geometry with data on it.
"""
import os, sys
os.environ["HARD"] = "1"
os.environ.setdefault("VILLA", "G502")
os.environ.setdefault("SIDE", "west")
sys.path[:0] = ["sim", "sim/lab"]

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as patches

plt.rcParams.update({
    "font.family": "serif",
    "font.serif": ["Times New Roman", "Times", "DejaVu Serif"],
    "axes.edgecolor": "#222222",
    "axes.linewidth": 0.9,
    "figure.facecolor": "white",
    "axes.facecolor": "white",
})

def draw_truth_floor(ax, V, z_lo=0.0, z_hi=3.4, title="Ground truth"):
    D = V.OUT["depth"]
    W = 15.0
    ax.set_xlim(-0.8, W + 0.8)
    ax.set_ylim(-0.8, D + 0.8)
    ax.set_aspect("equal")
    # Outer walls
    for w in V.WALLS:
        if not (w["z"][0] <= z_lo + 0.5 <= w["z"][1]):
            continue
        is_out = w["name"] in ("facade", "back", "west", "east")
        col = "#1d1b17" if is_out else "#0b5394"
        lw = 3.2 if is_out else 2.4
        for s0, s1, zz0, zz1 in V.wall_pieces(w):
            if zz0 <= z_lo + 1.2 <= zz1:
                if w["axis"] == "x":
                    ax.plot([s0, s1], [w["at"], w["at"]], color=col, lw=lw, solid_capstyle="butt")
                else:
                    ax.plot([w["at"], w["at"]], [s0, s1], color=col, lw=lw, solid_capstyle="butt")
        # Doorways
        for d0, d1 in w.get("doors", []):
            if w["axis"] == "x":
                ax.plot([d0, d1], [w["at"], w["at"]], color="#d95f02", lw=2.0, ls="--")
            else:
                ax.plot([w["at"], w["at"]], [d0, d1], color="#d95f02", lw=2.0, ls="--")
    # Furniture
    for f in V.FURNITURE:
        b = f["box"]
        if b[4] >= z_hi or b[5] <= z_lo:
            continue
        if f["cls"] in ("unit", "gate", "car", "door"):
            continue
        rect = patches.Rectangle((b[0], b[2]), b[1]-b[0], b[3]-b[2],
                                 facecolor="#e6e2d8", edgecolor="#7f7a70", lw=0.8)
        ax.add_patch(rect)
    # Stairs
    if z_lo < 1.0 and V.STAIRS:
        sx0, sx1 = V.STAIRS["x"]
        sy0 = V.STAIRS["y0"]
        sy1 = sy0 + V.STAIRS["n"] * V.STAIRS["run"]
        rect = patches.Rectangle((sx0, sy0), sx1-sx0, sy1-sy0,
                                 facecolor="#d9d2c5", edgecolor="#555555", lw=1.0, hatch="///")
        ax.add_patch(rect)
    # People
    for p in V.PEOPLE:
        b = p["box"]
        if b[4] >= z_hi or b[5] <= z_lo:
            continue
        cx, cy = 0.5*(b[0]+b[1]), 0.5*(b[2]+b[3])
        is_cat = "cat" in p["name"].lower()
        ax.scatter([cx], [cy], s=55 if not is_cat else 30,
                   c="#b4481e" if not is_cat else "#3d3a35",
                   marker="o" if not is_cat else "^", zorder=6)
    ax.set_title(title, fontsize=12, pad=8, fontweight="bold")
    ax.set_xlabel("x along street (m)", fontsize=10)
    ax.set_ylabel("y into house (m)", fontsize=10)

def plot_reconstruction_vs_truth(villa, segs_sure, segs_likely, unseen_rects,
                                 subtitle, out_png, extra_points=None):
    os.environ["VILLA"] = villa
    import importlib, villa as V
    importlib.reload(V)
    D = V.OUT["depth"]
    W = 15.0

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.2, 5.2), dpi=180)
    # Left: Reconstructed (sure, likely, unknown)
    ax1.set_xlim(-0.8, W + 0.8)
    ax1.set_ylim(-0.8, D + 0.8)
    ax1.set_aspect("equal")
    # Unseen / unknown zones
    for x0, x1, y0, y1 in unseen_rects:
        ax1.add_patch(patches.Rectangle((x0, y0), x1-x0, y1-y0,
                                        facecolor="#f3efe6", edgecolor="none", hatch="///", alpha=0.7))
    # Outer shell (seen from street)
    for w in V.WALLS:
        if w["z"][0] < 0.1 and w["name"] in ("facade", "back", "west", "east"):
            for s0, s1, zz0, zz1 in V.wall_pieces(w):
                if zz0 <= 1.2 <= zz1:
                    if w["axis"] == "x":
                        ax1.plot([s0, s1], [w["at"], w["at"]], color="#1d1b17", lw=3.0)
                    else:
                        ax1.plot([w["at"], w["at"]], [s0, s1], color="#1d1b17", lw=3.0)
    # Likely walls
    for axis, at, a, b in segs_likely:
        if axis == "x":
            ax1.plot([a, b], [at, at], color="#7aa6d6", lw=2.0, ls="--")
        else:
            ax1.plot([at, at], [a, b], color="#7aa6d6", lw=2.0, ls="--")
    # Sure walls
    for axis, at, a, b in segs_sure:
        if axis == "x":
            ax1.plot([a, b], [at, at], color="#0b5394", lw=2.8)
        else:
            ax1.plot([at, at], [a, b], color="#0b5394", lw=2.8)
    if extra_points is not None:
        xs, ys, cs = extra_points
        ax1.scatter(xs, ys, c=cs, s=8, alpha=0.6, cmap="inferno")
    ax1.set_title(f"{villa} Radar Reconstruction\n{subtitle}", fontsize=11, pad=8, fontweight="bold")
    ax1.set_xlabel("x along street (m)", fontsize=10)
    ax1.set_ylabel("y into house (m)", fontsize=10)

    # Legend cleanly outside top/bottom
    from matplotlib.lines import Line2D
    handles = [
        Line2D([0], [0], color="#1d1b17", lw=3.0, label="Outer shell (optical)"),
        Line2D([0], [0], color="#0b5394", lw=2.8, label="Sure wall"),
        Line2D([0], [0], color="#7aa6d6", lw=2.0, ls="--", label="Likely wall"),
        patches.Patch(facecolor="#f3efe6", edgecolor="#999999", hatch="///", label="Unknown / masked"),
    ]
    ax1.legend(handles=handles, loc="upper center", bbox_to_anchor=(0.5, -0.15), ncol=2, frameon=False, fontsize=9)

    draw_truth_floor(ax2, V, title=f"{villa} Ground Truth (Ground Floor)\nBlue=inner wall, Orange=door, Red=person")
    plt.tight_layout()
    os.makedirs(os.path.dirname(out_png), exist_ok=True)
    plt.savefig(out_png, bbox_inches="tight", dpi=180)
    plt.close(fig)
    print(f"Saved {out_png}", flush=True)

if __name__ == "__main__":
    # Quick diagnostic plot of G502 coherent (Sr - Ss) 2-sided peaks vs truth
    import bare_house_score as B
    from both_rows import *
    P = "results/oneside/around/profile_shell/"
    def level_coh(side, row):
        qr = np.load(f"{P}REAL_hollow_G502_{side}.npz")
        qs = np.load(f"{P}SHELL_fair_hollow_G502_{side}.npz")
        z, x, d, f, a = qr["z"].astype(float), qr["x"], qr["d"], qr["f"] * 1e9, V.DISTS[side]
        L = 15. if side in ("back", "front") else Dp
        lo = z.max(1) < 2.5 if row == "main" else z.min(1) > 2.5
        Sr = qr["S"][lo].astype(complex); Ss = qs["S"][lo].astype(complex); F = tones(f)
        o = next(w for w in V.WALLS if w["name"] == dict(front="facade").get(side, side))
        wi = [u for u in o["windows"] if u[2] - .2 < z[lo].max() and u[3] + .2 > z[lo].min()]
        ins = (x > .6) & (x < L - .6)
        plain = ins & ~near(x, wi, .5) & ~near(x, o["doors"], .5)
        tell = ins & ~near(x, o["doors"], .3)
        T0 = outer(Sr, d, F)[:, plain]
        T0 = (np.median(T0.real, 1) + 1j * np.median(T0.imag, 1))[:, None] * np.hanning(len(F) + 2)[1:-1][:, None]
        T0 = np.broadcast_to(T0, (len(Sr), len(x), *F.shape))
        G = np.arange(.45, min(d[-1] - .5, (Dp if side in ("back", "front") else 15.) - .6), DG)
        M = np.concatenate([match((Sr - Ss)[:, :, k_], x, d[k_], F, T0, G[i:i + 25]) for i in range(0, len(G), 25) for k_ in [np.abs(d - G[i:i + 25].mean()) < .9]], 1) + 20 * np.log10((a + G) / a)[None]
        M[~tell] = np.nan
        M = np.stack([np.nanmedian(M[max(0, i - 7):i + 8], 0) if tell[max(0, i - 7):i + 8].any() else np.full(len(G), np.nan) for i in range(len(x))])
        M[~tell] = np.nan
        return x, G, M
    M_side = {s: (level_coh(s, "main")[0], level_coh(s, "main")[1], 0.5*(level_coh(s, "main")[2]+level_coh(s, "high")[2])) for s in ("west", "east", "back", "front")}
    segs_sure, segs_likely = [], []
    # Extract 1D line runs above -42 dB (sure) and -47 dB (likely) from 2-sided mean
    for s1, s2, axis, La, Lc in [("west", "east", "y", Dp, 15.0), ("front", "back", "x", 15.0, Dp)]:
        x1, G1, M1 = M_side[s1]; x2, G2, M2 = M_side[s2]
        us = np.arange(0.5, La - 0.5, 0.1); vs = np.arange(0.6, Lc - 0.6, 0.03)
        A1 = np.full((len(us), len(vs)), np.nan); A2 = np.full((len(us), len(vs)), np.nan)
        for iu, u in enumerate(us):
            i1, i2 = np.argmin(np.abs(x1 - u)), np.argmin(np.abs(x2 - u))
            if abs(x1[i1] - u) < 0.11: A1[iu] = np.interp(vs + dO, G1, M1[i1], left=np.nan, right=np.nan)
            if abs(x2[i2] - u) < 0.11: A2[iu] = np.interp((Lc - vs) + dO, G2, M2[i2], left=np.nan, right=np.nan)
        A1m = maximum_filter1d(np.nan_to_num(A1, nan=-999.), 9, axis=1)
        A2m = maximum_filter1d(np.nan_to_num(A2, nan=-999.), 9, axis=1)
        MEAN = 0.5 * (A1m + A2m)
        pk = peaks(np.where(MEAN < -900, np.nan, MEAN))
        for j in range(len(vs)):
            col = pk[:, j]
            for T, dst in [(-39.0, segs_sure), (-44.0, segs_likely)]:
                on = col & (MEAN[:, j] > T)
                if on.sum() >= 8:  # >= 0.8 m coherent run
                    idx = np.flatnonzero(on)
                    # split into contiguous segments
                    splits = np.where(np.diff(idx) > 3)[0] + 1
                    for grp in np.split(idx, splits):
                        if len(grp) >= 8:
                            dst.append((axis, float(vs[j]), float(us[grp[0]]), float(us[grp[-1]])))
    plot_reconstruction_vs_truth("G502", segs_sure, segs_likely, [],
                                 "Oracle Coherent Shell Subtraction (2-sided mean, simulated)",
                                 "results/neon/fig_30min_G502_coh_oracle.png")
