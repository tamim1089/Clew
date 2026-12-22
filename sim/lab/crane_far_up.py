"""Are the wrong lines of a far scan upstairs walls, or luck? Wrong = no ground-floor wall within 0.3 m. Two named walls are moved in steps as controls. Truth only explains. Simulated.
  ... crane_far_up.py results/neon/raw_hollow_G502_west_far20_pole.npz f_y_back0 f_y_street0"""
import sys, re; sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, crane_far_score as S, crane_controls as C
f, names = sys.argv[1], sys.argv[2:]; h, side = re.search(r"raw_hollow_(\w+?)_(west|east|front|back)_", f).groups()
u, v, deep, flip, A0, Az, z0, g = S.one(f, h, side); G = S.walls_of(h, side); up = S.walls_of(h, side, True); import villa as V
none = np.full(A0.shape, -999.); gh = [(0, deep), (g, deep)] if flip else [(g, deep), (0, deep)]
def has(w, k): return w["a"] < u[k] < w["b"] and not C.near(np.array([u[k]]), w["doors"], 0)[0]
def on(walls, k, p, off=0.): return any(has(w, k) and abs(w["at"] + off - p) <= .3 for w in walls)
for rule, A in (("A", A0), ("B", Az)):
    maps = (none, A) if flip else (A, none); _, M = S.draw(rule, u, v, *maps, gh); wrong = [(k, p) for k, p in M if not on(G, k, p)]
    for label, sel in (("the named walls " + "+".join(names), [w for w in up if w["name"] in names]), ("all upstairs walls", up)):
        offs = (-2.5, -1., 0., 1., 2.5); got = {o: sum(on(sel, k, p, o) for k, p in wrong) * .1 for o in offs}
        sweep = [sum(on(sel, k, p, o) for k, p in wrong) * .1 for o in np.arange(-3, 3.01, .25) if abs(o) >= .5]
        print(f"{rule}: of {len(wrong)*.1:.1f} m wrong, on {label}: " + ", ".join(f"moved {o:+.1f} m {x:.1f} m" if o else f"TRUE PLACE {x:.1f} m" for o, x in got.items()) + f" | of {len(sweep)} moves of 0.5 to 3 m, {sum(x >= got[0.] for x in sweep)} do as well")
