"""How many metres of inner wall have an echo of their own at all, seen from one side, in the 2.0/2.3 m row after the frozen subtractions? The best share any rule could draw from one side with this scan. Simulated; the plan is used for the question itself, so this is a ceiling, not a rule.
Level: echo with the outer wall's pattern (middle of the plain places), 2 m along the walk, three height pairs, dB under the plain outer wall. Every 0.1 m place of every ground floor inner wall that faces the side (door gaps left out).
A place counts when, at the depth where the wall must appear (place + delay in the outer wall + delay in each inner wall in front):
 1 own peak: a highest point in depth within 0.15 m, and the level falls by PROM = 3 dB or more on both sides of it within 0.5 m. So a tail does not count.
 2 at least T dB over the middle, and over the 95 % line, of the places without a wall within 0.45 m of that depth (same kind of outer wall: plain or window). Under 10 such places: "no comparison", counted apart.
 3 over the noise floor (none, -70, -55 dB).
Control: the same three questions, same places, at depths every 0.3 m where no inner wall is within 0.45 m. Known copies and ground echoes stay in: what comes out there is what a rule would draw wrongly.
Cleaned: garden wall copies by garden_sub.py where the garden wall is higher than the row, else the neighbour's by up_subtract.py version 1.
Usage: VILLA=G501 python sim/lab/wall_ceiling.py [T]        without T: table of the control for T = 6 to 20 (only for G501)"""
import os, sys, json; os.environ["HARD"] = "1"; sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, villa as V
from garden_sub import *; from up_subtract import subtract; from up_subtract_test import match
v, Dp = os.environ["VILLA"], V.OUT["depth"]; place = dict(west=lambda q: q, east=lambda q: 15. - q, back=lambda q: Dp - q); PROM, WIN, FREE = 3., .15, .45; FLOORS = (-999., -70., -55.)
dO, dI = .2 * (np.sqrt(V.HB_EPS * V.EPSF["out"]) - 1), .1 * (np.sqrt(V.HB_EPS * V.EPSF["in"]) - 1); W_, C_ = [], []; LOST = dict(along=0., door=0., outer=0., deep=0.)
for side in ("west", "east", "back"):
    fn = f"results/oneside/around/profile/{v}_{side}.npz"
    if not os.path.exists(fn): print(side, "not home"); continue
    q = np.load(fn); z, x, d, f, a, g = q["z"].astype(float), q["x"], q["d"], q["f"] * 1e9, float(q["dist"]), V.GAPS[side]; lo = z.max(1) < 2.5; S = q["S"][lo].astype(complex); z = z[lo]; F = tones(f); L = 15. if side == "back" else Dp; ax = "x" if side == "back" else "y"; nb = V.OUT["neighbours"].get(side); R0 = S
    if z.max() <= V.BOUNDARY_H - .1: S = clean(S, x, d, f, z, a, g)[0]; how = "garden wall taken out"
    elif nb:
        how = "neighbour taken out"
        for D in (nb["d"] - a, nb["d"], 2 * nb["d"] - a):
            if D < d[-1] - .5: S = S - subtract(S, x, d, f, D, 1, 0, (0,))
    else: how = "raw"
    o = next(w for w in V.WALLS if w["name"] == side); inside = (x > .6) & (x < L - .6); near = lambda U, m: np.any([(x > u[0] - m) & (x < u[1] + m) for u in U] + [np.zeros(len(x), bool)], 0); wi = [u for u in o["windows"] if u[2] - .6 < z.max() and u[3] + .6 > z.min()]; door = near(o["doors"], .5); plain, win = inside & ~near(wi, .5) & ~door, inside & near(wi, .3) & ~door
    T0 = outer(R0, d, F)[:, plain]; T0 = (np.median(T0.real, 1) + 1j * np.median(T0.imag, 1))[:, None] * np.hanning(len(F) + 2)[1:-1][:, None]; T0 = np.broadcast_to(T0, (len(S), len(x), *F.shape)); G = np.arange(.3, d[-1] - .3, .02); M = np.concatenate([match(S[:, :, k_], x, d[k_], F, T0, G[i:i + 25]) for i in range(0, len(G), 25) for k_ in [np.abs(d - G[i:i + 25].mean()) < .9]], 1)      # place, depth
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
ok = lambda t, T, fl: t[4] >= max(t[5][0] + T, t[5][1], fl); share = lambda L_, T, fl: (sum(ok(t, T, fl) for t in L_ if t[5]) / max(1, sum(t[5] is not None for t in L_)))
if len(sys.argv) < 2:
    assert v == "G501"; print("control, share of places that come out where no wall is (plain | window | both), and walls")
    for T in (6, 7, 8, 9, 10, 12, 14, 16, 18, 20): print(f"  T {T:2d} dB: " + " | ".join(f"{share([t for t in C_ if t[3] in k], T, -999):.3f}" for k in (("plain",), ("window",), ("plain", "window"))), f"   walls {share(W_, T, -999):.2f}")
    sys.exit()
T = float(sys.argv[1]); print(f"\n{v}, T = {T:.0f} dB. Metres of wall facing a side (a wall seen from two sides counts twice). Not asked: along the viewing direction {LOST['along']:.0f} m, door gaps {LOST['door']:.1f}, behind outer doors or window edges {LOST['outer']:.1f}, deeper than the scan {LOST['deep']:.1f} m")
for kind in ("plain", "window"):
    for nm, c in (("all", lambda k: True), ("first in line", lambda k: k == 0), ("second", lambda k: k == 1), ("further back", lambda k: k > 1), ("CONTROL no wall", None)):
        A = [t for t in (W_ if c else C_) if t[3] == kind and (c is None or c(t[2]))]; n = sum(t[5] is not None for t in A); print(f"  {kind:6s} {nm:16s} {len(A) / 10:6.1f} m, comparable {n / 10:6.1f} m: own echo " + ", ".join(f"{t} {share(A, T, fl):.2f}" for t, fl in zip(("no floor", "-70 dB", "-55 dB"), FLOORS)) + (f"; without comparison {(len(A) - n) / 10:.1f} m, of them a peak {sum(t[4] > -999 for t in A if t[5] is None) / max(1, len(A) - n):.2f}" if len(A) > n else ""))
print("FALSE metres in the control (one per 0.3 m of depth):",*(f"{nm}: {sum(ok(t,T,fl) for t in C_ if t[5])/10:.1f}" for nm,fl in zip(("no floor","-70","-55"),FLOORS)),"| TRUE metres:",*(f"{sum(ok(t,T,fl) for t in W_ if t[5])/10:.1f}" for fl in FLOORS)); json.dump(W_, open(f"results/oneside/around/profile/wall_ceiling_{v}.json", "w"))
