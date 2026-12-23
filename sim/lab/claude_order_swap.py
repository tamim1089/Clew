# does the frozen house reader give the same plan when the two men are joined in the other order? seen house G503 only
import sys, io, contextlib
sys.path.insert(0, "sim/lab"); src0 = open("sim/lab/raven_house.py").read()
i = src0.index("\ntry:\n"); sys.argv = ["raven_house.py", "G503"]
ns = {"__name__": "x", "__file__": "sim/lab/raven_house.py"}
exec(src0[:i], ns)
with contextlib.redirect_stdout(io.StringIO()):
    import crane_own_height as C
    one, pieces = ns["readers"](C); read = {"reader": one, "pieces": pieces, "rule C": C.O.lines}
    R = []
    for fl, tag in (("ground", "over"), ("up", None)):
        q = []
        for s in ("front", "back"):
            p = C.path("G503", s, "over") if tag else C.row41("G503", s)[0]; z = C.load(p)
            if not tag: z["lim"] = C.UP_LIMIT
            q.append(z)
        m = ns["METHOD"][fl]; r = ns["RING"] if m != "rule C" else 0.
        S = [(z, read[m](z)) for z in q]; a, b = ns["plan"](S, r), ns["plan"](S[::-1], r)
        f = lambda D: {k: sorted(round(x, 4) for x in v) for k, v in D.items() if v}
        R.append((fl, sum(map(len, a.values())), f(a) == f(b)))
print("G503, front then back against back then front (simulated, seen house):", R)
