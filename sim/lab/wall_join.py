"""Which way of joining looks raises the share of inner wall metres that come out, when only 0.3 % of the depths without a wall may come out? Simulated. Questions, places, depths and cleaning as in wall_ceiling.py (plain outer wall, 2.0/2.3 m row, west, east, back); the plan is used for asking and for the delay of walls in front, so this measures the look and is no rule.
A look is a map (place, depth) in dB. A place comes out when the largest value within 0.15 m of the depth is T over the middle and over the 95 % line of the places without a wall there. T is set so that the control share is 0.3 % (or 3 %) over all sides together. No own-peak condition: it did nothing.
now   today: outer wall pattern, bands and height pairs summed in strength, 2 m of walk        a     the same over 4 m
b1    middle of the four bands in dB (geometric mean)      b2    second lowest band
c1    the same middle over the three height pairs          c2    now + what the 2.9/3.2 m row (neighbour taken out) has over its own middle, never less than nothing
d     west and east at the same place in the plan: sum of what each has over its middle, never less than nothing; back stays alone. Counted per metre of wall in the plan; to be compared with "one of two" = the better side
FLOOR=-70 cuts every look at that noise level (typical LibreVNA, lead 2026-12-22); without it three places at the house corner set the 0.3 % limit on G501.
Usage: VILLA=G501 python sim/lab/wall_join.py [look ...]"""
import os, sys, json; os.environ["HARD"] = "1"; sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, villa as V
from garden_sub import *; from up_subtract import subtract; from up_subtract_test import match; from scan_small import wide
v, Dp = os.environ["VILLA"], V.OUT["depth"]; place = dict(west=lambda q: q, east=lambda q: 15. - q, back=lambda q: Dp - q); H, FREE, DD = 7, .45, .02; FLOOR = float(os.environ.get('FLOOR', -999))
dO, dI = .2 * (np.sqrt(V.HB_EPS * V.EPSF["out"]) - 1), .1 * (np.sqrt(V.HB_EPS * V.EPSF["in"]) - 1); inn = [w for w in V.WALLS if w["z"][0] < .1 and w.get("grp") == "in"]; B = {}
def level(S, x, d, F, T0, G, half=1., bands=None):
    b = slice(None) if bands is None else bands; T = np.broadcast_to(T0[:, None][..., b], (len(S), len(x), F.shape[0], F[:, b].shape[1])); out = []
    for i in range(0, len(G), 25): e = G[i:i + 25]; k = np.abs(d - e.mean()) < .9; u = 1 / np.maximum(np.hanning(len(F) + 2)[1:-1][:, None], .1); out.append(match((u * spec(S[:, :, k], d[k], F))[..., b], x, np.zeros(1), F[:, b], T, e, half))      # tones made here, because spec() wants all four bands
    n = F[:, b].shape[1] / 4 * len(S) / 3 * half; return np.maximum(np.concatenate(out, 1), FLOOR - 10 * np.log10(n))      # FLOOR: noise of today's look (3 pairs, 4 bands, 2 m); a smaller sum has more noise, a longer one less
for side in ("west", "east", "back"):
    q = np.load(f"results/oneside/around/profile/{v}_{side}.npz"); z, x, d, f, a, g = q["z"].astype(float), q["x"], q["d"], q["f"] * 1e9, float(q["dist"]), V.GAPS[side]; lo, hi = z.max(1) < 2.5, (z.min(1) > 2.5) & (z.max(1) < 3.4); S = q["S"][lo].astype(complex); F = tones(f); L = 15. if side == "back" else Dp; nb = V.OUT["neighbours"].get(side); R0 = S; S3, xw = wide(q["S"][hi].astype(complex), x); R3 = S3
    def nbr(S, x):
        for D in ((nb["d"] - a, nb["d"], 2 * nb["d"] - a) if nb else ()):
            if D < d[-1] - .5: S = S - subtract(S, x, d, f, D, 1, 0, (0,))
        return S
    S = clean(S, x, d, f, z[lo], a, g)[0] if z[lo].max() <= V.BOUNDARY_H - .1 else nbr(S, x); S3 = nbr(S3, xw)
    o = next(w for w in V.WALLS if w["name"] == side); near = lambda U, m, x: np.any([(x > u[0] - m) & (x < u[1] + m) for u in U] + [np.zeros(len(x), bool)], 0)
    pl = lambda x, zz: (x > .6) & (x < L - .6) & ~near([u for u in o["windows"] if u[2] - .6 < zz.max() and u[3] + .6 > zz.min()], .5, x) & ~near(o["doors"], .5, x); P2, P3 = pl(x, z[lo]), pl(xw, z[hi])
    pat = lambda R, P: (lambda t: (np.median(t.real, 1) + 1j * np.median(t.imag, 1)) * np.hanning(len(F) + 2)[1:-1][:, None])(outer(R, d, F)[:, P]); T2, T3 = pat(R0, P2), pat(R3, P3); G = np.arange(.3, d[-1] - .3, DD); over = lambda M, P: M - np.median(M[P], 0)
    M = dict(now=level(S, x, d, F, T2, G)); M["a"] = level(S, x, d, F, T2, G, 2.); bd = np.sort([over(level(S, x, d, F, T2, G, 1., [b]), P2) for b in range(4)], 0); M["b1"], M["b2"] = bd.mean(0), bd[1]
    hp = np.array([over(level(S[i:i + 1], x, d, F, T2[i:i + 1], G), P2) for i in range(len(S))]); M["c1"] = hp.mean(0); m3 = over(level(S3, xw, d, F, T3, G), P3); m3[~P3] = 0; j = np.abs(xw[None] - x[:, None]).argmin(1); M["c2"] = over(M["now"], P2) + np.maximum(m3[j], 0)
    if "a+b1" in sys.argv: M["a+b1"] = np.mean([over(level(S, x, d, F, T2, G, 2., [b]), P2) for b in range(4)], 0)
    if "b1+c1" in sys.argv or "b1+c2" in sys.argv: bc = np.mean([over(level(S[i:i + 1], x, d, F, T2[i:i + 1], G, 1., [b]), P2) for b in range(4) for i in range(len(S))], 0); M["b1+c1"] = bc; M["b1+c2"] = M["b1"] + np.maximum(m3[j], 0)
    if "b2+c2" in sys.argv: M["b2+c2"] = M["b2"] + np.maximum(m3[j], 0)
    FW = [w for w in inn if w["axis"] == ("x" if side == "back" else "y")]; p = np.array([place[side](w["at"]) for w in FW]); has = np.array([(x > w["a"]) & (x < w["b"]) for w in FW]); gap = np.array([near(w["doors"], 0., x) for w in FW]); order = np.array([(has & (p[:, None] < t - .02)).sum(0) for t in p])
    B[side] = dict(M=M, P=P2, G=G, x=x, FW=FW, p=p, has=has, gap=gap, seen=p[:, None] + dO + dI * order)
def shown(s, pos):
    """per place: depth at which this side shows a plan place pos (own depth), and whether no wall is within FREE of it"""
    b = B[s]; k = (b["has"] & (b["p"][:, None] < pos - .02)).sum(0); D = pos + dO + dI * k; return D, ~(b["has"] & (np.abs(b["seen"] - D) < FREE)).any(0)
def asks(s, nm):
    """[(name, places, own depth)]: walls, then control"""
    b = B[s]; W = [(w["name"], b["has"][n] & ~b["gap"][n], b["p"][n]) for n, w in enumerate(b["FW"])]; return W + [(None, np.ones(len(b["x"]), bool), D) for D in np.arange(.5, b["G"][-1] - .8, .3)]
def pick(s, nm, pos):
    """value over the middle of the free places, and whether it is over their 95 % line; nan where not asked"""
    b = B[s]; D, free = shown(s, pos); J = np.round((D - b["G"][0]) / DD).astype(int); n = len(b["x"]); r = np.full(n, np.nan); hi = np.zeros(n, bool); M = b["M"][nm]
    for jj in np.unique(J):
        if jj < H or jj > len(b["G"]) - 26: continue
        lv = M[:, jj - H:jj + H + 1].max(1); fr = b["P"] & ~(b["has"] & (np.abs(b["seen"] - b["G"][jj]) < FREE)).any(0)
        if fr.sum() < 10: continue
        k = (J == jj) & b["P"]; r[k] = lv[k] - np.median(lv[fr]); hi[k] = lv[k] >= np.percentile(lv[fr], 95)
    return r, hi, free
def table(nm):
    W, C = [], []
    for s in B:
        for name, m, pos in asks(s, nm):
            r, hi, free = pick(s, nm, pos); r = np.where(hi, r, np.minimum(r, -1)); k = m & ~np.isnan(r)
            if name: o = ((B[s]["has"]) & (B[s]["p"][:, None] < pos - .02)).sum(0); W += [(r[i], int(o[i]), s) for i in np.flatnonzero(k)]
            else: C += [(r[i], 0, s) for i in np.flatnonzero(k & free)]
    return W, C
def pairs(join, nm="now"):
    """west and east at the same plan place; back alone"""
    W, C = [], []
    for name, m, pos in asks("west", nm):
        a, ah, af = pick("west", nm, pos); b_, bh, bf = pick("east", nm, 15. - pos); a, b_ = np.where(ah | np.isnan(a), a, np.minimum(a, -1)), np.where(bh | np.isnan(b_), b_, np.minimum(b_, -1)); r = np.fmax(a, b_) if join == "one" else np.where(np.isnan(a) & np.isnan(b_), np.nan, np.nansum([np.fmax(a, 0), np.fmax(b_, 0)], 0)); k = m & ~np.isnan(r)
        if name: W += [(r[i], 0, "we") for i in np.flatnonzero(k)]
        else: C += [(r[i], 0, "we") for i in np.flatnonzero(k & af & bf)]
    return W, C
def limit(C, share):
    c = np.sort([t[0] for t in C])[::-1]; return float(c[int(share * len(c))]) + 1e-9
def show(nm, W, C, T3=None):
    r = np.array([t[0] for t in W]); o = np.array([t[1] for t in W]); c = np.array([t[0] for t in C]); out = []
    for sh in (.003, .01, .03): T = max(limit(C, sh), 0) ; q = r >= T; out.append(f"{sh:.1%}: T {T:4.1f} dB, walls {q.mean():.2f}" + (f" (first {q[o == 0].mean():.2f}, second {q[o == 1].mean() if (o == 1).any() else 0:.2f}, back {q[o > 1].mean() if (o > 1).any() else 0:.2f}), true {q.sum() / 10:.1f} m, false {(c >= T).sum() / 10:.1f} m" if sh == .003 else ""))
    print(f"{nm:14s}" + "; ".join(out), flush=True)
if __name__ == "__main__":
    print(f"{v}: walls asked {len(table('now')[0]) / 10:.1f} m, control {len(table('now')[1]) / 10:.0f} m")
    for nm in ["now", "a", "b1", "b2", "c1", "c2"] + [s for s in sys.argv[1:] if "+" in s and not s.startswith("d")]: show(nm, *table(nm))
    print("west and east joined, per metre of wall in the plan, back not in it"); 
    for nm in ["now"] + [s[2:] for s in sys.argv[1:] if s.startswith("d+")]: show("one of two " + nm, *pairs("one", nm)); show("d " + nm, *pairs("sum", nm))
