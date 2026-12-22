"""Name the source of every false dot. Each source predicts the depth where its copy would appear; a source counts only if it
explains more false dots than dots thrown at random over the same depths would (the "by luck" share).
Also gives the chance level of the wall score: the same score with the true inner walls moved by 0.35 to 1.5 m.
Usage: VILLA=G7 HARD=1 WALK_Y=-3 python ghost_who.py <dots.bin> <zlo> <zhi>     prints one JSON line"""
import sys, json, os
import numpy as np, villas20_score as S
V, O, XC = S.V, S.O, S.XC; TOL = 0.12


def line(L_geo, z, yp):
    """Depth where the imager draws an echo of geometric depth L_geo that did not cross our walls: it takes off one facade delay,
    and one garden wall delay when the antenna is below the wall's top and in front of it."""
    C = V.EXT_T * (np.sqrt(V.HB_EPS) - 1); return L_geo - C - (C if z < V.BOUNDARY_H and yp < V.BOUNDARY_Y else 0.0)


def street_lines(z, yp, behind, kmax=2):
    """Each flat thing across the street at y_b: seen over the shoulder (k 0) and mirrored once or twice by the garden wall in front (k 1, 2)."""
    g = abs(V.BOUNDARY_Y - yp) if yp < V.BOUNDARY_Y else 0.0
    return [line(abs(b - yp) + k * g + yp, z, yp) for b in behind for k in range(kmax + 1 if g else 1)]


def edge_lines(z, yp, zs):
    """Horizontal edges on the house front at heights zs (upstairs window sills and heads, slab edge, parapet)."""
    return [line(float(np.hypot(yp, e - z)) + yp, z, yp) for e in zs]


def outside():
    """What a person can measure from outside: street fronts (turn round and walk back), window edge heights (a photo)."""
    fac = next(w for w in V.WALLS if w["name"] == "facade"); zs = {3.5, 7.0} | {round(q, 2) for w in fac.get("windows", []) for q in w[2:4] if q > 3.2}
    return sorted({round(w["at"], 3) for w in V.BEHIND if not V.OUT or w["axis"] == "x" and w["at"] < 0}), sorted(zs)


def sources(zt, yp, W):
    i = V.HARD_INFO or {}; C = V.EXT_T * (np.sqrt(V.HB_EPS) - 1); G = abs(V.BOUNDARY_Y); ys = [0.0] + [y for _, y, _ in W]; bins = {y: b for _, y, b in W}; bins[0.0] = set(range(len(XC)))
    corner = lambda y, h: y + np.hypot(y - yp, h) - (y - yp); s = {}; beh, zs = outside()
    s["wall then floor"] = [(corner(y, zt), bins[y]) for y in ys]
    s["upstairs window and slab edges"] = [(y, None) for y in edge_lines(zt, yp, zs)]
    s["street, seen directly"] = [(y, None) for y in street_lines(zt, yp, beh, 0)]
    s["street, mirrored by the garden wall"] = [(y, None) for y in street_lines(zt, yp, beh) if not any(abs(y - q) < 1e-6 for q in street_lines(zt, yp, beh, 0))]
    s["facade and garden wall, round trips"] = [(y + k * G - c, bins[y]) for y in ys for k in (1, 2, 3) for c in (0, C)]
    s["between inner walls"] = [(2 * b - a, bins[b]) for b in ys for a in ys if b > a and b > 0]
    ob = O.scene_objects(0.0, 3.5) + O.scene_objects(3.5, 7.0)
    s["duct, heater or furniture at another height"] = [(b[2], set(np.flatnonzero((XC > b[0] - 0.3) & (XC < b[1] + 0.3)).tolist())) for n, b in ob if b[2] > 0.3]
    return s


def run(D, zlo, zhi):
    zt = round((zlo + zhi) / 2, 2); yp = float(V.WALK_Y); d = D[(D[:, 2] >= zlo - 0.05) & (D[:, 2] <= zhi + 0.05)]; ix = np.clip(((d[:, 0] + 1.0) / O.XBIN).astype(int), 0, len(XC) - 1); W = S.facing(zt); ins = set(S.INSIDE.tolist())
    at = {}
    for a, y in zip(ix, d[:, 1]): at.setdefault(int(a), []).append(float(y))
    ymax = max(y for _, y, _ in W); inner = [(y, b) for _, y, b in W if y > 0.3]
    cov = lambda sh: float(np.mean([min((abs(q - (y + sh)) for q in at.get(a, [])), default=9) <= S.TOL for y, b in inner for a in sorted(b)]))
    luck = [cov(s) for s in np.r_[np.arange(-1.5, -0.34, 0.05), np.arange(0.35, 1.51, 0.05)]]
    r = dict(status="simulated", villa=os.environ["VILLA"], z=zt, walk_y=yp, shown=round(cov(0), 3), shown_by_luck=round(float(np.mean(luck)), 3), shown_by_luck_max=round(max(luck), 3))
    objs = O.scene_objects(0.0, 3.5); gh = []
    for a, y, z in zip(ix, d[:, 1], d[:, 2]):
        if y <= 0.3 or int(a) not in ins: continue
        if any(int(a) in b and abs(y - yw) <= S.TOL_GHOST for _, yw, b in W): continue
        if any(b[0] - 0.3 <= XC[a] <= b[1] + 0.3 and b[2] - 0.25 <= y <= b[3] + 0.25 and b[4] <= z + 0.3 and b[5] >= z - 0.3 for _, b in objs): continue
        gh.append((int(a), float(y), float(z)))
    r["false_dots"] = len(gh); r["beyond_back_wall"] = round(float(np.mean([y > ymax + 0.15 for _, y, *_ in gh])), 3) if gh else None; SR = {round(float(q), 2): sources(float(q), yp, W) for q in {g[2] for g in gh} | {zt}}; rng = np.random.default_rng(0)
    rd = [(a, rng.uniform(0.3, 12.5), z) for a, _, z in gh] * max(1, 4000 // max(len(gh), 1)); ex = lambda L, K: float(np.mean([any((b is None or a in b) and abs(y - p) <= TOL for k in K for p, b in SR[round(z, 2)][k]) for a, y, z in L])) if L else 0.0
    KS = list(SR[zt]); r["who"] = {k: [round(ex(gh, [k]), 3), round(ex(rd, [k]), 3)] for k in KS}; r["named"] = [round(ex(gh, KS), 3), round(ex(rd, KS), 3)]; OUT_ = KS[1:4]; r["named_from_outside"] = [round(ex(gh, OUT_), 3), round(ex(rd, OUT_), 3)]
    h, e = np.histogram([y for _, y, *_ in gh], np.arange(0, 13, 1.0)); r["depth"] = [int(q) for q in h]; return r


if __name__ == "__main__":
    print(json.dumps(run(np.fromfile(sys.argv[1], np.float32).reshape(-1, 5), float(sys.argv[2]), float(sys.argv[3]))))
