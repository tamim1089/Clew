"""Fox: furniture from two opposite sides (west, east) that must agree. Rule fixed in docs/debate/agents/fox/furniture.md.
fox_furnpair.py proof <dir with pix0..3.npz of fox_furnpix.py>   made-up sides built from the scene (and the real west picture)
fox_furnpair.py real <west.npz> <east.npz>                        pictures to full depth, keys u, d, P (power); no script makes these yet.
Everything SIMULATED."""
import sys, os, numpy as np
from scipy.ndimage import maximum_filter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import things_score as T
Hs = T.house_from_villa("G502"); W, D = Hs["W"], Hs["D"]; PIECES = Hs["pieces"]

def marks(u, d, P):
    du, dd = u[1] - u[0], d[1] - d[0]; Pdb = 10 * np.log10(P + 1e-30); lift = Pdb - np.median(Pdb, axis=0, keepdims=True)
    top = (lift == maximum_filter(lift, size=(int(round(0.5 / du)) + 1, int(round(0.35 / dd)) + 1))) & (lift >= 15) & (d[None, :] >= 0.4)
    out = []
    for i, j in zip(*np.nonzero(top)):
        lit = Pdb[:, max(j - 1, 0):j + 2].max(1) >= Pdb[i, j] - 6; a = b = i
        while a > 0 and lit[a - 1]: a -= 1
        while b < len(u) - 1 and lit[b + 1]: b += 1
        if u[b] - u[a] <= 1.5 and 0.5 <= u[i] <= D - 0.5: out.append((float(lift[i, j]), float(u[i]), float(d[j])))
    return sorted(out, reverse=True)

def pairs(west, east):
    c = sorted(((a[0] + b[0], i, j) for i, a in enumerate(west) for j, b in enumerate(east)
                if abs(a[1] - b[1]) <= 0.4 and 0.2 <= W - a[2] - b[2] <= 3.0), reverse=True)
    used_w, used_e, out = set(), set(), []
    for s, i, j in c:
        if i in used_w or j in used_e: continue
        used_w.add(i); used_e.add(j); w, e = west[i], east[j]
        x, y, size = (w[2] + W - e[2]) / 2, (w[1] + e[1]) / 2, W - w[2] - e[2]
        out.append(dict(score=s, mid=(x, y), face=(w[2], y), size=size))
    return out

def report(label, west, east):
    p = pairs(west, east); h = T.match(p, PIECES, "mid")
    luck = np.mean([len(T.match(p, PIECES, "mid", s)) for s in ((1.5, 0), (-1.5, 0), (0, 1.5), (0, -1.5))])
    err = [abs(p[n]["size"] - (PIECES[k]["box"][1] - PIECES[k]["box"][0])) for n, k in h.items()]
    print(f"{label}: marks {len(west)}+{len(east)}, pairs {len(p)}, true {len(h)}, false {len(p) - len(h)}, luck {luck:.1f}, size error median {np.median(err) if err else float('nan'):.2f} m")

def fake(side, rng, walls_hide=True):
    u = np.arange(0, D + 1e-9, 0.08); d = np.arange(0.3, 14.85, 0.05); P = rng.exponential(1.0, (len(u), len(d)))
    def put(y0, y1, depth, db):
        um = (y0 + y1) / 2; hw = max((y1 - y0) / 2, 0.05)
        shape = np.where(np.abs(u - um) <= hw, np.cos(np.clip((u - um) / hw, -1, 1) * 1.2) ** 2, 0)
        P[:] += 10 ** (db / 10) * shape[:, None] * np.exp(-((d - depth) / 0.05) ** 2)[None, :]
    ax_side = lambda x: x if side == "west" else W - x
    for p in PIECES:
        x0, x1, y0, y1 = p["box"][:4]
        front = [w for w in Hs["walls"] if w["axis"] == "y" and (w["at"] < x0 if side == "west" else w["at"] > x1)
                 and min(y1, w["b"]) - max(y0, w["a"]) > 0.3 * (y1 - y0)]
        if walls_hide and front: continue
        put(y0, y1, ax_side(x0 if side == "west" else x1), 30)
    for w in Hs["walls"]:                                              # wall ends: short bright points
        ends = [(w["at"], w["a"]), (w["at"], w["b"])] if w["axis"] == "y" else [(w["a"], w["at"]), (w["b"], w["at"])]
        for x, y in ends: put(y - 0.05, y + 0.05, ax_side(x), 30)
    return u, d, P

if __name__ == "__main__":
    if sys.argv[1] == "real":
        A, B = (np.load(p) for p in sys.argv[2:4]); report("real", marks(A["u"], A["d"], A["P"]), marks(B["u"], B["d"], B["P"])); sys.exit()
    Z = [np.load(f"{sys.argv[2]}/pix{i}.npz") for i in range(4)]
    wu, wd = Z[0]["u"], np.concatenate([z["d"] for z in Z]); WP = (np.abs(np.concatenate([z["img"][1] for z in Z], axis=-1)) ** 2).mean((0, 1))
    rng = np.random.default_rng(1)
    report("both made up, walls ignored (does the scorer work)", marks(*fake("west", rng, False)), marks(*fake("east", rng, False)))
    report("both made up, inner walls hide", marks(*fake("west", rng)), marks(*fake("east", rng)))
    real = marks(wu, wd, WP)
    report("real west + made-up east", real, marks(*fake("east", rng)))
    # chance: the same two mark lists with the east marks scattered at random
    n = []; 
    east = marks(*fake("east", rng))
    for k in range(200):
        e = [(s, float(rng.uniform(0.5, D - 0.5)), float(rng.uniform(0.4, 14.8))) for s, _, _ in east]
        p = pairs(real, e); n.append((len(p), len(T.match(p, PIECES, "mid"))))
    print("east marks at random, mean pairs %.1f, of them on a piece %.2f (200 draws)" % tuple(np.mean(n, 0)))
