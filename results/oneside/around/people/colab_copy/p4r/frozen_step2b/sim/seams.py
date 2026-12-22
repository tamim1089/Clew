"""Seams inside a wall are not edges. Walls are written as many flat pieces with their own corner points, so Sionna RT 2.2.1 takes every seam for a free rim with air beside it (2026-12-22, sim/lab/edge_seam.py).
Rule for an edge bounce where the surface goes on in one plane on all four sides (1 cm away):
  same sheet on both sides: dropped.   Different sheets a and b: strength times (R own - R other) / R own, complex, so that the sign is right too when only the weaker sheet gave a path; R of each sheet straight on at the centre frequency (physical optics: the mirror parts of two sheets that touch have opposite signs).
  If both sheets gave a path at the same point, only the one of the stronger reflector is kept. An edge of a third surface that only touches the wall (end of an inner wall) is dropped.
Free rims, box corners and door openings are not touched. SEAMS=0 switches it off. Called once in run_window, before anything is summed."""
import os, numpy as np
ON = os.environ.get("SEAMS", "1") != "0"; E, TOL, C0 = .01, .003, 299792458.0; _scene = {}; COUNT = dict(edge=0, dropped=0, scaled=0, seconds=0.0)


def read_ply(path):
    """Corner points and faces as walk.write_ply writes them"""
    b = open(path, "rb").read(); i = b.index(b"end_header\n") + 11; h = b[:i].decode().split("\n"); n = {q.split()[1]: int(q.split()[2]) for q in h if q.startswith("element")}
    v = np.frombuffer(b, "<f4", n["vertex"] * 3, i).reshape(-1, 3); f = np.frombuffer(b, np.dtype([("n", "u1"), ("i", "<i4", 3)]), n["face"], i + n["vertex"] * 12); assert (f["n"] == 3).all(), path; return v.astype(float), f["i"]


def rectangles(v, f):
    """Flat rectangles that lie in a plane x, y or z = constant: (axis, at, u0, u1, v0, v1). A rectangle is two triangles in a row with four corner points together."""
    out = []; t = v[f]
    for k in range(0, len(f) - 1):
        q = np.unique(np.r_[t[k], t[k + 1]].round(5), axis=0)
        if len(q) != 4 or np.ptp(q, 0).min() > 1e-5: continue
        ax = int(np.argmin(np.ptp(q, 0))); u = np.delete(q, ax, 1); lo, hi = u.min(0), u.max(0)
        if (np.isclose(u, lo, atol=1e-5) | np.isclose(u, hi, atol=1e-5)).all(): out.append((ax, q[0, ax], lo[0], hi[0], lo[1], hi[1]))
    return out


class Planes:
    """Which sheet covers a point of a plane? pieces: list of (axis, at, u0, u1, v0, v1, sheet number)"""
    def __init__(s, pieces):
        s.ax = {}
        for ax in range(3):
            P = np.array([p[1:] for p in pieces if p[0] == ax]).reshape(-1, 6)
            if not len(P): continue
            at = []                                                    # pieces less than 1 mm apart are one plane
            for a in np.unique(P[:, 0]):
                if not at or a - at[-1] > 1e-3: at.append(a)
            at = np.array(at); g = np.abs(P[:, 0][:, None] - at).argmin(1); T = []
            for k in range(len(at)):
                Q = P[g == k]; x, y = np.unique(Q[:, 1:3]), np.unique(Q[:, 3:5]); m = np.full((len(x) + 1, len(y) + 1), -1)
                for _, a, b, c, d, n in Q: m[np.searchsorted(x, a) + 1:np.searchsorted(x, b) + 1, np.searchsorted(y, c) + 1:np.searchsorted(y, d) + 1] = n
                T.append((x, y, m))
            s.ax[ax] = at, T

    def around(s, p):
        """(points, 4) sheet numbers at (-,-), (-,+), (+,-), (+,+); all -1 where no plane goes on on all four sides"""
        r = np.full((len(p), 4), -1)
        for ax, (at, T) in s.ax.items():
            u = np.delete(p, ax, 1); i = np.clip(np.searchsorted(at, p[:, ax]), 1, len(at) - 1) if len(at) > 1 else np.zeros(len(p), int)
            if len(at) > 1: i -= p[:, ax] - at[i - 1] < at[i] - p[:, ax]
            ok = np.abs(p[:, ax] - at[i]) < TOL
            for k in np.unique(i[ok]):
                j = np.flatnonzero(ok & (i == k)); x, y, m = T[k]; q = np.stack([m[np.searchsorted(x, u[j, 0] + a, "right"), np.searchsorted(y, u[j, 1] + b, "right")] for a in (-E, E) for b in (-E, E)], 1); full = (q >= 0).all(1); r[j[full]] = q[full]
        return r


def reflection(eps, sig, d, f):
    """Straight on, one flat sheet (as itu_coefficients_single_layer_slab)"""
    e = eps - 1j * sig / (2 * np.pi * f * 8.8541878128e-12); n = np.sqrt(e); r = (1 - n) / (1 + n); q = np.exp(-2j * 2 * np.pi * f / C0 * d * n); return r * (1 - q) / (1 - r * r * q)


def scene_planes(xml, sc, names):
    """Planes and sheet table of a scene, kept until its folder or its materials change"""
    folder = os.path.join(os.path.dirname(xml), "meshes"); key = (xml, tuple(os.path.getmtime(f"{folder}/{n}.ply") for n in names))
    if _scene.get("key") != key:
        P = [(n, rectangles(*read_ply(f"{folder}/{n}.ply"))) for n in names]; _scene.update(key=key, P=P)
    f = float(np.asarray(sc.frequency).ravel()[0]); sheets = {}; own = {}
    for n in names:
        o = sc.get(n); m = o.radio_material; q = tuple(round(float(np.asarray(v.numpy() if hasattr(v, "numpy") else v).ravel()[0]), 7) for v in (m.relative_permittivity, m.conductivity, m.thickness)); own[n] = sheets.setdefault(q, len(sheets)); own[int(o.object_id)] = own[n]
    if _scene.get("sheets") != (key, tuple(sorted((k, v) for k, v in own.items() if isinstance(k, str)))):
        _scene.update(sheets=(key, tuple(sorted((k, v) for k, v in own.items() if isinstance(k, str)))), G=Planes([(*r, own[n]) for n, L in _scene["P"] for r in L]))
    return _scene["G"], np.array([reflection(*q, f) for q in sheets]), own


def weights(G, R, sheet, points):
    """Factor on the strength for each edge bounce: 1 a true edge, 0 a seam, in between where two sheets meet; and whether the path belongs to the weaker of the two"""
    q = G.around(points); w = np.ones(len(points), complex); weak = np.zeros(len(points), bool); s = q[:, 0] >= 0; same = s & (q == q[:, :1]).all(1); w[same] = 0; i = np.flatnonzero(s & ~same)
    if len(i):
        z = R[q[i]]; own = sheet[i]; Ro = R[own]; j = np.abs(z - Ro[:, None]).argmax(1); Rb = z[np.arange(len(i)), j]; has = (q[i] == own[:, None]).any(1)
        w[i] = np.where(has, (Ro - Rb) / Ro, 0); weak[i] = np.abs(Ro) < np.abs(Rb)
    return w, weak


def apply(a, inter, verts, objects, tau, valid, xml, sc, names):
    """a (rx, tx, pol, path), inter and objects (depth, rx, tx, path), verts (..., 3) -> a with seams taken out"""
    if not ON: return a
    import time; t0 = time.time(); k, i, j, p = np.nonzero((inter == 8) & valid[None])
    if not len(k): return a
    G, R, own = scene_planes(xml, sc, names); ids = objects[k, i, j, p].astype(np.int64); u, back = np.unique(ids, return_inverse=True); sh = np.array([own.get(int(q), -1) for q in u])[back]
    w, weak = weights(G, R, sh, verts[k, i, j, p].astype(float)); c = np.flatnonzero((w > 0) & (w != 1))
    if len(c) and weak[c].any():                                       # both sheets at one point: drop the weaker one
        o = c[np.lexsort((tau[i[c], j[c], p[c]], j[c], i[c]))]
        for lag in (1, 2):
            if len(o) <= lag: break
            x, y = o[:-lag], o[lag:]; twin = (i[x] == i[y]) & (j[x] == j[y]) & (np.abs(tau[i[x], j[x], p[x]] - tau[i[y], j[y], p[y]]) * C0 < 1e-4) & (np.abs(verts[k[x], i[x], j[x], p[x]] - verts[k[y], i[y], j[y], p[y]]).max(-1) < 5e-3) & (weak[x] != weak[y]); w[np.where(weak[x], x, y)[twin]] = 0
    a = a.copy(); a[i, j, :, p] *= w[:, None].astype(np.complex64); COUNT["edge"] += len(k); COUNT["dropped"] += int((w == 0).sum()); COUNT["scaled"] += int(((w > 0) & (w != 1)).sum()); COUNT["seconds"] += time.time() - t0
    return a
