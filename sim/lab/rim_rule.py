"""COPY of edge_rule.py: 'lib' = as scanned since 10:36, against joints.py, rim_pairs.py and both. Does it change what the radar receives by more than another seed does? Received echo: all paths of a pair with their phases, 401 tones. Simulated. One side per call.
Walls: places in front of windows and of plain wall, difference per depth, dB under that place's outer wall echo. Doors: strength in the depth window of the leaf (straight on) and of the rim (1.2 m to the side, so that the flat wall is not at the same range), shut and open apart.
Usage: VILLA=G501 SIDE=back HARD=1 RAYS=4000000 python edge_rule.py walls|doors <out.json>"""
import os, sys, time, json, gc; sys.path[:0] = ["sim", "sim/lab"]; os.environ["HARD"] = "1"; import numpy as np, walk as K, around as A, s_fix, edge_mix, rim_pairs, joints, villa as V
side = os.environ["SIDE"]; what, out = sys.argv[1:3]; os.environ["VILLA"] += f"_er{os.getpid()}"; K.YAW_DEG = A.YAW[side]; xml, objs = K.build("A_bnd"); K.PANEL_W = 99; rays = int(os.environ["RAYS"]); W, D = 15.0, V.OUT["depth"]
F = K.FREQS; w = np.hanning(len(F)); G = np.arange(0, 16, .02); X = np.exp(2j * np.pi * np.outer(G, F) * 2 / 299792458.) / len(F); prof = lambda h: (h * w) @ X.T
FORMS = (("lib", 0, 42), ("seed", 0, 43), ("joints", 1, 42), ("corners", 2, 42), ("both", 3, 42), ("both seed", 3, 43)); FORMS = [q for q in FORMS if q[0] in "lib,seed,joints,corners,both,both seed".split(",")]
def runs(t, r):
    import drjit as dr
    tx = [(*p, "p") for p in A.to_house(side, t)]; rx = [(*p, "p") for p in A.to_house(side, r)]; H = {}
    for n, m, s in FORMS: joints.switch(0); edge_mix.switch(2); rim_pairs.switch(m > 1); joints.switch(m & 1); K.SEED = s; gc.collect(); dr.flush_malloc_cache(); H[n] = prof(np.concatenate([K.run_window(xml, objs, [q], rx, 8, rays)[0][:, 0] for q in tx]))
    assert all(np.isfinite(v).all() for v in H.values()); return H
res = []; DIST = A.DIST; L = lambda x: float(20 * np.log10(x + 1e-15)); rms = lambda x: np.sqrt((np.abs(x) ** 2).mean())
face = next(q for q in V.WALLS if q["name"] == {"front": "facade"}.get(side, side)); flip = (lambda u: u)
if what == "walls":
    win = [(a, b) for a, b, z0, z1, *_ in face["windows"] if z0 < 2.0 < z1]; dr_ = [(a, b) for a, b in face["doors"]]; P = [("window", round((a + b) / 2, 2)) for a, b in win]; free = [x for x in np.arange(1.5, face["b"] - 1.4, .5) if all(x < a - .8 or x > b + .8 for a, b in win + dr_)]; n = min(3, len(free)); P = P[:3]; P += [("plain wall", round(float(free[i]), 2)) for i in np.linspace(0, len(free) - 1, n).round().astype(int)]
    for g, x in P:
        t0 = time.time(); H = runs([(x, -DIST, 2.0)], [(x + .025 + u, -DIST, z) for z in (2.0, 2.3) for u in np.linspace(-.85, .85, 9)]); d = G - DIST; top = max(np.abs(H["lib"][:, np.abs(d) < .3]).max(), 1e-15); row = dict(side=side, group=g, x=x)
        for n, h in (("echo", H["lib"]), ("seed", H["seed"] - H["lib"]), *((q, H[q] - H["lib"]) for q in ("joints", "corners", "both")), ("seed both", H["both seed"] - H["both"])): row[n] = [round(L(rms(h[:, (d >= a) & (d < b)]) / top), 1) for a, b in ((.5, 2), (2, 4), (4, 7), (7, 10))]
        row["wall"] = round(L(top), 1); res.append(row); print(f"{side} {g:10s} x {x:5.2f} | echo {row['echo']} | seed {row['seed']} | joints {row['joints']} | corners {row['corners']} | both {row['both']} | seed both {row['seed both']} | {time.time() - t0:.0f} s", flush=True)
else:
    inv = {"back": lambda x, y: (x, D - y), "front": lambda x, y: (x, y), "west": lambda x, y: (y, x), "east": lambda x, y: (y, W - x)}[side]; along = "x" if side in ("front", "back") else "y"
    for q in V.WALLS:
        if q["axis"] != along or not q["doors"]: continue
        for i, (a, b) in enumerate(q["doors"]):
            z = 2.0 if q["z"][0] == 0 or q["name"] == "facade" else 4.2; m = (a + b) / 2; n, deep = inv(*((m, q["at"]) if along == "x" else (q["at"], m)))
            if deep < .3 or deep > 9: continue
            shut = f"furn_door_{q['name']}_{i}" in objs; s0 = n + (1.2 if n < face["b"] / 2 else -1.2) + ((b - a) / 2) * (1 if n < face["b"] / 2 else -1); t0 = time.time(); off = (.025, .125, .225, -.075, -.175)
            j = n + ((b - a) / 2) * (1 if s0 > n else -1); walls = sum(1 for k in V.WALLS if k["axis"] == along and k["z"][0] <= z < k["z"][1] and 0 < inv(*((m, k["at"]) if along == "x" else (k["at"], m)))[1] < deep - .1 and k["a"] <= m <= k["b"]); add = .17 + .087 * walls
            H1, H2 = runs([(n, -DIST, z)], [(n + o, -DIST, z) for o in off]), runs([(s0, -DIST, z)], [(s0 + o, -DIST, z) for o in off]); R1, R2 = deep + DIST + add, np.hypot(deep + DIST, s0 - j) + add; f = lambda H, R: {k: round(L(rms(h[:, (G > R - .2) & (G < R + .2)])), 1) for k, h in H.items()}
            r = dict(side=side, door=f"{q['name']}_{i}", shut=shut, deep=round(float(deep), 2), walls=walls, face=f(H1, R1), rim=f(H2, R2)); res.append(r); print(f"{side} {r['door']:14s} {'shut' if shut else 'open'} {deep:4.1f} m deep, {walls} inner walls before it | straight on {r['face']} | rim {r['rim']} | {time.time() - t0:.0f} s", flush=True)
json.dump(res, open(out, "w"))
