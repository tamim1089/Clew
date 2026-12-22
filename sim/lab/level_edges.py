"""Are the long false echoes level edges of the house (ground 0 m, slab 3.5 m, roof 7 m) met at a slant? G502, raw profiles, simulated. Written before the first run.
For every height pair: middle level along the walk (places over 1.5 m from the corners, no true inner wall within 0.3 m in depth), dB under the outer wall. Peaks standing 4 dB over the lowest level within 0.4 m on both sides are the LONG LINES. A line is explained when it lies within 0.10 m of an edge depth for ITS OWN pair of heights:
  depth = (sqrt(a^2+(H-h1)^2) + sqrt(a^2+(H-h2)^2)) / 2 - a, H = 0, 3.5, 7
CONTROL: the same count with the three edge heights moved to 25 wrong triples (0.7 to 6.3 m, at least 0.5 m from a real one). PREDICTION: 50 % of the lines explained, control 20 %. GO ON if real minus control is at least 0.25.
Usage: VILLA=G502 python sim/lab/level_edges.py"""
import os, sys; os.environ["HARD"] = "1"; os.environ.setdefault("SIDE", "back"); sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, villa as V, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
v = os.environ["VILLA"]; D0 = V.OUT["depth"]; place = dict(west=lambda q: q, east=lambda q: 15. - q, back=lambda q: D0 - q, front=lambda q: q); P = "results/oneside/around/profile/"; R = np.random.default_rng(0); HS = (0., 3.5, 7.); LINES = []; fig, AX = plt.subplots(1, 4, figsize=(17, 5), sharey=True, layout="constrained")
edge = lambda H, h, a: (np.sqrt(a * a + (H - h[0]) ** 2) + np.sqrt(a * a + (H - h[1]) ** 2)) / 2 - a
for ax_, side in zip(AX, place):
    rows = []; L = D0 if side in ("west", "east") else 15.
    for k in ({"front": "boom"}.get(side, side), side + "low", side + "foot"):
        if not os.path.exists(f"{P}{v}_{k}.npz"): continue
        q = np.load(f"{P}{v}_{k}.npz"); x, d, a = q["x"], q["d"], float(q["dist"]); A = 20 * np.log10(np.sqrt((np.abs(q["S"]) ** 2).mean(-1)) + 1e-12); use = (x > 1.5) & (x < L - 1.5)
        W = [(w["a"], w["b"], place[side](w["at"])) for w in V.WALLS if w.get("grp") == "in" and w["z"][0] < .1 and w["axis"] == ("x" if side in ("back", "front") else "y")]
        near = np.array([[any(b0 - .3 < xx < b1 + .3 and -.3 < dd - p < .75 for b0, b1, p in W) for dd in d] for xx in x])
        for i, z in enumerate(q["z"].astype(float)):
            o = np.median(A[i][use][:, np.abs(d) < .15].max(1)); B = np.where(near, np.nan, A[i])[use]; ok = np.isfinite(B).sum(0) >= 25; m = np.full(len(d), np.nan); m[ok] = np.nanmedian(B[:, ok], 0) - o; rows.append((z.mean(), z, m, a, d))
            n = int(.4 / (d[1] - d[0]))
            for j in range(n, len(d) - n):
                if d[j] > .3 and d[j] < 8 and np.isfinite(m[j]) and m[j] == np.nanmax(m[j - 4:j + 5]) and m[j] - np.nanmin(m[j - n:j + 1]) >= 4 and m[j] - np.nanmin(m[j:j + n + 1]) >= 4: LINES.append((side, z, float(d[j]), float(m[j]), a))
    rows.sort(key=lambda r: r[0]); g = np.linspace(.2, 8, 400); ax_.imshow(np.array([np.interp(g, r[4], np.nan_to_num(r[2], nan=-90)) for r in rows]), aspect="auto", origin="lower", extent=(.2, 8, -.5, len(rows) - .5), vmin=-65, vmax=-30, cmap="magma"); ax_.set_yticks(range(len(rows)), [f"{r[1][0]:.2f}/{r[1][1]:.2f}" for r in rows]); ax_.tick_params(labelleft=True)
    for H, c in zip(HS, ("#7fff7f", "#5ad1ff", "white")): ax_.plot([edge(H, r[1], r[3]) for r in rows], range(len(rows)), "--", color=c, lw=1.3, label=f"level edge at {H:g} m")
    ax_.set_xlim(.2, 8); ax_.set_title(f"{side}, standing at {rows[0][3]:.2f} m"); ax_.set_xlabel("depth behind the outer wall (m)")
AX[0].set_ylabel("antenna heights, sender / receiver (m)"); AX[0].legend(fontsize=8, loc="upper right"); fig.colorbar(AX[0].images[0], ax=AX, label="middle echo along the walk, dB under the outer wall")
fig.suptitle(f"{v}, simulated: echoes that run along the whole side where no inner wall stands. A wall is a straight vertical line, a level edge follows a dashed curve"); fig.savefig(f"results/figures/progress/level_edges_{v}.png", dpi=95)
def share(Hs, lim=-999.): t = [(min(abs(edge(H, z, a) - dd) for H in Hs) <= .10) for s, z, dd, m, a in LINES if m > lim]; return np.mean(t), len(t)
C = []
while len(C) < 25:
    h = np.sort(R.uniform(.7, 6.3, 3)); C += [h] if all(abs(q - H) >= .5 for q in h for H in HS) else []
for lim in (-999., -55., -45.): c = [share(h, lim)[0] for h in C]; r, n = share(HS, lim); print(f"lines louder than {lim:g} dB: {n} | explained by ground, slab, roof {r:.2f} | control {np.mean(c):.2f} (10 to 90 %: {np.quantile(c, .1):.2f} to {np.quantile(c, .9):.2f})")
for H in HS: print(f"  edge at {H:g} m alone: {share((H,), -55.)[0]:.2f}")
print("loudest lines:"); [print(f"  {s:5s} {z[0]:.2f}/{z[1]:.2f} m  depth {dd:.2f}  {m:.0f} dB  nearest edge {min(((abs(edge(H, z, a) - dd), H) for H in HS))[1]:g} m off by {min(abs(edge(H, z, a) - dd) for H in HS):.2f} m") for s, z, dd, m, a in sorted(LINES, key=lambda t: -t[3])[:22]]
