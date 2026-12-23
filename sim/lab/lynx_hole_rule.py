"""Do the plain "holes" come from how the depth is picked? Same pieces and doorways as crane_depth_window.py (8 m, 1.2 m), three ways: the wall beside picks the depth (as now),
each place takes its own loudest depth, or one fixed depth (+0.19 m, the measured wall peak). Simulated, seen houses, a look.
  python sim/lab/lynx_hole_rule.py <house>"""
import sys, io, runpy, contextlib; sys.path[:0] = ["sim", "sim/lab"]
import numpy as np
h = sys.argv[1]; z = float(sys.argv[2]) if len(sys.argv) > 2 else 1.2; f = sys.argv[3] if len(sys.argv) > 3 else f"results/neon/raw_hollow_{h}_front_far20_pole_back10_low_v_raven_yard_gone.npz"; import crane_controls as C; C.plan(h); sys.argv = ["x", f, str(z)]
with contextlib.redirect_stdout(io.StringIO()): g = runpy.run_path("sim/lab/crane_depth_window.py", run_name="__main__")
s, D, u = g["s"], g["D"], g["u"]; off = np.arange(-.05, .351, .03); n = {}
for w in g["W"]:
    if not w["doors"]: continue
    lanes = np.array([x for x in u if w["a"] < x < w["b"] and not D.other_wall(dict(W=g["W"]), w, x)])
    if len(lanes) < 6: continue
    L = np.array([s.level(z, x, s.depth(w["at"]) + off, (8.,))[:, 0] for x in lanes]); indoor = lambda x, m: any(c - m <= x <= e + m for c, e in w["doors"])
    items = [("plain", c) for name, c, r in g["plain"] if name == w["name"]] + [(t, a) for name, a, t, r in g["views"] if name == w["name"]]
    for kind, a in items:
        b = a + .9 if kind == "plain" else next(e for c, e in w["doors"] if c == a)
        door = np.flatnonzero((lanes >= a + .15) & (lanes <= b - .15)); beside = [i for i, x in enumerate(lanes) if not indoor(x, .15) and not (a <= x <= b) and a - 1.2 <= x <= b + 1.2]
        if len(door) < 3 or len(beside) < 3: continue
        k = int(np.median(L[beside], 0).argmax()); j = int(np.abs(off - .19).argmin()); db = lambda p, q: 20 * np.log10((p + 1e-30) / (q + 1e-30))
        for rule, v in (("beside picks", db(np.median(L[beside, k]), np.median(L[door, k]))), ("own peak", db(np.median(L[beside].max(1)), np.median(L[door].max(1)))), ("fixed depth", db(np.median(L[beside, j]), np.median(L[door, j])))):
            n.setdefault((rule, kind), []).append(v)
for (rule, kind), v in sorted(n.items()): print(h, rule, kind, sum(x >= 6 for x in v), len(v), " ".join(f"{x:.1f}" for x in v) if kind != "plain" else f"median {np.median(v):.1f}")
