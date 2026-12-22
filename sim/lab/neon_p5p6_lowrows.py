"""P5+P6 Low-Row Differential Batch (G502 east & west, 1.0 m standoff, fb=40, no_ext_bound, HOLLOW=1).

Traces 5 matched scene variants in ONE batch per side at rows z = (0.5, 0.8) and (1.2, 1.5) m
with BODIES=ellipsoid so exact complex subtractions isolate:
  v1_base:       house as-is (all furniture + shut doors), NO people/cat/shoes
  v2_no_furn:    v1 minus all interior furniture (v1 - v2 = pure furniture echo)
  v3_doors_open: v1 with all 4 inner doors opened (v1 - v3 = pure shut-door echo; v3 has open doors)
  v4_people:     v1 + 3 ellipsoid people (standing, sitting on east sofa, lying on west bed)
  v5_cat_shoe:   v1 + 2 ellipsoid cats (G502 cat + close west cat) + leather shoes

Saves raw H_hollow to /content/neon_out/p5p6/ AND computes differential SNR & imaging summary JSON.
"""
import os, sys, time, json, gc
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.dirname(HERE), HERE]

KEEP_NON_FURN_CLS = {"door", "duct", "unit", "gate", "car"}

def run_variant(villa, side, variant, dist_m=1.0, fb_db=40.0, rays=2000000,
                rows_list=((0.5, 0.8), (1.2, 1.5))):
    os.environ.update(
        VILLA=villa, HARD="1", SIDE=side, DIST_M=str(dist_m), FB_DB=str(fb_db),
        ELEMENT="tr38901", DIFFRACTION="1", HOLLOW="1", EDGE_MIX="2", S_FIX="1",
        JOINTS="1", RIM_PAIRS="1", EDGE_TONES="1", HOLLOW_RIMS="1", SHORT_BOUNCES="1",
        RAY_PASS="0.8", RAYS=str(rays), SPEC_TABLE="134217728", MAX_PATHS="8388608",
        TX_PER_TRACE="1", BODIES="ellipsoid",
    )
    os.environ.pop("NOPEOPLE", None)
    import importlib
    import villa as V; importlib.reload(V)
    import walk_hollow as K; importlib.reload(K)
    import around_hollow as A; importlib.reload(A)

    V.DIST = float(dist_m)
    K.FB_DB = float(fb_db)
    K.YAW_DEG = A.YAW[side]
    K.BODIES = "ellipsoid"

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

    # Remove exterior yard/neighbours (no_ext_bound)
    V.BEHIND[:] = []
    V.FURNITURE[:] = [f for f in V.FURNITURE if f["cls"] not in ("gate", "car")]

    # Control PEOPLE and SHOES explicitly per variant
    V.PEOPLE[:] = []
    V.SHOES[:] = []

    if variant == "v1_base":
        pass
    elif variant == "v2_no_furn":
        V.FURNITURE[:] = [f for f in V.FURNITURE if f["cls"] in KEEP_NON_FURN_CLS or f["name"].startswith("water_heater")]
    elif variant == "v3_doors_open":
        V.FURNITURE[:] = [f for f in V.FURNITURE if not (f["cls"] == "door" and f["name"].startswith("door_g_"))]
    elif variant == "v4_people":
        V.PEOPLE[:] = [
            dict(name="P1_standing", box=(4.72, 5.12, 1.09, 1.34, 0.0, 1.75), cls="human", move=(0, 0.005, 0)),
            dict(name="P2_sitting",  box=(11.80, 12.25, 7.15, 7.55, 0.0, 1.25), cls="human", move=(0, 0.005, 0)),
            dict(name="P3_lying",    box=(0.37, 2.07, 3.63, 3.98, 0.50, 0.75), cls="human", move=(0, 0, 0.005)),
        ]
    elif variant == "v5_cat_shoe":
        V.PEOPLE[:] = [
            dict(name="cat_orig", box=(6.30, 6.75, 9.90, 10.05, 0.0, 0.25), cls="animal", move=(0, 0.03, 0)),
            dict(name="cat_west", box=(1.80, 2.25, 7.00, 7.15, 0.0, 0.25), cls="animal", move=(0, 0.03, 0)),
        ]
        V.SHOES[:] = [
            dict(name="shoes_hall", box=(1.90, 2.20, 7.53, 7.83, 0.0, 0.12), mat="leather", cls="object"),
        ]
    else:
        raise ValueError(variant)

    DEPTH = next(w["at"] for w in V.WALLS if w["name"] == "back")
    W_HOUSE = 15.0
    end = (W_HOUSE if side in ("back", "front") else DEPTH) + 1.5

    os.environ["VILLA"] = f"{villa}_p5p6_{side}_{variant}"
    xml, objs = K.build("A_nob")
    os.environ["VILLA"] = villa

    HH_list, T_list, R_list = [], [], []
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
            K.run_split(xml, objs, [(*p, "p") for p in th], [(*p, "p") for p in rh], 8, int(rays))
            for i, q in enumerate(r):
                for j, p in enumerate(t):
                    if abs(q[0] - p[0]) <= K.PANEL_W:
                        T_list.append(p); R_list.append(q)
                        HH_list.append(K.H_HOLLOW[i, j])
            n_win += 1
            if n_win % 20 == 0:
                print(f"  [{villa} {side} {variant}] {n_win} windows in {time.time()-t0:.1f}s", flush=True)

    dt = time.time() - t0
    out_dir = "/content/neon_out/p5p6"
    os.makedirs(out_dir, exist_ok=True)
    H_arr = (np.array(HH_list) * K.ELEMENT_SCALE).astype(np.complex64)
    T_arr = np.array(T_list, np.float32); R_arr = np.array(R_list, np.float32)
    out_raw = f"{out_dir}/raw_hollow_{villa}_{side}_low_{variant}.npz"
    np.savez_compressed(out_raw, H_hollow=H_arr, tx=T_arr, rx=R_arr, freqs=K.FREQS,
                        side=side, dist=float(dist_m), fb_db=float(fb_db), rays=int(rays),
                        variant=variant, elapsed_s=dt)
    print(f"DONE {villa} {side} {variant}: pairs={len(H_arr)} time={dt:.1f}s -> {out_raw}", flush=True)
    gc.collect()
    return out_raw

if __name__ == "__main__":
    villa, side, var = sys.argv[1:4]
    out_raw = f"/content/neon_out/p5p6/raw_hollow_{villa}_{side}_low_{var}.npz"
    if os.path.exists(out_raw):
        print(f"SKIP existing {out_raw}", flush=True)
        sys.exit(0)
    onepass = len(sys.argv) > 4 and sys.argv[4] == "1"
    rows_list = ((0.5, 0.8, 1.2, 1.5),) if onepass else ((0.5, 0.8), (1.2, 1.5))
    run_variant(villa, side, var, rows_list=rows_list)
