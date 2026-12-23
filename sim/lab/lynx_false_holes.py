"""Which thing makes holes in PLAIN ground floor walls? The plain pieces of crane_depth_window.py (1.2 m, 8 m of walk, G501 and G503 front, garden emptied, seen houses) with what stands on the rays from the walk to each piece.
  python sim/lab/lynx_false_holes.py <house>     saves one row per piece; then: python sim/lab/lynx_false_holes.py table"""
import sys, io, json, runpy, contextlib; sys.path[:0] = ["sim", "sim/lab"]
import numpy as np
P = "/tmp/claude-1000/s/314614984985/scratchpad/lynx_holes_{}.json"
if sys.argv[1] != "table":
    h = sys.argv[1]; f = f"results/neon/raw_hollow_{h}_front_far20_pole_back10_low_v_raven_yard_gone.npz"
    import crane_controls as C; C.plan(h); sys.argv = ["x", f, "1.2"]
    with contextlib.redirect_stdout(io.StringIO()): g = runpy.run_path("sim/lab/crane_depth_window.py", run_name="__main__")
    V = g["s"].V; s = g["s"]; a = s.a; z = 1.2; face = next(w for w in V.WALLS if w["name"] == "facade")
    holes_in = [(x0, x1) for x0, x1, z0, z1, *_ in face["windows"] if z0 < z < z1] + [tuple(d) for d in face["doors"]]
    rc = face.get("rc_s") or []; boxes = [x["box"] for x in V.FURNITURE if x["cls"] not in ("door", "gate", "car") and x["box"][4] < z < x["box"][5]]
    W = {w["name"]: w for w in g["W"]}; cross = [w for w in V.WALLS if w["axis"] == "y" and w["z"][0] < .1]; out = []
    for name, c, r in g["plain"]:
        w = W[name]; D = w["at"]; xp = np.linspace(c, c + .9, 7); xa = c + .45 + np.linspace(-4, 4, 81); wt = g["F"].tukey((xa - c - .45) / 8); wt = wt[None, :] / wt.sum() / len(xp)
        xf = xa[None, :] + (xp[:, None] - xa[None, :]) * a / (a + D)      # where the ray crosses the front face
        win = np.zeros(xf.shape, bool)
        for x0, x1 in holes_in: win |= (xf > x0) & (xf < x1)
        col = np.zeros(xf.shape, bool)
        for q in rc: x0, x1 = (q[0], q[1]) if np.ndim(q) else (q - .15, q + .15); col |= (xf > x0) & (xf < x1)
        fur = np.zeros(xf.shape, bool); t = np.linspace(.01, .99, 120)
        for y in t * D:
            x = xa[None, :] + (xp[:, None] - xa[None, :]) * (a + y) / (a + D)
            for b in boxes:
                if b[2] <= y <= b[3]: fur |= (x > b[0]) & (x < b[1])
        near = any(c - .6 <= q["at"] <= c + 1.5 and q["a"] - .3 <= D <= q["b"] + .3 for q in cross)
        out.append(dict(house=h, wall=name, x=float(c), D=D, db=float(r[2][0]), win=float((win * wt).sum()), col=float((col * wt).sum()), fur=float((fur * wt).sum()), cross=bool(near)))
    json.dump(out, open(P.format(h), "w")); print(h, len(out), "pieces", sum(o["db"] >= 6 for o in out), "false holes; rc_s", rc, "front openings at 1.2 m", holes_in, "boxes at 1.2 m", len(boxes)); sys.exit()
R = sum((json.load(open(P.format(h))) for h in ("G501", "G503")), []); H = [r for r in R if r["db"] >= 6]; G = [r for r in R if r["db"] < 6]
print(f"{len(H)} false holes, {len(G)} good plain pieces. Share with the suspect; chance = its share of all {len(R)} pieces (what 14 picked at random would show).")
def row(name, t):
    a, b, c = sum(map(t, H)), sum(map(t, G)), sum(map(t, R)); rng = np.random.default_rng(1); v = np.array([t(r) for r in R])
    p = np.mean([rng.choice(v, len(H), replace=False).sum() >= a for _ in range(20000)])
    print(f"{name:48s} holes {a:2d}/{len(H)} = {a / len(H):4.0%} | good {b:2d}/{len(G)} = {b / len(G):4.0%} | chance {c / len(R):4.0%} | as many or more by luck {p:.2f}")
row("front window or door on 30 % of the rays or more", lambda r: r["win"] >= .3)
row("concrete column in the front on 10 % or more", lambda r: r["col"] >= .1)
row("furniture on 20 % of the rays or more", lambda r: r["fur"] >= .2)
row("a cross wall meets at or beside the piece", lambda r: r["cross"])
row("wall 3 m or deeper", lambda r: r["D"] >= 3.)
row("wall 5 m or deeper", lambda r: r["D"] >= 5.)
for k in ("win", "col", "fur"): print(f"median ray share {k}: holes {np.median([r[k] for r in H]):.0%}, good {np.median([r[k] for r in G]):.0%}")
walls = sorted({(r["house"], r["wall"]) for r in R})
for w in walls:
    m = [r for r in R if (r["house"], r["wall"]) == w]; print(f"  {w[0]} {w[1]:12s} depth {m[0]['D']:.1f} m: {sum(r['db'] >= 6 for r in m)} holes of {len(m)}")
