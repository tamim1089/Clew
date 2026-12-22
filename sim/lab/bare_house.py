"""The visible shell of a villa: the same walk and antennas as a scan, traced past a house without anything that cannot be seen from outside. Simulated. Names start with SHELL_, never a villa's own.
kinds: all (nothing filtered, check) | fair (even slab in H, hollow blocks in H_hollow = best case) | errors (what an officer would get wrong).
Usage, in a folder of its own: VILLA=G502 SIDE=west python sim/lab/bare_house.py <kind> <west|east|back|front>      small copies: data/oneside/small/SHELL_<kind>_<slab|hollow>_<villa>_<side>.npz
walk_hollow.py, around_hollow.py and scan_small.py are used as they are. scan_small's own main part is NOT called: it would write over the real house's hollow copy."""
import os, sys; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.dirname(HERE), HERE]
import numpy as np, villa as V, around_hollow as A          # A first: it keeps the true depth of the house for the antenna places, also when the shell's walls are off
OUTER = ("facade", "back", "west", "east")

def strip(errors=False):
    D = V.OUT["depth"]; V.WALLS[:] = [w for w in V.WALLS if w["name"] in OUTER]; V.CEILINGS[:] = []; V.PEOPLE[:] = []; V.SHOES[:] = []
    V.FURNITURE[:] = [f for f in V.FURNITURE if f["cls"] in ("unit", "gate", "car") or f["name"].startswith(tuple(f"door_{o}_" for o in OUTER))]
    for s in V.SLABS: s["hole"] = None
    V.STAIRS.update(x=(39.90, 39.91), y0=36.9, n=1, run=.01, rise=.01)          # the builder wants a stair: a 1 cm cube at the far corner of the ground
    if not errors: return
    r = np.random.default_rng(5); e, g = .03, .03; mv = lambda n: {"facade": e, "west": e, "back": -e, "east": -e}[n]
    for w in V.WALLS:
        w["at"] += mv(w["name"]); w["a"] += e; w["b"] -= e
    for w in V.WALLS + V.BEHIND + [V.BOUNDARY]:
        w["rc_s"], w["rc_z"] = [], []; w["windows"] = [(round(a + r.uniform(-.05, .05), 3), round(b + r.uniform(-.05, .05), 3), round(z0 + r.uniform(-.05, .05), 3), round(z1 + r.uniform(-.05, .05), 3), "itu_glass") for a, b, z0, z1, m in w.get("windows", [])]
        if w["name"].startswith("next_"): w["at"] += .10 * (-1 if w["name"] == "next_w" else 1)
        if w["name"].startswith("plot_"): w["at"] += g * (-1 if w["name"] == "plot_w" else 1)
        if w["name"] == "boundary": w["at"] -= g
    for f in V.FURNITURE:
        n = f["name"].split("_")[1] if f["cls"] == "door" else None
        if n: k = 2 if n in ("facade", "back") else 0; b = list(f["box"]); b[k] += mv(n); b[k + 1] += mv(n); f["box"] = tuple(b)
        if f["cls"] == "gate": b = list(f["box"]); b[2] -= g; b[3] -= g; f["box"] = tuple(b)
    full = V.HARD_INFO["block_db"] + V.HARD_INFO["damp_db"]; V.HB_SIG["out"] = V.HB_SIG["out"] * (full - 3) / full

def small(raw, kind, side):
    from scan_small import profile, EDGES
    q = np.load(raw); L, dp = (15., V.OUT["depth"]) if side in ("back", "front") else (V.OUT["depth"], 15.); v = os.environ["VILLA"].split("_")[0]; o = os.path.join(os.path.dirname(raw), "small"); os.makedirs(o, exist_ok=True); keep = {k: q[k] for k in q.files if k in ("rays", "ray_share", "seams", "paths_wanted", "spec_table", "s_fix", "edge_mix", "joints", "rim_pairs", "edge_tones", "hollow_rims", "short_bounces")}
    for f, n in (("H", "slab"), ("H_hollow", "hollow")):
        if f in q.files:
            x, d, Z, S = profile(q[f].reshape(len(q["tx"]), -1, q[f].shape[-1])[:, 0], q["tx"], q["rx"], q["freqs"], -float(q["tx"][0, 1]) if side == "front" else V.DIST, L, dp); p = f"{o}/SHELL_{kind}_{n}_{v}_{side}.npz"; np.savez_compressed(p, S=S, x=x, d=d, z=Z, f=EDGES / 1e9, dist=V.DIST, shell=kind, walls=n, **keep); print(p, S.shape, "paths wanted at most", int(q["paths_wanted"][:, 0].max()), "of", int(q["paths_wanted"][:, 1].min()), flush=True)

if __name__ == "__main__":
    kind, side = sys.argv[1:3]; assert os.environ.get("SIDE") == side and kind in ("all", "fair", "errors") and "/clew/" not in HERE.lower() + "/", "work in a folder of your own"
    if kind != "all": strip(kind == "errors")
    v = os.environ["VILLA"]; tag = f"_SHELL_{kind}"; print(v, kind, side, "walls", len(V.WALLS), "things", [f["name"] for f in V.FURNITURE] if kind != "all" else len(V.FURNITURE), flush=True)
    if side == "front":                                    # as tools/colab/colab_scan.py: WALK_Y=-1.8 PASSES="row1:2.0,2.3;row2:2.9,3.2"
        import walk_hollow as K
        os.environ["TAG"] = f"_h_boom_v{v}{tag}"; os.environ["VILLA"] = v + tag; K.run("A_bnd", depth=8, rays=int(os.environ["RAYS"])); os.environ["VILLA"] = v; raw = os.path.join(K.DATA, f"walk_A_bnd_h_boom_v{v}{tag}.npz")
    else:
        os.environ["OUTX"] = tag + os.environ.get("PART", ""); A.trace(side); import walk_hollow as K; raw = os.path.join(K.DATA, f"walk_A_bnd_h_{side}_v{v}{os.environ['OUTX']}.npz"); os.environ["VILLA"] = v
    if not os.environ.get("ONLYX"): small(raw, kind, side)
