"""Which kind of object makes the change of the THIN edge at 2 to 4 m: THIN on for one group at a time (needs HR_FILE with ONLY). Made from rim_pairs_size.py. Size of the box corner repair in real windows: rim_pairs on against off, same seed, beside the change by a second seed. Heights 1.5, 1.8 and 2.0, 2.3 m, pairs within a row pair as in the scans. dB under the outer wall echo per depth part. Simulated, 300,000 rays.
Lead's rule: a change above the seed difference at any depth from 0.5 to 7 m asks for new scans.
Usage: VILLA=G501 python rim_pairs_size.py back:3.6 west:5.4 ..."""
import os, sys, json, time; os.environ.update(HARD="1", HOLLOW="0", FAST="1", EDGE_MIX="2", JOINTS="1", RIM_PAIRS="1", SIDE=sys.argv[1].split(":")[0]); sys.path[:0] = ["sim", "sim/lab"]; 
if os.environ.get("HR_FILE"): import importlib.util as _u; _q = _u.spec_from_file_location("hollow_rims", os.environ["HR_FILE"]); _m = _u.module_from_spec(_q); sys.modules["hollow_rims"] = _m; _q.loader.exec_module(_m)      # test of another version of hollow_rims.py
import numpy as np, walk_hollow as K, around as A, mitsuba as mi, sionna.rt, ray_share, seam_rays, s_fix, edge_fix, edge_mix, joints, rim_pairs as P
rays = int(os.environ.get("RAYS", "300000")); v = os.environ["VILLA"]; K.PANEL_W = 99; K.TX_PER_TRACE = 0; F = K.FREQS; w = np.hanning(len(F)); R = np.arange(0, 12, .03); Z = np.exp(2j * np.pi * np.outer(R, F) * 2 / 299792458.) / len(F); d = R - A.DIST; PART = ((.5, 2), (2, 4), (4, 7)); HT = (1.5, 1.8, 2.0, 2.3); U = np.linspace(-.8, .8, 7); os.environ["VILLA"] = f"{v}_rp{os.getpid()}"; out = []
VARIANTS = [q.split("=") for q in os.environ.get("VARIANTS", "off=0").split(",")]
GR = [("all", [""]), ("outer block wall", ["wall_out", "wall_bnd"]), ("inner block wall", ["wall_in"]), ("concrete", ["rc_"]), ("slab", ["slabs"]), ("ceiling", ["ceilings"]), ("door leaves", ["furn_door"]), ("window glass", ["win_"]), ("other furniture", ["furn_kitchen", "furn_wardrobe", "furn_bed", "furn_sofa", "furn_book", "furn_din", "furn_chair", "furn_tv", "furn_low", "furn_shoe", "furn_desk"])]
for q in sys.argv[1:]:
    side, x = q.split(":"); x = float(x); K.YAW_DEG = A.YAW[side]; xml, objs = K.build("A_bnd"); T = [(*p, "p") for p in A.to_house(side, [(x, -A.DIST, z) for z in HT])]; Q = [(*p, "p") for p in A.to_house(side, [(x + .025 + u, -A.DIST, z) for z in HT for u in U])]
    def run(on, seed): P.ON[0] = on; K.SEED = seed; return (np.array(K.run_split(xml, objs, T, Q, 8, rays)[0]).reshape(4, 7, 4, len(F)) * w) @ Z.T
    import hollow_rims as X
    b = run(True, 42); X.THIN[0] = True; al = abs(d) < .3
    for nm, k in GR:
        X.ONLY[0] = k; c = run(True, 42)
        for n, z in (("low", slice(0, 2)), ("2 m", slice(2, 4))): g = lambda h: h[z][:, :, z]; top = abs(g(b)[..., al]).max(); print(v, side, x, n, f"{nm:28s}", "change 2-4 m", round(float(20 * np.log10(np.sqrt((abs(g(c - b)[..., (d >= 2) & (d < 4)]) ** 2).mean()) / top + 1e-12)), 1), flush=True)
    X.THIN[0] = False
