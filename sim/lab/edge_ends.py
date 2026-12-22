"""How strong are the edge paths whose touch point lies within 2 cm of the end of its edge? (The tracer has no path for the corner there.) Same 12 places of G501 as corner_size.py. An edge line ends where, on the same straight line, no rim of any sheet goes on. dB under the outer wall echo. Simulated.
Usage: SIDE=back RAYS=200000 python edge_ends.py <out.json>"""
import os, sys, json, gc; os.environ["HARD"] = "1"; os.environ["HOLLOW"] = "0"; os.environ.update(EDGE_MIX="2", JOINTS="1", RIM_PAIRS="1"); sys.path[:0] = ["sim", "sim/lab"]; import numpy as np, walk_hollow as K, around as A, villa as V, mitsuba as mi, sionna.rt, ray_share, seam_rays, s_fix, edge_fix, edge_mix, joints, rim_pairs as P, seams, hollow_rims as X, drjit as dr
from collections import defaultdict
side = os.environ["SIDE"]; name0 = os.environ["VILLA"]; K.YAW_DEG = A.YAW[side]; K.PANEL_W = 99; rays = int(os.environ["RAYS"]); F = K.FREQS; w = np.hanning(len(F)); G = np.arange(0, 16, .02); Z = np.exp(2j * np.pi * np.outer(G, F) * 2 / 299792458.) / len(F); prof = lambda h: (np.array(h).reshape(-1, len(F)) * w) @ Z.T; L = lambda x: float(20 * np.log10(x + 1e-15)); rms = lambda x: np.sqrt((np.abs(x) ** 2).mean())
os.environ["VILLA"] = f"{name0}_en{os.getpid()}"; xml, objs = K.build("A_bnd"); md = os.path.dirname(xml) + "/meshes/"; lines = defaultdict(list); q3 = lambda x: int(round(x / 3e-3))
for k in objs:
    for ax, at, u0, u1, z0, z1 in seams.rectangles(*seams.read_ply(md + k + ".ply")):
        o = [i for i in range(3) if i != ax]; m = (objs[k]["mat"], objs[k]["t"], ax)
        for (run, fix, a, b, c0) in ((o[1], o[0], z0, z1, (u0, u1)), (o[0], o[1], u0, u1, (z0, z1))):
            for s, c in zip((1, -1), c0): p = [0, 0, 0]; p[ax] = at; p[fix] = c; i, j = [x for x in range(3) if x != run]; lines[run, q3(p[i]), q3(p[j])].append((a, b, m, s, p[i], p[j]))
ends = []
for (run, *_), S in lines.items():                       # keep the parts that are a rim: a seam has the same sheet on both sides
    cut = np.unique(np.round([x for s in S for x in s[:2]], 3)); on = []
    for a, b in zip(cut[:-1], cut[1:]):
        c = defaultdict(set); [c[s[2]].add(s[3]) for s in S if s[0] < (a + b) / 2 < s[1]]; on.append(any(len(v) == 1 for v in c.values()) and b - a > 2e-3)
    for i, x in enumerate(on):
        for e, nb in ((cut[i], i > 0 and on[i - 1]), (cut[i + 1], i + 1 < len(on) and on[i + 1])):
            if x and not nb: p = np.zeros(3); r = [y for y in range(3) if y != run]; p[r] = S[0][4:6]; p[run] = e; ends.append(p)
ends = np.array(ends); from scipy.spatial import cKDTree; tree = cKDTree(ends); print("known place, distance to nearest listed end", round(float(tree.query([10.15, V.OUT["depth"] if False else 12.143, 1.0])[0]), 3), "m"); print(side, "edge lines", len(lines), "ends", len(ends), flush=True); MODE = [0]; N = [0, 0]; real = P.merge
def merge(a, inter, verts, objects, prims, tau, valid):
    a = real(a, inter, verts, objects, prims, tau, valid); e = (inter == 8) & valid[None]; hit = np.zeros(e.shape, bool); v = verts[e]; hit[e] = tree.query(v)[0] < .02; near = hit.any(0)
    if MODE[0]: N[0] += int(near.sum()); N[1] += int(e.any(0).sum()); a = np.where(near[:, :, None], 0, a)
    return a
P.merge = merge; X.switch_H(K, True)
wide = V.OUT["width"] if side in ("back", "front") else V.OUT["depth"]; inv = {"back": lambda q: q["axis"] == "y", "west": lambda q: q["axis"] == "x"}[side]
at = [q["at"] for q in V.WALLS if inv(q) and q["z"][0] == 0 and 1 < q["at"] < wide - 1 and not q["name"] in ("west", "east", "front", "back", "facade")]; near = [float(np.clip(at[i % len(at)] + (.4, -.5, .7)[i % 3], 1, wide - 1)) for i in range(3)]; free = [x for x in np.arange(1.2, wide - 1.2, .25) if all(abs(x - e) > 1 for e in at)]; far = [float(free[i]) for i in np.linspace(0, len(free) - 1, 3).astype(int)]; res = []
for x in near + far:
    tx = [(*p, "p") for p in A.to_house(side, [(x, -A.DIST, 2.)])]; rx = [(*p, "p") for p in A.to_house(side, [(x + .025 + u, -A.DIST, z) for z in (2., 2.3) for u in np.linspace(-.85, .85, 9)])]; H = {}; K.SEED = 42; N[:] = [0, 0]
    for n, m in (("all", 0), ("again", 0), ("without", 1)): MODE[0] = m; gc.collect(); dr.flush_malloc_cache(); H[n] = prof(K.run_window(xml, objs, tx, rx, 8, rays)[0])
    d = G - A.DIST; top = np.abs(H["all"][:, np.abs(d) < .3]).max(); lev = lambda h: [round(L(rms(h[:, (d >= a) & (d < b)]) / top)) for a, b in ((.5, 2), (2, 4), (4, 7))]; r = dict(side=side, x=round(x, 2), echo=lev(H["all"]), ends=lev(H["all"] - H["without"]), repeat=lev(H["all"] - H["again"]), near=N[0], edge_paths=N[1]); res.append(r); print(r, flush=True)
json.dump(res, open(sys.argv[1], "w"))
