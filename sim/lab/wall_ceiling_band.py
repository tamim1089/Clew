"""Copy of wall_ceiling.py that uses only the band parts named in BAND (0 = 1.6 to 2.4 GHz, 1 = 2.4 to 3.2, 2 = 3.2 to 4.0, 3 = 4.0 to 4.8). Question: do lower frequencies show more inner walls at the same share of false ones? Simulated.
PREDICTION, 13:24, before the first run, plain outer wall, limit set so that 3 % of the depths without a wall come out: part 0 finds 0.40 of all wall metres, part 3 0.25, all together 0.52 (known).
Usage: VILLA=G501 BAND=0 python sim/lab/wall_ceiling_band.py   (saves), then sim/lab/wall_ceiling_table.py"""      # SIDES=front: the front scan is saved as <villa>_boom.npz (units between garden wall and house)
import os, sys, json; os.environ["HARD"] = "1"; sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, villa as V
from garden_sub import *; from up_subtract import subtract; from up_subtract_test import match
if os.environ.get("JOIN") == "mid":      # middle value of the places within 0.7 m in place of their weighted mean; a single bright spot then counts for nothing
    from up_subtract_test import spec as _sp, C0 as _C0; from numpy.lib.stride_tricks import sliding_window_view as _sw
    def match(S, x, d, F, T, depths, half=1.):
        u = np.hanning(len(F) + 2)[1:-1][:, None]; u = 1 / np.maximum(u, .1); T = T * u; G = u * _sp(S, d, F) if S.shape[-2] == len(d) else S; out = []; h = 7; mid = lambda q: np.median(_sw(np.pad(q, ((0, 0), (h, h)), constant_values=np.nan), 2 * h + 1, axis=1), -1); den = (np.abs(T) ** 2).sum((-1, -2)).mean(1).sum()
        def m(q): y = _sw(np.pad(q, ((0, 0), (h, h)), constant_values=np.nan), 2 * h + 1, axis=1); return np.nanmedian(y, -1)
        for e in depths: n = (T.conj() * np.exp(4j * np.pi * F * e / _C0) * G).sum((-1, -2)); out.append(np.hypot(m(n.real), m(n.imag)).sum(0) / den)
        return 20 * np.log10(np.array(out).T + 1e-9)

v, Dp = os.environ["VILLA"], V.OUT["depth"]; place = dict(west=lambda q: q, east=lambda q: 15. - q, back=lambda q: Dp - q, front=lambda q: q); PROM, WIN, FREE = 3., .15, .45; FLOORS = (-999., -70., -55.); MARG = float(os.environ.get("MARG", .6))      # ROW=foot reads the scans at 0.35 / 0.65 m, MARG = how near in height a window counts
dO, dI = .2 * (np.sqrt(V.HB_EPS * V.EPSF["out"]) - 1), .1 * (np.sqrt(V.HB_EPS * V.EPSF["in"]) - 1); W_, C_ = [], []; LOST = dict(along=0., door=0., outer=0., deep=0.)
for side in os.environ.get("SIDES", "west,east,back").split(","):
    fn = f"results/oneside/around/profile/{v}_{dict(front='boom').get(side, side) if not os.environ.get('ROW') else side + os.environ['ROW']}.npz"
    if not os.path.exists(fn): print(side, "not home"); continue
    q = np.load(fn); z, x, d, f, a, g = q["z"].astype(float), q["x"], q["d"], q["f"] * 1e9, float(q["dist"]), V.GAPS[side]; lo = z.max(1) < 2.5 if not os.environ.get("HI") else z.min(1) > 2.5; S = q["S"][lo].astype(complex); z = z[lo]; F = tones(f); L = 15. if side in ("back", "front") else Dp; ax = "x" if side in ("back", "front") else "y"; nb = V.OUT["neighbours"].get(side); R0 = S
    if z.max() <= V.BOUNDARY_H - .1: S = clean(S, x, d, f, z, a, g)[0]; how = "garden wall taken out"
    elif nb:
        how = "neighbour taken out"
        for D in (nb["d"] - a, nb["d"], 2 * nb["d"] - a):
            if D < d[-1] - .5: S = S - subtract(S, x, d, f, D, 1, 0, (0,))
    else: how = "raw"
    o = next(w for w in V.WALLS if w["name"] == dict(front="facade").get(side, side)); inside = (x > .6) & (x < L - .6); near = lambda U, m: np.any([(x > u[0] - m) & (x < u[1] + m) for u in U] + [np.zeros(len(x), bool)], 0); wi = [u for u in o["windows"] if u[2] - MARG < z.max() and u[3] + MARG > z.min()]; door = near(o["doors"], .5); plain, win = inside & ~near(wi, .5) & ~door, inside & near(wi, .3) & ~door
    T0 = outer(R0, d, F)[:, plain]; T0 = (np.median(T0.real, 1) + 1j * np.median(T0.imag, 1))[:, None] * np.hanning(len(F) + 2)[1:-1][:, None]; T0 = T0 * np.array([str(k) in os.environ["BAND"] for k in range(F.shape[-1])], float); T0 = np.broadcast_to(T0, (len(S), len(x), *F.shape)); G = np.arange(.3, d[-1] - .3, .02); M = np.concatenate([match(S[:, :, k_], x, d[k_], F, T0, G[i:i + 25]) for i in range(0, len(G), 25) for k_ in [np.abs(d - G[i:i + 25].mean()) < .9]], 1)      # place, depth
    fall = int(.5 / .02); h = int(round(WIN / .02)); E_ = np.zeros((len(x), 1), bool); top = np.c_[E_, (M[:, 1:-1] >= M[:, :-2]) & (M[:, 1:-1] >= M[:, 2:]), E_]
    lowb = np.stack([M[:, max(0, j - fall):j + 1].min(1) for j in range(len(G))], 1); lowa = np.stack([M[:, j:j + fall + 1].min(1) for j in range(len(G))], 1); peak = np.where(top & (M - lowb >= PROM) & (M - lowa >= PROM), M, -999.)
    best = lambda A, j: A[:, max(0, j - h):j + h + 1].max(1); inn = [w for w in V.WALLS if w["z"][0] < .1 and w.get("grp") == "in"]; LOST["along"] += sum(w["b"] - w["a"] for w in inn if w["axis"] != ax); FW = [(w, place[side](w["at"])) for w in inn if w["axis"] == ax]
    has = np.array([(x > w["a"]) & (x < w["b"]) for w, p in FW]); P = np.array([p for w, p in FW]); order = np.array([(has & (P[:, None] < p - .02)).sum(0) for p in P]); seen = P[:, None] + dO + dI * order      # wall, place: where it must appear
    def ask(xs, D, free):
        j = int(np.argmin(abs(G - D))); pk, lv = best(peak, j), best(M, j); out = []
        for kind, m in (("plain", plain), ("window", win)):
            off = m & free; ref = (float(np.median(lv[off])), float(np.percentile(lv[off], 95))) if off.sum() >= 10 else None; out += [(kind, float(pk[i]), ref, int(i)) for i in np.flatnonzero(xs & m)]
        return out
    clear = lambda D: ~((has) & (np.abs(seen - D) < FREE)).any(0)
    for n, (w, p) in enumerate(FW):
        gapd = np.any([(x > u[0]) & (x < u[1]) for u in w["doors"]] + [np.zeros(len(x), bool)], 0); LOST["door"] += .1 * (has[n] & gapd).sum(); on = has[n] & ~gapd; LOST["outer"] += .1 * (on & ~plain & ~win).sum()
        for k in np.unique(order[n][on]):
            D = p + dO + dI * k; m = on & (order[n] == k)
            if D > G[-1] - .5 or D < G[0] + .1: LOST["deep"] += .1 * (m & (plain | win)).sum(); continue
            W_.extend((side, w["name"], int(k), *t) for t in ask(m, D, clear(D)))
    for D in np.arange(.6, G[-1] - .5, .3):                                                              # every place of the side once per depth
        m = clear(D) & (plain | win); C_.extend((side, f"{D:.1f}", 0, *t) for t in ask(m, D, clear(D)))
    print(f"{v} {side}: {how}, plain {plain.sum() / 10:.1f} m, window {win.sum() / 10:.1f} m, scan depth {G[-1]:.1f} m, walls facing it {sum(w['b'] - w['a'] for w, p in FW):.1f} m")
import pickle; pickle.dump((W_, C_), open(f"/tmp/claude-1000/s/314614984985/scratchpad/wcb_{v}_{os.environ['BAND']}{os.environ.get('TAG', '')}.pkl", "wb"))
