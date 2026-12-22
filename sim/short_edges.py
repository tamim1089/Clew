"""Edges shorter than the zone they need. Sionna RT 2.2.1 gives every edge echo the strength of an endless edge (Keller 1962, Kouyoumjian and Pathak 1974). From 20 m away a mirror-like echo needs a piece of edge about 1 m long
(first Fresnel zone, w = sqrt(lambda s1 s2 / (s1 + s2)) / sin(beta)), so the 6 cm end of a garden gate came out about 25 dB too strong and became the loudest echo "inside" the house (found by Hawk, 2026-12-23, docs/debate/agents/upstairs/exact.md).
Rule (Hawk, docs/debate/agents/upstairs/short_edges.md): strength times F = ((Cb - Ca) - 1j (Sb - Sa)) / (1 - 1j), the Fresnel integral along the edge between its two ends, a and b = signed distances from the edge point to the ends (collinear pieces that touch are one edge),
s1 and s2 = path before and after the edge, beta = angle between path and edge. F is 1 for a long edge, L / w for a short one, 0.5 at the end of a long one. Same as physical optics for a flat plate to 0.1 dB.
At the centre frequency only: up to 3 dB off at 1.6 and 4.8 GHz. Edges that do not run along x, y or z (people, turned doors) stay as they were and are counted as unknown.
SHORT_EDGES=0 switches it off. Called in run_window after seams.apply. Selftest: python sim/short_edges.py"""
import os, numpy as np
import seams
from scipy.special import fresnel
ON = os.environ.get("SHORT_EDGES", "1") != "0"; TOL, GAP, C0 = 3e-3, 2e-3, 299792458.0; _lines = {}; COUNT = dict(edge=0, shortened=0, unknown=0)


def lines(rects):
    """All rectangle sides as lines: {axis: (fixed coordinates (n, 2), start, end)}, collinear pieces that touch joined into one"""
    out = {}
    for k in range(3):
        o = [q for q in range(3) if q != k]; S = []
        for ax, at, u0, u1, v0, v1 in rects:
            if ax == k: continue
            r = [q for q in range(3) if q != ax]; lo = dict(zip(r, (u0, v0))); hi = dict(zip(r, (u1, v1))); m = next(q for q in r if q != k)      # m: the other direction inside the rectangle
            for side in (lo[m], hi[m]): c = {ax: at, m: side}; S.append((c[o[0]], c[o[1]], lo[k], hi[k]))
        if not S: continue
        S = np.unique(np.array(S, float).round(4), axis=0); S = S[np.lexsort((S[:, 2], S[:, 1], S[:, 0]))]; J = [S[0].copy()]
        for q in S[1:]:
            if abs(q[:2] - J[-1][:2]).max() < 1e-3 and q[2] <= J[-1][3] + GAP: J[-1][3] = max(J[-1][3], q[3])
            else: J.append(q.copy())
        J = np.array(J); out[k] = J[:, :2], J[:, 2], J[:, 3]
    return out


def edge_length(L, p, s=None):
    """For each edge point p (n, 3): axis of the edge (-1 unknown) and signed distances to the two ends of the line it lies on. In a corner of two lines the one that the path crosses most squarely (s: unit direction of arrival) counts"""
    ax, ea, eb, best = np.full(len(p), -1), np.full(len(p), -np.inf), np.full(len(p), np.inf), np.full(len(p), np.inf)
    for k, (fix, lo, hi) in L.items():
        q = np.delete(p, k, 1); o = np.argsort(fix[:, 0], kind="stable"); f0 = fix[o, 0]; a, b = np.searchsorted(f0, q[:, 0] - TOL), np.searchsorted(f0, q[:, 0] + TOL, "right")
        for i in np.flatnonzero(b > a):
            c = o[a[i]:b[i]]; c = c[(np.abs(fix[c, 1] - q[i, 1]) < TOL) & (lo[c] - TOL <= p[i, k]) & (hi[c] + TOL >= p[i, k])]
            if not len(c): continue
            score = abs(s[i, k]) if s is not None else 0.
            if score < best[i]: c = c[(hi[c] - lo[c]).argmax()]; best[i], ax[i], ea[i], eb[i] = score, k, min(lo[c] - p[i, k], 0.), max(hi[c] - p[i, k], 0.)
    return ax, ea, eb


def factor(ea, eb, s1, s2, sinb, lam):
    w = np.sqrt(lam * s1 * s2 / (s1 + s2)) / np.maximum(sinb, 1e-3); Sa, Ca = fresnel(2 ** .5 * ea / w); Sb, Cb = fresnel(2 ** .5 * eb / w); return ((Cb - Ca) - 1j * (Sb - Sa)) / (1 - 1j)


def apply(a, inter, verts, valid, tx, rx, xml, names, f):
    """a (rx, tx, pol, path), inter (depth, rx, tx, path), verts (..., 3), tx (tx, 3), rx (rx, 3) -> a with short edges made weaker"""
    if not ON: return a
    i, j, p = np.nonzero(((inter == 8) & valid[None]).any(0) & (np.abs(a) > 0).any(-2))
    if not len(i): return a
    if _lines.get("key") != xml: folder = os.path.join(os.path.dirname(xml), "meshes"); _lines.update(key=xml, L=lines([r for n in names for r in seams.rectangles(*seams.read_ply(f"{folder}/{n}.ply"))]))
    I = inter[:, i, j, p]; V = verts[:, i, j, p].astype(float); D, n = I.shape; e = (I == 8).argmax(0); q = np.arange(n)
    P = np.concatenate([tx[j][None], V, np.zeros((1, n, 3))]); last = (I != 0).sum(0); P[last + 1, q] = rx[i]; leg = np.linalg.norm(np.diff(P, axis=0), axis=-1); no = np.arange(D + 1)[:, None]
    s1 = np.where(no <= e, leg, 0).sum(0); s2 = np.where((no > e) & (no <= last), leg, 0).sum(0); d = P[e + 1, q] - P[e, q]; d /= np.maximum(np.linalg.norm(d, axis=1), 1e-9)[:, None]
    ax, ea, eb = edge_length(_lines["L"], V[e, q], d); known = ax >= 0; w = np.ones(n, complex); w[known] = factor(ea[known], eb[known], s1[known], s2[known], np.sqrt(np.maximum(0, 1 - d[known, ax[known]] ** 2)), C0 / f)
    a = a.copy(); a[i, j, :, p] *= w[:, None].astype(np.complex64); COUNT["edge"] += n; COUNT["shortened"] += int((np.abs(w) < .7).sum()); COUNT["unknown"] += int((~known).sum()); return a


if __name__ == "__main__":
    R = [(0, 5.0, 0., 2., 0., 1.), (0, 5.0, 2.001, 3., 0., 1.), (0, 5.06, 0., 2., 0., 1.), (2, 1.0, 5.0, 5.06, 0., 2.)]          # two wall pieces that touch, and the 6 cm top of a gate, 2 m long
    L = lines(R); ax, ea, eb = edge_length(L, np.array([[5.0, 1.5, 1.0], [5.03, 0.0, 1.0], [9., 9., 9.]])); assert list(ax) == [1, 0, -1] and abs(eb[0] - ea[0] - 3) < 1e-6 and abs(eb[1] - ea[1] - .06) < 1e-6 and abs(ea[0] + 1.5) < 1e-6, (ax, ea, eb)
    lam = C0 / 3.2e9; dB = lambda x: 20 * np.log10(np.abs(x)); f = lambda a, b: factor(np.array([a]), np.array([b]), 22.5, 22.5, 1., lam)[0]
    for a, b, want in ((-.03, .03, -24.7), (-.45, .45, -1.4), (-.225, .675, -1.9), (0, .9, -3.6), (-.25, .25, -6.4), (0., 2.5, -6.0), (-50, 50, 0.)):          # Hawk's physical optics sums, seen at the peak of the range profile
        print(f"  edge from {a:6.2f} to {b:5.2f} m: {dB(f(a, b)):6.1f} dB, physical optics {want:5.1f}"); assert abs(dB(f(a, b)) - want) < 1.2
    t = np.linspace(-.45, .45, 4001); num = np.trapezoid(np.exp(-2j * np.pi / lam * (t ** 2 / 2 * (2 / 22.5))), t) / (np.sqrt(lam * 22.5 / 2) * np.exp(-1j * np.pi / 4)); assert abs(num - f(-.45, .45)) < 1e-3, (num, f(-.45, .45))      # sign of the phase: waves go as exp(-j k r)
    print("short_edges selftest ok")
