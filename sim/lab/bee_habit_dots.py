"""Bee: draw three house habits dotted on G502-G505 and score them on the true plans, against the same mark at a random place.
Best case: the walls are taken from the true plan, as if the radar had heard them all. Simulated. Rules written before the first run.
R1 door: each inner wall stretch of 1.2 m or more gets a 0.9 m door starting 0.3 m from one end. Right if it covers 0.45 m of a real doorway.
R2 window: each upstairs room on an outer wall gets a 1.2 m window in the middle of its stretch. Right if it covers 0.6 m of a real window.
R3 small room: a room under 5 m2 gets a door on the side facing its largest neighbour. Right if that side has a real doorway.
Random: R1 uniform start on the same stretch; R2 anywhere on that floor's outer walls; R3 any side of the room that has an inner wall."""
import sys; sys.path[:0] = ["sim"]
import numpy as np
from scipy import ndimage
import villa_gen
W, F1, R = 15.0, 3.5, 0.05
rng = np.random.default_rng(1); N = 4000
ov = lambda a, b, L: max((min(b, d) - max(a, c) for c, d in L), default=0.0)
ix = lambda v: int(round(v / R)) + 1
tot = {k: [0.0, 0.0, 0] for k in ("R1", "R2", "R3")}
for s in (502, 503, 504, 505):
    V = villa_gen.make(s); WA = V["WALLS"]; D = V["OUT"]["depth"]; outer = WA[:4]; row = {k: [0.0, 0.0, 0] for k in tot}
    def add(k, rule, rand): row[k][0] += rule; row[k][1] += rand; row[k][2] += 1
    for fl, z0 in enumerate((0, F1)):
        I = [w for w in WA[4:] if w["z"][0] == z0]
        for w in I:
            j = sorted({w["a"], w["b"], *[o["at"] for o in I if o is not w and o["axis"] != w["axis"] and w["a"] < o["at"] < w["b"] and o["a"] - .01 <= w["at"] <= o["b"] + .01]})
            for a, b in zip(j[:-1], j[1:]):
                if b - a < 1.2: continue
                hit = lambda p: ov(p, p + .9, w["doors"]) >= .45
                add("R1", np.mean([hit(a + .3), hit(b - 1.2)]), np.mean([hit(p) for p in rng.uniform(a, max(b - .9, a + 1e-6), N)]))
        g = np.ones((ix(W) + 2, ix(D) + 2), bool); g[[0, -1], :] = g[:, [0, -1]] = False; g[1, :] = g[ix(W), :] = False; g[:, 1] = g[:, ix(D)] = False
        for w in I:
            if w["axis"] == "x": g[ix(w["a"]):ix(w["b"]) + 1, ix(w["at"])] = False
            else: g[ix(w["at"]), ix(w["a"]):ix(w["b"]) + 1] = False
        lab, n = ndimage.label(g); area = np.bincount(lab.ravel()) * R * R
        if fl:
            wins = [[(q[0], q[1]) for q in o["windows"] if q[2] > F1] for o in outer]; lens = np.array([o["b"] for o in outer])
            rnd = []
            for _ in range(N):
                k = rng.choice(4, p=lens / lens.sum()); p = rng.uniform(0, lens[k] - 1.2); rnd.append(ov(p, p + 1.2, wins[k]) >= .6)
            rnd = np.mean(rnd)
            for k, o in enumerate(outer):
                line = [lab[i, ix(0.2)] for i in range(ix(W) + 1)] if o["name"] == "facade" else [lab[i, ix(D - .2)] for i in range(ix(W) + 1)] if o["name"] == "back" else \
                       [lab[ix(.2), i] for i in range(ix(D) + 1)] if o["name"] == "west" else [lab[ix(W - .2), i] for i in range(ix(D) + 1)]
                line = np.array(line)
                for r in set(line) - {0}:
                    at = np.flatnonzero(line == r)
                    if len(at) * R < 1.4: continue
                    m = (at.mean() - 1) * R
                    add("R2", ov(m - .6, m + .6, wins[k]) >= .6, rnd)
        for r in range(1, n + 1):
            if not 0.6 < area[r] < 5.0: continue
            xs, ys = np.nonzero(lab == r); x0, x1, y0, y1 = [(q - 1) * R for q in (xs.min(), xs.max(), ys.min(), ys.max())]
            sides = []
            for axis, at, a, b, out in (("y", x0, y0, y1, (-1, 0)), ("y", x1, y0, y1, (1, 0)), ("x", y0, x0, x1, (0, -1)), ("x", y1, x0, x1, (0, 1))):
                m = (a + b) / 2; cx, cy = (at, m) if axis == "y" else (m, at)
                px, py = ix(cx) + 5 * out[0], ix(cy) + 5 * out[1]
                if not (0 <= px < lab.shape[0] and 0 <= py < lab.shape[1]) or lab[px, py] in (0, r): continue
                door = any(w["axis"] == axis and abs(w["at"] - at) < .15 and ov(a, b, w["doors"]) >= .45 for w in I)
                sides.append((area[lab[px, py]], door))
            if sides: add("R3", max(sides)[1], np.mean([d for _, d in sides]))
    print(f"G{s}: " + ", ".join(f"{k} {v[0]:.1f} right of {v[2]} (random {v[1]:.1f})" for k, v in row.items()))
    for k, v in row.items():
        for i in range(3): tot[k][i] += v[i]
for k, (a, b, n) in tot.items(): print(f"{k}: {a:.1f}/{n} = {100 * a / max(n, 1):.0f}% right; random {100 * b / max(n, 1):.0f}%; {n - a:.1f} false marks")
