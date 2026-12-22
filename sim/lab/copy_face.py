"""Take the neighbour's copies out with a simple picture of his face: plain wall, windows, nothing beyond his ends. Simulated. No plan of either house, only his distance and the walking distance.
Measured on G501 (2026-12-22): both copies have the tone pattern of the own wall echo, and N = one number x N-a for the whole side (rest -15 to -21 dB on the other side). Face at a place = what lies in the Fresnel zone there. Every tone has a free number for his wall and one for his windows, per height pair, for the whole side, the SAME for both copies (link "own": the number between them from this side; "dev": from G501, a property of the antenna; "no": each copy its own, first version).
known: his ends and ground floor windows given (measured by eye or camera), every edge off by that many metres, sign at random; only the strengths are fitted.
Ends and windows are searched one after the other. One is kept only if the rest gets smaller by NEED in BOTH copies over its places: a real inner wall lies in one copy only.
Usage: VILLA=G501 python sim/lab/copy_face.py [need ...]"""
import sys; sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, copy_rest
from copy_swap import *; from scipy.special import fresnel
class Side2(Side):
    """The same for the 2.9/3.2 m rows"""
def high(side):
    """Side for the high rows: own low rows swapped for the high ones"""
    fn = f"results/oneside/around/profile/{v}_{side}.npz"; q = dict(np.load(fn)); hi = q["z"].max(1) > 2.5; q["z"], q["S"] = q["z"][hi] - .9, q["S"][hi]; old = np.load; bh = V.BOUNDARY_H; np.load = lambda *a, **k: q; V.BOUNDARY_H = bh - .9      # heights moved down by 0.9 m together with the garden wall, only so that Side takes these rows
    try: s = Side(side)
    finally: np.load = old; V.BOUNDARY_H = bh
    return s
def edge(x, e, F, l):
    """Share of the Fresnel zone on the right of edge e: places x edges x tones. l: 1 / (1/way in + 1/way out)"""
    u = (x[:, None, None] - e[None, :, None]) * np.sqrt(2 * F[None, None] / C0 / l); S_, C_ = fresnel(u); return (C_ + .5 + 1j * (-1) * (S_ + .5)) / (1 - 1j)      # 0 far left of the edge, 1 far right
DEV = "results/oneside/around/v10/copy_link_G501.npy"
def link_of(s, A, B, good):
    """The number between the copies: N = c x N-a x way there / way here. Robust over the even places, one per height pair"""
    N, a = s.nb["d"], s.a; out = []
    for X, Y in zip(A[:, good] * N / (N + a), B[:, good]):
        nx = np.linalg.norm(X, axis=(1, 2)) + 1e-30; nx = np.maximum(nx, .1 * np.median(nx)); r = 1 / nx ** 2
        for _ in range(12): c = (r[:, None, None] * X.conj() * Y).sum() / (r[:, None, None] * np.abs(X) ** 2).sum(); e = np.linalg.norm(Y - c * X, axis=(1, 2)) / nx; r = 1 / nx ** 2 / np.maximum(e, .3 * np.median(e))
        out.append(c)
    return np.array(out)
def face(s, S, need=.3, link="own", known=None, most=4, thin=6, say=False):
    if not s.nb or s.garden or "N-a" not in s.copies or "N" not in s.copies: return s.now_of(S)
    x, F = s.x, s.F; R = outer(S, s.d, F); R = R / np.median(np.abs(R)); bad = uneven(S, s.d); N, a = s.nb["d"], s.a; cop = (("N-a", R, 1 / (1 / (N + a) + 1 / (N - a))), ("N", R, (N + a) / 2)); Y = [tone(s, S, s.copies[k]) for k, _, _ in cop]
    e = np.arange(-1., x[-1] + 1.05, .1); given = None
    if known is not None:
        n = next(w for w in V.BEHIND if w["name"] == f"next_{s.side[0]}"); W = sorted(w[:2] for w in n["windows"] if w[2] < 2.6 and w[1] > s.nb["a"] and w[0] < s.nb["b"] and w[1] > -2 and w[0] < x[-1] + 2); e = np.array([s.nb["a"], s.nb["b"]] + [q for w in W for q in w]); e = e + known * np.random.default_rng(3).choice([-1, 1], len(e)); given = (0, 1, [(2 + 2 * i, 3 + 2 * i) for i in range(len(W))])
    st = [np.stack([edge(x, e, F[:, b], l) for b in range(4)], -1) for _, _, l in cop]; one = np.ones((len(x), 1, *F.shape), complex); good = ~bad; c0 = np.ones(len(S)) if link == "no" else (np.load(DEV) if link == "dev" else link_of(s, *Y, good)) * N / (N + a); Y[1] = Y[1] / c0[:, None, None, None]
    def design(m, t=slice(None)):
        """m: (left end, right end, [windows]) as edge numbers, None = none -> per copy (wall part, window part)"""
        out = []
        for E in st:
            E = E[:, :, t]; w = one[:, 0, t] * (1 if m[0] is None else 0) + (0 if m[0] is None else E[:, m[0]]) - (0 if m[1] is None else E[:, m[1]]); g = sum((E[:, p] - E[:, q] for p, q in m[2]), 0 * w); out.append((w - g, g))
        return out
    def solve(m, t=slice(None), full=False):
        """Rest per copy and place (over the places that are even), or the copies themselves"""
        dz = design(m, t); r0 = R[:, :, t]; n0 = np.linalg.norm(r0, axis=(2, 3)); two = bool(m[2])
        def one_fit(ys, dd):
            """Copies stacked one behind the other as if they were more places"""
            y = np.concatenate([q[:, good] for q in ys], 1); c = [np.concatenate([(r0 * d[j][None])[:, good] for d in dd], 1) for j in range(1 + two)]; n = np.concatenate([n0[:, good]] * len(ys), 1); r = 1 / n
            for _ in range(6):
                W = (r ** 2)[..., None, None]; G = np.array([[(W * p.conj() * q).sum(1) for q in c] for p in c]); b = np.array([(W * p.conj() * y).sum(1) for p in c])
                if not two: z = b / (G[0] + 1e-9 * G[0].real.max())
                else: g0 = 1e-2 * G[0, 0].real; A, D_ = G[0, 0].real + 1e-3 * g0, G[1, 1].real + g0; B = G[0, 1]; det = A * D_ - np.abs(B) ** 2; z = np.array([(D_ * b[0] - B * b[1]) / det, (A * b[1] - B.conj() * b[0]) / det])
                u = np.linalg.norm(y - sum(z[j][:, None] * c[j] for j in range(len(c))), axis=(2, 3)) / n; r = 1 / n / np.sqrt(np.maximum(u, .3 * np.median(u)) + 1e-12)
            return z, np.split(u, len(ys), 1)
        ys = [q[:, :, t] for q in Y]
        if link == "no": q = [one_fit([a_], [b_]) for a_, b_ in zip(ys, dz)]; zs, us = [p[0] for p in q], [p[1][0] for p in q]
        else: z, us = one_fit(ys, dz); zs = [z, z]
        if full: return [sum(z[j][:, None] * r0 * d[j][None] for j in range(1 + two)) * (c0[:, None, None, None] if i else 1) for i, (z, d) in enumerate(zip(zs, dz))]
        res = []
        for u in us: q = np.full(len(x), np.nan); q[good] = np.sqrt((u ** 2).mean(0)); res.append(q)
        return res
    t = slice(thin // 2, None, thin); m = given or (None, None, []); now = solve(m, t); log = []
    def gain(new, old, on): on = on & good; return min(1 - np.nansum(p[on]) / np.nansum(q[on]) for p, q in zip(new, old)) if on.sum() > 3 else -9
    total = lambda q: sum(np.nansum(u) / np.nansum(u0) for u, u0 in zip(q, first)); first = now
    for _ in range(0 if given else most + 2):
        best = None; L = []
        if m[0] is None: L += [((i, m[1], m[2]), x < e[i] + .3) for i in range(12, len(e) // 2, 2)]
        if m[1] is None: L += [((m[0], i, m[2]), x > e[i] - .3) for i in range(len(e) // 2, len(e) - 12, 2)]
        if len(m[2]) < most: L += [((m[0], m[1], m[2] + [(i, i + w)]), (x > e[i] - .2) & (x < e[i + w] + .2)) for w in (6, 10, 14, 20, 28) for i in range(4, len(e) - w - 4, 2) if all(i > q + 2 or i + w < p - 2 for p, q in m[2])]
        for c, on in L:
            new = solve(c, t)
            if gain(new, now, on) > need and (best is None or total(new) < best[0]): best = (total(new), c, new, on)
        if best is None: break
        _, m, now_, on = best; g0 = gain(now_, now, on)
        for _ in range(4):                                                                                # edges moved one step at a time
            T = []
            for d1 in (-1, 0, 1):
                for i in range(2): T += [((m[0] + d1, m[1], m[2]) if i == 0 else (m[0], m[1] + d1, m[2]))] if d1 and m[i] is not None else []
                for j, (p, q) in enumerate(m[2]):
                    for h in ((d1, 0), (0, d1)): T += [(m[0], m[1], m[2][:j] + [(p + h[0], q + h[1])] + m[2][j + 1:])] if d1 and p + h[0] >= 0 and q + h[1] < len(e) and q + h[1] - p - h[0] > 3 else []
            z = min(((total(solve(c, t)), n) for n, c in enumerate(T)), default=(9e9, 0))
            if z[0] >= total(now_) - 1e-4: break
            m = T[z[1]]; now_ = solve(m, t)
        now = now_; log.append(round(float(g0), 2))
    if say: print(f"  need {need}, link {link}, known {known}: ends {[None if i is None else round(float(e[i]), 1) for i in m[:2]]}, windows {[(round(float(e[p]), 1), round(float(e[q]), 1)) for p, q in sorted(m[2])]}, gains {log}", flush=True)
    M = solve(m, full=True); return S - sum(put(s, P, s.copies[k]) for (k, _, _), P in zip(cop, M))
def ways(s, sets): w = {"now": s.now_of}; w.update({(f"known {k * 100:.0f} cm {l}" if k is not None else f"face {q} {l}"): (lambda S, q=q, l=l, k=k: face(s, S, q, l, k)) for q, l, k in sets}); return w
if __name__ == "__main__":
    sets = [((float(q.split(",")[0]), q.split(",")[1], None) if q[0] != "k" else (0., q.split(",")[1], float(q.split(",")[0][1:]))) for q in sys.argv[1:]]; rows = high if v == "G501" else Side; T = []; link = lambda s: link_of(s, tone(s, s.S, s.copies["N-a"]), tone(s, s.S, s.copies["N"]), ~uneven(s.S, s.d))
    if v == "G501": np.save(DEV, np.mean([link(rows(q)) for q in ("east", "back")], 0))
    for side in ("west", "east", "back"):
        s = rows(side)
        if not s.nb or s.garden: print(v, side, "no neighbour copy in this row"); continue
        n = next(w for w in V.BEHIND if w["name"] == f"next_{side[0]}"); print(f"{v} {side}: his ends {s.nb['a']}, {s.nb['b']}, his windows {[tuple(np.round(w[:4], 1).tolist()) for w in n['windows']]} (plan, only to compare); link", np.round(link(s), 3), "G501", np.round(np.load(DEV), 3), flush=True)
        for q, l, k in sets: face(s, s.S, q, l, k, say=True)
        T.append(judge(s, ways(s, sets)))
    print("\nALL SIDES, mean over sides and the two copies: middle, 90 %, wall loses")
    for k in T[0]: q = np.array([r[:5] for t in T for r in t[k].values()]); print(f"  {k:16s} {q[:, 0].mean():6.1f} {q[:, 1].mean():6.1f} {q[:, 2].mean():5.1f}, whole-side wall {q[:, 3].mean():5.1f}, ghost {np.nanmax(q[:, 4]):5.1f}")
