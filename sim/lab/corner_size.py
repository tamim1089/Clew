"""Size of the corner faults in a real window: box corner and L (hollow_rims.CORNERS), T (inner walls end 1.5 cm before the wall they meet, so that their end is an edge again; compared at the same seed). dB under the echo at the same depth and under the outer wall. G501, back and west, 12 places, half within 1 m of a T. Simulated.
Usage: SIDE=back python corner_size.py <out.json>"""
import os, sys, time, json, gc; os.environ["HARD"] = "1"; os.environ["HOLLOW"] = "0"; sys.path[:0] = ["sim", "sim/lab"]; import numpy as np, walk_hollow as K, around as A, villa as V, hollow_rims as X, seams, drjit as dr; from e3_scene import write_ply
side = os.environ["SIDE"]; name0 = os.environ["VILLA"]; K.YAW_DEG = A.YAW[side]; K.PANEL_W = 99; rays = int(os.environ["RAYS"]); F = K.FREQS; w = np.hanning(len(F)); G = np.arange(0, 16, .02); Z = np.exp(2j * np.pi * np.outer(G, F) * 2 / 299792458.) / len(F); prof = lambda h: (np.array(h).reshape(-1, len(F)) * w) @ Z.T; L = lambda x: float(20 * np.log10(x + 1e-15)); rms = lambda x: np.sqrt((np.abs(x) ** 2).mean())
def scene(tag, gap):
    os.environ["VILLA"] = f"{name0}_{tag}{os.getpid()}"; xml, objs = K.build("A_bnd"); n = 0; d = os.path.dirname(xml) + "/meshes/"; R = {k: seams.rectangles(*seams.read_ply(d + k + ".ply")) for k in objs}
    if gap:
        for k in [k for k in objs if "wall_in" in k or "rc_in" in k]:
            Q = []
            for ax, at, u0, u1, z0, z1 in R[k]:                      # upright wall piece: u runs along the wall, z up
                o = [i for i in range(3) if i != ax]; lim = [u0, u1]
                for e in (0, 1):
                    c = lim[e]
                    if any(r[0] == o[0] and abs(r[1] - c) < 2e-3 and r[2] - 2e-3 < at < r[3] + 2e-3 and r[4] < z1 and r[5] > z0 for q in objs if "wall" in q or "rc_" in q for r in R[q]): lim[e] += gap * (1 - 2 * e); n += 1
                P = lambda a, b: tuple(float(x) for x in np.eye(3)[ax] * at + np.eye(3)[o[0]] * a + np.eye(3)[o[1]] * b); Q.append([P(lim[0], z0), P(lim[1], z0), P(lim[1], z1), P(lim[0], z1)])
            write_ply(d + k + ".ply", Q)
        print(side, "wall ends moved", n, flush=True)
    return xml, objs
S0, S1 = scene("co", 0), scene("cg", .015); wide = V.OUT["width"] if side in ("back", "front") else V.OUT["depth"]; inv = {"back": lambda q: q["axis"] == "y", "west": lambda q: q["axis"] == "x"}[side]
ends = [q["at"] for q in V.WALLS if inv(q) and q["z"][0] == 0 and 1 < q["at"] < wide - 1 and not q["name"] in ("west", "east", "front", "back", "facade")]; near = [float(np.clip(ends[i % len(ends)] + (.4, -.5, .7)[i % 3], 1, wide - 1)) for i in range(3)]; free = [x for x in np.arange(1.2, wide - 1.2, .25) if all(abs(x - e) > 1 for e in ends)]; far = [float(free[i]) for i in np.linspace(0, len(free) - 1, 3).astype(int)]; res = []
for g, x in [("near T", x) for x in near] + [("away", x) for x in far]:
    tx = [(*p, "p") for p in A.to_house(side, [(x, -A.DIST, 2.)])]; rx = [(*p, "p") for p in A.to_house(side, [(x + .025 + u, -A.DIST, z) for z in (2., 2.3) for u in np.linspace(-.85, .85, 9)])]; H = {}
    for n, sc, co, seed in (("base", S0, 0, 42), ("seed", S0, 0, 43), ("corners", S0, 1, 42), ("gap", S1, 0, 42)): K.SEED = seed; X.CORNERS[0] = bool(co); X.switch_H(K, True); gc.collect(); dr.flush_malloc_cache(); H[n] = prof(K.run_window(*sc, tx, rx, 8, rays)[0])
    d = G - A.DIST; top = np.abs(H["base"][:, np.abs(d) < .3]).max(); r = dict(side=side, group=g, x=round(x, 2))
    for n, h in (("echo", H["base"]), *((n, H[n] - H["base"]) for n in ("seed", "corners", "gap"))): r[n] = [round(L(rms(h[:, (d >= a) & (d < b)]) / top)) for a, b in ((.5, 2), (2, 4), (4, 7), (7, 10))]
    res.append(r); print(r, flush=True)
print("counts", X.COUNT); json.dump(res, open(sys.argv[1], "w"))
