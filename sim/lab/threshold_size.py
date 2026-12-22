"""Size of each threshold of the tracer in a real window: the same window and seed with one threshold changed. Works on a private copy of sionna (PYTHONPATH first) in which the coplanar test reads image_method.IMAGE_TOL. dB under the outer wall echo per depth part. Simulated.
LIMIT, written before the run: a change is a finding when it is above the second seed and less than 10 dB under the echo in the same part.
Usage: VILLA=G501 SIDE=back X=3.6 RAYS=300000 python threshold_size.py"""
import os, sys, time; os.environ.update(HARD="1", HOLLOW="0", FAST="1"); sys.path[:0] = ["sim", "sim/lab"]; import numpy as np, walk_hollow as K, around as A, mitsuba as mi, sionna.rt, sionna.rt.path_solvers.image_method as M, sionna.rt.utils.wedges as WG, sionna.rt.utils.ray_tracing as RT, seams
from e3_scene import write_ply
assert hasattr(M, "IMAGE_TOL"), "needs the private copy"; side, x0, rays = os.environ["SIDE"], float(os.environ["X"]), int(os.environ["RAYS"]); K.YAW_DEG = A.YAW[side]; K.PANEL_W = 99; K.TX_PER_TRACE = 0; v0 = os.environ["VILLA"]; F = K.FREQS; w = np.hanning(len(F)); R = np.arange(0, 12, .03); Z = np.exp(2j * np.pi * np.outer(R, F) * 2 / 299792458.) / len(F); d = R - A.DIST; PART = ((.5, 2), (2, 4), (4, 7))
def scene(tag, nudge):
    """nudge: furniture and people whose lowest face lies in the plane of the floor, and ducts flush with a wall, 1 mm off that plane"""
    os.environ["VILLA"] = f"{v0}_{tag}{os.getpid()}"; xml, objs = K.build("A_bnd"); md = os.path.dirname(xml) + "/meshes/"; n = 0
    if nudge:
        Q = {k: seams.rectangles(*seams.read_ply(md + k + ".ply")) for k in objs}; fixed = [r for k in Q if k.startswith(("slab", "ground", "wall", "rc_")) for r in Q[k]]
        for k in Q:
            if not k.startswith(("furn", "live", "stairs")): continue
            q = np.array(Q[k], float); hit = set()
            for f in range(len(q)):
                for r in fixed:
                    if r[0] == q[f, 0] and abs(r[1] - q[f, 1]) < 1e-6 and min(r[3], q[f, 3]) - max(r[2], q[f, 2]) > 2e-3 and min(r[5], q[f, 5]) - max(r[4], q[f, 4]) > 2e-3: hit.add(f)
            for f in hit:                                         # only the face itself moves, towards the inside of its own box
                ax = int(q[f, 0]); o = q[q[:, 0] != ax]; o_ = [i for i in range(3) if i != ax]; mid = np.mean([r[1] for r in Q[k] if r[0] == ax]); q[f, 1] += 1e-3 * (1 if mid >= q[f, 1] else -1); n += 1
            if hit:
                L = []
                for ax, at, u0, u1, z0, z1 in q: ax = int(ax); o_ = [i for i in range(3) if i != ax]; e = np.eye(3); P = lambda a, b: tuple(float(t) for t in e[ax] * at + e[o_[0]] * a + e[o_[1]] * b); L.append([P(u0, z0), P(u1, z0), P(u1, z1), P(u0, z1)])
                write_ply(md + k + ".ply", L)
        print("faces moved 1 mm", n)
    return xml, objs
S0, S1 = scene("th", 0), scene("tn", 1); T = [(x0, -A.DIST, z) for z in (2., 2.3)]; U = [(x0 + .025 + u, -A.DIST, z) for z in (2., 2.3) for u in np.linspace(-.8, .8, 9)]
def run(sc=S0, seed=42, tol=1e-4, seg=1e-4, eps=None):
    K.SEED = seed; M.IMAGE_TOL = tol; e0 = K.short_bounces; e1 = sionna.rt.constants.EPSILON_FLOAT
    def sb(on): e0(on); M.MIN_SEGMENT_LENGTH = seg
    K.short_bounces = sb
    for m in (M, WG, RT): m.EPSILON_FLOAT = eps or e1
    h = np.array(K.run_split(*sc, [(*p, "p") for p in A.to_house(side, T)], [(*p, "p") for p in A.to_house(side, U)], 8, rays)[0]).reshape(-1, len(F)); K.short_bounces = e0
    return (h * w) @ Z.T
b = run(); top = np.abs(b[:, np.abs(d) < .3]).max(); lev = lambda h: [round(float(20 * np.log10(np.sqrt((np.abs(h[:, (d >= p) & (d < q)]) ** 2).mean()) / top + 1e-12))) for p, q in PART]
print(v0, side, x0, "echo", lev(b), "eps", sionna.rt.constants.EPSILON_FLOAT, flush=True)
for n, k in (("same again", {}), ("second seed", dict(seed=43)), ("coplanar test 1 cm -> 1 mm", dict(tol=1e-6)), ("coplanar test 1 cm -> 5 cm", dict(tol=2.5e-3)), ("shortest piece 0.1 mm -> 0.01 mm", dict(seg=1e-5)), ("shortest piece 0.1 mm -> 1 mm", dict(seg=1e-3)), ("shortest piece 0.1 mm -> 1 cm", dict(seg=1e-2)), ("small number x 5", dict(eps=5 * sionna.rt.constants.EPSILON_FLOAT)), ("small number / 3", dict(eps=sionna.rt.constants.EPSILON_FLOAT / 3)), ("faces in one plane, 1 mm apart", dict(sc=S1))): print(f"  {n:34s} {lev(run(**k) - b)}", flush=True)
