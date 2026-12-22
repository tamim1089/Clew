"""Fox: furniture from two neighbouring sides (west, front). Rule fixed in docs/debate/agents/fox/furniture.md before any front low scan.
  proof                      made-up scans from the scene geometry, and chance with 18 random marks per side
  focus <side> <k> <dir>     picture slice k (0..3) of the real v1_base low scan of west or front (one slot call each)
  pair <dir>                 the one run on the real pictures
Everything SIMULATED."""
import sys, os, numpy as np
from scipy.ndimage import maximum_filter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import things_score as T
Hs = T.house_from_villa("G502"); W, D = Hs["W"], Hs["D"]; PIECES = Hs["pieces"]
SIX = ["bed_down", "bookshelf", "dining_table", "chair_0", "chair_1", "oven"]
L = dict(west=D, front=W); DEEP = dict(west=W - 0.15, front=D - 0.15)

def marks(u, d, P, side):
    du, dd = u[1] - u[0], d[1] - d[0]; Pdb = 10 * np.log10(P + 1e-30); lift = Pdb - np.median(Pdb, axis=0, keepdims=True)
    top = (lift == maximum_filter(lift, size=(int(round(0.5 / du)) + 1, int(round(0.35 / dd)) + 1))) & (lift >= 15) & (d[None, :] >= 0.4)
    out = []
    for i, j in zip(*np.nonzero(top)):
        lit = Pdb[:, max(j - 1, 0):j + 2].max(1) >= Pdb[i, j] - 6; a = b = i
        while a > 0 and lit[a - 1]: a -= 1
        while b < len(u) - 1 and lit[b + 1]: b += 1
        if u[b] - u[a] <= 1.5 and 0.5 <= u[i] <= L[side] - 0.5: out.append((float(lift[i, j]), float(u[i]), float(d[j])))
    return sorted(out, reverse=True)[:18]

def cross(west, front):
    c = []
    for i, (sw, uw, dw) in enumerate(west):                    # uw = y along the west wall, dw = x
        for j, (sf, uf, df) in enumerate(front):               # uf = x along the front wall, df = y
            if 0.1 <= uf - dw <= 1.5 and 0.1 <= uw - df <= 1.5: c.append((sw + sf, i, j, dw, df, 2 * (uf - dw), 2 * (uw - df)))
    a, b, out = set(), set(), []
    for s, i, j, x, y, wx, wy in sorted(c, reverse=True):
        if i not in a and j not in b: a.add(i); b.add(j); out.append(dict(x=x, y=y, wx=wx, wy=wy))
    return out

def judge(c):
    used, hit = set(), []
    for q in c:
        near = sorted((np.hypot(q["x"] - p["box"][0], q["y"] - p["box"][2]), p["name"]) for p in PIECES if p["name"] not in used)
        if near[0][0] <= 0.4: used.add(near[0][1]); hit.append(near[0][1])
    return hit

def report(label, west, front):
    c = cross(west, front); h = judge(c)
    print(f"{label}: marks {len(west)}+{len(front)}, crossings {len(c)}, true {len(h)} ({sum(n in SIX for n in h)} of the six), false {len(c) - len(h)} | {', '.join(h)}")

def fake(side, rng, hide=True):
    u = np.arange(0, L[side] + 1e-9, 0.08); d = np.arange(0.3, DEEP[side], 0.05); P = rng.exponential(1.0, (len(u), len(d)))
    ax = "y" if side == "west" else "x"
    def put(a, b, depth):
        m = (a + b) / 2; hw = max((b - a) / 2, 0.05)
        sh = np.where(np.abs(u - m) <= hw, np.cos(np.clip((u - m) / hw, -1, 1) * 1.2) ** 2, 0)
        P[:] += 1000.0 * sh[:, None] * np.exp(-((d - depth) / 0.05) ** 2)[None, :]
    for p in PIECES:
        x0, x1, y0, y1 = p["box"][:4]; lo, hi, near = (y0, y1, x0) if side == "west" else (x0, x1, y0)
        if hide and any(w["axis"] == ax and w["at"] < near and min(hi, w["b"]) - max(lo, w["a"]) > 0.3 * (hi - lo) for w in Hs["walls"]): continue
        put(lo, hi, near)
    for w in Hs["walls"]:
        for e in (w["a"], w["b"]):
            x, y = (w["at"], e) if w["axis"] == "y" else (e, w["at"])
            along, depth = (y, x) if side == "west" else (x, y)
            if depth < DEEP[side]: put(along - 0.05, along + 0.05, depth)
    return u, d, P

def picture(d_):
    Z = [np.load(f"{d_}_{k}.npz") for k in range(4)]
    return Z[0]["u"], np.concatenate([z["d"] for z in Z]), np.concatenate([z["P"] for z in Z], axis=1)

if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "focus":
        side, k, out = sys.argv[2], int(sys.argv[3]), sys.argv[4]
        S = T.load(f"results/neon/raw_hollow_G502_{side}_low_v1_base.npz", 1)
        P_, dL, f0 = T.compress(T.remove_same_everywhere(S), S["f"])
        u = np.arange(0, L[side] + 1e-9, 0.08); d = np.array_split(np.arange(0.3, DEEP[side], 0.05), 4)[k]
        G = T.groups(S["tx"], S["rx"]); dd, zz = np.meshgrid(d, T.ZPIX, indexing="ij"); img = np.zeros((2, len(T.ZPIX), len(u), len(d)), np.complex64)
        for i, ui in enumerate(u):
            for g in (0, 1):
                v = T.focus_column([P_], dL, f0, S["tx"], S["rx"], S["a"], ui, dd.ravel(), zz.ravel(), G[g])[0]
                img[g, :, i] = v.reshape(len(d), len(T.ZPIX)).T
        np.savez(f"{out}/{side}_{k}.npz", u=u, d=d, P=(np.abs(img) ** 2).mean((0, 1)))
    elif mode == "pair":
        d_ = sys.argv[2]; report("REAL west + front", marks(*picture(f"{d_}/west"), "west"), marks(*picture(f"{d_}/front"), "front"))
    else:
        rng = np.random.default_rng(1)
        report("made up, walls ignored", marks(*fake("west", rng, False), "west"), marks(*fake("front", rng, False), "front"))
        report("made up, inner walls hide", marks(*fake("west", rng), "west"), marks(*fake("front", rng), "front"))
        n = []
        for _ in range(2000):
            r = {s: [(rng.random(), rng.uniform(0.5, L[s] - 0.5), rng.uniform(0.4, DEEP[s])) for _ in range(18)] for s in L}
            c = cross(r["west"], r["front"]); h = judge(c); n.append((len(c), len(h), sum(x in SIX for x in h)))
        print("chance, 18 random marks per side (2000 draws): crossings %.1f, on a piece %.2f, on one of the six %.2f" % tuple(np.mean(n, 0)))
