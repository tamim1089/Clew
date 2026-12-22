"""Neon S6 High-Drone Above-Neighbour Dihedral SAR + Standoff S21 + Roof-Nadir (max_depth=10).
STRICT ZERO WALL CONTACT — all drones flying freely in open air!
"""
import os, sys, time, json, gc
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.dirname(HERE), HERE]
from neon_standoff_solutions import run_standoff_config, register_narrow_pattern

def run_standoff_s21_and_roof():
    os.environ.update(
        VILLA="G502", HARD="1", SIDE="west", FB_DB="40", ELEMENT="tr38901",
        DIFFRACTION="1", EDGE_MIX="2", S_FIX="1", JOINTS="1", RIM_PAIRS="1",
        EDGE_TONES="1", HOLLOW_RIMS="1", SHORT_BOUNCES="1", RAY_PASS="0.8",
        SPEC_TABLE="134217728", MAX_PATHS="4000000", BODIES="ellipsoid",
    )
    import importlib
    import mitsuba as mi, drjit as dr
    from sionna.rt import load_scene, PlanarArray, Transmitter, Receiver, PathSolver
    from sionna.rt.path_solvers.sb_candidate_generator import SBCandidateGenerator
    import villa as V, walk as W, ray_share, seam_rays, s_fix, edge_fix, edge_mix, joints, rim_pairs, seams

    W.BODIES = "ellipsoid"; W.short_bounces(True)
    SBCandidateGenerator.MIN_SPEC_COUNT_SIZE = 134217728
    DEPTH = next(w["at"] for w in V.WALLS if w["name"] == "back")
    W_HOUSE = 15.0; C0 = 299792458.0

    pat_name = register_narrow_pattern("neon_s21_hp20_fb40", hpbw_deg=20.0, gain_dbi=15.0, fb_db=40.0)
    os.environ["VILLA"] = "G502_stand_s21"
    xml, objs = W.build("A_bnd")
    os.environ["VILLA"] = "G502"

    # 1. STANDOFF (a=1.5m, ZERO wall contact!) Opposite-Side Bistatic S21 across G502 (west x=-1.5 -> east x=16.5)
    sc = load_scene(xml, merge_shapes=False); W.materials(sc, objs); sc.frequency = 3.2e9
    sc.tx_array = PlanarArray(num_rows=1, num_cols=1, pattern=pat_name, polarization="V")
    sc.rx_array = PlanarArray(num_rows=1, num_cols=1, pattern=pat_name, polarization="V")
    ys = np.linspace(1.5, DEPTH - 1.5, 5)
    for i, yv in enumerate(ys):
        sc.add(Receiver(name=f"rx_{i}", position=mi.Point3f(W_HOUSE + 1.5, float(yv), 1.5), orientation=mi.Point3f(float(np.pi), 0.0, 0.0)))
    tx_o = Transmitter(name="tx_0", position=mi.Point3f(-1.5, float(ys[0]), 1.5), orientation=mi.Point3f(0.0, 0.0, 0.0))
    sc.add(tx_o)

    print("\n=== STANDOFF (a=1.5m, ZERO CONTACT!) BISTATIC S21 (20-deg beam, FB=40 dB) ===", flush=True)
    s21_stand = []
    for i, yv in enumerate(ys):
        tx_o.position = mi.Point3f(-1.5, float(yv), 1.5)
        paths = PathSolver()(sc, max_depth=8, samples_per_src=2000000, los=True,
                             specular_reflection=True, refraction=True, diffuse_reflection=False,
                             diffraction=True, edge_diffraction=True, synthetic_array=True,
                             seed=42, max_num_paths_per_src=4000000)
        a, tau = paths.cir(normalize_delays=False, out_type="numpy")
        a = np.asarray(a).reshape(len(ys), 1, -1); tau = np.asarray(tau).reshape(len(ys), 1, -1)
        val = np.asarray(paths.valid.numpy()).reshape(len(ys), 1, -1).astype(bool)
        verts = np.asarray(paths.vertices.numpy()).reshape(-1, len(ys), 1, tau.shape[-1], 3)
        inter = np.asarray(paths.interactions.numpy()).reshape(-1, len(ys), 1, tau.shape[-1])
        del paths; gc.collect(); dr.flush_malloc_cache()
        m = val[i, 0] & (np.abs(a[i, 0]) > 0)
        if not m.any(): continue
        ai, ti = a[i, 0, m], tau[i, 0, m] * C0
        vi, ii = verts[:, i, 0, m, :], inter[:, i, 0, m]; act = ii > 0
        ext = np.any(act & (vi[:, :, 2] > 6.5), axis=0) | np.any(act & ((vi[:, :, 1] < -0.2) | (vi[:, :, 1] > DEPTH + 0.2)), axis=0)
        ins = ~ext
        di = 10*np.log10(np.sum(np.abs(ai[ins])**2) + 1e-30); de = 10*np.log10(np.sum(np.abs(ai[ext])**2) + 1e-30)
        print(f"  y={yv:5.2f}m: interior={di:6.1f} dB (n={ins.sum():4d}) | exterior={de:6.1f} dB (n={ext.sum():4d}) | ratio={di-de:+6.1f} dB", flush=True)
        s21_stand.append(dict(y=float(yv), db_int=float(di), db_ext=float(de), ratio=float(di-de)))
    del sc; gc.collect(); dr.flush_malloc_cache()

    # 2. ROOF-DOWN NADIR (z=8.0m, beta=+90 deg, max_depth=10!) on Ellipsoid Humans (upper floor & ground floor!)
    print("\n=== ROOF-DOWN NADIR DRONE (z=8.0m, ZERO CONTACT, max_depth=10, ELLIPSOID BODIES) ===", flush=True)
    sc2 = load_scene(xml, merge_shapes=False); W.materials(sc2, objs); sc2.frequency = 3.2e9
    sc2.tx_array = PlanarArray(num_rows=1, num_cols=1, pattern=pat_name, polarization="VH")
    sc2.rx_array = PlanarArray(num_rows=1, num_cols=1, pattern=pat_name, polarization="VH")
    id_to_name = {sc2.get(n).object_id: n for n in sc2.objects}
    live_ids = {oid: n for oid, n in id_to_name.items() if "live_" in n}
    txp = Transmitter(name="pt", position=mi.Point3f(1.2, 3.8, 8.0), orientation=mi.Point3f(0.0, float(np.pi/2), 0.0))
    rxp = Receiver(name="pr", position=mi.Point3f(1.35, 3.8, 8.0), orientation=mi.Point3f(0.0, float(np.pi/2), 0.0))
    sc2.add(txp); sc2.add(rxp)
    roof_res = {}
    for pname, cx, cy in [("above_P4_up_P3_lie", 1.25, 4.05), ("above_P1_stand", 4.92, 1.22), ("above_cat", 6.52, 9.98)]:
        txp.position = mi.Point3f(cx, cy, 8.0); rxp.position = mi.Point3f(cx + 0.15, cy, 8.0)
        paths = PathSolver()(sc2, max_depth=10, samples_per_src=2000000, los=False,
                             specular_reflection=True, refraction=True, diffuse_reflection=False,
                             diffraction=True, edge_diffraction=True, synthetic_array=True,
                             seed=42, max_num_paths_per_src=3000000)
        a, _ = paths.cir(normalize_delays=False, out_type="numpy")
        a = np.asarray(a).reshape(1, 2, 1, 2, -1)
        oids = np.asarray(paths.objects.numpy()).reshape(-1, 1, 1, a.shape[-1])[:, 0, 0, :]
        val = np.asarray(paths.valid.numpy()).reshape(1, 1, -1)[0, 0].astype(bool)
        del paths; gc.collect(); dr.flush_malloc_cache()
        for oid, nm in live_ids.items():
            hit = val & np.any(oids == oid, axis=0)
            if not hit.any(): continue
            vv = 10*np.log10(np.sum(np.abs(a[0,0,0,0,hit])**2) + 1e-30)
            hh = 10*np.log10(np.sum(np.abs(a[0,1,0,1,hit])**2) + 1e-30)
            print(f"  {pname:20s} {nm:18s} (n={hit.sum():3d}): VV={vv:6.1f} HH={hh:6.1f} dB", flush=True)
            roof_res[f"{pname}_{nm}"] = dict(n=int(hit.sum()), vv=float(vv), hh=float(hh))

    with open("/content/neon_out/standoff_s21_roof_G502.json", "w") as f:
        json.dump(dict(s21_standoff=s21_stand, roof_nadir=roof_res), f, indent=2)

if __name__ == "__main__":
    villa = sys.argv[1] if len(sys.argv) > 1 else "G502"
    side = sys.argv[2] if len(sys.argv) > 2 else "east"
    rays = int(os.environ.get("NEON_RAYS", "1500000"))
    run_standoff_config(villa, side, "S6a_high82_p45", dist_m=2.5, hpbw_deg=20.0, fb_db=40.0,
                        squint_deg=0.0, pitch_deg=45.0, bistatic_dx=0.0, z_rows=(8.2,), use_cp=True, rays=rays)
    run_standoff_config(villa, side, "S6b_high76_p32", dist_m=2.0, hpbw_deg=20.0, fb_db=40.0,
                        squint_deg=0.0, pitch_deg=32.0, bistatic_dx=0.0, z_rows=(7.6,), use_cp=True, rays=rays)
    run_standoff_config(villa, side, "S6c_high85_p55", dist_m=1.0, hpbw_deg=22.0, fb_db=40.0,
                        squint_deg=0.0, pitch_deg=55.0, bistatic_dx=0.0, z_rows=(8.5,), use_cp=True, rays=rays)
    run_standoff_s21_and_roof()
