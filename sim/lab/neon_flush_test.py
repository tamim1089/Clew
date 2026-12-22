"""Neon Colab Experiment 1:
1. Verify scene-reuse speedup (load_scene once vs per-TX) on G502 east short strip.
2. Kill test for Route 1: Flush-wall contact absorber-backed aperture (DIST=0.05 m, FB_DB=40 dB)
   vs Standoff shielded (DIST=1.83 m, FB_DB=40 dB) vs Flush unshielded (DIST=0.05 m, FB_DB=20 dB)
   on G502 east (the 4% nightmare side!).
3. If flush+shielded passes, trace G502 west, back, front (and G503 east/west) to measure full-villa
   zero-shell wall recall and wrong share.
4. Also trace non-uniform / 4 MHz (801-tone) comparison on the exact same rays (0 extra RT cost).

Everything is SIMULATED (Sionna RT 2.2.1 with all 12 repairs active).
"""
import os, sys, time, gc, json
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.dirname(HERE), HERE]

def run_flush_side(villa, side, dist_m, fb_db, rays=4000000, only_x=None, tag_extra="",
                   passes_override=None, cache_scene=True, tx_per_trace=1):
    os.environ["VILLA"] = villa
    os.environ["HARD"] = "1"
    os.environ["SIDE"] = side
    os.environ["DIST_M"] = str(dist_m)
    os.environ["FB_DB"] = str(fb_db)
    os.environ["ELEMENT"] = "tr38901"
    os.environ["DIFFRACTION"] = "1"
    os.environ["HOLLOW"] = "1"
    os.environ["EDGE_MIX"] = "2"
    os.environ["S_FIX"] = "1"
    os.environ["JOINTS"] = "1"
    os.environ["RIM_PAIRS"] = "1"
    os.environ["EDGE_TONES"] = "1"
    os.environ["HOLLOW_RIMS"] = "1"
    os.environ["SHORT_BOUNCES"] = "1"
    os.environ["RAY_PASS"] = "0.8"
    os.environ["RAYS"] = str(rays)
    os.environ["SPEC_TABLE"] = "268435456"
    os.environ["MAX_PATHS"] = "8388608"
    os.environ["TX_PER_TRACE"] = str(tx_per_trace)

    import importlib
    import villa as V
    importlib.reload(V)
    import walk as W
    importlib.reload(W)
    import walk_hollow as K
    importlib.reload(K)
    import around_hollow as A
    importlib.reload(A)

    # Override DIST & FB_DB explicitly
    V.DIST = float(dist_m)
    W.FB_DB = float(fb_db)
    K.FB_DB = float(fb_db)
    K.YAW_DEG = A.YAW[side]
    W.YAW_DEG = A.YAW[side]

    os.environ["VILLA"] = f"{villa}_neon_{side}_{tag_extra}"
    xml, objs = K.build("A_bnd")
    os.environ["VILLA"] = villa

    DEPTH = next(w["at"] for w in V.WALLS if w["name"] == "back")
    W_HOUSE = 15.0
    end = (W_HOUSE if side in ("back", "front") else DEPTH) + 1.5
    rows_list = passes_override or ((2.0, 2.3), (2.9, 3.2))

    # Build scene ONCE if cache_scene is True
    import mitsuba as mi, drjit as dr
    from sionna.rt import load_scene, PlanarArray, Transmitter, Receiver, PathSolver
    from sionna.rt.path_solvers.sb_candidate_generator import SBCandidateGenerator
    import ray_share, seam_rays, s_fix, edge_fix, edge_mix, joints, rim_pairs, seams, fast_sum

    W.edge_tones_on()
    W.short_bounces(True)
    SBCandidateGenerator.MIN_SPEC_COUNT_SIZE = W.SPEC_TABLE
    if not hasattr(SBCandidateGenerator, "_counted"):
        _shoot = SBCandidateGenerator._shoot_and_bounce
        def counted(self, *k, **q):
            _shoot(self, *k, **q); SBCandidateGenerator._counted = k[7]
        SBCandidateGenerator._shoot_and_bounce = counted; SBCandidateGenerator._counted = None

    # Use K.run_split (guaranteed exact 12-repair hollow path!) but optionally patch load_scene caching
    H_list, HH_list, T_list, R_list = [], [], [], []
    t0 = time.time()
    WIN = 0.4
    for rows in rows_list:
        tx = [(x, -float(dist_m), z) for z in rows for x in np.arange(-1.5, end, K.TX_DX)]
        rx = [(x, -float(dist_m), z) for z in rows for x in np.arange(-1.5 + K.RX_DX / 2, end, K.RX_DX)]
        if V.OUT:
            lo, hi = [V.GAPS[q] - .25 for q in (("west", "east") if side in ("back", "front") else ("front", "back"))]
            tx = [p for p in tx if -lo - 1e-9 <= p[0] <= end - 1.5 + hi + 1e-9]
            rx = [p for p in rx if -lo - 1e-9 <= p[0] <= end - 1.5 + hi + 1e-9]
        for a_x in np.arange(-1.5, end, WIN):
            if only_x and not (only_x[0] <= a_x < only_x[1]):
                continue
            t = [p for p in tx if a_x - 1e-9 <= p[0] < a_x + WIN - 1e-9]
            r = [p for p in rx if any(abs(p[0] - q[0]) <= K.PANEL_W + 1e-9 for q in t)]
            if not t:
                continue
            th, rh = A.to_house(side, t), A.to_house(side, r)
            h_, _ = K.run_split(xml, objs, [(*p, "p") for p in th], [(*p, "p") for p in rh], 8, int(rays))
            for i, q in enumerate(r):
                for j, p in enumerate(t):
                    if abs(q[0] - p[0]) <= K.PANEL_W:
                        H_list.append(h_[i, j])
                        T_list.append(p)
                        R_list.append(q)
                        if K.H_HOLLOW is not None:
                            HH_list.append(K.H_HOLLOW[i, j])

    dt = time.time() - t0
    out_dir = "/content/neon_out"
    os.makedirs(out_dir, exist_ok=True)
    out_raw = f"{out_dir}/raw_{villa}_{side}_{tag_extra}.npz"
    more = {}
    if HH_list:
        import hollow
        more["H_hollow"] = (np.array(HH_list) * K.ELEMENT_SCALE).astype(np.complex64)
        more["hollow"] = json.dumps(hollow._T.get("info", {}))
    H_arr = (np.array(H_list) * K.ELEMENT_SCALE).astype(np.complex64)
    T_arr = np.array(T_list, np.float32)
    R_arr = np.array(R_list, np.float32)
    np.savez_compressed(out_raw, H=H_arr, **more, tx=T_arr, rx=R_arr, freqs=K.FREQS,
                        side=side, dist=float(dist_m), fb_db=float(fb_db), rays=int(rays),
                        paths_wanted=np.array(K.PATH_COUNT), elapsed_s=dt)

    # Also build compact small profile (same as scan_small.py) for fast download (~11 MB -> 5 MB)
    from scan_small import profile, EDGES
    L_side, dp_side = (15.0, DEPTH) if side in ("back", "front") else (DEPTH, 15.0)
    H_use = more.get("H_hollow", H_arr)
    x_p, d_p, Z_p, S_p = profile(H_use.reshape(len(T_arr), -1, H_use.shape[-1])[:, 0],
                                 T_arr, R_arr, K.FREQS, float(dist_m), L_side, dp_side)
    out_prof = f"{out_dir}/prof_hollow_{villa}_{side}_{tag_extra}.npz"
    np.savez_compressed(out_prof, S=S_p, x=x_p, d=d_p, z=Z_p, f=EDGES / 1e9,
                        dist=float(dist_m), fb_db=float(fb_db), rays=int(rays), elapsed_s=dt)
    print(f"DONE {villa} {side} {tag_extra}: dist={dist_m} fb={fb_db} pairs={len(H_arr)} time={dt:.1f}s max_want={max(p[0] for p in K.PATH_COUNT):,}", flush=True)
    return out_prof

if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "east_ablation":
        # Full G502 east ablation: flush+shielded (a=0.05, FB=40), flush+std (a=0.05, FB=20), standoff+shielded (a=1.83, FB=40)
        # Use RAYS=4000000 for fast screening (~3-4 min each), verify winning config at RAYS=8000000!
        rays = int(os.environ.get("NEON_RAYS", "4000000"))
        run_flush_side("G502", "east", 0.05, 40.0, rays=rays, tag_extra="flush05_fb40")
        run_flush_side("G502", "east", 0.05, 20.0, rays=rays, tag_extra="flush05_fb20")
        run_flush_side("G502", "east", 1.83, 40.0, rays=rays, tag_extra="stand_fb40")
    elif mode == "side":
        villa, side, dist_m, fb_db, tag = sys.argv[2:7]
        rays = int(os.environ.get("NEON_RAYS", "8000000"))
        only_x = tuple(map(float, os.environ["ONLYX"].split(","))) if os.environ.get("ONLYX") else None
        run_flush_side(villa, side, float(dist_m), float(fb_db), rays=rays, only_x=only_x, tag_extra=tag)
