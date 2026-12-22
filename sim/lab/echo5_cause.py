"""False metres of a scored plan split by what could have made them (simulated). A false piece may fit several causes by luck, so each count comes with the count expected by chance:
the same pieces moved to 400 random depths of the same villa (never within 0.3 m of a true wall).
The window row cannot be judged this way: a move in depth does not leave the window, so chance equals the count.
Usage: VILLA=G501 HARD=1 python echo5_cause.py <plan.npz from echo5_score.sh> [garden wall m, neighbour m for old villas]"""
import os, sys, json, numpy as np, villa as V
z = np.load(sys.argv[1]); m = json.loads(str(z["meta"])); old = [float(q) for q in sys.argv[2:4]]; W, DEP = float(m["W"]), float(m["DEPTH"]); C = .20 * (3.5 ** .5 - 1); TOL = .12
gap = {s: old[0] if old else V.GAPS[s] for s in ("west", "east", "back", "front")}
nb = {s: (dict(d=old[1], a=-99, b=99) if old and s != "front" and old[1] else ({} if old else V.OUT["neighbours"].get(s, {}))) for s in gap}
win = {s: [] if old else [q[:2] for q in V.OUT["windows"][k] if q[2] < 3] for s, k in dict(west="west", east="east", back="back", front="facade").items()}
sides = dict(x=("front", "back"), y=("west", "east")); own = lambda s, t: t if s in ("front", "west") else (DEP if s == "back" else W) - t


def sums(g, n):
    """Depths of up to three trips: (only garden wall), (with the neighbour in it)"""
    S = {(0.0, False)}; A, B = set(), set()
    for _ in range(3):
        S = {(a + d, q or w) for a, q in S for d, w in ((g, False), (n, True)) if d}
        for a, q in S: (B if q else A).update(a + k * C for k in (-1, 0, 1))
    return np.array(sorted(A)), np.array(sorted(B) or [-99.0])


near = lambda t, L: np.abs(np.subtract.outer(t, L)).min(-1) < TOL
def causes(ax, u, t):
    """u along the wall, t its place; one yes or no per mark and cause"""
    o = {k: np.zeros(len(t), bool) for k in ("garden wall", "neighbour", "clutter", "copy of an inner wall", "behind a window")}
    for s in sides[ax]:
        y = own(s, t); A, B = sums(gap[s], nb[s].get("d", 0)); o["garden wall"] |= near(y, A)
        if nb[s]: o["neighbour"] |= near(y, B) & (u > nb[s]["a"] - .3) & (u < nb[s]["b"] + .3)
        for at, sp in m["T"][ax]:
            q = own(s, at); on = np.any([(u > a - .1) & (u < b + .1) for a, b in sp], 0) if sp else False
            if q > .6: o["copy of an inner wall"] |= on & near(y, np.array([2 * q, 2 * q - C, q + gap[s]] + ([q + nb[s]["d"], q + nb[s]["d"] + C] if nb[s] else [])))
        for a, b in win[s]: o["behind a window"] |= (u > a) & (u < b)
    for x0, x1, y0, y1, z0, z1 in m["obj"]:
        lo, hi, a, b = (y0, y1, x0, x1) if ax == "x" else (x0, x1, y0, y1); o["clutter"] |= (u > a - .1) & (u < b + .1) & (t > lo - TOL) & (t < hi + TOL)
    return o


tot, luck, first, rng = {}, {}, {}, np.random.default_rng(0); n = 0
for ax in "xy":
    P = z[ax]
    if not len(P): continue
    u, t = P[:, 0], P[:, 1]; T = m["T"][ax]; far = lambda t: np.array([not any(abs(q - a) <= .3 and any(c - .1 <= p <= d + .1 for c, d in sp) for a, sp in T) for p, q in zip(u, t)], bool); k = far(t)
    if not k.any(): continue
    _, i = np.unique(np.round(np.c_[u[k] / .05, t[k] / .3]), axis=0, return_index=True); u, t = u[k][i], t[k][i]; n += len(u); o = causes(ax, u, t); left = np.ones(len(u), bool)
    for q, v in o.items(): tot[q] = tot.get(q, 0) + v.sum(); first[q] = first.get(q, 0) + (v & left).sum(); left &= ~v
    first["none of these"] = first.get("none of these", 0) + left.sum(); w = W if ax == "y" else DEP; lines, which = np.unique(np.round(t / .3), return_inverse=True)
    for r in range(400):
        d = rng.uniform(.5, w - .5, len(lines))
        for _ in range(30):
            bad = [any(abs(q - a) <= .3 for a, _ in T) for q in d]
            if not any(bad): break
            d = np.where(bad, rng.uniform(.5, w - .5, len(lines)), d)
        for q, v in causes(ax, u, d[which] + t - np.round(t / .3) * .3).items(): luck[q] = luck.get(q, 0) + v.sum() / 400
print(os.environ["VILLA"], f"false {n * .05:.1f} m (simulated). First cause that fits, metres:", {k: round(float(v) * .05, 1) for k, v in first.items()}, "| fits at all, and by chance:", {k: (round(float(v) * .05, 1), round(float(luck[k]) * .05, 1)) for k, v in tot.items()})
