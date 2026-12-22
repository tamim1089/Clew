"""Method 5, evidence per place and depth. After the shell is taken out (lines5_family.py), a wall with its whole family is laid at every depth at every place and fitted over 1.8 m of wall. Simulated.
free: every member has its own strength and phase. bounded: ground, ceiling and garden wall partners must be within RANGE dB of what the wall's own echo predicts (dry ground eps 15, ceiling slab eps 5.24 of 0.2 m, spreading, antenna pattern); a partner outside is set to the edge of the range, so it explains less or adds error.
Chance level per place: the same number at all wrong depths of that place (0.3 m or more from every true wall there). The true plan is used to judge only.
Usage: PYTHONPATH=sim:sim/lab python lines5_place.py made | real <profile folder> <villa> <side> <low|high>"""
import os, sys, numpy as np, lines4_echo as E, lines5_family as L
from scipy.ndimage import uniform_filter1d as uf
RANGE, STEP, TOP = 6., .04, 4.; dB = lambda p: 10 * np.log10(np.maximum(p, 1e-30))


def expected(D, g, a, z1, z2, b):
    """Strength of each partner over the wall's own echo without a ceiling, in the order of lines5_family.kin: own, ground, +g, +g-a."""
    f = np.linspace(1.6e9, 4.8e9, 5)[b] + np.linspace(0, .8e9, 20); s = (z1 + z2) / 2; L0 = 2 * (a + D); Q = np.hypot(a + D, s); ro = .33; return [1., np.abs(L.sheet(f, s / Q, 15., None)).mean() * L0 / (2 * Q) * 10 ** (-2.4 * (np.degrees(np.arctan2(s, a + D)) / 65) ** 2 / 2), ro * ro * L0 / (L0 + 2 * g), ro * L0 / (L0 + 2 * (g - a))]


def scan(R, g, n, half=.9, others=()):
    """others: walls already known, taken out with their families together with the shell. -> (depths, {free, bounded, tied: explained dB (place, depth)}, own level, rest under the outer wall dB). tied: one strength and phase per band part for ALL height pairs, with the ceiling pattern of lines5_family.GYP built in."""
    al = np.ones(len(R.x), bool); M0 = [[(*q, al) for q in L.shell(g, R.a, n, *z, TOP + 1.5)] + [(*q, (R.x > p) & (R.x < e)) for D, p, e in others for q in L.kin(D, L.LATE, g, R.a, *z, TOP + 1.5)] for z in R.z]; Q, d = L.left(R, M0, .4, TOP + 1.); Ds = np.arange(.4, TOP + 1e-9, STEP); W = 2 * int(round(half / .2)) + 1; run = lambda q: uf(q.real, W, axis=0) * W + (1j * uf(q.imag, W, axis=0) * W if np.iscomplexobj(q) else 0)
    out = {k: np.zeros((len(R.x), len(Ds))) for k in ("free", "bounded", "tied")}; own = np.zeros((len(R.x), len(Ds))); ref = np.sqrt((np.abs(R.S[:, :, np.abs(R.d) < .15]) ** 2).max(2).mean((0, 2))); ref = np.maximum(uf(ref, 9), 1e-15)
    gain = lambda c, B, G: 2 * (c.conj() * B).sum(1).real - np.einsum("pm,pmn,pn->p", c.conj(), G, c).real
    def held(c, c0, e, B, G):
        """Partners set to within RANGE of what c0 predicts, the wall's own strength may give way to them."""
        best = None
        for s in (.5, .7, 1., 1.4): m = np.abs(c); lim = np.abs(c0[:, None]) * s * e; q = np.where(m > 0, c / np.maximum(m, 1e-30), 1) * np.clip(m, lim * 10 ** (-RANGE / 20), lim * 10 ** (RANGE / 20)); q[:, 0] = c0 * s; v = gain(q, B, G); best = v if best is None else np.maximum(best, v)
        return best
    for j, D in enumerate(Ds):
        Y0 = np.zeros(len(R.x)); G0 = {k: np.zeros(len(R.x)) for k in out}; lev = 0
        for b in range(4):
            P = []
            for k, z in enumerate(R.z):
                KK = L.kin(D, L.LATE, g, R.a, *z, d[-1] - .1); r = np.min([np.abs(d - q[0]) for q in KK], 0) < .25; i_ = np.array([np.abs(R.d - q).argmin() for q in d[r]]); A = np.stack([R.moved(k, *q)[:, i_, b] for q in KK], -1); y = Q[k][:, r, b]; Y0 += run((np.abs(y) ** 2).sum(1)); B, G = run(np.einsum("pdm,pd->pm", A.conj(), y)), run(np.einsum("pdm,pdn->pmn", A.conj(), A)); t = np.trace(G, axis1=1, axis2=2).real / len(KK)
                c = np.linalg.solve(G + (1e-2 * t[:, None, None] + 1e-30) * np.eye(len(KK)), B[..., None])[..., 0]; P.append((c, B, G, np.array(expected(D, g, R.a, z[0], z[1], b))[:len(KK)])); G0["free"] += gain(c, B, G); G0["bounded"] += held(c, c[:, 0], P[-1][3], B, G); lev = lev + np.abs(c[:, 0]) ** 2 / 4 / len(R.z)
            w = np.array([q[2][:, 0, 0].real for q in P]); c0 = (w * np.array([q[0][:, 0] for q in P])).sum(0) / np.maximum(w.sum(0), 1e-30); G0["tied"] += sum(held(c, c0, e, B, G) for c, B, G, e in P)
        for k in out: out[k][:, j] = np.where(G0[k] >= 0, -dB(np.maximum(1 - G0[k] / Y0, 1e-3)), -dB(np.maximum(1 - G0[k] / Y0, 1)))
        own[:, j] = dB(lev)
    i_ = np.array([np.abs(d - (q + L.LATE)).argmin() for q in Ds]); return Ds, out, own, dB((np.abs(Q[:, :, i_]) ** 2).mean((0, 3))) - dB(ref ** 2)[:, None]


def judge(R, walls, g, n, say=print, others=(), only=None):
    """others: walls taken out first; only: judge just these."""
    h = L.GYP[0]; Ds, S, own, rest = scan(R, g, n, others=others); L.GYP[0] = None; flat = scan(R, g, n, others=others)[1]["tied"]; L.GYP[0] = h; S["pattern"] = S["tied"] - flat; S["tied+pattern"] = S["tied"] + S["pattern"]; T = np.zeros(rest.shape, np.int8); order = np.zeros(rest.shape, int)
    for i, x in enumerate(R.x):
        on = sorted(D for D, p, q in walls if p + .3 < x < q - .3); mine = [only is None or any(D == w[0] and w[1] < x < w[2] for w in only) for D in on]; edge = [D for D, p, q in walls if p - .9 < x < q + .9]
        for D in edge: T[i, np.abs(Ds - D) < .3] = -1
        for k, D in enumerate(on):
            if not mine[k]: continue
            T[i, np.abs(Ds - D - .087 * k) <= .06] = 1; order[i, np.abs(Ds - D - .087 * k) <= .06] = k + 1
    ok = (R.x > .8) & (R.x < R.x[-1] - .7); T[~ok] = -1; say(f"  rest after the shell, dB under the outer wall: empty places middle {np.median(rest[T == 0]):.0f}, 95 % under {np.percentile(rest[T == 0], 95):.0f} | own echo at true walls " + ("; ".join(f"{k - 1} in front {np.median(own[order == k]):.0f} ({(order == k).any(1).sum()} places)" for k in (1, 2, 3) if (order == k).any()) or "none") + f" | same number at empty places {np.median(own[T == 0]):.0f}, 95 % under {np.percentile(own[T == 0], 95):.0f}")
    res = {}
    for name, q in S.items():
        auc, over, near = {}, {}, []
        for i in np.flatnonzero(ok):
            C = q[i][T[i] == 0]
            if len(C) < 20: continue
            for k in np.unique(order[i][order[i] > 0]): v = q[i][order[i] == k].max(); C3 = np.convolve(C, np.ones(1), "same"); auc.setdefault(k, []).append((C3 < v).mean()); over.setdefault(k, []).append(v > np.percentile(C3, 95))
        res[name] = {k: (np.mean(auc[k]), np.mean(over[k]), len(auc[k])) for k in auc}; say(f"  {name:12s} true depth beats the wrong depths of the same place: " + ("; ".join(f"{k - 1} in front {a:.2f}, over their 95 % line {o:.2f} ({n_} places)" for k, (a, o, n_) in res[name].items()) or "no true wall") + f" | explained at wrong depths middle {np.median(q[T == 0]):.1f} dB, 95 % {np.percentile(q[T == 0], 95):.1f} dB")
    return res


def walls_of(H, side):
    ax = next(a for a, q in E.AX.items() if side in q); D = H["DEPTH"] if ax == "x" else H["W"]; return [w for w in (((t if side in ("front", "west") else D - t) - .05, p, e) for t, sp in H["T"][ax] for p, e in sp) if w[0] < TOP]


if __name__ == "__main__":
    def full(R, W, g, n):
        judge(R, W, g, n)
        for w in sorted(W):
            print(f"  -- wall {w[0]:.2f} m deep, {w[1]:.1f} to {w[2]:.1f} m, judged after the OTHER true walls are taken out (best case):"); judge(R, W, g, n, others=[u for u in W if u != w], only=[w])
    if sys.argv[1] == "made":
        os.environ.setdefault("VILLA", "G501"); os.environ["HARD"] = "1"; A = dict(g=3.04, a=2.79, n=6.34); walls = [(1.9, 0, 6.), (1.4, 8., 15.), (3.2, 0, 15.)]
        for name, mm in (("rows at 2.0/2.3 and 2.9/3.2 m, all exact", 0), ("the same, every echo wrong by 5 mm", 5)):
            q = [L.made(walls, z=z, mm=mm, seed=i, **A) for i, z in enumerate(((2., 2.3), (2.9, 3.2)))]; S, x, d, f = np.concatenate([u[0] for u in q]), *q[0][1:4]; print("MADE UP,", name, "| true ceiling 2.763, model told 2.80", flush=True); L.GYP[0] = 2.8; full(L.Record(S, x, d, f, A["a"], np.concatenate([u[4] for u in q]).astype(float)), walls, A["g"], A["n"])
    else:
        prof, v, side, row = sys.argv[2:6]; L.GYP[0] = float(os.environ.get("CEIL", "2.8")); H = E.house(v); q = np.load(f"{prof}/{v}_{E.SCANS[side][0]}.npz"); m = np.ones(len(q["z"]), bool) if row == "both" else (q["z"][:, 0] >= E.ROWS[row][0] - .01) & (q["z"][:, 1] <= E.ROWS[row][1] + .01); S, x = E.wide(q["S"][m], q["x"]); W = walls_of(H, side); print(f"{v} {side}, {row} row, ceiling told {L.GYP[0]}, TRUE PLAN USED, not a result; metres of wall under {TOP:.0f} m: {sum(w[2] - w[1] for w in W):.1f}"); full(L.Record(S, x, q["d"], q["f"], float(q["dist"]), q["z"][m].astype(float)), W, H["GAPS"][side], H["NB"].get(side))
