"""Small sums for checklist rows on the two aimed G502 pole scans. Simulated. Truth only scores. Nothing is tuned or written; the frozen rule is imported as it is."""
import sys; sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, inspect, contextlib, io, crane_controls as C, crane_far_v4 as F
V, R = F.V, F.R; code = inspect.getsource(C.on_at); assert code.count(">= 8") == 1
def run_len(n): exec(code.replace(">= 8", f">= {n}"), C.__dict__)
Q = {}
for side in ("west", "front"):
    f = f"results/neon/raw_hollow_G502_{side}_far20_pole_aim.npz"
    for n in (4, 8, 12):
        run_len(n)
        with contextlib.redirect_stdout(io.StringIO()): q, M = V.face(f); a = V.score(q, M, ("ground", "up"))
        print(side, f"run {n/10} m: shown {a[0]/a[1]:.2f}, wrong {a[2]/a[3]:.2f} of {a[3]*.1:.1f} m, right {(a[3]-a[2])*.1:.1f} m wrong {a[2]*.1:.1f} m")
        if n == 8: Q[side] = (q, M)
for side, (q, M) in Q.items():
    u, v, W = q["u"], q["v"], q["W"]; L = [(float(u[k]), float(V.from_face(q, p)), float(p)) for k, p in M]
    print(side, f"depth bin {v[1]-v[0]:.3f} m, a peak must top +-{8*(v[1]-v[0]):.2f} m")
    ends = []; err = {}
    for w in W:
        us = sorted(x for x, d, p in L if w["a"] < x < w["b"] and abs(p - w["at"]) <= .3)
        if len(us) >= 8: ends += [us[0] - w["a"], w["b"] - us[-1]]
    print("  end shortfall of walls with 0.8 m or more drawn (m):", np.round(np.abs(ends), 1).tolist())
    for x, d, p in L:
        near = [w["at"] for w in W if w["a"] < x < w["b"] and abs(p - w["at"]) <= .3]
        front = sum(1 for y, e, r in L if y == x and r < p - .3)
        err.setdefault(min(front, 2), []).append((min(near, key=lambda z: abs(z - p)) - p) if near else None)
    for n, e in sorted(err.items()):
        r = [z for z in e if z is not None]; print(f"  {n} drawn lines in front: {len(e)*.1:.1f} m, wrong {1-len(r)/len(e):.2f}, middle signed depth error {np.median(r) if r else 0:+.2f} m")
q, M = Q["west"]
for name, x, y0, y1 in (("wardrobe_up", 10.65, 6.61, 8.66), ("wardrobe_up_2", 8.91, 7.0, 8.53)):
    hit = [(float(q["u"][k]), float(p)) for k, p in M if y0 < q["u"][k] < y1 and abs(p - x) <= .3]
    print(name, f"face at {x} m: {len(hit)*.1:.1f} m of line within 0.3 m; true wall within 0.3 m of that face:", any(abs(w['at'] - x) <= .3 and w['a'] < y1 and w['b'] > y0 for w in q["W"]))
q, M = Q["front"]
s = [(float(q["u"][k]), float(p)) for k, p in M if 6.98 < q["u"][k] < 8.58]
print("front, lanes over the stair (x 7.0 to 8.6):", len(s) * .1, "m drawn, depths", sorted({round(p, 1) for x, p in s}), "| not on a wall:", sum(not any(w["a"] < x < w["b"] and abs(w["at"] - p) <= .3 for w in q["W"]) for x, p in s) * .1, "m")
for side, (q, M) in Q.items():          # where the lines the score calls wrong really lie
    P = R.places(q); bad = [(k, p) for k, p in M if not any(abs(z - p) <= .3 for z in P[k])]
    door = sum(any(w["a"] < q["u"][k] < w["b"] and abs(w["at"] - p) <= .3 for w in q["W"]) for k, p in bad)
    print(f"{side}: {len(bad)*.1:.1f} m of lines scored wrong, {door*.1:.1f} m of them on a wall's own line in a doorway lane")
