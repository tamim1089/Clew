"""Ceiling for doorways and furniture on the unfiltered picture stacks (doors5_vol.py): is there a dip (doorway) or an echo (piece) at the true place, seen from a side, at a height? Uses the true plan on purpose; no rule. Simulated.
Chance level: the same number measured at places of the same villa side where there is nothing (solid wall for a doorway, free floor at the same depth for a piece). "There" means above the 97.5 % point of those.
Usage: python doors5_ceiling.py <stack folder> [<page folder of a rule>]"""
import sys, os, glob, json
import numpy as np
SIDES = ("west", "east", "back"); W = 15.0; DU, DY = .05, .04; DELAY = .087; LOW = slice(0, 7); LEAF = 2.1


class Villa:
    def __init__(s, p):
        z = np.load(p); s.v = os.path.basename(p)[:-4]; s.T = json.loads(str(z["truth"])); s.D = s.T["D"]; s.z = z["z"]; s.I = {k: z[k].astype(np.float32) / 2 - 200 for k in SIDES}
        s.T["people"] = s.T["people"]

    def size(s, side): return (W, s.D) if side == "back" else (s.D, W)

    def own(s, side, box):
        """House box -> (from, to along; near, far depth) in the side's frame."""
        x0, x1, y0, y1 = box[:4]; return dict(west=(y0, y1, x0, x1), east=(y0, y1, W - x1, W - x0), back=(x0, x1, s.D - y1, s.D - y0))[side]

    def walls(s, side, inner=True):
        """Inner walls this side faces: (depth, from, to, doorways)."""
        out = []
        for w in s.T["walls"]:
            if (w["axis"] == "x") != (side == "back"): continue
            d = dict(west=w["at"], east=W - w["at"], back=s.D - w["at"])[side]; out.append((d, w["a"], w["b"], [(t["a"], t["b"], t["shut"]) for t in s.T["doors"] if t["axis"] == w["axis"] and abs(t["at"] - w["at"]) < .01 and w["a"] - .01 <= t["a"] and t["b"] <= w["b"] + .01]))
        return sorted(out)

    def late(s, side, d, u):
        """Extra depth at (u) from the inner walls in front of depth d."""
        return DELAY * sum(((u > a) & (u < b)).astype(float) for q, a, b, _ in s.walls(side) if q < d - .1) if True else 0

    def line(s, side, d, u, ap=1, tol=.10):
        """(heights, u) strongest level within tol of depth d along u."""
        I = s.I[side][ap]; i = np.clip((u / DU).astype(int), 0, I.shape[1] - 1); q = d + (s.late(side, d, u) if True else 0) + np.zeros(len(u)); k = np.round(q / DY - .5).astype(int); r = int(round(tol / DY)); n = I.shape[2]
        return np.max([I[:, i, np.clip(k + e, 0, n - 1)] for e in range(-r, r + 1)], 0)


def dip(L, u, a, b, bad):
    """Per height: wall beside minus inside, dB; the weaker of the two sides beside is not trusted alone, so the mean of what exists."""
    i = (u > a + .12) & (u < b - .12); l = (u > a - .9) & (u < a - .12) & ~bad; r = (u > b + .12) & (u < b + .9) & ~bad; m = [np.median(L[:, q], 1) for q in (l, r) if q.sum() >= 5]
    return np.mean(m, 0) - np.median(L[:, i], 1) if m and i.sum() >= 4 else None


def doorways(VS):
    rows, null = [], []
    for V in VS:
        for side in SIDES:
            far = V.size(side)[0]; u = np.arange(DU / 2, far, DU)
            for d, a, b, ds in V.walls(side):
                if d > 12.2: continue
                L = V.line(side, d, u); B = np.median([V.line(side, d + e, u, tol=.06) for e in (-.5, -.4, .4, .5)], 0); bad = (u < a + .05) | (u > b - .05) | np.any([(u > p - .1) & (u < q + .1) for p, q, _ in ds] or [np.zeros(len(u), bool)], 0); solid = ~bad
                see = np.median((L - B)[LOW][:, solid]) if solid.sum() > 8 else np.nan
                for p, q, sh in ds:
                    g = dip(L, u, p, q, bad)
                    if g is not None: rows.append(dict(v=V.v, side=side, d=d, key=(V.v, "back" if side == "back" else "y", round(p, 2), round(d if side != "east" else W - d, 2)), shut=sh, g=g, see=see))
                for p in np.arange(a + .1, b - 1.3, .2):
                    if bad[(u > p) & (u < p + 1.2)].any(): continue
                    g = dip(L, u, p, p + 1.2, bad)
                    if g is not None: null.append(g)
    return rows, np.array(null)


def pieces(VS):
    rows = []
    for V in VS:
        th = [t for t in V.T["things"] if "door" not in t["name"] and t["box"][4] < 1.0 and t["box"][5] < 3.0 and t["box"][2] > 0]; ppl = [dict(name=p["name"], box=p["box"], cls="person") for p in V.T["people"]]
        for side in SIDES:
            far, deep = V.size(side); u = np.arange(DU / 2, far, DU); st = V.T["stairs"]; every = [V.own(side, t["box"]) for t in th + ppl] + [V.own(side, (st["x"][0], st["x"][1], .4, 4.8))]
            for t in th:
                a, b, n, f = V.own(side, t["box"]); hs = (V.z > t["box"][4] - .05) & (V.z < t["box"][5] + .05)
                if not hs.any() or n > 12: hs = np.abs(V.z - t["box"][5]) == np.abs(V.z - t["box"][5]).min()
                lev = lambda c, d: np.median(V.line(side, d, u)[hs][:, (u > c) & (u < c + b - a)], 1).mean()
                if n > 12.2: continue
                L0 = lev(a, n); E = []
                for d in (n - .6, n - .3, n, n + .3, n + .6):
                    Ld = V.line(side, d, u)[hs]
                    for c in np.arange(.3, far - .3 - (b - a), .2):
                        if any(p < c + b - a + .3 and q > c - .3 and d > x - .3 and d < y + .3 for p, q, x, y in every) or any(abs(w - d) < .3 and p < c + b - a and q > c for w, p, q, _ in V.walls(side)): continue
                        E.append(np.median(Ld[:, (u > c) & (u < c + b - a)], 1).mean())
                hid = any(o is not t and (lambda q: q[3] < n and min(q[1], b) - max(q[0], a) > .5 * (b - a) and o["box"][5] > .4)(V.own(side, o["box"])) for o in th + ppl); wl = sum(w < n and p < (a + b) / 2 < q for w, p, q, _ in V.walls(side))
                rows.append(dict(v=V.v, name=t["name"], cls=t["cls"], side=side, d=n, ex=L0 - (np.percentile(E, 97.5) if len(E) > 15 else np.nan), hid=hid, walls=wl))
    return rows


if __name__ == "__main__":
    VS = [Villa(p) for p in sorted(glob.glob(sys.argv[1] + "/G*.npz"))]; print(len(VS), "villas"); R, N = doorways(VS); z = VS[0].z
    print("wall echo over its surroundings, middle dB:", {s: round(float(np.nanmedian([r["see"] for r in R if r["side"] == s])), 1) for s in SIDES})
    for name, k in (("open", False), ("shut", True)):
        G = np.array([r["g"] for r in R if r["shut"] == k]); print(name, "views", len(G), "dip per height, middle dB", dict(zip(z.tolist(), np.median(G, 0).round(1).tolist())))
    print("solid wall windows", len(N), "95 % point per height", dict(zip(z.tolist(), np.percentile(N, 95, 0).round(1).tolist())))
    sc = lambda g: float(np.mean(g[LOW])); t0 = np.percentile([sc(g) for g in N], 97.5); res = {}
    for r in R: k = r["key"]; q = res.setdefault(k, dict(shut=r["shut"], ok=False, n=0, see=-99)); q["ok"] |= sc(r["g"]) > t0; q["n"] += 1; q["see"] = max(q["see"], r["see"])
    print("97.5 % point of the mean dip over the 7 heights to 2.0 m:", round(t0, 2))
    for name, k in (("open", False), ("shut", True)): q = [x for x in res.values() if x["shut"] == k]; print(f"{name}: {len(q)} doorways with a view, dip there {sum(x['ok'] for x in q)} = {np.mean([x['ok'] for x in q]):.2f}; wall itself under 3 dB over its surroundings {sum(x['see'] < 3 for x in q)}")
    print("doorways in all:", sum(len(V.T["doors"]) for V in VS), "x walls", sum(t["axis"] == "x" for V in VS for t in V.T["doors"]))
    P = pieces(VS); by = {}
    for r in P: q = by.setdefault((r["v"], r["name"]), []); q.append(r)
    print("PIECES: name, count, echo there from any side, from a side where nothing stands in front, all three sides hidden")
    for n in sorted({k[1] for k in by}):
        q = [x for k, x in by.items() if k[1] == n]; ok = [any(r["ex"] > 0 for r in x) for x in q]; hd = [all(r["hid"] for r in x) for x in q]; print(f"  {n:14s} {len(q):3d}  there {np.mean(ok):.2f}  sides {np.mean([[max([r['ex'] for r in x if r['side'] == s and r['ex'] == r['ex']] + [-99]) > 0 for s in SIDES] for x in q], 0).round(2)}  best excess dB {np.nanmedian([np.nanmax([r['ex'] for r in x] + [-99]) for x in q]):.1f}  hidden {np.mean(hd):.2f}")
    ok = [any(r["ex"] > 0 for r in x) for x in by.values()]; print("all pieces", len(ok), "echo there", round(np.mean(ok), 3))
