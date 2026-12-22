"""What is left of the doorway and furniture signal after the edge correction of 08:13 (sim/edge_fix.py)? The same true places in two sets of the same villas: old edges and corrected edges. Simulated, uses the true plan, no rule.
Usage: VILLAS="G501" HARD=1 PYTHONPATH=sim:sim/lab python doors5_edges.py maps <old soft folder> <new soft folder>       soft maps: strongest mark at the place, share of the length with a mark
       PYTHONPATH=sim:sim/lab python doors5_edges.py stacks <old stacks> <new stacks>                                    unfiltered pictures (doors5_vol.py), villas present in both"""
import sys, os, glob, json
import numpy as np, doors5_ceiling as C
KIND = lambda n: n.rstrip("0123456789").rstrip("_")


def table(rows, head):
    """rows (group, villa thing, old, new): one line per group, the middle over things, and how many got weaker by 3 dB or more."""
    print(head)
    for g in sorted({r[0] for r in rows}):
        q = [r for r in rows if r[0] == g]; o, n = np.array([r[2] for r in q], float), np.array([r[3] for r in q], float); print(f"  {g:22s} {len({r[1] for r in q}):3d} things {len(q):3d} views | old {np.nanmedian(o):6.1f}  new {np.nanmedian(n):6.1f}  change {np.nanmedian(n - o):+6.1f} (10 to 90 %: {np.nanpercentile(n - o, 10):+.1f} to {np.nanpercentile(n - o, 90):+.1f})  weaker by 3 or more: {np.mean(n - o < -3):.2f}  over chance old {np.mean(o > 0):.2f} new {np.mean(n > 0):.2f}")


if sys.argv[1] == "stacks":
    A = {os.path.basename(p)[:-4]: p for p in glob.glob(sys.argv[2] + "/G*.npz")}; B = {os.path.basename(p)[:-4]: p for p in glob.glob(sys.argv[3] + "/G*.npz")}; vs = sorted(set(A) & set(B)); print(len(vs), "villas in both:", *vs); O, N = ([C.Villa(d[v]) for v in vs] for d in (A, B)); (Ro, No), (Rn, Nn) = C.doorways(O), C.doorways(N); s = lambda g: float(np.mean(g[C.LOW])); co, cn = (np.percentile([s(g) for g in q], 97.5) for q in (No, Nn))
    key = lambda r: (r["v"], r["side"], round(r["d"], 2), r["key"]); new = {key(r): r for r in Rn}; print(f"chance point of the doorway dip: old {co:.1f}, new {cn:.1f} dB"); table([("open" if not r["shut"] else "shut", r["key"], s(r["g"]) - co, s(new[key(r)]["g"]) - cn) for r in Ro if key(r) in new], "doorways: dip of the wall echo inside the doorway, dB over its chance point")
    Po, Pn = C.pieces(O), C.pieces(N); k = lambda r: (r["v"], r["name"], r["side"]); new = {k(r): r for r in Pn}; table([(KIND(r["name"]), (r["v"], r["name"]), r["ex"], new[k(r)]["ex"]) for r in Po if k(r) in new], "pieces: echo at the front face, dB over its chance point (0 = 97.5 % of empty places)")
else:
    import villa as V, doors5_vol as V5
    v = os.environ["VILLA"]; T = V5.truth(); W, D = 15.0, T["D"]; X = C.Villa.__new__(C.Villa); X.v, X.T, X.D = v, T, D; rows = []; door = []
    for m in ("west", "east", "back", "front", "westfoot", "eastfoot", "backfoot", "frontfoot", "westlow", "eastlow", "backlow", "frontlow"):
        p = [f"{q}/spray_{v}_h_{m}_cf0.3_rep.bin" for q in sys.argv[2:4]]
        if not all(map(os.path.exists, p)): continue
        side = m.replace("foot", "").replace("low", ""); M = [np.fromfile(q, np.float32).reshape(-1, 5) for q in p]; hs = np.unique(M[0][:, 2].round(2)); print(m, "marks old", len(M[0]), "new", len(M[1]))
        if side == "front": continue
        far = X.size(side)[0]
        def lev(d, a, b, n, z):
            u = np.array([(a + b) / 2]); late = float(np.ravel(X.late(side, n, u))[0]); q = d[(d[:, 0] > a) & (d[:, 0] < b) & (np.abs(d[:, 1] - n - late) < .12) & np.isin(d[:, 2].round(2), z)]; return len(np.unique(np.c_[(q[:, 0] / .05).astype(int), q[:, 2].round(2)], axis=0)) / max((b - a) / .05 * len(z), 1), (60 * (np.percentile(q[:, 3], 90) - 1) if len(q) else np.nan)
        for t in T["things"] + T["people"]:
            if "door" in t["name"] or t["box"][4] > 1 or t["box"][2] < 0 or t["box"][0] < 0 or t["box"][1] > W: continue
            a, b, n, f = X.own(side, t["box"]); z = [h for h in hs if t["box"][4] - .05 < h < t["box"][5] + .05]
            if z and n < 12: rows.append((KIND(t["name"]) if not t["name"].startswith("P") else "person", t["name"], m, *lev(M[0], a, b, n, z), *lev(M[1], a, b, n, z)))
        zl = [h for h in hs if h < 2.05]
        for d, a, b, ds in X.walls(side):
            for p_, q_, sh in ds:
                if not zl or d > 12: continue
                f = []
                for d_ in M: i = lev(d_, p_ + .1, q_ - .1, d, zl)[0]; o = [lev(d_, x, y, d, zl)[0] for x, y in ((max(a, p_ - .8), p_ - .1), (q_ + .1, min(b, q_ + .8))) if y - x > .3 and not any(x < g and y > e for e, g, _ in ds)]; f.append((np.mean(o) if o else np.nan, i))
                door.append(("shut" if sh else "open", m, round(d, 2), round(p_, 1), *f[0], *f[1]))
    print("doorways: share of the length with a mark, wall beside and inside, old then new"); [print("  ", *[round(float(q), 2) if not isinstance(q, str) else q for q in r]) for r in sorted(door)]
    print("pieces: share of the front face with a mark and level of the strongest marks (dB), old then new"); [print("  ", *[round(float(q), 2) if not isinstance(q, str) else q for q in r]) for r in sorted(rows)]
