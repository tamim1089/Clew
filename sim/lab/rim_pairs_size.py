"""Size of the box corner repair in real windows: rim_pairs on against off, same seed, beside the change by a second seed. Heights 1.5, 1.8 and 2.0, 2.3 m, pairs within a row pair as in the scans. dB under the outer wall echo per depth part. Simulated, 300,000 rays.
Lead's rule: a change above the seed difference at any depth from 0.5 to 7 m asks for new scans.
Usage: VILLA=G501 python rim_pairs_size.py west:5.4"""
import os, sys, json, time; os.environ.update(HARD="1", HOLLOW=os.environ.get("HOLLOW", "0"), FAST="1", EDGE_MIX="2", JOINTS="1", RIM_PAIRS="1", SIDE=sys.argv[1].split(":")[0]); sys.path[:0] = ["sim", "sim/lab"]; 
if os.environ.get("HR_FILE"): import importlib.util as _u; _q = _u.spec_from_file_location("hollow_rims", os.environ["HR_FILE"]); _m = _u.module_from_spec(_q); sys.modules["hollow_rims"] = _m; _q.loader.exec_module(_m)      # test of another version of hollow_rims.py
import numpy as np, walk_hollow as K, around as A, mitsuba as mi, sionna.rt, ray_share, seam_rays, s_fix, edge_fix, edge_mix, joints, rim_pairs as P
rays = int(os.environ.get("RAYS", "300000")); v = os.environ["VILLA"]; K.PANEL_W = 99; K.TX_PER_TRACE = 0; F = K.FREQS; w = np.hanning(len(F)); R = np.arange(0, 12, .03); Z = np.exp(2j * np.pi * np.outer(R, F) * 2 / 299792458.) / len(F); d = R - A.DIST; PART = ((.5, 2), (2, 4), (4, 7)); HT = (1.5, 1.8, 2.0, 2.3); U = np.linspace(-.8, .8, 7); os.environ["VILLA"] = f"{v}_rp{os.getpid()}"; out = []
VARIANTS = [q.split("=") for q in os.environ.get("VARIANTS", "off=0").split(",")]
assert len({q.split(":")[0] for q in sys.argv[1:]}) == 1, "one side per process: villa.py reads the standing distance once, from SIDE (all west and east rows before 12:55 on 2026-12-22 were void)"
for q in sys.argv[1:]:
    side, x = q.split(":"); x = float(x); K.YAW_DEG = A.YAW[side]; xml, objs = K.build("A_bnd"); T = [(*p, "p") for p in A.to_house(side, [(x, -A.DIST, z) for z in HT])]; Q = [(*p, "p") for p in A.to_house(side, [(x + .025 + u, -A.DIST, z) for z in HT for u in U])]
    def run(on, seed): P.ON[0] = on; K.SEED = seed; h = K.run_split(xml, objs, T, Q, 8, rays)[0]; h = K.H_HOLLOW if os.environ["HOLLOW"] == "1" else h; return (np.array(h).reshape(4, 7, 4, len(F)) * w) @ Z.T      # with HOLLOW=1 the scans use H_HOLLOW, not the first result
    b, s = run(True, 42), run(True, 43); import hollow_rims as X
    if os.environ.get("NEW") in ("tab", "door", "wall"):           # edge strength from the full field: free wall ends and door leaves, or one of them alone
        import edge_tab as T_; T_.install(); T_.COUNT.update({k: 0 for k in T_.COUNT}); T_.ON[0], T_.DOOR[0] = os.environ["NEW"] != "door", os.environ["NEW"] != "wall"; c = run(True, 42); T_.ON[0] = T_.DOOR[0] = False; print(v, side, x, "edge touches", T_.COUNT, "capped", X.COUNT["capped"], flush=True)
    elif os.environ.get("NEW"): X.WEDGE[0], X.THIN[0] = os.environ["NEW"] in ("1", "wedge"), os.environ["NEW"] in ("1", "thin"); c = run(True, 42); X.WEDGE[0] = X.THIN[0] = False
    else: c = run(False, 42)
    P.ON[0] = True
    for n, k in (("low rows", slice(0, 2)), ("2 m rows", slice(2, 4))):
        g = lambda h: h[k][:, :, k]; top = abs(g(b)[..., abs(d) < .3]).max(); l = lambda h: [round(float(20 * np.log10(np.sqrt((abs(g(h)[..., (d >= p) & (d < e)]) ** 2).mean()) / top + 1e-12)), 1) for p, e in PART]; r = dict(villa=v, side=side, x=x, row=n, echo=l(b), seed=l(s - b), change=l(c - b)); r["above_seed"] = [bool(p > e) for p, e in zip(r["change"], r["seed"])]; out.append(r); print(v, side, x, n, "echo", r["echo"], "seed", r["seed"], "new edges" if os.environ.get("NEW") else "rim_pairs off", r["change"], "above seed", r["above_seed"], flush=True)
json.dump(out, open(f"results/oneside/around/profile/rim_pairs_size_{v}{"_new" + os.environ["NEW"] if os.environ.get("NEW") else ""}{"_hollow" if os.environ["HOLLOW"] == "1" else ""}_{sys.argv[1].replace(":", "_")}.json", "w"))
