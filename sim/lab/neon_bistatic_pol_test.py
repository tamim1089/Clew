"""Neon Colab Experiment 2 (Route 2B Kill Test + Speedup Benchmark):
1. Benchmark load_scene vs scene reuse (moving TX/RX without reloading XML!).
2. Opposite-side bistatic transmission (S21: west flush TX -> east flush RX) across G502 (1 TX at a time):
   - Direct through-house path power vs exterior diffraction (roof/sides) power.
   - Toggling an interior door (open vs shut) & adding a lying human vs empty!
3. Polarimetry (VV, HH, HV, VH) & Elevation (0.5, 1.5, 3.0, 5.5 m) on G502 people/cat/shoe meshes!

Everything is SIMULATED (Sionna RT 2.2.1).
"""
import os, sys, time, json, gc
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.dirname(HERE), HERE]

def test_bistatic_and_pol():
    os.environ.update(
        VILLA="G502", HARD="1", SIDE="west", FB_DB="40", ELEMENT="tr38901",
        DIFFRACTION="1", EDGE_MIX="2", S_FIX="1", JOINTS="1", RIM_PAIRS="1",
        EDGE_TONES="1", HOLLOW_RIMS="1", SHORT_BOUNCES="1", RAY_PASS="0.8",
        SPEC_TABLE="134217728", MAX_PATHS="4000000",
    )
    import mitsuba as mi, drjit as dr
    from sionna.rt import load_scene, PlanarArray, Transmitter, Receiver, PathSolver
    from sionna.rt.path_solvers.sb_candidate_generator import SBCandidateGenerator
    import villa as V, walk as W, ray_share, seam_rays, s_fix, edge_fix, edge_mix, joints, rim_pairs, seams

    W.FB_DB = 40.0
    W.short_bounces(True)
    SBCandidateGenerator.MIN_SPEC_COUNT_SIZE = 134217728

    DEPTH = next(w["at"] for w in V.WALLS if w["name"] == "back")
    W_HOUSE = 15.0

    os.environ["VILLA"] = "G502_neon_bistatic"
    xml, objs = W.build("A_bnd")
    os.environ["VILLA"] = "G502"

    t0 = time.time()
    sc = load_scene(xml, merge_shapes=False)
    W.materials(sc, objs)
    t_load = time.time() - t0
    sc.frequency = 3.2e9
    pat = W.element()
    sc.tx_array = PlanarArray(num_rows=1, num_cols=1, pattern=pat, polarization="V")
    sc.rx_array = PlanarArray(num_rows=1, num_cols=1, pattern=pat, polarization="V")
    print(f"[BENCH] load_scene + materials = {t_load:.2f} s", flush=True)

    # Opposite-side Bistatic Transmission: TX on west flush (-0.05), RX on east flush (15.05)
    ys = np.linspace(1.5, DEPTH - 1.5, 6)
    tx_ori = mi.Point3f(0.0, 0.0, 0.0)
    rx_ori = mi.Point3f(float(np.pi), 0.0, 0.0)
    C0 = 299792458.0

    # Add all 6 RX once, move 1 TX per call (tests scene reuse too!)
    for i, yv in enumerate(ys):
        sc.add(Receiver(name=f"rx_{i}", position=mi.Point3f(W_HOUSE + 0.05, float(yv), 1.5), orientation=rx_ori))
    tx_obj = Transmitter(name="tx_0", position=mi.Point3f(-0.05, float(ys[0]), 1.5), orientation=tx_ori)
    sc.add(tx_obj)

    print("\n=== BISTATIC TRANSMISSION S21 (west flush -> east flush across 15m G502, FB=40 dB) ===", flush=True)
    bist_res = []
    solve_times = []
    for i, yv in enumerate(ys):
        tx_obj.position = mi.Point3f(-0.05, float(yv), 1.5)
        t1 = time.time()
        paths = PathSolver()(sc, max_depth=8, samples_per_src=2000000, los=True,
                             specular_reflection=True, refraction=True, diffuse_reflection=False,
                             diffraction=True, edge_diffraction=True, synthetic_array=True,
                             seed=42, max_num_paths_per_src=4000000)
        solve_times.append(time.time() - t1)
        a, tau = paths.cir(normalize_delays=False, out_type="numpy")
        a = np.asarray(a).reshape(len(ys), 1, -1)
        tau = np.asarray(tau).reshape(len(ys), 1, -1)
        valid = np.asarray(paths.valid.numpy()).reshape(len(ys), 1, -1).astype(bool)
        verts = np.asarray(paths.vertices.numpy()).reshape(-1, len(ys), 1, tau.shape[-1], 3)
        inter = np.asarray(paths.interactions.numpy()).reshape(-1, len(ys), 1, tau.shape[-1])
        del paths; gc.collect(); dr.flush_malloc_cache()

        m = valid[i, 0] & (np.abs(a[i, 0]) > 0)
        if not m.any():
            print(f"  y={yv:5.2f}m: NO VALID PATHS ({solve_times[-1]:.2f}s)", flush=True)
            continue
        ai = a[i, 0, m]; ti = tau[i, 0, m] * C0
        vi = verts[:, i, 0, m, :]
        ii = inter[:, i, 0, m]
        act = ii > 0
        over_roof = np.any(act & (vi[:, :, 2] > 6.5), axis=0)
        around_side = np.any(act & ((vi[:, :, 1] < -0.2) | (vi[:, :, 1] > DEPTH + 0.2)), axis=0)
        exterior = over_roof | around_side
        interior = ~exterior
        p_int = np.sum(np.abs(ai[interior])**2)
        p_ext = np.sum(np.abs(ai[exterior])**2)
        db_int = 10 * np.log10(p_int + 1e-30)
        db_ext = 10 * np.log10(p_ext + 1e-30)
        L_int = float(np.min(ti[interior])) if interior.any() else np.nan
        L_ext = float(np.min(ti[exterior])) if exterior.any() else np.nan
        print(f"  y={yv:5.2f}m ({solve_times[-1]:.2f}s): interior={db_int:6.1f} dB (n={interior.sum():4d}, Lmin={L_int:5.2f}m) | exterior={db_ext:6.1f} dB (n={exterior.sum():4d}, Lmin={L_ext:5.2f}m) | ratio={db_int-db_ext:+6.1f} dB", flush=True)
        bist_res.append(dict(y=float(yv), db_int=float(db_int), db_ext=float(db_ext),
                             n_int=int(interior.sum()), n_ext=int(exterior.sum()),
                             L_int=L_int, L_ext=L_ext))

    print(f"[BENCH] PathSolver per TX (scene reused, 2M rays): 1st={solve_times[0]:.2f}s, subsequent mean={np.mean(solve_times[1:]):.2f}s", flush=True)

    # --- 3. Polarimetry (VV, HH, HV, VH) & Elevation on G502 people/cat/shoe meshes ---
    print("\n=== POLARIMETRY (VV, HH, HV, VH) & ELEVATION TEST ON G502 TARGETS ===", flush=True)
    # Note: disable hollow_rims edge_tones single-pol assertion since we use POL=VH directly on PathSolver
    sc2 = load_scene(xml, merge_shapes=False)
    W.materials(sc2, objs)
    sc2.frequency = 3.2e9
    sc2.tx_array = PlanarArray(num_rows=1, num_cols=1, pattern=pat, polarization="VH")
    sc2.rx_array = PlanarArray(num_rows=1, num_cols=1, pattern=pat, polarization="VH")

    # Find where each live_ object sits in G502 and place a flush-wall sensor directly facing it at 4 heights!
    id_to_name = {sc2.get(n).object_id: n for n in sc2.objects}
    live_ids = {oid: n for oid, n in id_to_name.items() if "live_" in n}
    print(f"  Live objects in G502: {list(live_ids.values())}", flush=True)
    for p in V.PEOPLE:
        print(f"    {p['name']:18s} box={p['box']}", flush=True)

    # Place sensor on nearest side for each target, at 4 heights (0.5, 1.5, 3.0, 5.5 m)
    # In G502: test from front (y=-0.05, +y) and west (x=-0.05, +x) and roof nadir (z=7.3, pointing -z!)
    # Check Mitsuba orientation for pointing -z: pitch = +pi/2 (or test both +pi/2 and -pi/2)
    probes = [
        ("west_z0.5", (-0.05, 3.8, 0.5), (-0.05, 3.95, 0.5), (0.0, 0.0, 0.0)),
        ("west_z1.5", (-0.05, 3.8, 1.5), (-0.05, 3.95, 1.5), (0.0, 0.0, 0.0)),
        ("west_z3.0", (-0.05, 3.8, 3.0), (-0.05, 3.95, 3.0), (0.0, 0.0, 0.0)),
        ("front_z0.5", (5.0, -0.05, 0.5), (5.15, -0.05, 0.5), (float(np.pi/2), 0.0, 0.0)),
        ("front_z1.5", (5.0, -0.05, 1.5), (5.15, -0.05, 1.5), (float(np.pi/2), 0.0, 0.0)),
        ("front_z3.0", (5.0, -0.05, 3.0), (5.15, -0.05, 3.0), (float(np.pi/2), 0.0, 0.0)),
        ("back_z0.5", (10.8, DEPTH+0.05, 0.5), (10.95, DEPTH+0.05, 0.5), (float(-np.pi/2), 0.0, 0.0)),
        ("back_z1.5", (10.8, DEPTH+0.05, 1.5), (10.95, DEPTH+0.05, 1.5), (float(-np.pi/2), 0.0, 0.0)),
        ("back_z3.0", (10.8, DEPTH+0.05, 3.0), (10.95, DEPTH+0.05, 3.0), (float(-np.pi/2), 0.0, 0.0)),
    ]
    txp = Transmitter(name="pt", position=mi.Point3f(0,0,1), orientation=mi.Point3f(0,0,0))
    rxp = Receiver(name="pr", position=mi.Point3f(0,0.15,1), orientation=mi.Point3f(0,0,0))
    sc2.add(txp); sc2.add(rxp)
    pol_res = {}
    for pname, tp, rp, ori in probes:
        txp.position = mi.Point3f(*tp); txp.orientation = mi.Point3f(*ori)
        rxp.position = mi.Point3f(*rp); rxp.orientation = mi.Point3f(*ori)
        paths2 = PathSolver()(sc2, max_depth=5, samples_per_src=1000000, los=False,
                              specular_reflection=True, refraction=True, diffuse_reflection=False,
                              diffraction=True, edge_diffraction=True, synthetic_array=True,
                              seed=42, max_num_paths_per_src=2000000)
        a2, _ = paths2.cir(normalize_delays=False, out_type="numpy")
        a2 = np.asarray(a2).reshape(1, 2, 1, 2, -1)
        obj2 = np.asarray(paths2.objects.numpy()).reshape(-1, 1, 1, a2.shape[-1])
        val2 = np.asarray(paths2.valid.numpy()).reshape(1, 1, -1).astype(bool)
        del paths2; gc.collect(); dr.flush_malloc_cache()
        m = val2[0, 0]; oids = obj2[:, 0, 0, :]
        for oid, nm in live_ids.items():
            hit = m & np.any(oids == oid, axis=0)
            if not hit.any(): continue
            vv = 10 * np.log10(np.sum(np.abs(a2[0, 0, 0, 0, hit])**2) + 1e-30)
            vh = 10 * np.log10(np.sum(np.abs(a2[0, 0, 0, 1, hit])**2) + 1e-30)
            hv = 10 * np.log10(np.sum(np.abs(a2[0, 1, 0, 0, hit])**2) + 1e-30)
            hh = 10 * np.log10(np.sum(np.abs(a2[0, 1, 0, 1, hit])**2) + 1e-30)
            print(f"  {pname:11s} {nm:20s} (n={hit.sum():3d}): VV={vv:6.1f} HH={hh:6.1f} HV={hv:6.1f} (HH-VV={hh-vv:+5.1f})", flush=True)
            pol_res[f"{pname}_{nm}"] = dict(n=int(hit.sum()), vv=float(vv), hh=float(hh), hv=float(hv), vh=float(vh))

    os.makedirs("/content/neon_out", exist_ok=True)
    with open("/content/neon_out/bistatic_pol_G502.json", "w") as f:
        json.dump(dict(t_load=t_load, solve_times=solve_times, bistatic=bist_res, pol=pol_res), f, indent=2)
    print("SAVED /content/neon_out/bistatic_pol_G502.json", flush=True)

if __name__ == "__main__":
    test_bistatic_and_pol()
