"""Edge echoes from places that are not edges (simulated). Walls are written as many flat pieces with their own corner points, so Sionna takes every seam between them for a free edge; same for ends of walls and boxes that touch another surface.
An edge bounce is dropped when the surface goes on in one plane on all four sides of the point (1 cm away). Real rims, box corners and window or door openings stay; a window pane or shut door flush with its wall counts as wall going on.
Use: on() before walk.build; it notes the faces as they are written and works through fast_sum.keep_first, so walk.py stays as it is."""
import numpy as np
Q = {}; COUNT = [0, 0]


def quads2(parts):
    """All faces that are rectangles in a plane x, y or z = constant: axis -> array (at, u0, u1, v0, v1)"""
    o = {0: [], 1: [], 2: []}
    for qs, _ in parts:
        for c in qs:
            c = np.array(c, float)
            if len(c) != 4 or np.ptp(c, 0).min() > 1e-6: continue
            ax = int(np.argmin(np.ptp(c, 0))); u = np.delete(c, ax, 1); o[ax].append((c[0, ax], u[:, 0].min(), u[:, 0].max(), u[:, 1].min(), u[:, 1].max()))
    return {a: np.array(q).reshape(-1, 5) for a, q in o.items()}


def flat(p, G=None, e=.01, tol=.003):
    """p (points, 3) -> True where one plane goes on around the point"""
    G = G or Q; r = np.zeros(len(p), bool)
    for ax in range(3):
        u = np.delete(p, ax, 1)
        for at in np.unique(G[ax][:, 0].round(4)) if len(G[ax]) else ():
            i = np.flatnonzero(~r & (np.abs(p[:, ax] - at) < tol))
            if not len(i): continue
            c = np.zeros((4, len(i)), bool)
            for _, a, b, g, d in G[ax][np.abs(G[ax][:, 0] - at) < tol]:
                for k, (s, t) in enumerate(((-e, -e), (-e, e), (e, -e), (e, e))): x, y = u[i, 0] + s, u[i, 1] + t; c[k] |= (x > a) & (x < b) & (y > g) & (y < d)
            r[i[c.all(0)]] = True
    return r


def drop(inter, verts):
    """inter (depth, path), verts (depth, path, 3) -> True for paths to drop"""
    k, i = np.nonzero(inter == 8); r = np.zeros(inter.shape[1], bool); r[i[flat(verts[k, i].astype(float))]] = True; COUNT[0] += len(np.unique(i)); COUNT[1] += int(r.sum()); return r


def on():
    import walk as K, fast_sum as F
    build, keep, ply, seen = K.build, F.keep_first, K.write_ply, []
    def w(path, quads): seen.append((quads, None)); return ply(path, quads)
    def b(case): seen.clear(); r = build(case); Q.update(quads2(seen)); print("seam filter on, flat pieces", {a: len(q) for a, q in Q.items()}, flush=True); return r
    def f(n, tau, inter, objects, verts): q = keep(n, tau, inter, objects, verts); return q[~drop(inter[:, q], verts[:, q])]
    K.build, F.keep_first, K.write_ply = b, f, w
