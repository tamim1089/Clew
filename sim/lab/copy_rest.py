"""What is left of the copies of neighbour and garden wall after the removal used today, along the walk. Simulated, 2.0/2.3 m row. The plan is used only to say what lies where, this is a look and not a rule.
Level: as in wall_ceiling.py (outer wall's pattern, strongest within 0.15 m of the copy's depth), dB under the plain outer wall.
Usage: VILLA=G502 python sim/lab/copy_rest.py [walk]      walk: also print every 0.5 m, over 0.3 m of walk instead of 2 m"""
import os, sys; os.environ["HARD"] = "1"; sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, villa as V
from garden_sub import outer, clean, uneven, tones, spec, pic
from up_subtract import subtract, subtract_free
from up_subtract_test import match
v, DP = os.environ["VILLA"], V.OUT["depth"]; dO, dI = .2 * (np.sqrt(V.HB_EPS * V.EPSF["out"]) - 1), .1 * (np.sqrt(V.HB_EPS * V.EPSF["in"]) - 1); PLACE = dict(west=lambda q: q, east=lambda q: 15. - q, back=lambda q: DP - q)
near = lambda x, U, m: np.any([(x > u[0] - m) & (x < u[1] + m) for u in U] + [np.zeros(len(x), bool)], 0)

class Side:
    def __init__(s, side):
        q = np.load(f"results/oneside/around/profile/{v}_{side}.npz"); lo = q["z"].max(1) < 2.5; s.side, s.z, s.S, s.x, s.d, s.f, s.a, s.g = side, q["z"][lo].astype(float), q["S"][lo].astype(complex), q["x"], q["d"], q["f"] * 1e9, float(q["dist"]), V.GAPS[side]; s.F = tones(s.f); x = s.x; L = 15. if side == "back" else DP; ax = "x" if side == "back" else "y"
        s.nb = V.OUT["neighbours"].get(side); s.garden = s.z.max() <= V.BOUNDARY_H - .1; n = s.g if s.garden else s.nb["d"] if s.nb else None; s.copies = {} if n is None else {k: D for k, D in (("N-a", n - s.a), ("N", n), ("2N-a", 2 * n - s.a)) if .5 < D < s.d[-1] - .5}
        o = next(w for w in V.WALLS if w["name"] == side); h0, h1 = s.z.min(), s.z.max(); wi = [u[:2] for u in o["windows"] if u[2] - .6 < h1 and u[3] + .6 > h0]; s.own = near(x, wi, .5) | near(x, o["doors"], .5); s.plain = (x > .6) & (x < L - .6) & ~s.own
        N = [w for w in V.BEHIND if w["name"] == f"next_{side[0]}"]; s.nwin = near(x, [w[:2] for w in N[0]["windows"] if w[2] < 2.6] if N and not s.garden else [], .3); s.nface = (x > s.nb["a"] + .5) & (x < s.nb["b"] - .5) if s.nb and not s.garden else np.ones(len(x), bool)
        inn = [w for w in V.WALLS if w["z"][0] < .1 and w.get("grp") == "in" and w["axis"] == ax]; P = np.array([PLACE[side](w["at"]) for w in inn]); has = np.array([(x > w["a"]) & (x < w["b"]) for w in inn]); order = np.array([(has & (P[:, None] < p - .02)).sum(0) for p in P]); s.has, s.seen = has, P[:, None] + dO + dI * order
        T = outer(s.S, s.d, s.F)[:, s.plain]; s.T0 = np.broadcast_to((np.median(T.real, 1) + 1j * np.median(T.imag, 1))[:, None] * np.hanning(len(s.F) + 2)[1:-1][:, None], (len(s.S), len(x), *s.F.shape))
    def clear(s, D): return ~(s.has & (np.abs(s.seen - D) < .45)).any(0)
    def level(s, S, D, half=1.): k = np.abs(s.d - D) < .9; return match(S[:, :, k], s.x, s.d[k], s.F, s.T0, np.arange(D - .15, D + .16, .02), half).max(1)
    def now(s):
        """The removal used today, as in wall_ceiling.py"""
        if s.garden: return clean(s.S, s.x, s.d, s.f, s.z, s.a, s.g)[0]
        S = s.S
        for D in s.copies.values(): S = S - subtract(S, s.x, s.d, s.f, D, 1, 0, (0,))
        return S

if __name__ == "__main__":
    q2 = lambda L: f"{np.median(L):6.1f} /{np.percentile(L, 90):6.1f}" if len(L) > 4 else "      -       "
    for side in ("west", "east", "back"):
        s = Side(side)
        if not s.copies: continue
        now = s.now(); free = s.S
        for D in s.copies.values(): free = free - subtract_free(free, s.x, s.d, s.f, D, use=s.plain & s.clear(D))      # steady part, every tone its own number: only a look, places picked with the plan
        print(f"\n{v} {side}, {'garden wall' if s.garden else 'neighbour'}, a {s.a:.2f} m, g {s.g:.2f} m; middle / 90 % level, dB")
        for nm, D in s.copies.items():
            c = s.plain & s.clear(D); R = {k: s.level(S, D) for k, S in (("raw", s.S), ("now", now), ("free", free))}; G = {"all plain": c, "nb plain face": c & s.nface & ~s.nwin, "nb window": c & s.nwin, "nb end or none": c & ~s.nface}
            print(f"  {nm:4s} {D:.2f} m | " + " | ".join(f"{g} ({m.sum()}): raw {q2(R['raw'][m])}, now {q2(R['now'][m])}, steady part out {q2(R['free'][m])}" for g, m in G.items() if m.sum() > 4), flush=True)
            if "walk" in sys.argv:
                r = {k: s.level(S, D, .15) for k, S in (("raw", s.S), ("now", now), ("free", free))}; own = 20 * np.log10(np.abs(s.S[:, :, np.abs(s.d) < .12].sum(-1)).max(2).mean(0)); own -= np.median(own[s.plain]); i = np.arange(2, len(s.x) - 2, 5)
                for t, L in (("x", s.x), ("own echo", own), *r.items()): print(f"    {t:9s}" + "".join(f"{q:5.1f}" if t == "x" else f"{q:5.0f}" for q in L[i]))
                print("    lies here" + "".join(f"{('o' if s.own[j] else '') + ('w' if s.nwin[j] else '') + ('' if s.nface[j] else 'e') + ('' if s.clear(D)[j] else 'I'):>5s}" for j in i) + "   o own window or door, w neighbour window, e his end or none, I inner wall at this depth")
