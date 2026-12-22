"""Method 5, walls fitted together with the shell and with each other. Simulated.
Every place is divided by the outer wall's own echo there, so the pictures of all members are the same at every place and all matrices are made once. The shell (outer wall over the ground, garden wall and neighbour copies) stays free per height pair and is fitted TOGETHER with the walls (its part is projected out of record and walls alike), so it can not swallow a wall unseen.
A wall is ONE unknown per band part for all height pairs and rows: own echo with ceiling, and ground partner with calculated strength and phase. The phase of the partner against its own wall hardly depends on the depth.
Single: best wall alone. Pair: the best two walls together. Evidence of a depth = what the best pair with it explains beyond the best pair without it (0.2 m around it left out).
Usage: PYTHONPATH=sim:sim/lab python lines5_joint.py made"""
import os, sys, numpy as np, lines5_family as L
from up_subtract import pic
STEP = .04


class Joint:
    def __init__(J, R, g, n, top=4., keep=None, rigid=True, bounce=False, shell_tied=False, gtop=2.57):
        J.R = R; J.Ds = np.arange(.4, top + 1e-9, STEP); near = np.flatnonzero((R.d > .35) & (R.d < top + 1.2))[::3]; ks = [k for k in range(len(R.z)) if keep is None or keep(R.z[k])]; F = R.F; J.Y, J.T = [], []; SH, two = [], []; fam = [(0., 1)] + [q for k in (1, 2) for q in ((k * g, 2 * k), (k * g - R.a, 2 * k)) if q[0] > .1] + ([(n, 3), (n - R.a, 2), (2 * n - R.a, 4)] if n else []); fam = [q for q in fam if q[0] < top + 2]; md = np.median(np.abs(R.v), axis=1, keepdims=True); J.ok = (np.abs(R.v) > .5 * md).all((0, 2))          # places behind a window or door of the outer wall are left out
        D2 = lambda q, D: pic(R.w * q * np.exp(-4j * np.pi * F * D / L.C0), R.d, F)[near]
        eps = R.slab[0]; cross = lambda c: np.exp(-4j * np.pi * F / L.C0 * .2 * ((np.sqrt(eps - 1 + c * c) - c) - (np.sqrt(eps) - 1)))                   # extra delay in the outer wall for a slanted path
        for k in ks:
            z = R.z[k]; s = z.mean(); y = R.S[k][:, near] / np.where(np.abs(R.v[k]) > 0, R.v[k], 1)[:, None]; Sh = [D2(L.face(F, *R.slab, .2, c) ** o / .3 ** (o - 1), D) for D, o, c in L.shell(g, R.a, n, *z, top + 2)]; W = []
            for D in J.Ds:
                q = R.a + D; Q = np.hypot(q, s); m = np.hypot(q, (z[0] - z[1]) / 2) - R.a; own = L.face(F, 3.3, 2.5, .1, 1.) * L.ceiling(F, q, s); gr = L.face(F, 3.3, 2.5, .1, q / Q) * L.sheet(F, s / Q, 15., None) * q / Q * 10 ** (-2.4 * (np.degrees(np.arctan2(s, q)) / 65) ** 2 / 2) * cross(q / Q); a, b = D2(own, m + L.LATE), D2(gr, Q - R.a + L.LATE); W.append(np.stack(([a + b] if rigid else [a, b]) + ([D2(L.face(F, 3.3, 2.5, .1, 1.) ** 2 * L.face(F, *R.slab, .2, 1.) * 3, 2 * D - .2 + L.LATE)] if bounce else [])))
            W = np.array(W); J.Y.append(y); J.T.append(W); SH.append(Sh); two.append([D2(L.face(F, *R.slab, .2, 1.) ** o / .3 ** (o - 1), np.hypot(R.a + q, (z[0] - z[1]) / 2) - R.a) + D2(L.face(F, *R.slab, .2, (R.a + q) / np.hypot(R.a + q, s)) ** o / .3 ** (o - 1) * L.sheet(F, s / np.hypot(R.a + q, s), 15., None) * (R.a + q) / np.hypot(R.a + q, s) * 10 ** (-2.4 * (np.degrees(np.arctan2(s, R.a + q)) / 65) ** 2 / 2), np.hypot(R.a + q, s) - R.a) for q, o in fam])
        if rigid: J.T = np.concatenate(J.T, 2)                                                       # depth, unknown, sample, band
        else: K = len(ks); J.T = np.concatenate([np.concatenate([t if j == k else 0 * t for j in range(K)], 1) for k, t in enumerate(J.T)], 2)
        J.Y = np.concatenate(J.Y, 1); K, nd = len(ks), len(near); J.T0 = J.T.copy(); J.T = J.T.copy()
        # shell columns over all pairs: free = every member of every pair by itself; tied = a copy and its ground partner are one unknown for all pairs under the garden wall's top and one for all above it
        if shell_tied == "below":                                                                    # tied only for pairs under the garden wall's top (gtop, by tape); above it the copy fades and its ground partner does not, so there every member is free
            low = [R.z[k].max() < gtop for k in ks]; cols = [np.concatenate([two[k][m] * low[k] for k in range(K)]) for m in range(len(fam))] * any(low) + [np.concatenate([c if q == k else 0 * c for q in range(K)]) for k in range(K) if not low[k] for c in SH[k]]
        elif shell_tied: cols = [np.concatenate([two[k][m] if (R.z[ks[k]].max() < gtop) == lowrow else 0 * two[k][m] for k in range(K)]) for m in range(len(fam)) for lowrow in (True, False)]
        else: cols = [np.concatenate([c if q == k else 0 * c for q in range(K)]) for k in range(K) for c in SH[k]]
        for b in range(4): U, sv, _ = np.linalg.svd(np.stack([c[:, b] for c in cols], 1), full_matrices=False); U = U[:, sv > (.01 if shell_tied else .03) * sv[0]]; J.Y[..., b] -= (J.Y[..., b] @ U.conj()) @ U.T; J.T[..., b] -= (J.T[..., b] @ U.conj()) @ U.T
        J.Y[~J.ok] = 0; J.nd = nd
        n_, m = J.T.shape[:2]; J.A = [np.einsum("isb,jtb->isjtb", x.conj(), x) if 0 else None for x in ()]; J.G = np.einsum("isqb,jtqb->isjtb", J.T.conj(), J.T, optimize=True); J.m = m
        J.i, J.j = np.triu_indices(n_, 4); J.inv1, J.inv2 = [], []
        for b in range(4):
            t = np.einsum("isis->i", J.G[..., b]).real.mean() / m; reg = 1e-2 * t * np.eye(m); J.inv1.append(np.linalg.inv(J.G[np.arange(n_), :, np.arange(n_), :, b] + reg)); g_ = np.block([[J.G[J.i, :, J.i, :, b], J.G[J.i, :, J.j, :, b]], [J.G[J.j, :, J.i, :, b], J.G[J.j, :, J.j, :, b]]]) + 1e-2 * t * np.eye(2 * m); J.inv2.append(np.linalg.inv(g_))
    def run(J, half):
        """half: half length of wall summed with phase, m. -> (E1 (place, depth), E2 (place, pair), whole (place))"""
        w = (np.abs(J.R.x[:, None] - J.R.x) <= half + .01) * J.ok; w = w / np.maximum(w.sum(1, keepdims=True), 1); y = np.tensordot(w, J.Y, 1); B = np.einsum("isqb,pqb->pisb", J.T.conj(), y, optimize=True); E1 = E2 = 0
        for b in range(4): c = B[..., b]; E1 = E1 + np.einsum("pis,ist,pit->pi", c.conj(), J.inv1[b], c, optimize=True).real; c = np.concatenate([c[:, J.i], c[:, J.j]], 2); E2 = E2 + np.einsum("pis,ist,pit->pi", c.conj(), J.inv2[b], c, optimize=True).real
        return E1, E2, (np.abs(y) ** 2).sum((1, 2))
    def evidence(J, E2):
        n = len(J.Ds); out = np.zeros((len(E2), n))
        for k in range(n): own = (J.i == k) | (J.j == k); far = (np.abs(J.i - k) > 5) & (np.abs(J.j - k) > 5); out[:, k] = E2[:, own].max(1) - E2[:, far].max(1)
        return out


def rate(J, walls, half, tol=.09):
    """Share of places where the wall is among the walls picked, and where it beats 95 % of the wrong depths of its place; by number of walls in front. single: strongest depth, then strongest one 0.2 m or more away. pair: best two together."""
    E1, E2, all_ = J.run(half); ev = J.evidence(E2); r = {}
    for p, x in enumerate(J.R.x):
        on = sorted(w[0] for w in walls if w[1] + .3 < x < w[2] - .3)
        if not J.ok[p] or not 1 < x < J.R.x[-1] - .8 or not on: continue
        tr = [D + .087 * k for k, D in enumerate(on)]; e = E1[p].copy(); s = [J.Ds[e.argmax()]]; e[np.abs(J.Ds - s[0]) < .2] = -1; s.append(J.Ds[e.argmax()]); q = E2[p].argmax(); q = J.Ds[[J.i[q], J.j[q]]]; wrong = np.min([np.abs(J.Ds - t) for t in tr], 0) > .2
        for k, t in enumerate(tr): h = np.abs(J.Ds - t) < tol; r.setdefault(k, []).append((min(abs(np.array(s) - t)) < tol, min(abs(q - t)) < tol, E1[p][h].max() > np.percentile(E1[p][wrong], 95), ev[p][h].max() > np.percentile(ev[p][wrong], 95)))
    return {k: (*np.mean(v, 0), len(v)) for k, v in r.items()}


def side_first(v):
    """From the plan alone: metres of inner wall by the smallest number of inner walls in front, over both sides."""
    import lines4_echo as E; H = E.house(v); c = np.zeros(6)
    for a in "xy":
        for t, sp in H["T"][a]:
            for p, q in sp:
                for u in np.arange(p + .05, q, .1): o = [w[0] for w in H["T"][a] if any(b < u < e for b, e in w[1])]; c[min(sum(z < t for z in o), sum(z > t for z in o))] += .1
    return c


if __name__ == "__main__":
    os.environ.setdefault("VILLA", "G501"); os.environ["HARD"] = "1"; A = dict(g=3.04, a=2.79, n=6.34); ROW = dict(foot=(.35, .65), low=(1.5, 1.8), mid=(2., 2.3), high=(2.9, 3.2)); L.GYP[0] = 2.8
    for v in ("G501", "G502"): c = side_first(v); print(f"{v}, from the plan: {c.sum():.1f} m of inner wall, first in line from its better side {c[0] / c.sum():.3f}, one in front {c[1] / c.sum():.3f}, more {c[2:].sum() / c.sum():.3f}", flush=True)
    for spot, D2 in (("second wall at 2.5 m, clear of the shell", 2.5), ("second wall at 3.2 m, ON the ground partner of the garden wall copy", 3.2)):
        walls = [(1.9, 0, 6.), (1.4, 8., 15.), (D2, 0, 15.)]
        for name, mm in (("exact", 0), ("5 mm error", 5)):
            q = [L.made(walls, z=z, mm=mm, seed=i, **A) for i, z in enumerate(ROW.values())]; S, x, d, f = np.concatenate([u[0] for u in q]), *q[0][1:4]; R = L.Record(S, x, d, f, A["a"], np.concatenate([u[4] for u in q]).astype(float)); print(f"\nMADE UP, {spot}, {name}. Picked = among the two walls chosen | over = beats 95 % of the wrong depths of its place", flush=True)
            for rn, keep in (("row 2.0/2.3 only", lambda z: 1.95 < z[0] and z[1] < 2.4), ("rows 2.0/2.3 and 2.9/3.2", lambda z: z[0] > 1.95), ("all four rows", None)):
                for how, rigid in (("partner free", False), ("partner tied", True)):
                    J = Joint(R, A["g"], A["n"], keep=keep, rigid=rigid)
                    for ln, half in (("one place", 0.), ("1 m", .5), ("2 m", 1.)):
                        if not rigid and half != 1.: continue
                        r = rate(J, walls, half); print(f"  {rn:25s} {how}, {ln:9s} | " + " | ".join(f"{'FIRST ' if k == 0 else 'SECOND'} picked: single {v[0]:.2f}, pair {v[1]:.2f}; over: single {v[2]:.2f}, pair {v[3]:.2f} ({v[4]})" for k, v in r.items()), flush=True)
