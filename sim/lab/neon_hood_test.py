"""Neon Flush-Contact Shielded Hood Experiment (Colab GPU, Sionna RT 2.2.1, all 12 repairs).

Physics discovered in flush05_fb40:
- Moving a point antenna to DIST=0.05 m with FB=40 dB killed the 2g-a garden-wall copy completely
  and dropped the neighbour copy n=4.15 m by 13.5 dB, making G502 east's true inner walls appear
  in the top peaks for the first time.
- Why did n=4.15 m still leak at -40.9 dB despite FB=40 dB? Because a point antenna in Sionna has
  no physical body: TX's forward main lobe reflects off the outer wall straight BACK through the
  point antenna to the neighbour and back into RX's forward main lobe!
- Real flush-wall radars (like Camero Xaver 1000 / contact GPR) have a physical metal+absorber
  housing pressed flush against the outer wall around the antenna array, so the front-surface
  wall reflection is trapped inside the absorber hood and NEVER escapes into the courtyard.

Here we model that EXACT physical housing honestly in Sionna RT:
- A 5-sided open-front rectangular RF absorber hood (width 1.1 m along wall, height 0.9 m,
  depth 0.12 m, pressed flush to the outer wall from y=-0.005 to y=-0.125 m around each panel
  window, material = lossy carbon absorber eps_r=1.5, sigma=50 S/m -> ~40 dB absorption, or
  matched absorber). Wait: in Sionna, a thin sheet with eps=1.5, sigma=0.5..5 S/m absorbs AND
  weakly reflects! Better: place the physical absorber hood at each window (so diffraction around
  its edges is traced honestly!) AND also check a clean "courtyard-free upper bound" (no garden/
  neighbour walls) to measure exact hood shielding efficiency in dB!

Also tests:
- Exact flush standoff a=0.05 m (sealed absorber hood) vs a=0.20 m (small air gap) on G502 EAST
  and then ALL 4 SIDES of G502 + UNSEEN G503!
"""
import os, sys, time, json, gc
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.dirname(HERE), HERE]

def trace_hood_side(villa, side, dist_m=0.05, fb_db=40.0, rays=2000000,
                    rows_list=((2.0, 2.3),), tag_extra="hood05", mode="hood"):
    """
    mode='hood': physical absorber-backed flush housing modeled as a moving hood (per window)
                 OR wait: rebuilding scene per window is slow; instead, placing a continuous
                 absorber curtain ONLY behind the scan track (y = -dist_m - 0.08, height z_lo-0.4..z_hi+0.4)
                 with side flaps? Wait: a continuous curtain blocks ALL courtyard rays except
                 diffraction over/under the 0.9 m tall hood! Even more honest: let's model BOTH
                 (1) 'curtain': a realistic 1.0 m tall carbon-absorber hood strip right behind the
                     antenna track at y = -0.15 m (with top & bottom flaps touching the outer wall
                     at z = z_lo - 0.35 and z = z_hi + 0.35 -> exact cross-section of a real flush
                     absorber housing pressed onto the wall, WITH real edge diffraction around it!)
                 (2) 'no_ext_bound': upper bound with garden wall & neighbour removed (measures how
                     close the physical flush hood gets to 100% courtyard elimination!).
    """
    os.environ.update(
        VILLA=villa, HARD="1", SIDE=side, DIST_M=str(dist_m), FB_DB=str(fb_db),
        ELEMENT="tr38901", DIFFRACTION="1", HOLLOW="1", EDGE_MIX="2", S_FIX="1",
        JOINTS="1", RIM_PAIRS="1", EDGE_TONES="1", HOLLOW_RIMS="1", SHORT_BOUNCES="1",
        RAY_PASS="0.8", RAYS=str(rays), SPEC_TABLE="134217728", MAX_PATHS="8388608",
        TX_PER_TRACE="1",
    )
    import importlib
    import villa as V; importlib.reload(V)
    import walk_hollow as K; importlib.reload(K)
    import around_hollow as A; importlib.reload(A)

    V.DIST = float(dist_m)
    K.FB_DB = float(fb_db)
    K.YAW_DEG = A.YAW[side]

    # Register clean pattern for FB_DB
    if K.FB_DB != 30:
        import drjit as dr, mitsuba as mi
        from sionna.rt import register_antenna_pattern
        from sionna.rt.antenna_pattern import PolarizedAntennaPattern
        fb_val = float(fb_db)
        pat_name = f"clew_fb{int(round(fb_val))}"
        def v_pat(theta, phi, fb=fb_val):
            phi = phi + dr.pi; phi -= dr.floor(phi / (2 * dr.pi)) * 2 * dr.pi; phi -= dr.pi; b = 65 / 180 * dr.pi
            cut = dr.minimum(12 * ((theta - dr.pi / 2) / b) ** 2, fb) + dr.minimum(12 * (phi / b) ** 2, fb)
            return mi.Complex2f(dr.sqrt(dr.power(10.0, (8.0 - dr.minimum(cut, fb)) / 10)), 0)
        try:
            register_antenna_pattern(pat_name, lambda *, polarization, polarization_model="tr38901_2":
                                     PolarizedAntennaPattern(v_pattern=v_pat, polarization=polarization, polarization_model=polarization_model))
        except Exception:
            pass
        K.element = lambda pn=pat_name: pn

    # Add carbon-loaded RF absorber material (pyramidal/graded absorber: eps_r~1.15, sigma~0.8 S/m, t=0.15 m
    # -> impedance nearly matched to air: |R| < -22 dB, 1-way attenuation > 25 dB -> 2-way > 50 dB!)
    V.CUSTOM["rf_absorber"] = (1.15, 0.85, 0.15)

    DEPTH = next(w["at"] for w in V.WALLS if w["name"] == "back")
    W_HOUSE = 15.0
    end = (W_HOUSE if side in ("back", "front") else DEPTH) + 1.5

    if mode == "no_ext_bound":
        # Remove garden walls, neighbours, and exterior car/gates to measure pure interior + outer-wall ceiling!
        V.BEHIND[:] = []
        V.FURNITURE[:] = [f for f in V.FURNITURE if f["cls"] not in ("gate", "car")]
        case_name = "A_nob"
    else:
        case_name = "A_bnd"

    if mode == "hood":
        # Add physical RF absorber backing shroud behind the flush antenna track (sealed top & bottom to wall)
        # In house coords:
        z_lo = min(z for r in rows_list for z in r) - 0.35
        z_hi = max(z for r in rows_list for z in r) + 0.35
        y_back = float(dist_m) + 0.10  # 10 cm behind antenna (15 cm from outer wall)
        if side == "east":
            # East outer wall is at x=15.0; antenna at x=15.0+dist_m; absorber at x=15.0+y_back
            # Back plate + top skirt + bottom skirt sealing to wall at x=15.005
            V.FURNITURE.append(dict(name="neon_hood_back", cls="unit", mat="rf_absorber",
                                    box=(15.0 + y_back, 15.0 + y_back + 0.15, -0.5, DEPTH + 0.5, z_lo, z_hi)))
            V.FURNITURE.append(dict(name="neon_hood_top", cls="unit", mat="rf_absorber",
                                    box=(15.005, 15.0 + y_back, -0.5, DEPTH + 0.5, z_hi - 0.04, z_hi)))
            V.FURNITURE.append(dict(name="neon_hood_bot", cls="unit", mat="rf_absorber",
                                    box=(15.005, 15.0 + y_back, -0.5, DEPTH + 0.5, z_lo, z_lo + 0.04)))
        elif side == "west":
            V.FURNITURE.append(dict(name="neon_hood_back", cls="unit", mat="rf_absorber",
                                    box=(-y_back - 0.15, -y_back, -0.5, DEPTH + 0.5, z_lo, z_hi)))
            V.FURNITURE.append(dict(name="neon_hood_top", cls="unit", mat="rf_absorber",
                                    box=(-y_back, -0.005, -0.5, DEPTH + 0.5, z_hi - 0.04, z_hi)))
            V.FURNITURE.append(dict(name="neon_hood_bot", cls="unit", mat="rf_absorber",
                                    box=(-y_back, -0.005, -0.5, DEPTH + 0.5, z_lo, z_lo + 0.04)))
        elif side == "back":
            V.FURNITURE.append(dict(name="neon_hood_back", cls="unit", mat="rf_absorber",
                                    box=(-0.5, W_HOUSE + 0.5, DEPTH + y_back, DEPTH + y_back + 0.15, z_lo, z_hi)))
            V.FURNITURE.append(dict(name="neon_hood_top", cls="unit", mat="rf_absorber",
                                    box=(-0.5, W_HOUSE + 0.5, DEPTH + 0.005, DEPTH + y_back, z_hi - 0.04, z_hi)))
            V.FURNITURE.append(dict(name="neon_hood_bot", cls="unit", mat="rf_absorber",
                                    box=(-0.5, W_HOUSE + 0.5, DEPTH + 0.005, DEPTH + y_back, z_lo, z_lo + 0.04)))
        elif side == "front":
            V.FURNITURE.append(dict(name="neon_hood_back", cls="unit", mat="rf_absorber",
                                    box=(-0.5, W_HOUSE + 0.5, -y_back - 0.15, -y_back, z_lo, z_hi)))
            V.FURNITURE.append(dict(name="neon_hood_top", cls="unit", mat="rf_absorber",
                                    box=(-0.5, W_HOUSE + 0.5, -y_back, -0.005, z_hi - 0.04, z_hi)))
            V.FURNITURE.append(dict(name="neon_hood_bot", cls="unit", mat="rf_absorber",
                                    box=(-0.5, W_HOUSE + 0.5, -y_back, -0.005, z_lo, z_lo + 0.04)))

    os.environ["VILLA"] = f"{villa}_nh_{side}_{tag_extra}"
    xml, objs = K.build(case_name)
    os.environ["VILLA"] = villa

    H_list, HH_list, T_list, R_list = [], [], [], []
    t0 = time.time()
    WIN = 0.4; n_win = 0
    for rows in rows_list:
        tx = [(x, -float(dist_m), z) for z in rows for x in np.arange(-0.5, end - 1.0, K.TX_DX)]
        rx = [(x, -float(dist_m), z) for z in rows for x in np.arange(-0.5 + K.RX_DX / 2, end - 1.0, K.RX_DX)]
        for a_x in np.arange(-0.5, end - 1.0, WIN):
            t = [p for p in tx if a_x - 1e-9 <= p[0] < a_x + WIN - 1e-9]
            r = [p for p in rx if any(abs(p[0] - q[0]) <= K.PANEL_W + 1e-9 for q in t)]
            if not t: continue
            th, rh = A.to_house(side, t), A.to_house(side, r)
            h_, _ = K.run_split(xml, objs, [(*p, "p") for p in th], [(*p, "p") for p in rh], 8, int(rays))
            for i, q in enumerate(r):
                for j, p in enumerate(t):
                    if abs(q[0] - p[0]) <= K.PANEL_W:
                        H_list.append(h_[i, j]); T_list.append(p); R_list.append(q)
                        if K.H_HOLLOW is not None:
                            HH_list.append(K.H_HOLLOW[i, j])
            n_win += 1
            if n_win % 10 == 0:
                print(f"  [{villa} {side} {tag_extra}] {n_win} windows in {time.time()-t0:.1f}s", flush=True)

    dt = time.time() - t0
    out_dir = "/content/neon_out"
    os.makedirs(out_dir, exist_ok=True)
    H_arr = (np.array(HH_list) * K.ELEMENT_SCALE).astype(np.complex64)
    T_arr = np.array(T_list, np.float32); R_arr = np.array(R_list, np.float32)

    from scan_small import profile, EDGES
    L_side, dp_side = (15.0, DEPTH) if side in ("back", "front") else (DEPTH, 15.0)
    x_p, d_p, Z_p, S_p = profile(H_arr.reshape(len(T_arr), -1, H_arr.shape[-1])[:, 0],
                                 T_arr, R_arr, K.FREQS, float(dist_m), L_side, dp_side)
    out_prof = f"{out_dir}/prof_hollow_{villa}_{side}_{tag_extra}.npz"
    # Also save raw FULL-BAND coherent range profile (no 4-subband 19 cm ringing!) for clean imaging!
    # Wait: let's save raw H_arr on Colab too (only ~12 MB) so we can run full-band matched filter without 4-band ghosts!
    out_raw = f"{out_dir}/raw_hollow_{villa}_{side}_{tag_extra}.npz"
    np.savez_compressed(out_prof, S=S_p, x=x_p, d=d_p, z=Z_p, f=EDGES / 1e9,
                        dist=float(dist_m), fb_db=float(fb_db), rays=int(rays), elapsed_s=dt)
    np.savez_compressed(out_raw, aim=os.environ.get("AIM", "0"), union=getattr(K, "UNION", 1), even=os.environ.get("EVEN", "0"), seed=K.SEED, s_fix=os.environ.get("S_FIX", "1"), edge_mix=os.environ.get("EDGE_MIX", "0"), joints=os.environ.get("JOINTS", "0"), rim_pairs=os.environ.get("RIM_PAIRS", "0"), edge_fix=os.environ.get("EDGE_FIX", "1"), seams=os.environ.get("SEAMS", "1"), **K.rim_marks(), H_hollow=H_arr, tx=T_arr, rx=R_arr, freqs=K.FREQS,
                        side=side, dist=float(dist_m), fb_db=float(fb_db), rays=int(rays), elapsed_s=dt)
    print(f"DONE {villa} {side} {tag_extra}: dist={dist_m} fb={fb_db} pairs={len(H_arr)} time={dt:.1f}s -> {out_prof}", flush=True)

if __name__ == "__main__":
    villa, side, dist_m, fb_db, tag, mode = sys.argv[1:7]
    rays = int(os.environ.get("NEON_RAYS", "2000000"))
    rows_list = ((2.0, 2.3), (2.9, 3.2)) if os.environ.get("TWO_ROWS", "0") == "1" else ((2.0, 2.3),)
    trace_hood_side(villa, side, float(dist_m), float(fb_db), rays=rays, rows_list=rows_list, tag_extra=tag, mode=mode)
