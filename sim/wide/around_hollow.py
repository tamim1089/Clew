# COPY for houses of any width, written by sim/wide/build.py from sim/lab/around_hollow.py, md5 c0a630293012d3fb80a43eff9812f0a4. Do not edit here.
import os as _o, sys as _s; _s.path.insert(0, _o.path.dirname(_o.path.abspath(__file__))); import use
"""Walk along the west, east and back of the house as well as the street. Everything is simulated.
trace <side>: the over-the-wall pass of night.sh (1.8 m from the wall, rows 2.0/2.3 and 2.55/2.8), moved to another side. Plot walls
  stand 2.0 m from the house on all sides, as high as the garden wall in front (assumed setback; no neighbour house behind them).
  Saved in the side's own frame, x' along the wall and y' into the house, so surface_spray.py maps it unchanged:
  west x'=y, y'=x;  east x'=y, y'=W-x;  back x'=x, y'=D-y.
<side> may end in: foot (rows 0.35/0.65: a sofa or bed faces them, and doorways are gaps), low (rows 1.5/1.8, below the door tops), up (the usual rows 3.5 m higher, a drone at the upper floor),
  upfoot (rows 3.85/4.15: foot height on the upper floor),
  real (as the plain pass, plus windows in the west, east and back walls and a neighbour's house front 2 m behind each plot wall).
Usage: VILLA=G41 python sim/lab/around.py trace west"""
import os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); 
import numpy as np, villa as V
W = (V.OUT["width"] if V.OUT else 15.0); DIST = V.DIST; GAPS = V.GAPS; YAW = dict(west=90.0, east=-90.0, back=180.0, front=0.0); ROWS = {"": ((2.0, 2.3), (2.55, 2.8)), "low": ((1.5, 1.8),), "up": ((5.5, 5.8), (6.05, 6.3)), "foot": ((0.35, 0.65),), "upfoot": ((3.85, 4.15),)}; ROWS[""] = ((2.0, 2.3), (2.9, 3.2)) if V.OUT else ROWS[""]; ROWS["real"] = ROWS["slab"] = ROWS[""]     # new villas since 2026-12-22 08:55: the upper row stands above the garden wall, whose copies fade there (sim/lab/height_fade.py)
ROWS["lowslab"] = ROWS["low"]; ROWS["footslab"] = ROWS["foot"]
DEPTH = next(w["at"] for w in V.WALLS if w["name"] == "back")


def to_house(side, p):
    """Side frame (n, 2+) to house frame."""
    p = np.array(p, float); x, y = p[:, 0].copy(), p[:, 1].copy()
    p[:, 0], p[:, 1] = dict(west=(y, x), east=(W - y, x), back=(x, DEPTH - y), front=(x, y))[side]
    return p


def split(name):
    kind = next((k for k in ("lowslab", "footslab", "slab", "upfoot", "low", "up", "real", "foot") if name.endswith(k)), ""); return name[:len(name) - len(kind)], kind


def trace(name):
    side, kind = split(name)
    if kind.endswith("slab"): import walk_slab as K                  # walls with a front and a back face (walk_slab.py)
    else: import walk_hollow as K
    h = V.HARD_INFO["garden_wall_m"]
    base = dict(z=(0, h), t=0.2, mat="hollow_block", doors=[], windows=[], grp="bnd", rc_s=[], rc_z=[])
    if V.OUT: assert os.environ.get("SIDE") == side or os.environ.get("DIST_M"), "G401 on: set SIDE=" + side + ", the standing distance belongs to the side"
    if V.OUT: assert kind != "real", "G401 on have windows and neighbours in every scan"      # and their garden walls come from villa_real.py
    else: V.BEHIND += [dict(base, name="plot_w", axis="y", at=-2.0, a=-1.9, b=DEPTH + 2), dict(base, name="plot_e", axis="y", at=W + 2, a=-1.9, b=DEPTH + 2),
                 dict(base, name="plot_b", axis="x", at=DEPTH + 2, a=-2.0, b=W + 2)]
    if kind == "real":                                             # openings drawn with their own seed, so the rest of the villa is unchanged
        r = np.random.default_rng([2026, 12, 22, int(os.environ["VILLA"][1:])])
        for w in V.WALLS:
            if w["name"] in ("west", "east", "back"):
                L = w["b"] - w["a"]; n = int(r.integers(2, 4)); win = []
                for z0 in (1.0, 4.5):
                    for k in range(n):
                        wd = float(r.uniform(0.8, 2.0)); a = float(r.uniform(L * k / n + 0.3, L * (k + 1) / n - 0.3 - wd)); win.append((round(a, 3), round(a + wd, 3), z0, z0 + 1.2, "coat"))
                w["windows"] = win
        far = dict(base, z=(0, 7.0), grp="out")
        V.BEHIND += [dict(far, name="next_w", axis="y", at=-4.0, a=-2.0, b=DEPTH + 4), dict(far, name="next_e", axis="y", at=W + 4, a=-2.0, b=DEPTH + 4), dict(far, name="next_b", axis="x", at=DEPTH + 4, a=-4.0, b=W + 4)]
    os.environ["VILLA"] += "_around_" + name + os.environ.get("OUTX", "")                       # own mesh folder: runs side by side must not share files
    K.YAW_DEG = YAW[side]; xml, objs = K.build("A_bnd"); H, T, R = [], [], []; HH = []; t0 = time.time()
    WIN = float(os.environ.get("WIN", "0.4"))                      # metres of walk traced in one go
    end = (W if side in ("back", "front") else DEPTH) + 1.5
    for rows in ROWS[kind]:
        tx = [(x, -DIST, z) for z in rows for x in np.arange(-1.5, end, K.TX_DX)]; rx = [(x, -DIST, z) for z in rows for x in np.arange(-1.5 + K.RX_DX / 2, end, K.RX_DX)]
        if V.OUT: lo, hi = [V.GAPS[q] - .25 for q in (("west", "east") if side in ("back", "front") else ("front", "back"))]; tx, rx = [[p for p in q if -lo - 1e-9 <= p[0] <= end - 1.5 + hi + 1e-9] for q in (tx, rx)]      # the walk ends in front of the garden walls round the corner
        for a in np.arange(-1.5, end, WIN):
            if os.environ.get("ONLYX") and not float(os.environ["ONLYX"].split(",")[0]) <= a < float(os.environ["ONLYX"].split(",")[1]): continue      # short test run
            t = [p for p in tx if a - 1e-9 <= p[0] < a + WIN - 1e-9]; r = [p for p in rx if any(abs(p[0] - q[0]) <= K.PANEL_W + 1e-9 for q in t)]      # only receivers that a pair uses (until 2026-12-22 10:05 also 0.4 m more, traced for nothing)
            if not t: continue
            th, rh = to_house(side, t), to_house(side, r)
            open(os.path.join(K.DATA, f"progress_{name}_{os.environ['VILLA'].split('_')[0]}.txt"), 'w').write(f"rows {rows} at {a:.1f} of {end:.1f} m after {time.time() - t0:.0f} s\n")
            h_, _ = K.run_split(xml, objs, [(*p, "p") for p in th], [(*p, "p") for p in rh], 8, int(os.environ.get("RAYS", "200000")))
            for i, q in enumerate(r):
                for j, p in enumerate(t):
                    if abs(q[0] - p[0]) <= K.PANEL_W: H.append(h_[i, j]); T.append(p); R.append(q); HH += [K.H_HOLLOW[i, j]] if K.H_HOLLOW is not None else []
    villa = os.environ["VILLA"].split("_")[0]; os.makedirs(os.path.join(K.DATA, "wide"), exist_ok=True); out = os.path.join(K.DATA, "wide", f"walk_A_bnd_h_{name}_v{villa}{os.environ.get('OUTX', '')}.npz")
    more = {}
    if HH: import hollow, json; more = dict(H_hollow=(np.array(HH) * K.ELEMENT_SCALE).astype(np.complex64), hollow=json.dumps(hollow._T.get('info', {})), hollow_table=hollow.MODE); print('hollow', hollow.COUNT, 'paths wanted at most', max(p[0] for p in K.PATH_COUNT))
    np.savez(out + ".tmp.npz", **more, H=(np.array(H) * K.ELEMENT_SCALE).astype(np.complex64), tx=np.array(T, np.float32), rx=np.array(R, np.float32), freqs=K.FREQS, side=name, edge_fix=os.environ.get("EDGE_FIX", "1"), edge_mix=os.environ.get("EDGE_MIX", "0"), joints=os.environ.get("JOINTS", "0"), rim_pairs=os.environ.get("RIM_PAIRS", "0"), **K.rim_marks(), seams=os.environ.get("SEAMS", "1"), rays=int(os.environ.get("RAYS", "200000")), ray_share=f"{os.environ.get('RAY_SHARE', '1')} gamma {os.environ.get('RAY_GAMMA', '0')} pass {os.environ.get('RAY_PASS', '0.5')}", dist=DIST, fb_db=K.FB_DB, paths_wanted=np.array(K.PATH_COUNT), spec_table=K.SPEC_TABLE, s_fix=os.environ.get('S_FIX', '1'), tx_per_trace=K.TX_PER_TRACE, status="simulated")
    os.replace(out + ".tmp.npz", out); print(f"{villa} {name} {len(H)} pairs {time.time() - t0:.0f} s", flush=True)


if __name__ == "__main__":
    if sys.argv[1] == "trace": trace(sys.argv[2])
    else:                                                          # selftest: a point 1 m inside each outer wall lands where it should
        assert np.allclose(to_house("west", [[3, 1]]), [[1, 3]]) and np.allclose(to_house("east", [[3, 1]]), [[W - 1, 3]]) and np.allclose(to_house("back", [[3, 1]]), [[3, DEPTH - 1]]); assert split("westlow") == ("west", "low") and split("back") == ("back", ""); print("selftest ok")
