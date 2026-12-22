"""Mirror bounces on faces smaller than the zone they need. Sionna RT 2.2.1 gives every mirror bounce the strength of an endless plane. From 20 m the zone that has to be filled is about 1 m (first Fresnel zone,
w = sqrt(lambda s1 s2 / (s1 + s2))), so a 0.25 m square came out about 20 dB too strong (Hawk, 2026-12-23, docs/debate/agents/upstairs/small_faces.md).
Rule: a mirror bounce on a face with a side under SMALL_FACES_W (1.5) x w is multiplied by the Fresnel integral over that face (edges and corners of the flat plate included). The edge paths of the face that stand
beside the bounce (same pair, same other touches, edge point on the face's rim) are removed: the integral holds them already, and short_edges.py has only scaled them.
Two small-face bounces in a row and close together (leg x lambda < SMALL_FACES_CORNER (4) x a^2, a = smaller face side: a corner, a step) are one opening seen twice: only the smaller factor is used.
The product was 4 to 11 dB too weak there (sim/lab/upstairs_two_faces.py). Farther apart: one factor each.
Face = all rectangles in one plane that touch, of any object, so a wall cut into pieces, a window or a flush column stays one big face and is left alone. Flat faces across x, y or z only.
One factor, at the centre frequency, as short_edges.py: for a small plate single tones are up to 6 dB high at 1.6 GHz and 3 dB low at 4.4 GHz, the range peak over 1.6 to 4.8 GHz is within 0.4 dB. SMALL_FACES=0 switches it off. Called in run_window after short_edges.apply. Selftest: python sim/small_faces.py"""
import os, time, numpy as np
import seams, short_edges
from scipy import ndimage
from scipy.special import fresnel
ON = os.environ.get("SMALL_FACES", "1") != "0"; LIMIT = float(os.environ.get("SMALL_FACES_W", "1.5")); CORNER = float(os.environ.get("SMALL_FACES_CORNER", "4")); TOL, GAP, C0 = 3e-3, 2e-3, 299792458.0; _faces = {}; COUNT = dict(mirror=0, small=0, dropped=0, seconds=0.0)
NODE, WEIGHT = np.polynomial.legendre.leggauss(48); OTHER = ((1, 2), (0, 2), (0, 1))     # the two directions inside a plane across x, y, z, as seams.rectangles orders them
MIX = np.uint64(0x9E3779B97F4A7C15)


def joined(v):
    """coordinates closer than GAP become one"""
    u = np.unique(v); return u[np.r_[True, np.diff(u) > GAP]]


def faces(rects):
    """rectangles (axis, at, u0, u1, v0, v1) -> faces [(axis, cells (k, 4), side u, side v)] and, per axis, (plane positions, [(u lines, v lines, cell -> face number, -1 = open)])"""
    F, P = [], {}
    for ax in range(3):
        Q = np.array([r[1:] for r in rects if r[0] == ax], float).reshape(-1, 5)
        if not len(Q): continue
        Q = Q[np.argsort(Q[:, 0], kind="stable")]; plane = np.r_[0, np.cumsum(np.diff(Q[:, 0]) > 1e-3)]; at, T = [], []
        for k in range(plane[-1] + 1):
            R = Q[plane == k]; x, y = joined(R[:, 1:3]), joined(R[:, 3:5]); m = np.zeros((len(x) - 1, len(y) - 1), bool)
            for _, a, b, c, d in R: m[np.searchsorted(x, a - GAP):np.searchsorted(x, b - GAP), np.searchsorted(y, c - GAP):np.searchsorted(y, d - GAP)] = True
            lab, n = ndimage.label(m); ids = np.full(m.shape, -1)          # cells that share a side are one face
            for q in range(1, n + 1):
                i, j = np.nonzero(lab == q); cells = []
                for c in np.unique(i):                                     # cells of one column that follow each other are one rectangle
                    J = j[i == c]
                    for run in np.split(J, np.flatnonzero(np.diff(J) > 1) + 1): cells.append((x[c], x[c + 1], y[run[0]], y[run[-1] + 1]))
                ids[i, j] = len(F); cells = np.array(cells); F.append((ax, cells, cells[:, 1].max() - cells[:, 0].min(), cells[:, 3].max() - cells[:, 2].min()))
            at.append(R[0, 0]); T.append((x, y, ids))
        P[ax] = np.array(at), T
    return F, P


def under(P, ax, p, du, dv):
    """face number under each point p (n, 3) in a plane across ax, after a small shift (du, dv) inside the plane; -1 none"""
    out = np.full(len(p), -1)
    if ax not in P or not len(p): return out
    at, T = P[ax]; k = np.zeros(len(p), int)
    if len(at) > 1: k = np.clip(np.searchsorted(at, p[:, ax]), 1, len(at) - 1); k = k - (p[:, ax] - at[k - 1] < at[k] - p[:, ax])
    ok = np.abs(p[:, ax] - at[k]) < TOL; u, v = OTHER[ax]
    for q in np.unique(k[ok]):
        j = np.flatnonzero(ok & (k == q)); x, y, ids = T[q]; a = np.searchsorted(x, p[j, u] + du, "right") - 1; b = np.searchsorted(y, p[j, v] + dv, "right") - 1
        inside = (a >= 0) & (a < ids.shape[0]) & (b >= 0) & (b < ids.shape[1]); out[j[inside]] = ids[a[inside], b[inside]]
    return out


def face_at(P, ax, p):
    """the face a point lies on, rim included"""
    out = under(P, ax, p, 1e-3, 1e-3)
    for du, dv in ((-1e-3, 1e-3), (1e-3, -1e-3), (-1e-3, -1e-3)): out = np.where(out < 0, under(P, ax, p, du, dv), out)
    return out


def rim_of(P, ax, p):
    """the face on whose rim (not inside) the point lies, -1 none"""
    f = face_at(P, ax, p); inner = np.ones(len(p), bool)
    for du, dv in ((.01, .01), (-.01, .01), (.01, -.01), (-.01, -.01)): inner &= under(P, ax, p, du, dv) == f
    return np.where(inner, -1, f)


def factor(cells, ax, p, d, s1, s2, lam):
    """Fresnel integral over a face around the mirror point p (n, 3), rays arriving along the unit vectors d (n, 3), s1 and s2 = path before and after, divided by that of an endless plane (complex)"""
    u, v = OTHER[ax]; w = np.sqrt(lam * s1 * s2 / (s1 + s2)); dn = np.maximum(np.abs(d[:, ax]), 1e-2); total = np.zeros(len(p), complex)
    for x0, x1, y0, y1 in cells:
        o, i, O0, O1, I0, I1 = (u, v, x0, x1, y0, y1) if x1 - x0 <= y1 - y0 else (v, u, y0, y1, x0, x1)      # short side: quadrature; long side: Fresnel integral
        a = np.maximum(1 - d[:, i] ** 2, 1e-4)[:, None]; c = (d[:, o] * d[:, i])[:, None] / a; b = (dn ** 2)[:, None] / a; k = np.sqrt(2 * a) / w[:, None]
        y = (O0 + O1) / 2 - p[:, o, None] + (O1 - O0) / 2 * NODE; S1, C1 = fresnel(k * (I1 - p[:, i, None] - c * y)); S0, C_0 = fresnel(k * (I0 - p[:, i, None] - c * y))
        total += (O1 - O0) / 2 * (WEIGHT * np.exp(-1j * np.pi * b * (y / w[:, None]) ** 2) * ((C1 - C_0) - 1j * (S1 - S0))).sum(1) / np.sqrt(2 * a[:, 0])
    return total * 1j * dn / w


def together(val, mm, kk, side, leg, lam):
    """one factor per path from the factors per touch: in a corner (two small faces close together) the smaller one alone, else the product.  leg (depth + 1, n): leg m ends at touch m"""
    D, n = leg.shape[0] - 1, leg.shape[1]; F = np.ones((D, n), complex); a = np.full((D, n), np.inf); F[mm, kk] = val; a[mm, kk] = side
    for m in range(D - 1):
        q = np.flatnonzero(np.isfinite(a[m]) & np.isfinite(a[m + 1])); q = q[leg[m + 1, q] * lam < CORNER * np.minimum(a[m, q], a[m + 1, q]) ** 2]
        F[m + 1, q] = np.where(np.abs(F[m, q]) < np.abs(F[m + 1, q]), F[m, q], F[m + 1, q]); a[m + 1, q] = np.minimum(a[m, q], a[m + 1, q]); F[m, q] = 1
    return F.prod(0)


def load(xml, names):
    key = (xml, os.path.getmtime(xml))
    if _faces.get("key") != key:
        folder = os.path.join(os.path.dirname(xml), "meshes"); F, P = faces([r for n in names for r in seams.rectangles(*seams.read_ply(f"{folder}/{n}.ply"))]); _faces.update(key=key, F=F, P=P)
    return _faces["F"], _faces["P"]


def apply(a, inter, verts, valid, tx, rx, xml, names, f, prims=None, objects=None):
    """a (rx, tx, pol, path), inter (depth, rx, tx, path), verts (..., 3), tx (tx, 3), rx (rx, 3) -> a. prims and objects are not needed: the face comes from the point and the mirror direction"""
    if not ON: return a
    t0 = time.time(); i, j, p = np.nonzero(((inter == 1) | (inter == 8)).any(0) & valid & (np.abs(a) > 0).any(-2))
    if not len(i): return a
    F, P = load(xml, names); lam = C0 / f; size = np.array([min(q[2], q[3]) for q in F])                   # shorter side of each face
    I = inter[:, i, j, p].astype(np.int64); V = verts[:, i, j, p].astype(float); D, n = I.shape; last = (I != 0).sum(0)
    X = np.concatenate([tx[j][None], V, np.zeros((1, n, 3))]); X[last + 1, np.arange(n)] = rx[i]              # sender, touches, receiver
    step = np.diff(X, axis=0); leg = np.linalg.norm(step, axis=-1); step /= np.maximum(leg, 1e-9)[..., None]; leg[np.arange(D + 1)[:, None] > last] = 0; run = np.cumsum(leg, axis=0); total = run[-1]
    on = np.full((D, n), -1)                                                                                  # face touched, per touch
    for m in range(D):
        for kind in (1, 4):
            h = np.flatnonzero(I[m] == kind)
            if not len(h): continue
            order = np.argsort(-np.abs(step[m + 1, h] - step[m, h] if kind == 1 else step[m, h]), axis=1)      # mirror: the normal; through a wall: the axis crossed most squarely
            for r in range(1 if kind == 1 else 3):
                for ax in range(3):
                    s = h[(order[:, r] == ax) & (on[m, h] < 0)]; on[m, s] = face_at(P, ax, V[m, s])
    mm, kk = np.nonzero((I == 1) & (on >= 0)); s1 = run[mm, kk]; s2 = total[kk] - s1
    small = size[on[mm, kk]] < LIMIT * np.sqrt(lam * s1 * s2 / np.maximum(s1 + s2, 1e-9)); mm, kk, s1, s2 = mm[small], kk[small], s1[small], s2[small]; S = on[mm, kk]; val = np.ones(len(mm), complex)
    for face in np.unique(S):
        sel = np.flatnonzero(S == face)
        for c in range(0, len(sel), 20000):
            h = sel[c:c + 20000]; val[h] = factor(F[face][1], F[face][0], V[mm[h], kk[h]], step[mm[h], kk[h]], s1[h], s2[h], lam)
    W = together(val, mm, kk, size[S], leg, lam); drop = np.zeros(n, bool)
    if len(mm):                                                                                               # edge paths of a face whose mirror bounce now holds them
        pair = i.astype(np.uint64) * np.uint64(valid.shape[1]) + j.astype(np.uint64)

        def key(path, pos, face):                                                                             # pair, all other touches, and the face at this position
            h = (pair[path] + np.uint64(1)) * MIX + pos.astype(np.uint64)
            for t in range(D):
                code = np.where(pos == t, (1 << 40) + face, I[t, path] + 16 * (on[t, path] + 2)); h = (h ^ (h >> np.uint64(29))) * MIX + code.astype(np.uint64)
            return h

        mirrors = key(kk, mm, S); dm, dk = np.nonzero(I == 8)
        for ax in range(3):
            face = rim_of(P, ax, V[dm, dk]); has = face >= 0
            if has.any(): drop[dk[has][np.isin(key(dk[has], dm[has], face[has]), mirrors)]] = True
    W[drop] = 0; a = a.copy(); a[i, j, :, p] *= W[:, None].astype(np.complex64)
    COUNT["mirror"] += int((I == 1).sum()); COUNT["small"] += len(mm); COUNT["dropped"] += int(drop.sum()); COUNT["seconds"] += time.time() - t0
    return a


# ---- selftest: square plates against a direct physical optics sum, a wall cut into pieces, and the removal of edge paths ----

def optics(L, R, f, off, tilt, p):
    """Physical optics sum over the plate x = 0, |y|, |z| < L/2, mirror point (0, p), arrival off degrees from the normal toward the direction tilt = (ty, tz); divided by an endless mirror"""
    lam = C0 / f; k = 2 * np.pi / lam; t = np.radians(off); d = np.array([np.cos(t), np.sin(t) * tilt[0], np.sin(t) * tilt[1]]); point = np.array([0, p[0], p[1]]); tx, rx = point - R * d, point + R * d * [-1, 1, 1]
    n = max(int(L / (lam / 8)), 60); u = -L / 2 + (np.arange(n) + .5) * L / n; y, z = u[:, None], u[None]
    rt = np.sqrt(tx[0] ** 2 + (y - tx[1]) ** 2 + (z - tx[2]) ** 2); rr = np.sqrt(rx[0] ** 2 + (y - rx[1]) ** 2 + (z - rx[2]) ** 2)
    return 1j / lam * np.sum((abs(tx[0]) / rt + abs(rx[0]) / rr) / 2 / (rt * rr) * np.exp(-1j * k * (rt + rr))) * (L / n) ** 2 * 2 * R * np.exp(1j * k * 2 * R), tx, rx, d, point


def chain(L, R, f, d, point):
    """What the scan builds for that plate: mirror x factor when small, else the mirror plus the four edge paths scaled by short_edges.factor"""
    lam = C0 / f; w = np.sqrt(lam * R / 2); cells = np.array([[-L / 2, L / 2, -L / 2, L / 2]]); one = np.ones(1)
    if L < LIMIT * w: return factor(cells, 0, point[None], d[None], R * one, R * one, lam)[0], True
    total = 1.0 + 0j                                                                                          # the mirror point is on the plate in all cases below
    for u, v in ((1, 2), (2, 1)):
        for edge in (-L / 2, L / 2):
            x = np.sqrt(2 * d[0] ** 2 / (1 - d[v] ** 2)) * abs(edge - point[u]) / w; S, C = fresnel(x); half = .5 - (C - 1j * S) / (1 - 1j)      # endless edge
            keller = point[v] + d[u] * d[v] / (1 - d[v] ** 2) * (edge - point[u])
            if abs(keller) <= L / 2: total -= half * short_edges.factor(np.array([-L / 2 - keller]), np.array([L / 2 - keller]), R, R, np.sqrt(1 - d[v] ** 2), lam)[0]
    return total, False


if __name__ == "__main__":
    dB = lambda x: 20 * np.log10(np.abs(x) + 1e-12); FC = 3.2e9
    print("square plates, model minus physical optics in dB (s = factor on the mirror, b = big face, mirror + edges). mid = mirror point at the centre, cor = 0.4 L toward a corner")
    print(" side  range  GHz |  straight mid   straight cor | 20 deg one side: mid     cor | 20 deg to corner: mid    cor | optics, straight mid")
    worst = {}
    for L in (.25, .5, 1.0, 2.5):
        for R in (20.0, 6.0):
            for f in (1.6e9, 3.2e9, 4.4e9):
                row = []; kind = ""
                for off, tilt in ((0, (1, 0)), (20, (1, 0)), (20, (.7071068, .7071068))):
                    for p in ((0, 0), (.4 * L, .4 * L)):
                        U, tx, rx, d, point = optics(L, R, f, off, tilt, p); M, small = chain(L, R, f, d, point); e = dB(M) - dB(U); row.append(e); kind = "s" if small else "b"
                        key = (kind, "straight" if off == 0 else "20 deg"); worst[key] = max(worst.get(key, 0), abs(e))
                U0 = optics(L, R, f, 0, (1, 0), (0, 0))[0]
                print(f" {L:4.2f} m {R:3.0f} m {f / 1e9:4.1f} {kind} | {row[0]:+8.1f}       {row[1]:+8.1f}     | {row[2]:+12.1f} {row[3]:+8.1f}      | {row[4]:+13.1f} {row[5]:+8.1f}      | {dB(U0):6.1f}")
    print("worst |error|, dB:", ", ".join(f"{'small' if k == 's' else 'big'} face {o}: {v:.1f}" for (k, o), v in sorted(worst.items())))

    print("as applied in a scan (one factor at 3.2 GHz for all tones): range-profile peak 1.6 to 4.8 GHz, model minus optics, mirror point at the centre, straight")
    tones = np.arange(1.6e9, 4.8001e9, .1e9); win = np.blackman(len(tones) + 2)[1:-1]; delay = np.linspace(-.25, .25, 201)
    peak = lambda H, R: np.abs(np.exp(4j * np.pi / C0 * np.outer(delay, tones)) @ (win * H * 1.0)).max()
    for R in (20.0, 6.0):
        out = []
        for L in (.25, .5, 1.0):
            U = np.array([optics(L, R, f, 0, (1, 0), (0, 0))[0] for f in tones]); one = chain(L, R, FC, np.array([1., 0, 0]), np.zeros(3))
            M = np.full(len(tones), one[0]) if one[1] else np.array([chain(L, R, f, np.array([1., 0, 0]), np.zeros(3))[0] for f in tones])
            out.append(f"{L:g} m {dB(peak(M, R)) - dB(peak(U, R)):+.1f} dB ({'factor' if one[1] else 'left as is'})")
        print(f"  from {R:g} m: " + ", ".join(out))

    # a 6 x 3 m wall in 0.5 m pieces with a 1 x 1 m window of another object inside it: one face, left alone
    R_ = [(0, 0.0, y, y + .5, 0.0, 1.0) for y in np.arange(0, 6, .5)] + [(0, 0.0, y, y + .5, 2.0, 3.0) for y in np.arange(0, 6, .5)] + [(0, 0.0, 0, 2.5, 1.0, 2.0), (0, 0.0, 3.5, 6, 1.0, 2.0), (0, 0.0, 2.5, 3.5, 1.0, 2.0)]
    F, P = faces(R_); assert len(F) == 1 and abs(F[0][2] - 6) < 1e-6 and abs(F[0][3] - 3) < 1e-6, [(q[2], q[3]) for q in F]
    a_, b_ = factor(F[0][1], 0, np.array([[0, 3.0, 1.5]]), np.array([[1., 0, 0]]), np.array([20.]), np.array([20.]), C0 / FC)[0], factor(np.array([[0, 6, 0, 3.]]), 0, np.array([[0, 3.0, 1.5]]), np.array([[1., 0, 0]]), np.array([20.]), np.array([20.]), C0 / FC)[0]
    assert abs(a_ - b_) < 1e-3, (a_, b_)
    print(f"wall in {len(R_)} pieces with a window: {len(F)} face of {F[0][2]:.0f} x {F[0][3]:.0f} m, sum over the pieces equals the whole wall to {abs(a_ - b_):.1e}: ok")

    leg = np.array([[20., 20.], [.03, 5.], [20., 20.]]); got = together(np.array([.5, .2, .5, .2], complex), np.array([0, 1, 0, 1]), np.array([0, 0, 1, 1]), np.full(4, .3), leg, C0 / FC)
    assert np.allclose(got, [.2, .1]), got
    print("two small faces 3 cm apart: the smaller factor alone; 5 m apart: the product: ok")

    # one small face, one sender, two receivers: the mirror path gets the factor, its own edge paths go, other edge paths stay
    _faces.clear(); F, P = faces([(0, 0.0, -.25, .25, -.25, .25), (0, 0.0, 2.0, 2.5, -.25, .25)]); load_ = load; load = lambda xml, names: (F, P)
    tx, rx = np.array([[-20., 0, 0]]), np.array([[-20., 0, 0], [-20., 3, 0]]); inter = np.zeros((1, 2, 1, 4), int); verts = np.zeros((1, 2, 1, 4, 3)); a = np.ones((2, 1, 1, 4), np.complex64); valid = np.ones((2, 1, 4), bool)
    for r in (0, 1): inter[0, r, 0] = (1, 8, 8, 8); verts[0, r, 0] = ((0, 0, 0), (0, .25, 0), (0, 2.0, 0), (0, 0, -.25))
    inter[0, 1, 0, 0] = 0; a[1, 0, 0, 0] = 0                                                                  # the second receiver has no mirror path
    out = apply(a, inter, verts, valid, tx, rx, "x", [], FC); got = np.abs(out[:, 0, 0])
    assert got[0, 0] < .5 and got[0, 1] == 0 and got[0, 3] == 0 and got[0, 2] == 1 and (got[1, 1:] == 1).all(), got
    print(f"small face: mirror x {got[0, 0]:.3f}, its two edge paths removed, the other face's edge path and the pair without a mirror path kept: ok")
