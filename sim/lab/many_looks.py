"""Fuse several antenna positions ("looks") of one hard villa. Each look is one antenna row pair at one distance from the house.
1. outside filter on each look (frozen, outside_filter.py)   2. a dot stays if at least K looks have a dot within DY in depth and 2 x steps
3. what stays must lie on a line at least LEN m long (gaps up to 0.35 m, depth within 0.06 m)
   "seed" rule (like the two thresholds of Canny's edge finder): a line of at least LEN m seen by any look stays whole if at least a share SEED of it is confirmed by a second look
A wall keeps its depth from every position; an echo from the street or an upstairs edge moves.
BANDS=2 adds two more predicted depths to step 1: the foot of the house front (ground line), and the street fronts mirrored by the house front (depth |b| less the
wall delays), which stay at one depth from every position. The mirrored street is dropped only for antennas above the garden wall's top or in the street: an antenna
inside the garden below the top is shielded from the street. SEED=shield: the confirmation must include a shielded antenna. BANDS=r is the control: the same number of extra bands at random depths. BANDS=3 adds the echo that bounces once off a street front and once off the house front
(depth |b| - |yp| less the wall delays; from the street also over the garden wall's top edge, |b| - |garden wall|), found with list_paths.py in G43. BANDS=r3 is its control.
Usage: VILLA=G21 HARD=1 python many_looks.py <folder> <looks, e.g. pole:2.6,boom:2.0,boom:2.55>      one JSON line: {"K,LEN": [shown, luck, false, dots]}"""
import sys, json, os
import numpy as np, villas20_score as S, outside_filter as F
YP = dict(pole=-3.0, boom=-1.8, near=-1.2, low=-1.8); YP = dict(pole=S.V.BOUNDARY_Y - 1.0, boom=-S.V.DIST, near=-1.2, low=-S.V.DIST) if S.V.OUT else YP; PAIR = {1.5: 1.8, 2.0: 2.3, 2.55: 2.8, 2.6: 2.85, 3.0: 3.4}; DY, TOL, ZT = 0.08, 0.12, 2.7
X0, XB, YB = -1.0, S.O.XBIN, 0.02; NX, NY = 360, 800


def grid(d):
    g = np.zeros((NX, NY), bool); i, j = ((d[:, 0] - X0) / XB).astype(int), (d[:, 1] / YB).astype(int); ok = (i >= 0) & (i < NX) & (j >= 0) & (j < NY); g[i[ok], j[ok]] = True; return g


def grow(g, nx, ny):
    for ax, n in ((0, nx), (1, ny)):
        c = np.cumsum(np.pad(g, [(n + 1, n) if a == ax else (0, 0) for a in (0, 1)]).astype(int), ax); m = g.shape[ax]; t = lambda a, b: np.take(c, np.arange(a, b), ax); g = (t(2 * n + 1, 2 * n + 1 + m) - t(0, m)) > 0
    return g


def long_lines(g, length, gap=0.35, half=3, sure=None, share=0.0):
    """Cells of g that lie on a line along x: occupied share of the x steps, depth within half cells, runs with gaps up to `gap` at least `length` long."""
    if not length: return g
    b = grow(g, 0, half); c = None if sure is None else grow(g & sure, 0, half); out = np.zeros_like(b); m = int(round(gap / XB))
    for j in np.flatnonzero(b.any(0)):
        x = np.flatnonzero(b[:, j]); cut = np.flatnonzero(np.diff(x) > m + 1)
        for r in np.split(x, cut + 1):
            if (r[-1] - r[0] + 1) * XB >= length and len(r) >= 0.5 * (r[-1] - r[0] + 1) and (c is None or c[r, j].mean() >= share): out[r, j] = True
    return g & grow(out, 0, half)


def thin(d, mode, span=0.35, half=0.06, reach=1.0):
    """Two walls do not stand closer than span: where marks at one x step lie within span of each other, keep one depth. mode "support": the depth with most
    marks within reach along x; mode "deep": the deepest with at least half of that support (a wall shift that counts fake lines only pulls marks nearer)."""
    if not len(d): return d
    i = np.round((d[:, 0] - X0) / XB - 0.5).astype(int); y = d[:, 1]; keep = np.zeros(len(d), bool); o = np.argsort(d[:, 0]); dx, dy = d[o, 0], y[o]
    sup = np.array([np.sum(np.abs(dy[np.searchsorted(dx, a - reach):np.searchsorted(dx, a + reach)] - b) <= half) for a, b in d[:, :2]])
    for a in np.unique(i):
        k = np.flatnonzero(i == a); k = k[np.argsort(y[k])]
        while len(k):
            b = k[np.argmax(sup[k])]; g = k[np.abs(y[k] - y[b]) <= span]
            if mode == "deep": b = g[sup[g] >= 0.5 * sup[b]][-1]
            keep[g[np.abs(y[g] - y[b]) <= half]] = True; k = k[~np.isin(k, g)]
    return d[keep]


def shielded(d, yp): return d[(d[:, 2] < S.V.HARD_INFO["garden_wall_m"])] if yp > S.V.BOUNDARY_Y else d[:0]


def fuse(D, K, length, share=None, SH=None):
    G = [grow(grid(d), 2, int(round(DY / YB))) for d in D]; votes = np.sum(G, 0); allg = np.any([grid(d) for d in D], 0)
    keep = long_lines(allg & (votes >= K), length) if share is None else long_lines(allg, length, sure=(votes >= 2) if SH is None else (votes >= 2) & np.any([grow(grid(d), 2, int(round(DY / YB))) for d in SH], 0), share=share); i, j = np.nonzero(keep)
    d = np.c_[X0 + (i + 0.5) * XB, (j + 0.5) * YB, np.full(len(i), ZT), i * 0, i * 0]; return thin(d, os.environ["THIN"]) if os.environ.get("THIN") else d


def extra(z, yp, rng=None):
    V = S.V; C = V.EXT_T * (np.sqrt(V.HB_EPS) - 1); foot = [float(np.hypot(yp, z)) + yp - C]; mir = [] if yp > V.BOUNDARY_Y and z < S.V.HARD_INFO["garden_wall_m"] else [abs(b) - k * C for b in F.G.outside()[0] for k in (1, 2)]
    if os.environ.get("BANDS") in ("3", "r3") and (mir or yp < V.BOUNDARY_Y): mir = mir + [abs(b) - q - k * C for b in F.G.outside()[0] for q in ([abs(yp)] + ([abs(V.BOUNDARY_Y)] if yp < V.BOUNDARY_Y else [])) for k in (1, 2)]
    L = foot + [m for m in mir if m < 12.5]; return L if rng is None else list(rng.uniform(0.3, 12.5, len(L)))


def look(folder, spec):
    m, lo = spec.split(":"); lo = float(lo); D = np.fromfile(f"{folder}/spray_{os.environ['VILLA']}_h_{m}_cf0.3_rep.bin", np.float32).reshape(-1, 5); d = D[(D[:, 2] >= lo - 0.05) & (D[:, 2] <= PAIR[lo] + 0.05) & (D[:, 1] > 0.3)]
    zz = np.round(d[:, 2], 2); B = os.environ.get("BANDS", "1"); rng = np.random.default_rng(int(lo * 100)) if B[0] == "r" else None
    L = {z: np.r_[F.lines(float(z), YP[m]), extra(float(z), YP[m], rng) if B != "1" else []] for z in np.unique(zz)}; return d[[not np.any(np.abs(L[z] - y) <= TOL) for y, z in zip(d[:, 1], zz)]] if len(d) else d


if __name__ == "__main__":
    D = [look(sys.argv[1], s) for s in sys.argv[2].split(",")]; SH = [shielded(d, YP[s.split(":")[0]]) for d, s in zip(D, sys.argv[2].split(","))] if os.environ.get("SEED") == "shield" else None
    def split(d):
        """Share of marks that are false but within 0.35 m of a real wall at that x (wall drawn out of place), and false further away (invented)."""
        W = S.facing(ZT); ins = set(S.INSIDE.tolist()); n = near = far = 0; ob = S.O.scene_objects(0.0, 3.5)
        for x, y, z in d[:, :3]:
            a = int(np.clip((x + 1.0) / XB, 0, len(S.XC) - 1))
            if y <= 0.3 or a not in ins: continue
            n += 1; e = min([abs(y - q) for _, q, b in W if a in b and q > 0.3], default=9)
            if e <= S.TOL_GHOST or any(b[0] - .3 <= S.XC[a] <= b[1] + .3 and b[2] - .25 <= y <= b[3] + .25 and b[4] <= z + .3 and b[5] >= z - .3 for _, b in ob): continue
            near += e <= 0.35; far += e > 0.35
        return [round(near / max(n, 1), 3), round(far / max(n, 1), 3)]
    print(json.dumps(dict(status="simulated", villa=os.environ["VILLA"], looks=sys.argv[2], garden_wall_m=S.V.HARD_INFO["garden_wall_m"], split={f"{n},s{q}": split(fuse(D, 1, n, q, SH)) for n, q in ((0.5, 0.1), (1.0, 0.1), (1.5, 0.2), (2.0, 0.1))}, **{f"{K},{n}": F.stats(fuse(D, K, n), ZT) for K in range(1, len(D) + 1) for n in (0, 0.5, 1.0, 1.5, 2.0)},
                          **{f"{n},s{q}": F.stats(fuse(D, 1, n, q, SH), ZT) for n in (0.5, 1.0, 1.5, 2.0) for q in (0.1, 0.2, 0.3, 0.5)})))
