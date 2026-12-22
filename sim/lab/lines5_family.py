"""Method 5, first step: how much of the echo behind the outer wall do the KNOWN walls explain, each with its whole family? Uses the floor plan: a test of the idea, never a result. Simulated.
Family of a wall at depth D (a = walking distance, z1, z2 = antenna heights): itself at hypot(a+D, (z1-z2)/2) - a, over the ground at hypot(a+D, (z1+z2)/2) - a, over the ceiling at hypot(a+D, h - (z1+z2)/2) - a; copies by the garden wall at +g and +g-a; the shell: outer wall with ground partner, garden wall copies k g and k g - a, neighbour d, d-a, 2d-a, each with a ground partner.
Each member is a calculated slab echo at its own angle (the outer slab's two numbers are read from the outer wall's echo), with strength and phase of the outer wall at the same place. Free: one complex number per member, height pair and band part, changing slowly along the wall (one per 2 m). Walls may slide 6 cm, true and control walls alike.
Control: the same walls at wrong depths, same freedom. Only what true walls explain beyond that counts.
Usage: PYTHONPATH=sim:sim/lab python lines5_family.py made | real <profile folder> <villa> <side> <low|high>"""
import os, sys, numpy as np, lines4_echo as E
from up_subtract import tones, spec, pic
C0 = 299792458.; H_CEIL, NODE, LATE = 3.5, 2., .17


def shell(g, a, n, z1, z2, top):
    """[(depth, how often the echo touched a slab like the outer wall, cosine to the wall)]"""
    m, s = abs(z1 - z2) / 2, (z1 + z2) / 2; two = lambda D, o: [(np.hypot(a + D, v) - a, o, (a + D) / np.hypot(a + D, v)) for v in (m, s)]; out = two(0., 1)
    for k in (1, 2): out += two(k * g, 2 * k) + (two(k * g - a, 2 * k) if k * g - a > .1 else [])
    for D, o in ((n, 3), (n - a, 2), (2 * n - a, 4)) if n else (): out += two(D, o)
    return [q for q in out if q[0] < top]


GYP = [2.8]                                          # height of the hung gypsum ceiling, one number per villa; None = leave the ceiling out (what a copy without a ceiling would do)


def kin(D, late, g, a, z1, z2, top):
    """Own echo with its ceiling double bounce in one member (o = minus the mean height), partner over the ground, copies by the garden wall."""
    m, s = abs(z1 - z2) / 2, (z1 + z2) / 2; v = lambda q: (np.hypot(a + D, q) - a, (a + D) / np.hypot(a + D, q)); return [q for q in ((v(m)[0] + late, -s, 1.), (v(s)[0] + late, 0, v(s)[1]), (D + g + late, -s, 1.), (D + g - a + late, -s, 1.)) if q[0] < top]


def sheet(F, sn, eps, t):
    """Reflection of a level sheet for vertical polarisation, sn = sine of the grazing angle; t None: endless."""
    c2 = 1 - sn ** 2; p = np.sqrt(eps - c2); q = (eps * sn - p) / (eps * sn + p)
    if t is None: return q + 0j * F
    e = np.exp(-4j * np.pi * F / C0 * p * t); return q * (1 - e) / (1 - q * q * e)


def ceiling(F, R, h):
    """Wall alone = 1, with the double bounces over the gypsum and, for antennas above it, over the slab at 3.5 m."""
    s = np.ones_like(F, complex)
    for at, eps, t in [] if GYP[0] is None else [(GYP[0], 2.73, .0125)] + ([(H_CEIL, 5.24, .2)] if h > GYP[0] else []): H = abs(at - h); Q = np.hypot(R, H); s = s + sheet(F, H / Q, eps, t) * R / Q * 10 ** (-2.4 * (np.degrees(np.arctan2(H, R)) / 65) ** 2 / 2) * np.exp(-4j * np.pi * F * (Q - R) / C0)
    return s


def face(F, eps, loss, t, c):
    """Reflection of a slab (tones x band), loss one way in dB, c = cosine to its normal."""
    p = np.sqrt(eps - 1 + c * c); q = (c - p) / (c + p); e = np.exp(-4j * np.pi * F / C0 * p * t - 2 * loss / 8.686); return q * (1 - e) / (1 - q * q * e)


class Record:
    """One side, one row of a small scan copy."""
    def __init__(R, S, x, d, f, a, z):
        R.S, R.x, R.d, R.a, R.z = S.astype(complex), x, d, a, z; R.F = tones(f * 1e9); q = np.arange(x[0], x[-1] + NODE, NODE); R.N = np.clip(1 - np.abs(x[:, None] - q) / NODE, 0, None); R.c = {}; R.w = np.hanning(len(R.F) + 2)[1:-1][:, None]; i0 = np.abs(d) < .1
        near = np.flatnonzero((d > -.25) & (d < .55))[::2]; best = None; R.v = None                            # the outer slab: the pair of numbers that explains the echo up to 0.55 m best, with its ground partner fitted beside it
        for eps in np.arange(2.8, 4.01, .15):
            for loss in (5., 7., 9., 12., 16.):
                e = 0
                for k in range(len(z)):
                    s_ = (z[k][0] + z[k][1]) / 2; h = np.hypot(a, s_)
                    for b in range(4):
                        A = np.stack([pic(R.w * face(R.F, eps, loss, .2, c) * np.exp(-4j * np.pi * R.F * D / C0), d, R.F)[near, b] for D, c in ((np.hypot(a, (z[k][0] - z[k][1]) / 2) - a, 1.), (h - a, a / h))], 1); Y = R.S[k][:, near, b].T; e += (np.abs(Y - A @ np.linalg.lstsq(A, Y, rcond=None)[0]) ** 2).sum()
                if best is None or e < best[0]: best = (e, eps, loss)
        R.slab = best[1:]; one = pic(R.w * face(R.F, *R.slab, .2, 1.), d, R.F)[i0]; R.v = np.einsum("db,kpdb->kpb", one.conj(), R.S[:, :, i0]) / (np.abs(one) ** 2).sum(0)                       # strength and phase of the outer wall per pair, place, band part
    def moved(R, k, D, o, c):
        """o >= 1: touched the outer slab (or one like it) o times, strength follows the place. o = 0: a 0.1 m wall (eps 3.3, loss 2.5 dB, both guessed), the same at every place."""
        key = (k, round(float(D), 3), round(float(o), 3), round(float(c), 2), GYP[0] if o < 0 else 0)
        if key not in R.c: q = R.w * (face(R.F, *R.slab, .2, c) ** o / .3 ** (o - 1) if o > 0 else face(R.F, 3.3, 2.5, .1, c) * (ceiling(R.F, R.a + D, -o) if o < 0 else 1)); m = pic(q * np.exp(-4j * np.pi * R.F * D / C0), R.d, R.F); R.c[key] = (m[None] * (R.v[k][:, None] if o > 0 else np.median(np.abs(R.v[k])))).astype(np.complex64) * np.ones((len(R.x), 1, 1), np.float32)
        return R.c[key]


def left(R, members, lo=.5, hi=4., ridge=1e-3, rec=None):
    """members: per height pair a list of (depth, touches, cosine, on: places) -> what is left of the record (pair, place, depth, band). Fitted between lo - 0.2 and hi + 0.2 m."""
    k_ = np.flatnonzero((R.d >= lo - .2) & (R.d < hi + .2))[::3]; Y = R.S[:, :, k_] if rec is None else rec; out = Y.copy()      # every 0.09 m: a band part of 0.8 GHz needs one sample per 0.19 m
    for k in range(len(R.z)):
        M = [(R.moved(k, D, o, c)[:, k_], on) for D, o, c, on in members[k] if lo - .9 < D < hi + .6]
        if not M: continue
        for b in range(4):
            A = np.concatenate([(m[..., b] * on[:, None])[..., None] * R.N[:, None] for m, on in M], -1).reshape(-1, len(M) * R.N.shape[1]); A = A[:, np.abs(A).max(0) > 0]; y = Y[k][:, :, b].ravel(); G = A.conj().T @ A; out[k, :, :, b] = (y - A @ np.linalg.solve(G + ridge * np.trace(G).real / len(G) * np.eye(len(G)), A.conj().T @ y)).reshape(out.shape[1:3])
    return out, R.d[k_]


def test(R, walls, g, n, top=4., draws=12, seed=0, say=print):
    """walls: [(depth of the near face, from, to)] along the side."""
    al = np.ones(len(R.x), bool); S0 = [[(*q, al) for q in shell(g, R.a, n, *z, top + .5)] for z in R.z]; use = (R.x > .5) & (R.x < R.x[-1] - .4); bands = [(.5, 1.5), (1.5, 2.5), (2.5, 4.)]
    power = lambda Q, d, lo, hi: (np.abs(Q[:, use][:, :, (d >= lo) & (d < hi)]) ** 2).sum(); order = sorted(walls); lay = lambda D, p, q: LATE + .087 * sum(w[0] < D - .1 and w[1] < (p + q) / 2 < w[2] for w in order)
    Q1, d1 = left(R, S0, .5, top)
    def put(W):
        """Best slide of each wall in turn, strongest first by depth."""
        M = [list(m) for m in S0]
        for D, p, q in sorted(W):
            on = (R.x > p) & (R.x < q); best = None                                       # slide against what the shell leaves, full fit once at the end
            for o in np.arange(-.06, .061, .02):
                T = [[(*k, on) for k in kin(D + o, lay(D, p, q), g, R.a, *z, top + .5)] for z in R.z]; Q, d = left(R, T, .5, top, rec=Q1); e = power(Q, d, .5, top)
                if best is None or e < best[0]: best = (e, [m + t for m, t in zip(M, T)])
            M = best[1]
        return left(R, M, .5, top)
    raw = left(R, [[] for _ in R.z], .5, top)[0]; Q2, d2 = put(walls); rng = np.random.default_rng(seed); C = []
    for _ in range(draws):
        W = []
        for D, p, q in walls:
            for _t in range(200):
                D2 = rng.uniform(.4, top)
                if all(abs(D2 - w[0]) > .3 for w in walls): break
            W.append((D2, p, q))
        C.append(put(W)[0])
    dB = lambda u, v: 10 * np.log10(u / v); res = {}
    for lo, hi in [(.5, top)] + bands:
        r = power(raw, d1, lo, hi); s, t = power(Q1, d1, lo, hi), power(Q2, d2, lo, hi); c = np.array([power(q, d1, lo, hi) for q in C]); res[lo, hi] = (dB(r, s), dB(r, t), dB(s, t), [dB(s, u) for u in c]); say(f"  {lo} to {hi} m: shell explains {dB(r, s):5.1f} dB, shell and walls {dB(r, t):5.1f} dB | walls add {dB(s, t):4.1f} dB, walls at wrong depths add {np.median(dB(s, c)):4.1f} (highest of {draws}: {max(dB(s, c)):4.1f})")
    return res


def made(walls, g, a, n, z, noise=-90., seed=0, mm=0., W=15., gyp=2.763, off=(), gtop=None):
    """A made-up record from mirror images, pair by pair and tone by tone, then through scan_small.profile like a real scan. Walls are slabs with two faces, ground and ceiling reflect by angle, garden wall and neighbour copies follow from the images. mm: each copy, partner and wall stands wrong by this much (standard deviation), the model does not know it."""
    import scan_small as Z
    f = np.linspace(1.6e9, 4.8e9, 201); k = 2 * np.pi * f / C0; r = np.random.default_rng(seed); tx, rx = [], []
    for z1 in z:
        for z2 in z:
            for x in np.arange(-1, W + 1, .4):
                for y in np.arange(-1.025, W + 1, .05):
                    if abs(x - y) <= .45: tx.append((x, -a, z1)); rx.append((y, -a, z2))
    tx, rx = np.array(tx), np.array(rx); off = np.abs(tx[:, 0] - rx[:, 0]); mid = (tx[:, 0] + rx[:, 0]) / 2; H = np.zeros((len(tx), len(f)), complex); s, m = (tx[:, 2] + rx[:, 2]), (tx[:, 2] - rx[:, 2])
    def slab(cos, eps, t, loss): p = np.sqrt(eps - 1 + cos ** 2); q = (cos - p) / (cos + p); e = np.exp(-1j * np.outer(2 * p * t, k) - 2 * loss / 8.686); return q[:, None] * (1 - e) / (1 - q[:, None] ** 2 * e), (1 - q[:, None] ** 2) * np.exp(-1j * np.outer(p * t - cos * t, k) - loss / 8.686) / (1 - q[:, None] ** 2 * e)
    def add(D, v, refl, thru, loss=1.):
        j = r.normal() * mm / 1e3; L = np.sqrt(off ** 2 + v ** 2 + 4 * (a + D + j) ** 2); cos = 2 * (a + D) / L; ro, to = slab(cos, 3.2, .2, 7.); ri, ti = slab(cos, 3.5, .1, 2.5); w = np.ones((len(L), 1), complex)
        for q in refl: w = w * {"o": ro, "i": ri, "g": ro}[q]
        for q in thru: w = w * (to ** 2 if q == "o" else np.where(q(mid)[:, None], ti ** 2, 1))
        if isinstance(loss, str): sn = np.abs(v) / L; eps, t = dict(ground=(15., None), gypsum=(2.73, .0125), ceiling=(5.24, .2))[loss]; w = w * np.stack([sheet(k * C0 / 2 / np.pi, q, eps, t) for q in np.unique(sn.round(4))])[np.unique(sn.round(4), return_inverse=True)[1]] * (10 ** (-2.4 * (np.degrees(np.arcsin(sn)) / 65) ** 2 / 2))[:, None]
        return w * np.exp(-1j * np.outer(L, k)) / L[:, None]
    def edge(Lh, at, direct, over):
        """How much of a copy the garden wall (top at gtop) sends back, or lets over it: half plane at every meeting point, height of the ray there from the unfolded path. Lh: path length on the flat, at: meeting points along it."""
        if gtop is None: return 1.
        from scipy.special import fresnel; w = 1.
        for u in at:
            h = np.abs(tx[:, 2] + ((rx[:, 2] if direct else -rx[:, 2]) - tx[:, 2]) * u / Lh); s_, c_ = fresnel((gtop - h)[:, None] * np.sqrt(k / np.pi * (1 / u + 1 / (Lh - u)))); e = (1 + 1j) / 2 * ((c_ + .5) - 1j * (s_ + .5)); w = w * (1 - e if over else e)
        return w
    way = {} if gtop is None else {g: (2 * a + 2 * g, [a + g], 0), g - a: (2 * g, [g - a], 0), 2 * g: (2 * a + 4 * g, [a + g, a + 3 * g], 0), **({n: (2 * a + 2 * n, [a + g, a + 2 * n - g], 1), n - a: (2 * n, [g - a, 2 * n - g - a], 1), 2 * n - a: (4 * n, [g - a, 2 * n - g - a, 2 * n + g - a, 4 * n - g - a], 1)} if n else {})}
    fade = lambda D, direct: 1. if gtop is None else edge(way[D][0], way[D][1], direct, way[D][2])
    H += add(0, m, "o", []) + (0 if "ground of outer wall" in off else add(0, s, "o", [], "ground"))
    for D, refl in () if "garden wall and neighbour copies" in off else ((g, "og"), (g - a, "oog"[:2]), (2 * g, "oogg")) + (((n, "oo"), (n - a, "oo"), (2 * n - a, "oooo")) if n else ()): H += add(D, m, refl, []) * fade(D, True) + add(D, s, refl, [], "ground") * fade(D, False)
    for D, p, q in walls:
        on = ((mid > p) & (mid < q))[:, None]; th = ["o"] + [(lambda u, w=w: (u > w[1]) & (u < w[2])) for w in walls if w[0] < D - .1]; up = s / 2 > gyp; H += on * (add(D, m, "i", th) + (0 if "ground of inner walls" in off else add(D, s, "i", th, "ground")) + (0 if "bounce between outer and inner wall" in off else add(2 * D - .2, m, "ioi", th)) + add(D, 2 * gyp - s, "i", th, "gypsum") + up[:, None] * add(D, 2 * H_CEIL - s, "i", th, "ceiling") + (0 if "garden wall and neighbour copies" in off else add(D + g, m, "iog", th)))
    H += 10 ** (noise / 20) * np.abs(H).mean() * (r.normal(size=H.shape) + 1j * r.normal(size=H.shape)); x, d, ZZ, S = Z.profile(H, tx, rx, f, a, W, 8.); S, x = E.wide(S, x); return S, x, d, Z.EDGES / 1e9, ZZ


if __name__ == "__main__":
    if sys.argv[1] == "made":
        os.environ.setdefault("VILLA", "G501"); os.environ["HARD"] = "1"; A = dict(g=3.04, a=2.79, n=6.34); walls = [(1.9, 0, 6.), (1.4, 8., 15.), (3.2, 0, 15.)]
        for name, z, mm in (("low row, all exact", (2., 2.3), 0), ("low row, NO inner walls in the record", (2., 2.3), 0), ("high row, all exact", (2.9, 3.2), 0), ("low row, every echo wrong by 5 mm", (2., 2.3), 5), ("low row, every echo wrong by 20 mm", (2., 2.3), 20)):
            S, x, d, f, Z = made([] if "NO" in name else walls, z=z, mm=mm, **A); R = Record(S, x, d, f, A["a"], Z); print("MADE UP,", name, S.shape, flush=True); test(R, walls, A["g"], A["n"], draws=6)
    else:
        prof, v, side, row = sys.argv[2:6]; H = E.house(v); ax = next(a for a, q in E.AX.items() if side in q); D = H["DEPTH"] if ax == "x" else H["W"]; q = np.load(f"{prof}/{v}_{E.SCANS[side][0]}.npz"); lo, hi = E.ROWS[row]; m = (q["z"][:, 0] >= lo - .01) & (q["z"][:, 1] <= hi + .01); S, x = E.wide(q["S"][m], q["x"]); R = Record(S, x, q["d"], q["f"], float(q["dist"]), q["z"][m].astype(float))
        W = [((t if side in ("front", "west") else D - t) - .05, p, e) for t, sp in H["T"][ax] for p, e in sp]; W = [w for w in W if w[0] < 4.]; print(f"{v} {side}, {row} row, TRUE PLAN USED, not a result; rays {q['rays']}, short_bounces {q['short_bounces'] if 'short_bounces' in q else 'MISSING'}; walls under 4 m: {[(round(w[0], 2), round(w[1], 1), round(w[2], 1)) for w in W]}"); test(R, W, H["GAPS"][side], H["NB"].get(side))
