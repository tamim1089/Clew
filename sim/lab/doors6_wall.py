"""Doorways from the solved echo along each wall (doors6_solve.py), on raw side scans of one villa. Simulated.
Score of a stretch, per side: echo beside over echo inside, low rows (up to 1.8 m), minus the same for the top row (2.7 m and up), where the wall goes on over every door. Sides are averaged. No learned weights, no known door places; widths 0.9 to 1.6 m are tried.
Lines: true, or WALLS=<folder>. Usage: VILLA=G501 python doors6_wall.py <scan folder> <out.json>"""
import os, sys, json
import numpy as np, oneside as O, villa as V, doors5_vol as T, doors6_solve as S
W = 15.; DELAY = .087; WID = (.9, 1.1, 1.3, 1.5); SIDES = ("west", "east", "back", "front"); DZ = {}; SEE = {}; JOINT = os.environ.get("JOINT") == "1"   # 1 = one solution for all low rows and one for the top rows, false lines in their own layers


def scans(folder, v, side):
    """{height: (H, tx x, rx x, f, dist)}"""
    out = {}; rng = np.random.default_rng(int(v[1:]))
    for k in ("foot", "low", ""):
        p = f"{folder}/walk_A_bnd_h_{side}{k}_v{v}.npz"
        if not os.path.exists(p): continue
        z = np.load(p); H, tx, rx, f = z["H"], z["tx"].astype(float), z["rx"].astype(float), z["freqs"]; mz = ((tx[:, 2] + rx[:, 2]) / 2).round(3)
        for h in np.unique(mz):
            m = mz == h; Hn = O.add_noise(H[m], f, O.t_eq(tx, m), rng)[0] if os.environ.get("NOISE", "1") == "1" else H[m]; out[float(h)] = (Hn, tx[m, 0], rx[m, 0], f, -float(tx[m][0, 1])); DZ[side, float(h)] = np.abs(tx[m, 2] - rx[m, 2])
    return out


def solved(sc, d, a, b, front):
    """(u, {height: level dB}, extra depth used). The line may be off by a few cm: the depth that explains most is taken, one for all heights."""
    u = np.arange(a + S.CELL / 2, b, S.CELL); late = DELAY * sum(((u > p) & (u < q)).astype(float) for w, p, q in front if w < d - .1) + np.zeros(len(u)); best = None
    for off in (-.12, -.08, -.04, 0., .04, .08, .12):
        G = {h: S.solve(H, tx, rx, f, d + off + dist, u, late, V.HB_EPS, V.EXT_T) for h, (H, tx, rx, f, dist) in sc.items()}; e = np.mean([q[1] for q in G.values()])
        if best is None or e > best[0]: best = (e, off, G)
    return u, {h: np.abs(q[0]) ** 2 for h, q in best[2].items()}, best[1], best[0]


def solved_joint(sc, side, d, a, b, front, lo, hi):
    """As solved(), but the rows of each group share one g. The front face is 0.05 m before the line's middle; no depth search."""
    u = np.arange(a + S.CELL / 2, b, S.CELL); late = DELAY * sum(((u > p) & (u < q)).astype(float) for w, p, q in front if w < d - .1) + np.zeros(len(u)); P = {}
    for g in (lo, hi):
        if not g: continue
        dd = d - .05 + sc[g[0]][4]; mid = lambda h, o: np.median(np.abs(S.solve(*sc[h][:4], dd + o, u, late, V.HB_EPS, V.EXT_T)[0]) ** 2); see = [10 * np.log10(mid(h, 0.) / np.percentile([mid(h, o) for o in (-.45, -.35, -.25, .25, .35, .45)], 25)) for h in g]; w = np.clip((np.array(see) - 2) / 4, 0, 1); SEE[side, round(d, 2), round(a, 1), "low" if g is lo else "top"] = np.round(see, 1).tolist()
        if w.sum() < .5: continue                                      # this group does not show the wall
        q = np.abs(S.joint([sc[h][:4] + (DZ[side, h],) for h in g], dd, u, late, V.HB_EPS, V.EXT_T, layers=S.LAYERS, weights=w)) ** 2
        for h in g: P[h] = q
    return u, P, -.05, np.nan


def drop(P, u, m, w):
    i = np.abs(u - m) < w / 2 - .1; o = (np.abs(u - m) > w / 2 + .1) & (np.abs(u - m) < w / 2 + .9)
    return 10 * np.log10(np.median(P[o]) / (P[i].mean() + 1e-30)) if o.sum() >= 4 and i.sum() >= 4 else np.nan


if __name__ == "__main__":
    v = os.environ["VILLA"]; t = T.truth(); D = t["D"]; WF = os.environ.get("WALLS"); L = [(ax, r[0], r[1], r[2]) for ax, R in json.load(open(f"{WF}/{v}.json"))["walls"].items() for r in R] if WF else [(w["axis"], w["at"], w["a"], w["b"]) for w in t["walls"]]; own = lambda s, at: dict(west=at, east=W - at, back=D - at, front=at)[s]; SC = {s: scans(sys.argv[1], v, s) for s in SIDES}; print(v, "found lines" if WF else "TRUE lines", {s: sorted(q) for s, q in SC.items()}, flush=True); C = []; keep = []; blind = []
    for ax, at, a, b in L:
        if b - a < 1.5: continue
        sees = {}
        for s in (("west", "east") if ax == "y" else ("back", "front")):
            d = own(s, at); lo, hi = [h for h in SC[s] if h <= 1.85], [h for h in SC[s] if h >= 2.6]
            if d > 12.2 or not lo: continue
            fr = [(own(s, q), p, r) for x, q, p, r in L if x == ax]; u, P, off, ex = solved_joint(SC[s], s, d, a, b, fr, lo, hi) if JOINT else solved(SC[s], d, a, b, fr); lo, hi = [h for h in lo if h in P], [h for h in hi if h in P]; keep.append(dict(axis=ax, at=at, a=a, b=b, side=s, off=off, explained=ex, dB={h: (10 * np.log10(q + 1e-30)).round(1).tolist() for h, q in P.items()}))
            if lo: sees[s] = (u, P, lo, hi, off, ex)
        ds = [((q["a"] + q["b"]) / 2, q["b"] - q["a"], q["shut"]) for q in t["doors"] if q["axis"] == ax and abs(q["at"] - at) < .35 and a - .3 < (q["a"] + q["b"]) / 2 < b + .3]
        if not sees: blind += ["shut" if q[2] else "open" for q in ds]; continue
        for w in WID:
            for m in np.arange(a + w / 2 + .05, b - w / 2, .1):
                g = [(np.nanmean([drop(P[h], u, m, w) for h in lo]), np.nanmean([drop(P[h], u, m, w) for h in hi]) if hi else np.nan) for u, P, lo, hi, _, _ in sees.values()]; low = np.nanmean([x[0] for x in g]); rat = np.nanmean([x[0] - np.nan_to_num(x[1]) for x in g]); near = min(ds, key=lambda q: abs(q[0] - m), default=None); C.append((ax, at, m, w, low, rat, -1 if near is None or abs(near[0] - m) > (near[1] + w) / 2 else (1 + near[2] if abs(near[0] - m) < .16 and abs(near[1] - w) < .25 else 0)))
    print("how well each row shows the wall, dB:", {" ".join(map(str, k)): q for k, q in SEE.items()}); print("doorways on walls no low row shows (cannot tell):", blind)
    if not C: sys.exit("no wall shown")
    X = np.array([c[4:] for c in C], float); print("lines solved", len(keep), "explained share", np.round([k["explained"] for k in keep], 2).tolist(), "depth offsets", [k["off"] for k in keep])
    for j, n in enumerate(("low rows alone", "low over top row")):
        ok = np.isfinite(X[:, j]); no = X[ok & (X[:, 2] == -1), j]; auc = lambda q: np.mean([np.mean(no < x) + .5 * np.mean(no == x) for x in q]) if len(q) and len(no) else np.nan; print(n, "| solid middle", round(float(np.median(no)), 1), "97.5 % point", round(float(np.percentile(no, 97.5)), 1), "|", {k: (round(float(np.median(X[ok & (X[:, 2] == c), j])), 1), "tells from solid", round(float(auc(X[ok & (X[:, 2] == c), j])), 2)) for k, c in (("open", 1), ("shut", 2)) if (ok & (X[:, 2] == c)).any()})
        marks = []; used = set(); hits = []
        for i in np.argsort(-np.where(ok, X[:, j], -99)):
            ax, at, m, w = C[i][:4]
            if X[i, j] < 3 or not ok[i]: break
            if any(q[0] == ax and abs(q[1] - at) < .3 and abs(q[2] - m) < (q[3] + w) / 2 for q in marks): continue
            marks.append((ax, at, m, w)); k = next((k for k, q in enumerate(t["doors"]) if k not in used and q["axis"] == ax and abs(q["at"] - at) < .35 and abs((q["a"] + q["b"]) / 2 - m) < .5), None); used.add(k); hits.append("." if k is None else "s" if t["doors"][k]["shut"] else "O")
        print("   marks, strongest first (O open, s shut, . wrong):", "".join(hits), "| real:", sum(not q["shut"] for q in t["doors"]), "open", sum(q["shut"] for q in t["doors"]), "shut", flush=True)
    json.dump(dict(villa=v, blind=blind, cands=[[c[0]] + [float(q) for q in c[1:]] for c in C], lines=keep, doors=t["doors"]), open(sys.argv[2], "w"), default=float)
