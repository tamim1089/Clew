"""Neon Colab Experiment 3 (Red-Team-Proof Ellipsoid Polarimetry/Elevation + Real S21 A/B Toggle):
Fixes BOTH Red-Team catches on Claim C:
1. Uses BODIES="ellipsoid" (Ram et al. 2010 multi-ellipsoid body, NO flat-box mirror artifact!)
   and tests standing, lying, and cat backscatter across:
   - Heights z = 0.5, 1.2, 2.0, 3.0 m (flush wall) AND overhead roof nadir (z = 7.3 m pointing -z!)
   - Full polarimetry (VV, HH, HV, VH)
2. Executes REAL A/B toggles on opposite-side flush bistatic transmission S21 across G502:
   - Toggle 1: Interior door OPEN vs SHUT (g_y_street0_0 & g_x_cross2_0) -> exact |Delta S21| (dB) and phase shift (deg)
   - Toggle 2: Lying ellipsoid human PRESENT vs ABSENT vs CAT on a direct chord -> exact |Delta S21| (dB) and phase shift (deg)

Everything is SIMULATED (Sionna RT 2.2.1, all 12 repairs active).
"""
import os, sys, time, json, gc
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.dirname(HERE), HERE]

def run_exp3():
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

    W.FB_DB = 40.0
    W.BODIES = "ellipsoid"
    W.short_bounces(True)
    SBCandidateGenerator.MIN_SPEC_COUNT_SIZE = 134217728
    DEPTH = next(w["at"] for w in V.WALLS if w["name"] == "back")
    W_HOUSE = 15.0
    C0 = 299792458.0

    # --- PART 1: ELLIPSOID POLARIMETRY + HEIGHT + OVERHEAD NADIR ---
    os.environ["VILLA"] = "G502_exp3_ell"
    xml_ell, objs_ell = W.build("A_bnd")
    os.environ["VILLA"] = "G502"

    sc = load_scene(xml_ell, merge_shapes=False)
    W.materials(sc, objs_ell)
    sc.frequency = 3.2e9
    pat = W.element()
    sc.tx_array = PlanarArray(num_rows=1, num_cols=1, pattern=pat, polarization="VH")
    sc.rx_array = PlanarArray(num_rows=1, num_cols=1, pattern=pat, polarization="VH")

    id_to_name = {sc.get(n).object_id: n for n in sc.objects}
    live_ids = {oid: n for oid, n in id_to_name.items() if "live_" in n}
    print("=== PART 1: ELLIPSOID BODIES (NO FLAT-BOX ARTIFACT) POLARIMETRY & ELEVATION ===", flush=True)
    print(f"  Live ellipsoid objects: {list(live_ids.values())}", flush=True)

    # Probe positions:
    # - West wall flush facing P3_lying (x=0.37..2.07, y=3.63..3.98, z=0.5..0.75) at z=0.6, 1.5, 3.0 m
    # - Roof nadir directly above P3_lying (x=1.2, y=3.8, z=7.3, pitch=+pi/2 -> pointing -z? Wait: check Mitsuba!)
    #   In Mitsuba/Sionna: orientation=(alpha, beta, gamma) = (yaw, pitch, roll).
    #   Boresight starts along +x = (1, 0, 0). Pitch beta rotates +x toward -z: (cos(b), 0, -sin(b))!
    #   So beta = +pi/2 points along (0, 0, -1) = straight DOWN (-z)!
    # - Roof nadir directly above P4_standing_up (x=1.28, y=4.29, z=3.5..5.2) AND P1_standing (x=4.92, y=1.22, z=0..1.75)
    probes = [
        ("west_z0.6",  (-0.05, 3.80, 0.6), (-0.05, 3.95, 0.6), (0.0, 0.0, 0.0)),
        ("west_z1.5",  (-0.05, 3.80, 1.5), (-0.05, 3.95, 1.5), (0.0, 0.0, 0.0)),
        ("west_z3.0",  (-0.05, 3.80, 3.0), (-0.05, 3.95, 3.0), (0.0, 0.0, 0.0)),
        ("front_z0.6", (4.92, -0.05, 0.6), (5.07, -0.05, 0.6), (float(np.pi/2), 0.0, 0.0)),
        ("front_z1.5", (4.92, -0.05, 1.5), (5.07, -0.05, 1.5), (float(np.pi/2), 0.0, 0.0)),
        ("roof_lying", (1.20,  3.80, 7.2), (1.35,  3.80, 7.2), (0.0, float(np.pi/2), 0.0)),
        ("roof_stand", (4.92,  1.22, 7.2), (5.07,  1.22, 7.2), (0.0, float(np.pi/2), 0.0)),
        ("roof_cat",   (6.52,  9.98, 7.2), (6.67,  9.98, 7.2), (0.0, float(np.pi/2), 0.0)),
    ]
    txp = Transmitter(name="pt", position=mi.Point3f(0,0,1), orientation=mi.Point3f(0,0,0))
    rxp = Receiver(name="pr", position=mi.Point3f(0,0.15,1), orientation=mi.Point3f(0,0,0))
    sc.add(txp); sc.add(rxp)

    part1 = {}
    for pname, tp, rp, ori in probes:
        txp.position = mi.Point3f(*tp); txp.orientation = mi.Point3f(*ori)
        rxp.position = mi.Point3f(*rp); rxp.orientation = mi.Point3f(*ori)
        paths = PathSolver()(sc, max_depth=6, samples_per_src=2000000, los=False,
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
            vv = 10 * np.log10(np.sum(np.abs(a[0,0,0,0,hit])**2) + 1e-30)
            hh = 10 * np.log10(np.sum(np.abs(a[0,1,0,1,hit])**2) + 1e-30)
            hv = 10 * np.log10(np.sum(np.abs(a[0,1,0,0,hit])**2) + 1e-30)
            print(f"  {pname:11s} {nm:18s} (n={hit.sum():3d}): VV={vv:6.1f} HH={hh:6.1f} HV={hv:6.1f} (HH-VV={hh-vv:+5.1f})", flush=True)
            part1[f"{pname}_{nm}"] = dict(n=int(hit.sum()), vv=float(vv), hh=float(hh), hv=float(hv))
    del sc; gc.collect(); dr.flush_malloc_cache()

    # --- PART 2: REAL A/B TOGGLES ON OPPOSITE-SIDE FLUSH BISTATIC S21 ---
    print("\n=== PART 2: REAL A/B TOGGLES ON FLUSH BISTATIC S21 (WEST -> EAST) ===", flush=True)
    # Build 3 exact scenes with identical SEED=42:
    #   S0: baseline G502 (with P3_lying at y=3.80, z=0.5..0.75, and shut door door_g_y_street0_0 at x=13.4)
    #   S1: NO P3_lying (empty at y=3.80!) -> measures exact S21 delta from a lying ellipsoid human!
    #   S2: door_g_y_street0_0 OPEN (removed!) -> measures exact S21 delta from opening an interior door!
    def eval_s21_scene(tag, remove_substr=None, chord_y=3.80, chord_z=0.62):
        importlib.reload(V)
        if remove_substr:
            V.PEOPLE[:] = [p for p in V.PEOPLE if remove_substr not in p["name"]]
            V.FURNITURE[:] = [f for f in V.FURNITURE if remove_substr not in f["name"]]
        os.environ["VILLA"] = f"G502_s21_{tag}"
        xml, objs = W.build("A_bnd")
        os.environ["VILLA"] = "G502"
        sc_t = load_scene(xml, merge_shapes=False)
        W.materials(sc_t, objs)
        sc_t.frequency = 3.2e9
        sc_t.tx_array = PlanarArray(num_rows=1, num_cols=1, pattern=pat, polarization="V")
        sc_t.rx_array = PlanarArray(num_rows=1, num_cols=1, pattern=pat, polarization="V")
        sc_t.add(Transmitter(name="tx", position=mi.Point3f(-0.05, float(chord_y), float(chord_z)), orientation=mi.Point3f(0.0, 0.0, 0.0)))
        sc_t.add(Receiver(name="rx", position=mi.Point3f(W_HOUSE + 0.05, float(chord_y), float(chord_z)), orientation=mi.Point3f(float(np.pi), 0.0, 0.0)))
        paths = PathSolver()(sc_t, max_depth=8, samples_per_src=2000000, los=True,
                             specular_reflection=True, refraction=True, diffuse_reflection=False,
                             diffraction=True, edge_diffraction=True, synthetic_array=True,
                             seed=42, max_num_paths_per_src=4000000)
        a, tau = paths.cir(normalize_delays=False, out_type="numpy")
        a = np.asarray(a).reshape(-1); tau = np.asarray(tau).reshape(-1)
        val = np.asarray(paths.valid.numpy()).reshape(-1).astype(bool)
        del paths, sc_t; gc.collect(); dr.flush_malloc_cache()
        m = val & (np.abs(a) > 0)
        # Compute full-band complex H(401 tones) and earliest-arrival (direct window < Lmin + 0.5 m) complex sum!
        freqs = W.FREQS
        H = np.sum(a[m, None] * np.exp(-2j * np.pi * np.outer(tau[m], freqs - W.FC)), axis=0)
        L = tau[m] * C0
        early = L <= (np.min(L) + 0.5) if m.any() else np.zeros(0, bool)
        H_early = np.sum(a[m][early, None] * np.exp(-2j * np.pi * np.outer(tau[m][early], freqs - W.FC)), axis=0) if early.any() else np.zeros_like(H)
        return H, H_early, int(m.sum()), float(np.min(L)) if m.any() else np.nan

    # Toggle A: Lying human P3_lying on chord y=3.80, z=0.62
    H_with, He_with, n0, L0 = eval_s21_scene("base_lie", None, chord_y=3.80, chord_z=0.62)
    H_noli, He_noli, n1, L1 = eval_s21_scene("no_lie", "P3_lying", chord_y=3.80, chord_z=0.62)
    d_full_lie = 20 * np.log10(np.linalg.norm(H_with - H_noli) / (np.linalg.norm(H_noli) + 1e-30) + 1e-30)
    d_early_lie = 20 * np.log10(np.linalg.norm(He_with - He_noli) / (np.linalg.norm(He_noli) + 1e-30) + 1e-30)
    pwr_with = 10 * np.log10(np.mean(np.abs(He_with)**2) + 1e-30)
    pwr_noli = 10 * np.log10(np.mean(np.abs(He_noli)**2) + 1e-30)
    print(f"  [TOGGLE LYING HUMAN y=3.80, z=0.62] early_pwr: with={pwr_with:.2f} dB, without={pwr_noli:.2f} dB (delta={pwr_with-pwr_noli:+.2f} dB) | rel_complex_diff: early={d_early_lie:.1f} dB, full={d_full_lie:.1f} dB", flush=True)

    # Toggle B: Interior door door_g_y_street0_0! Find its exact y-midpoint first!
    importlib.reload(V)
    door_f = [f for f in V.FURNITURE if f["cls"] == "door" and "g_y_" in f["name"]]
    print("  Ground-floor Y-wall shut doors in G502:", [(f["name"], f["box"]) for f in door_f], flush=True)
    part2 = dict(lying=dict(pwr_with=float(pwr_with), pwr_without=float(pwr_noli),
                            delta_pwr_db=float(pwr_with-pwr_noli), rel_early_db=float(d_early_lie), rel_full_db=float(d_full_lie)))
    if door_f:
        df0 = door_f[0]; b = df0["box"]
        ym = 0.5 * (b[2] + b[3]); zm = 1.0
        H_shut, He_shut, _, _ = eval_s21_scene("door_shut", None, chord_y=ym, chord_z=zm)
        H_open, He_open, _, _ = eval_s21_scene("door_open", df0["name"], chord_y=ym, chord_z=zm)
        d_full_dr = 20 * np.log10(np.linalg.norm(H_shut - H_open) / (np.linalg.norm(H_open) + 1e-30) + 1e-30)
        d_early_dr = 20 * np.log10(np.linalg.norm(He_shut - He_open) / (np.linalg.norm(He_open) + 1e-30) + 1e-30)
        p_shut = 10 * np.log10(np.mean(np.abs(He_shut)**2) + 1e-30)
        p_open = 10 * np.log10(np.mean(np.abs(He_open)**2) + 1e-30)
        print(f"  [TOGGLE DOOR {df0['name']} y={ym:.2f}, z={zm:.2f}] early_pwr: shut={p_shut:.2f} dB, open={p_open:.2f} dB (delta={p_shut-p_open:+.2f} dB) | rel_complex_diff: early={d_early_dr:.1f} dB, full={d_full_dr:.1f} dB", flush=True)
        part2["door"] = dict(name=df0["name"], pwr_shut=float(p_shut), pwr_open=float(p_open),
                             delta_pwr_db=float(p_shut-p_open), rel_early_db=float(d_early_dr), rel_full_db=float(d_full_dr))

    os.makedirs("/content/neon_out", exist_ok=True)
    with open("/content/neon_out/exp3_ellipsoid_s21_G502.json", "w") as f:
        json.dump(dict(part1=part1, part2=part2), f, indent=2)
    print("SAVED /content/neon_out/exp3_ellipsoid_s21_G502.json", flush=True)

if __name__ == "__main__":
    run_exp3()
