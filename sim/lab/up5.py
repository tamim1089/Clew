"""Version 5 of the upper floor walls (simulated), being built. As up4.py, with
 1 the scans at 3.85/4.15 m of west, east and back next to those at 5.5 to 6.3 m
 2 the street scan for walls that face the street; its outside echoes are what at least two other sides hear at the same depth and height
 3 a line that only one side hears, while the other side is near enough to hear it and does not, needs evidence SOLO
 4 two lines closer than JOIN m over most of their length are one wall: the stronger stays
Usage: VILLA=G41 HARD=1 python up5.py cache <strict> <soft> <cache folder>
       VILLA=G41 HARD=1 python up5.py try <cache folder> "tx,ty,solo,join,rows,street" ...      rows: up or all, street: 0 or 1; background from the other villas"""
import sys, os, json, numpy as np, up4 as U, up4_things as UT
L, P, A, H3 = U.L, U.P, U.A, U.H3; S3 = ("west", "east", "back"); S4 = S3 + ("front",); v = os.environ["VILLA"]


def cache(strict, soft, out):
    p = f"{out}/{v}.npz"; Z = dict(np.load(p)) if os.path.exists(p) else {}; U.setup(); L.H = H3
    if "new|plan|x" not in Z:
        D0 = H3.plan(strict, strict, 1)
        for k, d in D0.items(): Z[f"new|plan|{k}"] = d
    D0 = {k: Z[f"new|plan|{k}"] for k in ("street", "x", "y")}
    for s in S4:
        if not any(k.startswith(f"new|{s}|") for k in Z) and os.path.exists(f"{soft}/spray_{v}_h_{s}up_cf0.3_rep.bin"):
            for a, g in (L.hits(soft, s, 1, D0) or {}).items(): Z[f"new|{s}|{a}"] = np.packbits(g); Z[f"new|{s}|{a}|n"] = np.array(g.shape)
        if not os.path.exists(f"{out}/share/{v}_{s}.npz") and os.path.exists(f"{soft}/spray_{v}_h_{s}up_cf0.3_rep.bin"):
            G = L.hits(soft, s, 1)
            if G: np.savez(f"{out}/share/{v}_{s}.npz", **{f"{k:.2f}": g.mean(0) for k, g in G.items()})
        if s != "front" and not any(k.startswith(f"foot|{s}|") for k in Z):
            g0, g1 = UT.grids(soft, s, D0), UT.grids(soft, s, None)
            for a, g in (g0 or {}).items(): Z[f"foot|{s}|{a}"] = np.packbits(g); Z[f"foot|{s}|{a}|n"] = np.array(g.shape)
            if g1: os.makedirs(f"{out}/share_foot", exist_ok=True); np.savez(f"{out}/share_foot/{v}_{s}.npz", **{a: g.mean(0) for a, g in g1.items()})
    np.savez(p, **Z); print(v, "up", [s for s in S4 if any(k.startswith(f"new|{s}|") for k in Z)], "foot", [s for s in S3 if any(k.startswith(f"foot|{s}|") for k in Z)], flush=True)


class Villa:
    def __init__(s, F, rows="all", street=True):
        Z = np.load(f"{F}/{v}.npz"); s.D0 = {k: Z[f"new|plan|{k}"] for k in ("street", "x", "y")}; G, SH = {}, {}; tags = ("new", "foot") if rows == "all" else ("new",)
        for t in S4:
            G[t] = {round(float(k.split("|")[2]), 2): np.unpackbits(Z[k])[:np.prod(Z[k + "|n"])].reshape(Z[k + "|n"]).astype(bool) for k in Z.files for tag in tags if k.startswith(f"{tag}|{t}|") and not k.endswith("|n")}
            for f in (f"{F}/share/{v}_{t}.npz",) + ((f"{F}/share_foot/{v}_{t}.npz",) if rows == "all" else ()):
                if os.path.exists(f):
                    with np.load(f) as z: SH.setdefault(t, {}).update({k: z[k] for k in z.files})
        T = U.table(F + "/share", skip=v)
        if rows == "all": T.update(U.table(F + "/share_foot", skip=v))
        T0 = T

        def shifted(t):                                                      # the ground straight below an antenna z m up shows at z - distance of this side
            k = int(round((1.8 - dist(t)) / L.DY)); q = {a: np.r_[np.zeros(max(k, 0)), q][max(-k, 0):][:220] for a, q in T0.items()} if k else T0; return {a: np.pad(x, (0, 220 - len(x))) for a, x in q.items()}
        U.setup(); L.H = H3; sel = [0]; L.hits = lambda folder, t, floor=0, D0=None: ({a: g for a, g in G.get(t, {}).items() if a < sel[0]} if sel[0] else G.get(t)) or None; old = L.TAB; s.E, s.F = {}, {}
        for t in S3:
            T = shifted(t)
            o = [q for q in S3 if q != t and q in SH]; c = {}
            for a in SH.get(t, {}):
                g = [near(SH[q][a]) for q in o if a in SH[q]]; c[a] = np.min(g, 0) if len(g) > 1 else np.zeros(220)
            L.TAB = U.Tab({a: np.maximum(T[a], c.get(a, 0)) for a in T}); s.E[t] = L.evidence("x", t, 1, None); sel[0] = 1; f = L.evidence("x", t, 1, None); sel[0] = 0
            if f is not None: s.F[t] = f
        if street and G["front"]:
            T = shifted("front")
            c = {a: np.median([near(SH[q][a]) for q in S3 if a in SH.get(q, {})], 0) for a in SH["front"]}; L.TAB = U.Tab({a: np.maximum(T[a], c.get(a, 0)) for a in T}); s.E["front"] = L.evidence("x", "front", 1, None)
        L.TAB = old


def dist(side): return (getattr(H3.V, "DISTS", None) or {}).get(side, A.DIST)       # antenna distance of this side of the house


def near(q): q = np.pad(q[:220].astype(float), (0, max(0, 220 - len(q)))); return np.max([np.roll(q, k) for k in (-1, 0, 1)], 0)


def join(K, w):
    """The stronger of two lines closer than w m stays where they overlap."""
    keep = []
    for k in sorted(K, reverse=True):
        free = np.ones(k[3] - k[2], bool)
        for q in keep:
            if .1 < abs(q[1] - k[1]) * L.DY < w: free[max(q[2] - k[2], 0):max(q[3] - k[2], 0)] = False
        if free.mean() > .5: keep.append(k)
    return keep


NO = float(os.environ.get('NO', 0))       # 0 is off. The side that stands nearer to a line must not deny it by more than NO evidence per metre


def lines(V, tx, ty, solo, w, reach=7):
    out = {}
    for ax, (p, q), th in (("x", ("front", "back"), tx), ("y", ("west", "east"), ty)):
        use = [s for s in (p, q) if V.E.get(s) is not None]; K = []
        for s in use:
            e = V.E[s]; ny = e.shape[1]; at = (np.arange(ny) + .5) * L.DY; own = np.abs(P.along(s, np.c_[np.zeros(ny), at])[:, 1]); o = [t for t in use if t != s]; m = P.along(s, V.D0[ax]) if len(V.D0[ax]) else np.zeros((0, 2)); known = []
            for y in np.unique(np.round(m[:, 1], 1)):
                k = np.abs(m[:, 1] - y) < .08
                if k.sum() * P.XB > 1: x = m[k, 0] / L.DX; known.append((1e9, float(np.median(m[k, 1])), int(x.min()), int(x.max()) + 1))
            for t, j, a, b in L.real_lines(e, own, 15.0, known):
                if (b - a) * L.DX < L.LEAST: continue
                f, far = 0., 99.
                if o: f = max(V.E[o[0]][a:b, (j + k) % ny].sum() for k in (-2, -1, 0, 1, 2)); far = abs(P.along(o[0], np.array([[0., at[j]]]))[0, 1])
                if o and f <= 0 and far <= reach + 3 and t < solo: continue
                if NO and o and f / ((b - a) * L.DX) < -NO and far < own[j] - .5: continue
                f = f if f > 0 else (L.VETO * f if far <= reach else 0.)
                if 6.8 - dist(s) < own[j] < 7.1 - dist(s) and t < U.BANDEV and f < L.FARM: continue
                if t + f >= th: K.append((t + f, j, a, b))
        q = V.D0[ax]; T = []
        for t, j, a, b in U.twins(K):                                       # the tail behind a wall the strict plan already has is that wall
            r = q[(np.abs(q[:, 1] - (j + .5) * L.DY) < w) & (q[:, 0] > a * L.DX) & (q[:, 0] < b * L.DX)] if len(q) and w else np.zeros((0, 2))
            if len(np.unique(np.floor(r[:, 0] / L.DX))) > .3 * (b - a): j = int(np.floor(np.median(r[:, 1]) / L.DY))       # same wall: drawn where the strict plan has it, over the new length
            T.append((t, j, a, b))
        out[ax] = join(T, w)
    return out


def cut(V, K, least):
    """Cut every line where it crosses another found wall; a piece needs LEAST evidence per metre from at least one side. A wall ends at a crossing wall, its evidence goes on only by adding up."""
    D = plan(V, K); out = {}
    for ax in "xy":
        q = D["y" if ax == "x" else "x"]; C = [y for y in (np.unique(np.round(q[:, 1], 1)) if len(q) else []) if len(np.unique(np.floor(q[np.abs(q[:, 1] - y) < .12, 0] / L.DX))) > 15]; out[ax] = []
        for t, j, a, b in K[ax]:
            c = [a]
            for y in C:
                i = int(y / L.DX)
                if i - c[-1] >= 5 and b - i >= 5: c.append(i)
            on = []
            for p, q in zip(c, c[1:] + [b]):
                e = max(max(V.E[s][p:q, (j + d) % V.E[s].shape[1]].sum() for d in (-1, 0, 1)) for s in (("front", "back") if ax == "x" else ("west", "east")) if s in V.E) / ((q - p) * L.DX)
                if e < least: continue
                if on and on[-1][1] == p: on[-1][1] = q
                else: on.append([p, q])
            out[ax] += [(t, j, p, q) for p, q in on if (q - p) * L.DX >= L.LEAST]
    return out


def feet(V, K, least):
    """A wall stands on the floor, an air duct hangs under the ceiling: the rows at 3.85/4.15 m must hear at least LEAST per metre from one side, where they can hear that depth at all."""
    out = {}
    for ax in "xy":
        out[ax] = []
        for t, j, a, b in K[ax]:
            e = [max(V.F[s][a:b, (j + d) % V.F[s].shape[1]].sum() for d in (-1, 0, 1)) / ((b - a) * L.DX) for s in (("back",) if ax == "x" else ("west", "east")) if s in V.F]
            if not e or max(e) >= least: out[ax].append((t, j, a, b))
    return out


def plan(V, K):
    D = dict(V.D0)
    for ax in "xy": dep = A.DEPTH if ax == "x" else A.W; m = L.marks(K[ax]); m = m[(m[:, 1] > .35) & (m[:, 1] < dep - .35)] if len(m) else m; D[ax] = P.merge([V.D0[ax], m])
    return D


if __name__ == "__main__":
    if sys.argv[1] == "cache": cache(*sys.argv[2:5])
    elif sys.argv[1] == "try":
        M = {}
        for spec in sys.argv[3:]:
            q = spec.split(","); tx, ty, solo, w = map(float, q[:4]); k = (q[4], q[5] == "1"); M[k] = M.get(k) or Villa(sys.argv[2], *k); K = lines(M[k], tx, ty, solo, w); K = cut(M[k], K, float(q[6])) if len(q) > 6 else K; K = feet(M[k], K, float(q[7])) if len(q) > 7 else K; print(U.line(plan(M[k], K), rule=spec), flush=True)
