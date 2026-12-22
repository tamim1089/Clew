"""Neon Non-Contact Standoff 4-Side + Dual-Height + Upper-Floor Hollow-Block Scanner (Fast Exact 801-tone).

STRICTLY ZERO WALL CONTACT: radar stays at natural standoff distance a = V.DISTS[side] (1.57 to 3.45 m
outside the outer wall, carried by two operators or two drones moving around the villa).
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
    fb = float(fb_db)
    g0 = float(gain_dbi)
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

def warm_hollow_801(K, hollow, villa):
    """Compute/load standard 401-tone hollow ratio table once per villa (~45s; 0.1s if cached),
    then interpolate cleanly to 801 tones (4 MHz) and inject into hollow._T cache!"""
    f401 = np.linspace(1.6e9, 4.8e9, 401)
    f801 = np.linspace(1.6e9, 4.8e9, 801)
    K.FREQS = f401
    t0 = time.time()
    Q401 = hollow.ratios(K)
    print(f"  [{villa}] hollow.ratios(401) ready in {time.time()-t0:.1f}s", flush=True)
    # Interpolate each (401, 41) complex array to (801, 41)
    Q801 = {}
    for k, tup in Q401.items():
        if k == "info":
            continue
        new_tup = []
        for arr in tup:
            out = np.empty((801, arr.shape[1]), dtype=np.complex64)
            for a_i in range(arr.shape[1]):
                out[:, a_i] = (np.interp(f801, f401, arr[:, a_i].real) +
                               1j * np.interp(f801, f401, arr[:, a_i].imag)).astype(np.complex64)
            new_tup.append(out)
        Q801[k] = tuple(new_tup)
    K.FREQS = f801
    hollow._T[(villa, hollow.MODE)] = Q801
    return Q801

def run_side(villa, side, z_rows=(2.85, 1.15), tag="gf2", rays=750000, step_x=0.40, hpbw_deg=20.0, fb_db=40.0):
    os.environ.update(
        VILLA=villa, HARD="1", SIDE=side, FB_DB=str(fb_db),
        ELEMENT="tr38901", DIFFRACTION="1", HOLLOW="1", EDGE_MIX="2", S_FIX="1",
        JOINTS="1", RIM_PAIRS="1", EDGE_TONES="1", HOLLOW_RIMS="1", SHORT_BOUNCES="1",
        RAY_PASS="0.8", RAYS=str(rays), SPEC_TABLE="134217728", MAX_PATHS="8388608",
        BODIES="ellipsoid",
    )
    import mitsuba as mi, drjit as dr
    from sionna.rt import load_scene, PlanarArray, Transmitter, Receiver, PathSolver
    from sionna.rt.path_solvers.sb_candidate_generator import SBCandidateGenerator
    import villa as V; importlib.reload(V)
    import walk_hollow as K; importlib.reload(K)
    import around_hollow as A; importlib.reload(A)
    import hollow; importlib.reload(hollow)
    import seams, fast_sum

    K.short_bounces(True)
    SBCandidateGenerator.MIN_SPEC_COUNT_SIZE = 134217728

    dist_m = float(V.DISTS[side])
    DEPTH = next(w["at"] for w in V.WALLS if w["name"] == "back")
    W_HOUSE = 15.0
    L_side = W_HOUSE if side in ("back", "front") else DEPTH

    # Pre-warm hollow ratios at 401 -> 801 tones cleanly!
    warm_hollow_801(K, hollow, villa)

    os.environ["VILLA"] = f"{villa}_sf_{side}_{tag}"
    xml, objs = K.build("A_bnd")
    os.environ["VILLA"] = villa
    hollow._S.clear()

    pat_name = register_narrow_pattern(f"neon_hp{int(hpbw_deg)}_fb{int(fb_db)}", hpbw_deg=hpbw_deg, gain_dbi=15.0, fb_db=fb_db)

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

    base_yaw = np.radians(90.0 - A.YAW[side])
    ori = mi.Point3f(float(base_yaw), 0.0, 0.0)

    rx_offsets = np.arange(-0.40, 0.41, 0.10)  # 9 RX per TX (0.80 m panel -> exact 0.05 m midpoint grid at step_x=0.40!)
    n_rx = len(rx_offsets)
    tx_obj = Transmitter(name="t0", position=mi.Point3f(0, 0, 2), orientation=ori)
    sc.add(tx_obj)
    rx_objs = []
    for ri in range(n_rx):
        ro = Receiver(name=f"r{ri}", position=mi.Point3f(0, 0, 2), orientation=ori)
        sc.add(ro); rx_objs.append(ro)

    xs_scan = np.arange(0.40, L_side - 0.40 + 1e-9, float(step_x))
    H_h_vv, H_h_hh, H_h_vh, H_h_hv = [], [], [], []
    H_s_vv, H_s_hh = [], []
    T_pts, R_pts = [], []
    t0 = time.time()
    n_done = 0
    n_tot = len(z_rows) * len(xs_scan)

    for z_val in z_rows:
        for x_mid in xs_scan:
            th = A.to_house(side, [(x_mid, -dist_m, z_val - 0.002)])[0]
            r_local = [(x_mid + dx, -dist_m, z_val + 0.002) for dx in rx_offsets]
            rh = A.to_house(side, r_local)
            tx_obj.position = mi.Point3f(*map(float, th))
            for ri, rp in enumerate(rh):
                rx_objs[ri].position = mi.Point3f(*map(float, rp))

            paths = PathSolver()(sc, max_depth=8, samples_per_src=int(rays), los=False,
                                 specular_reflection=True, refraction=True, diffuse_reflection=False,
                                 diffraction=True, edge_diffraction=True, synthetic_array=True,
                                 seed=42, max_num_paths_per_src=4000000)
            a, tau = paths.cir(normalize_delays=False, out_type="numpy")
            a = np.asarray(a).reshape(n_rx, 2, 1, 2, -1)
            tau = np.asarray(tau).reshape(n_rx, 1, -1)
            valid = np.asarray(paths.valid.numpy()).reshape(n_rx, 1, -1).astype(bool)
            inter = np.asarray(paths.interactions.numpy()).reshape(-1, n_rx, 1, tau.shape[-1])
            verts = np.asarray(paths.vertices.numpy()).reshape(-1, n_rx, 1, tau.shape[-1], 3)
            objects = np.asarray(paths.objects.numpy()).reshape(-1, n_rx, 1, tau.shape[-1])
            del paths

            a_flat = a.transpose(0, 2, 1, 3, 4).reshape(n_rx, 1, 4, -1)
            a_flat = seams.apply(a_flat, inter, verts, objects, tau, valid, xml, sc, list(objs))
            dtau = K.slab_delay(objects, inter, verts, np.asarray([th], np.float32), idmap) / C0
            through = np.where(inter == K.REFR, blk[np.clip(objects.astype(np.int64), 0, len(blk) - 1)], 0.0).sum(0)
            dtau = dtau - 1j * K.BLOCK_SLOPE / (2 * np.pi) * through

            m = valid & (np.abs(a_flat) > 0).any(-2)
            rows = np.arange(n_rx); cols = np.zeros(n_rx, int)
            n_idx, k_idx = np.nonzero(m[rows, cols]); i_idx, j_idx = rows[n_idx], cols[n_idx]

            H_sl = np.zeros((n_rx, 4, len(K.FREQS)), np.complex64)
            H_hl = np.zeros((n_rx, 4, len(K.FREQS)), np.complex64)
            if len(n_idx):
                q = fast_sum.keep_first(n_idx, tau[i_idx, j_idx, k_idx], inter[:, i_idx, j_idx, k_idx],
                                        objects[:, i_idx, j_idx, k_idx], verts[:, i_idx, j_idx, k_idx])
                n_idx, i_idx, j_idx, k_idx = n_idx[q], i_idx[q], j_idx[q], k_idx[q]
                tau_c = tau[i_idx, j_idx, k_idx] + dtau[i_idx, j_idx, k_idx]
                a_sel = a_flat[i_idx, j_idx, :, k_idx]
                u, hs = fast_sum.tone_sums(n_idx, a_sel, tau_c, K.FREQS, K.FC)
                H_sl[u] = hs
                starts = np.broadcast_to(np.asarray(th, np.float32), (len(n_idx), 3))
                uh, hh = hollow.sums(K, sc, objs, xml, n_idx, a_sel, tau_c,
                                     inter[:, i_idx, j_idx, k_idx], objects[:, i_idx, j_idx, k_idx],
                                     verts[:, i_idx, j_idx, k_idx], starts)
                H_hl[uh] = hh

            for ri in range(n_rx):
                H_h_vv.append(H_hl[ri, 0]); H_h_vh.append(H_hl[ri, 1])
                H_h_hv.append(H_hl[ri, 2]); H_h_hh.append(H_hl[ri, 3])
                H_s_vv.append(H_sl[ri, 0]); H_s_hh.append(H_sl[ri, 3])
                T_pts.append((x_mid, -dist_m, z_val))
                R_pts.append(r_local[ri])
            n_done += 1
            if n_done % 15 == 0 or n_done == n_tot:
                gc.collect(); dr.flush_malloc_cache()
                print(f"  [{villa} {side} {tag}] {n_done}/{n_tot} TX in {time.time()-t0:.1f}s", flush=True)

    dt = time.time() - t0
    os.makedirs("/content/neon_out", exist_ok=True)
    out_fn = f"/content/neon_out/s2full_{villa}_{side}_{tag}.npz"
    H_h_vv = np.array(H_h_vv, np.complex64); H_h_hh = np.array(H_h_hh, np.complex64)
    H_h_vh = np.array(H_h_vh, np.complex64); H_h_hv = np.array(H_h_hv, np.complex64)
    H_h_even_cp = (0.5 * ((H_h_vv + H_h_hh) + 1j * (H_h_vh - H_h_hv))).astype(np.complex64)
    H_h_odd_cp  = (0.5 * ((H_h_vv - H_h_hh) + 1j * (H_h_vh + H_h_hv))).astype(np.complex64)
    H_s_even_cp = (0.5 * (np.array(H_s_vv, np.complex64) + np.array(H_s_hh, np.complex64))).astype(np.complex64)
    np.savez_compressed(
        out_fn,
        H_h_even_cp=H_h_even_cp, H_h_odd_cp=H_h_odd_cp,
        H_h_vv=H_h_vv, H_h_hh=H_h_hh,
        H_s_even_cp=H_s_even_cp,
        tx=np.array(T_pts, np.float32), rx=np.array(R_pts, np.float32),
        freqs=K.FREQS.astype(np.float64), dist=dist_m,
        hpbw=float(hpbw_deg), fb_db=float(fb_db), z_rows=np.array(z_rows, np.float32),
        elapsed_s=dt, hollow_info=json.dumps(hollow._T.get("info", {}))
    )
    print(f"DONE {villa} {side} {tag}: dist={dist_m:.2f}m pairs={len(T_pts)} time={dt:.1f}s -> {out_fn}", flush=True)
    return out_fn

if __name__ == "__main__":
    villa = sys.argv[1]
    side = sys.argv[2]
    tag = sys.argv[3]
    z_rows = tuple(float(z) for z in sys.argv[4].split(","))
    rays = int(os.environ.get("NEON_RAYS", "750000"))
    run_side(villa, side, z_rows=z_rows, tag=tag, rays=rays)
