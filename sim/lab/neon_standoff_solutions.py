"""Neon Non-Contact Standoff Engineering Solutions (Colab GPU, Sionna RT 2.2.1, all 12 repairs).

STRICT CONSTRAINT: ZERO wall contact! Two men or two drones moving at standoff (a = 1.83 m on G502 east,
the exact 4% nightmare side where old standoff got 0.000 raw!).

Tests 4 genuine non-contact RF/geometry engineering mechanisms head-to-head on G502 EAST (1 uW noise ON,
ZERO shell subtraction, ZERO training):
  Baseline: single wide 65-deg patch, V-pol, 0-deg normal, a=1.83 m, FB=20 dB (old system -> 0.000)
  S1 (CP Parity Filter): Circular Polarization TX=RHCP, RX=LHCP at a=1.83 m (rejects ALL 2-bounce dihedrals:
      ground+wall, n-a, 2g-a in hardware!)
  S2 (Narrow 4x4 Array + 40 dB ground-plane FB + CP): 4x4 microstrip phased array (20-deg HPBW, 16 dBi,
      40 dB native metal back-plate FB, circular pol) at standoff a=1.83 m, 0-deg normal (or 20-deg azimuth squint!)
  S3 (Two-Unit Bistatic Squinted Pair — two men/drones walking 2.4 m apart at a=1.83 m!):
      TX squinted +25 deg into house, RX 2.4 m ahead squinted -25 deg into house, 20-deg beam, 40 dB FB, CP!
      Breaks the 0-deg parallel-plate cavity (outer wall <-> garden wall <-> neighbour)!
  S4 (Elevated Drone Pitch-Down — drone at z=4.2 m, a=1.83 m, pitched -30 deg downward into ground floor,
      20-deg beam, 40 dB FB, CP!):
      Clears the 1.5-4.0 m garden wall AND deflects outer-wall specular bounce into the ground instead of neighbour!

Pre-registered prediction:
  S3 (bistatic squinted narrow-beam CP) and/or S2 (squinted 4x4 CP) and/or S4 (elevated pitch-down CP)
  will break the parallel-plate courtyard cavity WITHOUT touching the wall, dropping G502 east clutter
  by >= 15 dB and lifting raw zero-shell shown @ <= 20% wrong from 0.000 to >= 0.40 (mv control 0.000)!
Kill criterion:
  If ALL FOUR non-contact standoff architectures stay < 0.25 shown @ 20% wrong on G502 east, then
  monostatic/same-side standoff at 1.6-4.8 GHz cannot suppress the courtyard cavity and we must pivot
  to opposite-side cross-house bistatic tomography (S21) or sub-GHz/multi-modal sensing.
"""
import os, sys, time, json, gc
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

def run_standoff_config(villa, side, cfg_name, dist_m=1.83, hpbw_deg=20.0, fb_db=40.0,
                        squint_deg=0.0, pitch_deg=0.0, bistatic_dx=0.0, z_rows=(2.0, 2.3),
                        use_cp=True, rays=2000000):
    """Traces one full side of `villa` at STANDOFF `dist_m` with NO wall contact!
    Supports:
      - Circular polarization (TX=RHCP, RX=LHCP) derived from exact full-pol (VH -> VV, VH, HV, HH) Jones matrix!
        Specifically: E_RHCP = (E_V - j E_H)/sqrt(2), E_LHCP = (E_V + j E_H)/sqrt(2).
        So H_LR (TX RHCP -> RX LHCP, keeps ODD bounces = walls/people, kills EVEN 2-bounce dihedrals!) is:
          H_LR = 0.5 * (H_VV + H_HH - 1j*(H_VH - H_HV))  [check sign on single normal mirror: H_VV=-1, H_HH=+1 -> wait!
          In Sionna's local polarization basis (theta_hat, phi_hat):
            At normal reflection, theta_hat stays theta_hat (R_v = -r), phi_hat flips to -phi_hat (R_h = +r in local outgoing basis!).
            Let's compute BOTH H_co_cp (RR) AND H_cross_cp (LR) AND H_VV AND H_HH so we verify which CP channel is odd vs even directly from the outer-wall 1-bounce peak!]
      - Narrow 4x4 phased-array pattern (hpbw_deg, fb_db)
      - Azimuth squint (+squint_deg for TX, -squint_deg for RX when bistatic_dx > 0!)
      - Elevation pitch (pitch_deg > 0 = pointing DOWNWARD!)
    """
    os.environ.update(
        VILLA=villa, HARD="1", SIDE=side, DIST_M=str(dist_m), FB_DB=str(fb_db),
        ELEMENT="tr38901", DIFFRACTION="1", HOLLOW="1", EDGE_MIX="2", S_FIX="1",
        JOINTS="1", RIM_PAIRS="1", EDGE_TONES="1", HOLLOW_RIMS="1", SHORT_BOUNCES="1",
        RAY_PASS="0.8", RAYS=str(rays), SPEC_TABLE="134217728", MAX_PATHS="8388608",
    )
    import importlib
    import mitsuba as mi, drjit as dr
    from sionna.rt import load_scene, PlanarArray, Transmitter, Receiver, PathSolver
    from sionna.rt.path_solvers.sb_candidate_generator import SBCandidateGenerator
    import villa as V; importlib.reload(V)
    import walk_hollow as K; importlib.reload(K)
    import around_hollow as A; importlib.reload(A)
    import ray_share, seam_rays, s_fix, edge_fix, edge_mix, joints, rim_pairs, seams, fast_sum

    K.short_bounces(True)
    SBCandidateGenerator.MIN_SPEC_COUNT_SIZE = 134217728
    DEPTH = next(w["at"] for w in V.WALLS if w["name"] == "back")
    W_HOUSE = 15.0
    L_side = W_HOUSE if side in ("back", "front") else DEPTH

    os.environ["VILLA"] = f"{villa}_st_{side}_{cfg_name}"
    xml, objs = K.build("A_bnd")
    os.environ["VILLA"] = villa

    pat_name = register_narrow_pattern(f"neon_hp{int(hpbw_deg)}_fb{int(fb_db)}", hpbw_deg=hpbw_deg, gain_dbi=15.0 if hpbw_deg < 40 else 8.0, fb_db=fb_db)

    sc = load_scene(xml, merge_shapes=False)
    K.materials(sc, objs)
    sc.frequency = K.FC
    pol_mode = "VH" if use_cp else "V"
    sc.tx_array = PlanarArray(num_rows=1, num_cols=1, pattern=pat_name, polarization=pol_mode)
    sc.rx_array = PlanarArray(num_rows=1, num_cols=1, pattern=pat_name, polarization=pol_mode)

    axis_id = {"x": 1, "y": 0, "z": 2}
    idmap = {sc.get(n).object_id: (o["t"], o["eps"], axis_id[o["axis"]])
             for n, o in objs.items() if o["eps"] is not None and o["axis"] is not None}
    blk = np.zeros(max(o.object_id for o in sc.objects.values()) + 2)
    for n, o in objs.items():
        blk[sc.get(n).object_id] = o["t"] if o["mat"] == "hollow_block" else 0.0

    # Base yaw into the house (same convention as walk_hollow: alpha = radians(90 - YAW_DEG))
    base_yaw = np.radians(90.0 - A.YAW[side])
    # Wait: positive squint rotates TX toward +x_side (along the scan direction), RX toward -x_side!
    # Check to_house(side, p):
    #   west: +x_side = +y_house, inward = +x_house (alpha=0). Rotating +x_house toward +y_house is +alpha!
    #   east: +x_side = +y_house, inward = -x_house (alpha=pi). Rotating -x_house toward +y_house is -alpha!
    #   front: +x_side = +x_house, inward = +y_house (alpha=+pi/2). Rotating +y_house toward +x_house is -alpha!
    #   back: +x_side = +x_house, inward = -y_house (alpha=-pi/2). Rotating -y_house toward +x_house is +alpha!
    sign_sq = dict(west=+1.0, east=-1.0, front=-1.0, back=+1.0)[side]
    tx_ori = mi.Point3f(float(base_yaw + sign_sq * np.radians(squint_deg)), float(np.radians(pitch_deg)), 0.0)
    rx_ori = mi.Point3f(float(base_yaw - sign_sq * np.radians(squint_deg)), float(np.radians(pitch_deg)), 0.0)

    # Place 1 TX + small array of RX (7 RX spaced 0.10 m around TX + bistatic_dx)
    # Using a single scene reused across ALL x positions -> ~1.2 s per TX = ~35 s per full side!!
    rx_offsets = np.arange(-0.30, 0.31, 0.10)  # 7 RX per TX (0.6 m panel)
    n_rx = len(rx_offsets)
    tx_obj = Transmitter(name="t0", position=mi.Point3f(0, 0, 2), orientation=tx_ori)
    sc.add(tx_obj)
    rx_objs = []
    for ri in range(n_rx):
        ro = Receiver(name=f"r{ri}", position=mi.Point3f(0, 0, 2), orientation=rx_ori)
        sc.add(ro); rx_objs.append(ro)

    xs_scan = np.arange(0.2, L_side - 0.2 + 1e-9, 0.25)  # 45 TX along 11.4 m wall
    H_vv, H_hh, H_vh, H_hv = [], [], [], []
    T_pts, R_pts = [], []
    t0 = time.time()
    n_done = 0

    for z_val in z_rows:
        for x_mid in xs_scan:
            x_tx = x_mid - 0.5 * bistatic_dx
            x_rx_c = x_mid + 0.5 * bistatic_dx
            # Stay inside side garden walls
            if V.OUT:
                lo_g, hi_g = [V.GAPS[q] - 0.25 for q in (("west", "east") if side in ("back", "front") else ("front", "back"))]
                if x_tx < -lo_g or x_rx_c > L_side + hi_g:
                    continue
            th = A.to_house(side, [(x_tx, -float(dist_m), z_val - 0.002)])[0]
            r_local = [(x_rx_c + dx, -float(dist_m), z_val + 0.002) for dx in rx_offsets]
            rh = A.to_house(side, r_local)
            tx_obj.position = mi.Point3f(*map(float, th))
            for ri, rp in enumerate(rh):
                rx_objs[ri].position = mi.Point3f(*map(float, rp))

            paths = PathSolver()(sc, max_depth=8, samples_per_src=int(rays), los=False,
                                 specular_reflection=True, refraction=True, diffuse_reflection=False,
                                 diffraction=True, edge_diffraction=True, synthetic_array=True,
                                 seed=42, max_num_paths_per_src=4000000)
            a, tau = paths.cir(normalize_delays=False, out_type="numpy")
            npol = 2 if use_cp else 1
            a = np.asarray(a).reshape(n_rx, npol, 1, npol, -1)
            tau = np.asarray(tau).reshape(n_rx, 1, -1)
            valid = np.asarray(paths.valid.numpy()).reshape(n_rx, 1, -1).astype(bool)
            inter = np.asarray(paths.interactions.numpy()).reshape(-1, n_rx, 1, tau.shape[-1])
            verts = np.asarray(paths.vertices.numpy()).reshape(-1, n_rx, 1, tau.shape[-1], 3)
            objects = np.asarray(paths.objects.numpy()).reshape(-1, n_rx, 1, tau.shape[-1])
            del paths

            # Apply seams on co-pol and cross-pol channels (4 channels if CP, 1 if V)
            # Reshape a to (n_rx, 1, npol*npol, path)
            a_flat = a.transpose(0, 2, 1, 3, 4).reshape(n_rx, 1, npol * npol, -1)
            a_flat = seams.apply(a_flat, inter, verts, objects, tau, valid, xml, sc, list(objs))
            dtau = K.slab_delay(objects, inter, verts, np.asarray([th], np.float32), idmap) / C0
            through = np.where(inter == K.REFR, blk[np.clip(objects.astype(np.int64), 0, len(blk) - 1)], 0.0).sum(0)
            dtau = dtau - 1j * K.BLOCK_SLOPE / (2 * np.pi) * through

            # Use 801 tones (4 MHz step -> 37.5 m unambiguous range, kills 18.74 m street folding at ZERO extra RT cost!)
            freqs_4mhz = np.linspace(1.6e9, 4.8e9, 801)
            m = valid & (np.abs(a_flat) > 0).any(-2)
            rows = np.arange(n_rx); cols = np.zeros(n_rx, int)
            n_idx, k_idx = np.nonzero(m[rows, cols]); i_idx, j_idx = rows[n_idx], cols[n_idx]
            H_all = np.zeros((n_rx, npol * npol, len(freqs_4mhz)), np.complex64)
            if len(n_idx):
                q = fast_sum.keep_first(n_idx, tau[i_idx, j_idx, k_idx], inter[:, i_idx, j_idx, k_idx],
                                        objects[:, i_idx, j_idx, k_idx], verts[:, i_idx, j_idx, k_idx])
                n_idx, i_idx, j_idx, k_idx = n_idx[q], i_idx[q], j_idx[q], k_idx[q]
                u, h = fast_sum.tone_sums(n_idx, a_flat[i_idx, j_idx, :, k_idx],
                                          tau[i_idx, j_idx, k_idx] + dtau[i_idx, j_idx, k_idx],
                                          freqs_4mhz, K.FC)
                H_all[u] = h

            for ri in range(n_rx):
                H_vv.append(H_all[ri, 0])
                if use_cp:
                    H_vh.append(H_all[ri, 1]); H_hv.append(H_all[ri, 2]); H_hh.append(H_all[ri, 3])
                T_pts.append((x_tx, -float(dist_m), z_val))
                R_pts.append(r_local[ri])
            n_done += 1
            if n_done % 20 == 0:
                gc.collect(); dr.flush_malloc_cache()
                print(f"  [{cfg_name}] {n_done} TX done in {time.time()-t0:.1f}s", flush=True)

    dt = time.time() - t0
    os.makedirs("/content/neon_out", exist_ok=True)
    out_fn = f"/content/neon_out/standoff_{villa}_{side}_{cfg_name}.npz"
    save_kw = dict(H_vv=np.array(H_vv, np.complex64), tx=np.array(T_pts, np.float32), rx=np.array(R_pts, np.float32),
                   freqs=np.linspace(1.6e9, 4.8e9, 801), dist=float(dist_m), hpbw=float(hpbw_deg),
                   fb_db=float(fb_db), squint=float(squint_deg), pitch=float(pitch_deg),
                   bistatic_dx=float(bistatic_dx), elapsed_s=dt)
    if use_cp:
        save_kw.update(H_hh=np.array(H_hh, np.complex64), H_vh=np.array(H_vh, np.complex64), H_hv=np.array(H_hv, np.complex64))
    np.savez_compressed(out_fn, **save_kw)
    print(f"DONE {cfg_name}: pairs={len(H_vv)} time={dt:.1f}s -> {out_fn}", flush=True)
    return out_fn

if __name__ == "__main__":
    cfg = sys.argv[1]
    villa = sys.argv[2] if len(sys.argv) > 2 else "G502"
    side = sys.argv[3] if len(sys.argv) > 3 else "east"
    rays = int(os.environ.get("NEON_RAYS", "1500000"))
    if cfg == "S1_cp_wide":
        run_standoff_config(villa, side, cfg, dist_m=1.83, hpbw_deg=65.0, fb_db=20.0, squint_deg=0.0, pitch_deg=0.0, bistatic_dx=0.0, z_rows=(2.0,), use_cp=True, rays=rays)
    elif cfg == "S2_narrow_cp":
        run_standoff_config(villa, side, cfg, dist_m=1.83, hpbw_deg=20.0, fb_db=40.0, squint_deg=0.0, pitch_deg=0.0, bistatic_dx=0.0, z_rows=(2.0,), use_cp=True, rays=rays)
    elif cfg == "S3_bistatic_squint_cp":
        # Two men / two drones walking 3.0 m apart at standoff 1.83 m, aimed inward at +-25 deg!
        run_standoff_config(villa, side, cfg, dist_m=1.83, hpbw_deg=20.0, fb_db=40.0, squint_deg=25.0, pitch_deg=0.0, bistatic_dx=3.0, z_rows=(2.0,), use_cp=True, rays=rays)
    elif cfg == "S4_drone_pitchdown_cp":
        # Elevated drone at z=4.2 m (above 2.08 m garden wall!), standoff 1.83 m, pitched -30 deg down into ground floor!
        run_standoff_config(villa, side, cfg, dist_m=1.83, hpbw_deg=22.0, fb_db=40.0, squint_deg=0.0, pitch_deg=30.0, bistatic_dx=0.0, z_rows=(4.2,), use_cp=True, rays=rays)
    elif cfg == "S5_bistatic_elev_cp":
        # COMBINED: Two drones at z=3.8 m (above garden wall!), 2.8 m apart, squinted +-22 deg + pitched -25 deg down, narrow 20-deg CP!
        run_standoff_config(villa, side, cfg, dist_m=1.83, hpbw_deg=20.0, fb_db=40.0, squint_deg=22.0, pitch_deg=25.0, bistatic_dx=2.8, z_rows=(3.8,), use_cp=True, rays=rays)
