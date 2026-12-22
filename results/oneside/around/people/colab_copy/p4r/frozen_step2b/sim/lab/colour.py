"""Do real inner walls have another colour than false lines? An echo from inside has crossed the outer wall twice, which costs more at high frequencies; a copy made by the garden wall or a neighbour never went in. Simulated.
Tilt = echo in the low half of the band (1.6 to 3.2 GHz) minus the high half (3.2 to 4.8), in dB, less the same for the outer wall's own echo at that place. Raw scans, 0.4 m of walk summed for a wall parallel to the side.
Usage: VILLA=G501 HARD=1 python sim/lab/colour.py west east back      (needs data/oneside/walk_A_bnd_h_<side>_v<villa>.npz)"""
import os, sys; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.dirname(HERE), HERE]
import numpy as np, villa as V
C0 = 299792458.0; D, W = V.OUT["depth"], 15.0; G = [w for w in V.WALLS if w["z"][0] < .1 and w.get("grp") == "in"]; villa = os.environ["VILLA"]; ALL = []

def lines(side):
    """Depths of true walls (from, to, walls in front) and of known copies, seen from a side."""
    ax = "y" if side in ("west", "east") else "x"; f = dict(west=lambda q: q, east=lambda q: W - q, back=lambda q: D - q, front=lambda q: q)[side]; T = [(f(w["at"]), w["a"], w["b"], [d[:2] for d in w["doors"]]) for w in G if w["axis"] == ax]
    g, a = V.GAPS[side], V.DISTS[side]; K = {"GAP": g - .17, "GAP-DIST": g - a - .17, "2 GAP": 2 * g - .34, "2 GAP-DIST": 2 * g - a - .34}; n = V.OUT["neighbours"].get(side)
    if n: n = n if isinstance(n, float) else n.get("gap", n.get("d", n.get("at"))); K.update({"neighbour": n - .17, "neighbour-DIST": n - a - .17, "neighbour-2 DIST": n - 2 * a - .17})
    return T, K

for side in sys.argv[1:]:
    q = np.load(os.path.join(os.path.dirname(os.path.dirname(HERE)), "data/oneside", f"walk_A_bnd_h_{side}_v{villa}.npz")); i = 0; dist = float(q["dist"]); H, tx, rx, F = q["H"], q["tx"], q["rx"], q["freqs"]; m = (tx[:, i] + rx[:, i]) / 2; off = np.hypot(tx[:, i] - rx[:, i], tx[:, 2] - rx[:, 2]); T, K = lines(side); L = W if side in ("back", "front") else D
    lo, hi = F < 3.2e9, F >= 3.2e9; win = np.zeros(len(F)); win[lo] = np.hanning(lo.sum()); wh = np.zeros(len(F)); wh[hi] = np.hanning(hi.sum()); dd = np.arange(-.2, 9.5, .02)
    for zl, zh, row in ((1.9, 2.4, "low"), (2.8, 3.3, "high")):
        for x in np.arange(.5, L - .4, .4):
            s = (np.abs(m - x) < .2) & (tx[:, 2] > zl) & (tx[:, 2] < zh) & (rx[:, 2] > zl) & (rx[:, 2] < zh)
            if s.sum() < 8: continue
            P = []
            for w in (win, wh):
                A = np.zeros(len(dd), complex); h = H[s] * w
                for o in np.unique(np.round(off[s], 3)): k = np.round(off[s], 3) == o; A += np.exp(2j * np.pi * np.outer(np.sqrt(o ** 2 + 4 * (dd + dist) ** 2), F) / C0) @ h[k].sum(0)
                P.append(20 * np.log10(np.abs(A) + 1e-12))
            P = np.array(P); base = P[:, np.abs(dd) < .2].max(1); full = P.max(0)
            def add(kind, d, n):
                k = np.abs(dd - d) < .16; j = np.flatnonzero(k)[full[k].argmax()]; ALL.append((side, row, kind, n, round(float(x), 2), round(d, 2), (P[0, k].max() - base[0]) - (P[1, k].max() - base[1]), full[j] - base.max()))
            here = [t for t in T if t[1] <= x <= t[2] and not any(u <= x <= v for u, v in t[3])]
            for t in here: add("wall", t[0] + .14, sum(1 for u in here if u[0] < t[0] - .02))
            for n, d in K.items():
                if .5 < d < 9 and not any(abs(d - t[0] - .14) < .35 for t in here): add("copy " + n, d, 0)
            for d in np.random.default_rng(int(x * 100)).uniform(1, 9, 4):
                if not any(abs(d - t[0] - .14) < .4 for t in here) and not any(abs(d - k) < .4 for k in K.values()): add("empty", float(d), 0)
def auc(a, b): a, b = np.asarray(a), np.asarray(b); return float(np.mean([(a > v).mean() + .5 * (a == v).mean() for v in b]))
print("tilt in dB: middle, and the middle half of the places; level in dB under the outer wall")
for row in ("low", "high"):
    g = {}
    for r in ALL:
        if r[1] == row: g.setdefault(r[2] + (f", {min(r[3], 2)} in front" if r[2] == "wall" else ""), []).append(r)
    for k, v in sorted(g.items()): t = [r[6] for r in v]; print(f"{row:5s}{k:22s} {len(v):4d} places  tilt {np.median(t):5.1f} ({np.percentile(t, 25):5.1f} to {np.percentile(t, 75):5.1f})  level {np.median([r[7] for r in v]):6.1f}")
    c = [r[6] for k, v in g.items() if k.startswith("copy") for r in v]
    for sd in sys.argv[1:]: a_, b_ = [r[6] for r in ALL if r[0] == sd and r[1] == row and r[2] == "wall"], [r[6] for r in ALL if r[0] == sd and r[1] == row and r[2].startswith("copy") and r[7] > -60]; print(f"{row:5s}{sd}: {len(a_)} wall places tilt {np.median(a_) if a_ else np.nan:.1f}, {len(b_)} copy places louder than -60 dB tilt {np.median(b_) if b_ else np.nan:.1f}, told apart {auc(a_, b_) if a_ and b_ else np.nan:.2f}")
    for k in g:
        if k.startswith("wall"): print(f"{row:5s}{k} against copies, one place: {auc([r[6] for r in g[k]], c):.2f} (0.5 = chance)")
np.save(os.path.join(os.path.dirname(os.path.dirname(HERE)), "results/oneside/around/stand", f"colour_{villa}.npy"), np.array(ALL, dtype=object), allow_pickle=True)
