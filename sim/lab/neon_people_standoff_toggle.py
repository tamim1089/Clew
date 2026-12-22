"""Neon Non-Contact Standoff People / Cat / Shoe Discrimination Experiment (G502, BODIES=ellipsoid, HOLLOW=1).

Tests BOTH opposite-side standoff bistatic S21 (a = 1.5 m outside west & east / front & back, 20-deg CP)
AND monostatic standoff S2_narrow_cp across 6 controlled scene toggles on G502:
  1. empty:      no people, no cat, no shoes (baseline)
  2. standing:   ONLY P1_standing (ellipsoid human, x=4.92, y=1.22, z=0..1.75 m)
  3. lying:      ONLY P3_lying (ellipsoid human, x=1.22, y=3.80, z=0.50..0.75 m)
  4. sitting:    synthetic ellipsoid sitting human (x=4.92, y=1.22, z=0.0..1.25 m)
  5. cat:        ONLY cat (ellipsoid animal, x=6.52, y=9.98, z=0..0.25 m)
  6. shoes:      ONLY shoes_hall (x=2.05, y=7.68, z=0..0.12 m)

Measures BOTH:
  - Static complex difference & transmission shadow |S21_obj| / |S21_empty| across 5 standoff chords
    (proving whether non-breathing static detection separates human from cat/shoe at standoff!).
  - Full-pol (VV, HH, even_cp, odd_cp) & cross-pol depolarization ratio (VH/VV) — a human torso + limbs
    has distinct height (z=0.5-1.75 m), volume, and depolarization signature vs a floor-level cat (z<0.25 m)
    or shoe (z<0.12 m)!
"""
import os, sys, time, json, gc, importlib
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.dirname(HERE), HERE]
C0 = 299792458.0

def register_narrow_pattern(name, hpbw_deg=20.0, gain_dbi=15.0, fb_db=40.0):
    import drjit as dr, mitsuba as mi
    from sionna.rt import register_antenna_pattern
    from sionna.rt.antenna_pattern import PolarizedAntennaPattern
    b = float(hpbw_deg) / 180.0 * dr.pi
    fb = float(fb_db); g0 = float(gain_dbi)
    def v_pat(theta, phi):
        phi = phi + dr.pi; phi -= dr.floor(phi / (2 * dr.pi)) * 2 * dr.pi; phi -= dr.pi
        cut = dr.minimum(12.0 * ((theta - dr.pi / 2) / b) ** 2, fb) + dr.minimum(12.0 * (phi / b) ** 2, fb)
        return mi.Complex2f(dr.sqrt(dr.power(10.0, (g0 - dr.minimum(cut, fb)) / 10.0)), 0)
    try:
        register_antenna_pattern(name, lambda *, polarization, polarization_model="tr38901_2":
                                 PolarizedAntennaPattern(v_pattern=v_pat, polarization=polarization, polarization_model=polarization_model))
    except Exception:
        pass
    return name

def run_toggle(case_name, keep_names=None, extra_people=None):
    os.environ.update(
        VILLA="G502", HARD="1", SIDE="west", FB_DB="40",
        ELEMENT="tr38901", DIFFRACTION="1", HOLLOW="1", EDGE_MIX="2", S_FIX="1",
        JOINTS="1", RIM_PAIRS="1", EDGE_TONES="1", HOLLOW_RIMS="1", SHORT_BOUNCES="1",
        RAY_PASS="0.8", RAYS="2000000", SPEC_TABLE="134217728", MAX_PATHS="8388608",
        BODIES="ellipsoid",
    )
    import mitsuba as mi, drjit as dr
    from sionna.rt import load_scene, PlanarArray, Transmitter, Receiver, PathSolver
    from sionna.rt.path_solvers.sb_candidate_generator import SBCandidateGenerator
    import villa as V; importlib.reload(V)
    import walk_hollow as K; importlib.reload(K)
    import hollow; importlib.reload(hollow)
    import seams, fast_sum

    K.short_bounces(True)
    SBCandidateGenerator.MIN_SPEC_COUNT_SIZE = 134217728
    # Filter V.PEOPLE and V.SHOES cleanly
    if keep_names is not None:
        V.PEOPLE = [p for p in V.PEOPLE if p["name"] in keep_names]
        V.SHOES = [p for p in V.SHOES if p["name"] in keep_names]
    if extra_people:
        V.PEOPLE = list(V.PEOPLE) + list(extra_people)

    os.environ["VILLA"] = f"G502_ptog_{case_name}"
    xml, objs = K.build("A_bnd")
    os.environ["VILLA"] = "G502"
    hollow._S.clear()

    pat_name = register_narrow_pattern("neon_ptog_20_40", hpbw_deg=20.0, gain_dbi=15.0, fb_db=40.0)
    sc = load_scene(xml, merge_shapes=False)
    K.materials(sc, objs)
    sc.frequency = K.FC
    sc.tx_array = PlanarArray(num_rows=1, num_cols=1, pattern=pat_name, polarization="VH")
    sc.rx_array = PlanarArray(num_rows=1, num_cols=1, pattern=pat_name, polarization="VH")

    axis_id = {"x": 1, "y": 0, "z": 2}
    idmap = {sc.get(n).object_id: (o["t"], o["eps"], axis_id[o["axis"]])
             for n, o in objs.items() if o["eps"] is not None and o["axis"] is not None}
    blk = np.zeros(max(o.object_id for o in sc.objects.values()) + 2)
    for n, o in objs.items():
        blk[sc.get(n).object_id] = o["t"] if o["mat"] == "hollow_block" else 0.0

    # Define 6 standoff chords (a = 1.5 m outside wall -> ZERO WALL CONTACT!)
    # 1-2: west (-1.5) -> east (16.5) at P3_lying y=3.80, z=0.65 (body height) and z=1.50 (above lying)
    # 3-4: front (y=-1.5) -> back (y=12.93) at P1_standing/sitting x=4.92, z=1.05 and z=0.35
    # 5:   west (-1.5) -> east (16.5) at cat y=9.98, z=0.20 (floor height) and z=1.05 (human height)
    # 6:   west (-1.5) -> east (16.5) at shoes y=7.68, z=0.20
    # PLUS monostatic standoff reflections right outside P3_lying (west, x=-1.5, y=3.80, z=0.65),
    # P1_standing (front, x=4.92, y=-1.5, z=1.10), cat (back, x=6.52, y=12.93, z=0.25)
    Dp = V.OUT["depth"]
    chords = [
        ("s21_lying_z065",  (-1.5, 3.80, 0.65), (0.0, 0.0, 0.0),    (16.5, 3.80, 0.65), (np.pi, 0.0, 0.0)),
        ("s21_lying_z150",  (-1.5, 3.80, 1.50), (0.0, 0.0, 0.0),    (16.5, 3.80, 1.50), (np.pi, 0.0, 0.0)),
        ("s21_stand_z105",  (4.92, -1.5, 1.05), (np.pi/2, 0.0, 0.0),(4.92, Dp+1.5, 1.05), (-np.pi/2, 0.0, 0.0)),
        ("s21_stand_z035",  (4.92, -1.5, 0.35), (np.pi/2, 0.0, 0.0),(4.92, Dp+1.5, 0.35), (-np.pi/2, 0.0, 0.0)),
        ("s21_cat_z020",    (-1.5, 9.98, 0.25), (0.0, 0.0, 0.0),    (16.5, 9.98, 0.25), (np.pi, 0.0, 0.0)),
        ("s21_cat_z105",    (-1.5, 9.98, 1.05), (0.0, 0.0, 0.0),    (16.5, 9.98, 1.05), (np.pi, 0.0, 0.0)),
        ("s21_shoe_z020",   (-1.5, 7.68, 0.20), (0.0, 0.0, 0.0),    (16.5, 7.68, 0.20), (np.pi, 0.0, 0.0)),
        ("mono_lying_z065", (-1.5, 3.80, 0.65), (0.0, 0.0, 0.0),    (-1.5, 3.90, 0.65), (0.0, 0.0, 0.0)),
        ("mono_stand_z110", (4.92, -1.5, 1.10), (np.pi/2, 0.0, 0.0),(5.02, -1.5, 1.10), (np.pi/2, 0.0, 0.0)),
        ("mono_cat_z025",   (6.52, Dp+1.5, 0.25), (-np.pi/2, 0.0, 0.0),(6.62, Dp+1.5, 0.25), (-np.pi/2, 0.0, 0.0)),
    ]

    tx_obj = Transmitter(name="t0", position=mi.Point3f(0, 0, 1), orientation=mi.Point3f(0, 0, 0))
    rx_obj = Receiver(name="r0", position=mi.Point3f(1, 0, 1), orientation=mi.Point3f(0, 0, 0))
    sc.add(tx_obj); sc.add(rx_obj)

    out_H = {}
    for cname, tp, to, rp, ro in chords:
        tx_obj.position = mi.Point3f(*map(float, tp)); tx_obj.orientation = mi.Point3f(*map(float, to))
        rx_obj.position = mi.Point3f(*map(float, rp)); rx_obj.orientation = mi.Point3f(*map(float, ro))
        paths = PathSolver()(sc, max_depth=8, samples_per_src=2000000, los=True,
                             specular_reflection=True, refraction=True, diffuse_reflection=False,
                             diffraction=True, edge_diffraction=True, synthetic_array=True,
                             seed=42, max_num_paths_per_src=4000000)
        a, tau = paths.cir(normalize_delays=False, out_type="numpy")
        a = np.asarray(a).reshape(1, 2, 1, 2, -1)
        tau = np.asarray(tau).reshape(1, 1, -1)
        valid = np.asarray(paths.valid.numpy()).reshape(1, 1, -1).astype(bool)
        inter = np.asarray(paths.interactions.numpy()).reshape(-1, 1, 1, tau.shape[-1])
        verts = np.asarray(paths.vertices.numpy()).reshape(-1, 1, 1, tau.shape[-1], 3)
        objects = np.asarray(paths.objects.numpy()).reshape(-1, 1, 1, tau.shape[-1])
        del paths

        a_flat = a.transpose(0, 2, 1, 3, 4).reshape(1, 1, 4, -1)
        a_flat = seams.apply(a_flat, inter, verts, objects, tau, valid, xml, sc, list(objs))
        dtau = K.slab_delay(objects, inter, verts, np.asarray([tp], np.float32), idmap) / C0
        through = np.where(inter == K.REFR, blk[np.clip(objects.astype(np.int64), 0, len(blk) - 1)], 0.0).sum(0)
        dtau = dtau - 1j * K.BLOCK_SLOPE / (2 * np.pi) * through

        m = valid & (np.abs(a_flat) > 0).any(-2)
        k_idx = np.nonzero(m[0, 0])[0]
        H_hl = np.zeros((4, len(K.FREQS)), np.complex64)
        if len(k_idx):
            n_idx = np.zeros(len(k_idx), int)
            q = fast_sum.keep_first(n_idx, tau[0, 0, k_idx], inter[:, 0, 0, k_idx],
                                    objects[:, 0, 0, k_idx], verts[:, 0, 0, k_idx])
            k_idx = k_idx[q]; n_idx = n_idx[q]
            tau_c = tau[0, 0, k_idx] + dtau[0, 0, k_idx]
            starts = np.broadcast_to(np.asarray(tp, np.float32), (len(k_idx), 3))
            uh, hh = hollow.sums(K, sc, objs, xml, n_idx, a_flat[0, 0, :, k_idx], tau_c,
                                 inter[:, 0, 0, k_idx], objects[:, 0, 0, k_idx],
                                 verts[:, 0, 0, k_idx], starts)
            if len(uh): H_hl = hh[0].astype(np.complex64)
        out_H[cname] = H_hl
    gc.collect(); dr.flush_malloc_cache()
    return out_H

def main():
    t0 = time.time()
    cases = [
        ("empty",    set(), None),
        ("standing", {"P1_standing"}, None),
        ("lying",    {"P3_lying"}, None),
        ("sitting",  set(), [{"name": "P_sitting", "cls": "human", "mat": "human", "box": [4.72, 5.12, 1.09, 1.44, 0.0, 1.25]}]),
        ("cat",      {"cat"}, None),
        ("shoes",    {"shoes_hall"}, None),
    ]
    all_H = {}
    for name, keep, extra in cases:
        print(f"Running {name}...", flush=True)
        all_H[name] = run_toggle(name, keep, extra)

    # Compare every case against empty!
    summary = {}
    base = all_H["empty"]
    # Realistic 1 uW thermal noise floor over 0.5 s stare (401 tones, RX 15 dBi inside H, TX capped at 1 uW EIRP -> /sqrt(10^1.5))
    P_INST, NF_DB, KT = 1e-6, 6.0, 1.380649e-23 * 290
    t_tone = 0.5 / 401.0
    g_tx = 10 ** 1.5
    sigma_tone = np.sqrt(KT * 10 ** (NF_DB / 10) / (t_tone * P_INST)) * np.sqrt(g_tx)
    noise_pow_coh = (sigma_tone ** 2) / 401.0  # coherent over 401 tones
    noise_db = 10 * np.log10(noise_pow_coh)
    print(f"\nCoherent 0.5s 1uW noise floor (in raw H units, EIRP-capped): {noise_db:.1f} dB", flush=True)

    for name in ("standing", "sitting", "lying", "cat", "shoes"):
        summary[name] = {}
        print(f"\n=== {name.upper()} vs EMPTY (HOLLOW=1, BODIES=ellipsoid, a=1.5m ZERO CONTACT) ===", flush=True)
        for cname in base:
            H0 = base[cname]; H1 = all_H[name][cname]
            dH = H1 - H0
            # Direct power (mean over 401 tones) in VV and even_cp
            p0_vv = float(np.mean(np.abs(H0[0])**2))
            p1_vv = float(np.mean(np.abs(H1[0])**2))
            dp_vv = float(np.mean(np.abs(dH[0])**2))
            dp_hh = float(np.mean(np.abs(dH[3])**2))
            dp_vh = float(np.mean(np.abs(dH[1])**2))
            # Time-domain peak of dH (coherent across 401 tones!)
            td_dH = np.fft.ifft(dH[0], n=4096)
            td_H0 = np.fft.ifft(H0[0], n=4096)
            pk_dH_db = 10 * np.log10(float(np.max(np.abs(td_dH)**2)) + 1e-30)
            pk_H0_db = 10 * np.log10(float(np.max(np.abs(td_H0)**2)) + 1e-30)
            snr_dH = pk_dH_db - noise_db
            shadow_db = 10 * np.log10((p1_vv + 1e-30) / (p0_vv + 1e-30))
            rel_diff_db = 10 * np.log10((dp_vv + 1e-30) / (p0_vv + 1e-30))
            xpol_db = 10 * np.log10((dp_vh + 1e-30) / (dp_vv + 1e-30))
            summary[name][cname] = dict(shadow_db=round(shadow_db, 2), rel_diff_db=round(rel_diff_db, 2),
                                        pk_dH_db=round(pk_dH_db, 1), snr_1uW_05s_db=round(snr_dH, 1),
                                        xpol_vh_vv_db=round(xpol_db, 1))
            if abs(shadow_db) > 0.05 or snr_dH > 5.0:
                print(f"  {cname:16s}: shadow={shadow_db:+6.2f} dB | rel_dH={rel_diff_db:+6.1f} dB | pk_dH={pk_dH_db:6.1f} dB | SNR(1uW,0.5s)={snr_dH:+5.1f} dB | VH/VV={xpol_db:+5.1f} dB", flush=True)

    os.makedirs("/content/neon_out", exist_ok=True)
    with open("/content/neon_out/people_standoff_toggle_G502.json", "w") as f:
        json.dump(dict(elapsed_s=round(time.time() - t0, 1), noise_db=round(noise_db, 2), results=summary), f, indent=2)
    print(f"\nSaved /content/neon_out/people_standoff_toggle_G502.json in {time.time()-t0:.1f}s", flush=True)

if __name__ == "__main__":
    main()
