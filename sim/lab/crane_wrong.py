"""Every wrong metre of the frozen factory limit on G502, with what stands there. Truth used only to explain. Simulated. No arguments."""
import sys; sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, crane_factory as F, crane_controls as C
import os, importlib
u, v, A, walls = F.load("G502", [f"results/neon/raw_hollow_G502_{s}_d100_noext_fb40.npz" for s in ("west", "east")])
import villa as V
per = []
for s in ("west", "east"):
    f = f"results/neon/raw_hollow_G502_{s}_d100_noext_fb40.npz"; _, x, d, M, _ = F.ns["focus_side_fullband"](f, "G502", s)
    col = lambda p, grid: np.interp(grid, d, M[np.argmin(np.abs(x - p))], left=np.nan, right=np.nan)
    per.append(np.nan_to_num(np.array([col(p, 15. - v if s == "east" else v) - col(p, np.arange(-.15, .25, .03)).max() for p in u]), nan=-999.))
on = C.on_at(A, F.LIMIT); W = [w for w in walls if w["axis"] == "y"]
inside = lambda p, w: w["a"] < p < w["b"]
wrong = [(i, j) for i, j in zip(*np.nonzero(on)) if min([abs(w["at"] - v[j]) for w in W if inside(u[i], w) and not C.near(np.array([u[i]]), w["doors"], 0)[0]] + [9]) > .3]
right = on.sum() - len(wrong)
runs = []
for i, j in sorted(wrong, key=lambda q: (q[1], q[0])):
    for r in runs:
        if i - r[-1][0] <= 2 and i >= r[-1][0] and abs(v[j] - v[r[-1][1]]) <= .09: r.append((i, j)); break
    else: runs.append([(i, j)])
print(f"{on.sum()*.1:.1f} m drawn, {len(wrong)*.1:.1f} m wrong, in {len(runs)} pieces")
for r in sorted(runs, key=len, reverse=True):
    I = [i for i, _ in r]; a, b = u[min(I)] - .05, u[max(I)] + .05; dep = float(np.median([v[j] for _, j in r]))
    lev = [np.median([p[i, j] for i, j in r]) - F.LIMIT for p in per]
    what = []
    for w in V.WALLS:
        if w["z"][0] > .1: continue
        if w["axis"] == "y":
            if abs(w["at"] - dep) <= .45:
                if any(min(b, q1) - max(a, q0) > 0 for q0, q1 in w["doors"]): what.append(f"doorway of {w['name']} at {w['at']:.2f}")
                if min(b, w["b"]) - max(a, w["a"]) > 0: what.append(f"{w['name']} itself at {w['at']:.2f} ({dep - w['at']:+.2f} m)")
                elif min(abs(a - w["b"]), abs(b - w["a"])) <= .6: what.append(f"past the end of {w['name']}")
        else:  # a wall running from the walk inwards: its line sits at along = at, from depth a to b
            if a - .3 <= w["at"] <= b + .3 and w["a"] - .3 <= dep <= w["b"] + .3: what.append(f"cross wall {w['name']} at along {w['at']:.2f}" + (" (its end)" if min(abs(dep - w["a"]), abs(dep - w["b"])) <= .35 else ""))
    for q in V.FURNITURE:
        x0, x1, y0, y1, z0, z1 = q["box"]
        if z0 < 2.6 and min(b, y1) - max(a, y0) > 0 and x0 - .35 <= dep <= x1 + .35: what.append(f"{q['name']} (x {x0:.2f} to {x1:.2f}, top {z1:.1f} m)")
    for s, dd in (("west", dep), ("east", 15 - dep)):
        other = [(w["name"], w["at"] if s == "west" else 15 - w["at"]) for w in W if min(b, w["b"]) - max(a, w["a"]) > 0]
        what += [f"twice the {s} depth of {n}" for n, q in other if abs(dd - 2 * q) <= .25 and lev[s == "east"] > 0]
    print(f"{len(r)*.1:.1f} m | along {a:.1f} to {b:.1f} | depth {dep:.2f} from west | over limit west {lev[0]:+.0f} east {lev[1]:+.0f} dB | {'; '.join(what) or 'nothing listed'}")
for off in (0., .11):
    for forgive in (False, True):
        i, j = np.nonzero(on); vv = v - off
        _, at, has, hd = C.truth(walls) if False else (None, np.array([w["at"] for w in W]), np.array([(u > w["a"]) & (u < w["b"]) & ~C.near(u, w["doors"], 0) for w in W]), np.array([(u > w["a"]) & (u < w["b"]) & C.near(u, w["doors"], .3) for w in W]))
        bad = (np.where(has[:, i].T, np.abs(at[None] - vv[j][:, None]), 9.).min(1) > .3)
        if forgive: bad &= ~(np.where(hd[:, i].T, np.abs(at[None] - vv[j][:, None]), 9.).min(1) <= .35)
        hit = sum((np.abs(vv[j][i == k] - at[n]) <= .2).any() for n in range(len(W)) for k in np.flatnonzero(has[n]))
        print(f"depths moved {off:.2f} m nearer the west wall{', doorways forgiven' if forgive else ''}: shown {hit/has.sum():.2f}, wrong {bad.mean():.2f}")
# Otter's delay: each side hears a wall too deep from its OWN face, so shift each side's map before joining (4 cells = 0.12 m)
move = lambda p, k: np.roll(np.where(p > -900, p, -999.), k, axis=1)
B = np.fmax(move(per[0], -4), move(per[1], 4)); on2 = C.on_at(B, F.LIMIT)
for forgive in (False, True):
    h, d, w, tot = C.count(on2, walls, forgive) if len(u) == len(C.u) else (0, 1, 0, 1)
    print(f"each side moved 0.12 m toward itself{', doorways forgiven' if forgive else ''}: shown {h/tot:.2f}, wrong {w/d:.2f}")
