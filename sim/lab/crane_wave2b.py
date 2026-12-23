"""Crane, wave 2b: crane_wave2.py's counts again with the frozen house reader and both sides joined as raven_house.py does (its pairs, plan, readers; ground floor, ring 0.6).
Seen houses G501 to G504 (both _over scans). Simulated; truth only scores."""
import os, sys, io, contextlib, importlib, warnings; warnings.filterwarnings("ignore"); sys.path[:0] = ["sim", "sim/lab"]; os.environ.setdefault("HARD", "1")
H = open("sim/lab/raven_house.py").read()
ns = {"src": open("sim/lab/raven_reader.py").read(), "RING": .6}
exec(H[H.index("def pairs("):H.index("def strict(")] + H[H.index("def readers("):H.index("def work(")], ns)
import numpy as np, crane_own_height as C, villa
read = ns["readers"](C)[0]; tot = {}; pair = [0, 0, 0]; pruns = [set(), set()]
for h in ("G501", "G502", "G503", "G504"):
    with contextlib.redirect_stdout(io.StringIO()):
        sides = [(q, read(q)) for q in (C.load(C.path(h, s, "over")) for s in ("front", "back"))]
    D = ns["plan"](sides, ns["RING"]); q0 = sides[0][0]
    os.environ["VILLA"] = h; importlib.reload(villa)
    W = C.O.walls(q0, ("ground",)); T = C.R.places(dict(q0, W=W))
    # the depth frame of the wall places must be villa y, or the furniture boxes do not line up
    assert all(all(any(abs(z - w["at"]) < .02 for w in villa.WALLS) for z in t) for t in T), "depth frame differs from villa y"
    for k, x in enumerate(q0["u"]):
        d = D.get(k, []); walls = [w["at"] for w in W if w["a"] < x < w["b"]]; near = lambda z: any(abs(z - y) <= .3 for y in walls)
        solid = sorted(T[k])
        for a, b in zip(solid, solid[1:]):
            if .15 < b - a < 1.7:
                got = [p for p, t in ((p, z) for z in (a, b) for p in d) if abs(p - t) <= .2]
                n = len(ns["pairs"](d, [a, b], .2)); pair[0] += 1; pair[1] += n == 2; pair[2] += n >= 1
                if n: pruns[0].add((h, round(a, 2), round(b, 2)))
                if n == 2: pruns[1].add((h, round(a, 2), round(b, 2)))
        for i, it in enumerate(villa.FURNITURE):
            x0, x1, y0, y1, z0, z1 = it["box"]
            if not (x0 < x < x1) or z0 > 2.5: continue
            r = tot.setdefault(it["cls"], [0, 0, 0, 0, set(), set(), set()])
            for n, sh, who in ((0, 0., 4), (2, -.6, 5), (2, .6, 5)):
                faces = [y0 + sh, y1 + sh]
                if any(near(z) for z in faces): continue
                hit = any(abs(p - z) <= .15 for p in d for z in faces); r[n] += hit; r[n + 1] += 1
                if hit: r[who].add((h, i))
    print(h, "joined lines in", sum(map(len, D.values())), "lane places", flush=True)
for c in ("table", "sofa", "kitchen", "metal"):
    a, n, b, m, on, aside, _ = tot[c]
    print(f"{c}: on the face {a} of {n} places ({a / max(n, 1):.3f}), from {len(on)} pieces; 0.6 m aside {b} of {m} ({b / max(m, 1):.3f}), from {len(aside)} pieces")
print(f"two walls 0.15 to 1.7 m apart: {pair[0]} places; both drawn {pair[2 - 1]} ({pair[1] / max(pair[0], 1):.3f}), at least one {pair[2]} ({pair[2] / max(pair[0], 1):.3f}); wall pairs with any hit {len(pruns[0])}, with both {len(pruns[1])}")
