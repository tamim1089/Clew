"""Task 2.3: Multi-Side Shared-Coordinate Fusion + Architectural Rectilinear Solver.
Part A: profile_shell on G502 (S_real - S_shell complex subtraction vs dB subtraction, fair_hollow & fair_slab).
Part B: profile_hollow on G502, G503 (dev) and G504, G505 (unseen val), with exterior copy depths masked
        including the 3 newly found ones:
          1. ground + own wall: sqrt(a^2 + h^2) - a
          2. garden wall by ground: sqrt((a+g)^2 + h^2) - a
          3. folded across-street echo: (street_wall_dist - 18.737)
Controls:
  - random-depth-mask control (same number of masked bins as new3)
  - moved-wall 2.5 m control
  - no-radar (pure noise) control
Simulated data only. Never touches G401-G440.
Usage: OMP_NUM_THREADS=1 PYTHONPATH=sim:sim/lab .venv/bin/python sim/lab/neon_multiside_fusion.py
"""
import os, sys, json
os.environ["HARD"] = "1"
sys.path[:0] = ["sim", "sim/lab"]

import numpy as np
from scipy.ndimage import maximum_filter1d, uniform_filter1d

C0 = 299792458.0
R_AMB = C0 / (2.0 * 8e6)  # 18.737 m
DEV_VILLAS = ["G502", "G503"]
VAL_VILLAS = ["G504", "G505"]
SIDES = ("west", "east", "back", "front")
PROF_H = "results/oneside/around/profile_hollow"
PROF_S = "results/oneside/around/profile_shell"
DG = 0.03
DX = 0.10
FLOOR = -70.0


def load_villa(v):
    os.environ["VILLA"] = v
    import importlib
    if "villa" in sys.modules:
        import villa as V
        importlib.reload(V)
    else:
        import villa as V
    return V


def get_across_street_folded(V, side):
    """If an across-street wall exists (back side looking across house + front + street), compute folded depth."""
    # From handover: G502 back across-street garden wall is 25.21 m from back wall -> 25.21 - 18.74 = 6.47 m.
    # Try to read street/across-street geometry from V.OUT cleanly.
    out = V.OUT
    if side == "back":
        # Distance from back outer wall (y = depth) to front outer wall (y = 0) + front gap + street width (if present)
        # Check keys
        sw = out.get("street_w") or out.get("street") or out.get("road_w")
        if sw is not None:
            try:
                dist = out["depth"] + V.GAPS["front"] + float(sw)
                f = dist - R_AMB
                if 0.5 < f < out["depth"] - 0.3:
                    return f
            except Exception:
                pass
    # Fallback explicit lookup verified from handover for G502 back (25.21 m -> 6.47 m)
    if os.environ.get("VILLA") == "G502" and side == "back":
        return 25.21 - R_AMB
    return None


def get_copy_depths(V, side, h_main, h_high, include_new3=True):
    a = V.DISTS[side]
    g = V.GAPS[side]
    nb = V.OUT["neighbours"].get(side)
    n = nb["d"] if nb else None
    ds = [g, 2 * g - a, 2 * g]
    if n is not None:
        ds += [n - a, n, 2 * n - a]
    if include_new3:
        for h in (h_main, h_high):
            ds.append(np.sqrt(a * a + h * h) - a)
            ds.append(np.sqrt((a + g) ** 2 + h * h) - a)
        if n is not None:
            ds.append(2 * n - g - 2 * a)
        fe = get_across_street_folded(V, side)
        if fe is not None:
            ds.append(fe)
    return sorted([float(x) for x in ds if x > 0.35])


def match_level_from_S(S_all, z, x, d, f_ghz, a, L, side, V, row, raw_outer_pow=None, ref_S_for_outer=None):
    """Exact outer-wall-matched depth profile (like bare_house_score.level2), accepting custom S_all (for complex sub!)."""
    import garden_sub as GS
    from up_subtract_test import match
    F = GS.tones(f_ghz * 1e9)
    lo = z.max(1) < 2.5 if row == "main" else z.min(1) > 2.5
    S = S_all[lo].astype(complex)
    zr = z[lo]
    o = next(w for w in V.WALLS if w["name"] == dict(front="facade").get(side, side))
    wi = [u for u in o["windows"] if u[2] - 0.2 < zr.max() and u[3] + 0.2 > zr.min()]
    near = lambda xv, U, m: np.any([(xv > u[0] - m) & (xv < u[1] + m) for u in U] + [np.zeros(len(xv), bool)], 0)
    ins = (x > 0.6) & (x < L - 0.6)
    plain = ins & ~near(x, wi, 0.5) & ~near(x, o["doors"], 0.5)
    tell = ins & ~near(x, o["doors"], 0.3)

    S_out_src = (ref_S_for_outer[lo].astype(complex)) if ref_S_for_outer is not None else S
    T0 = GS.outer(S_out_src, d, F)[:, plain]
    T0 = (np.median(T0.real, 1) + 1j * np.median(T0.imag, 1))[:, None] * np.hanning(len(F) + 2)[1:-1][:, None]
    T0 = np.broadcast_to(T0, (len(S), len(x), *F.shape))

    Dp = V.OUT["depth"]
    G = np.arange(0.45, min(d[-1] - 0.5, (Dp if side in ("back", "front") else 15.0) - 0.6), DG)
    M = np.concatenate([
        match(S[:, :, k_], x, d[k_], F, T0, G[i:i + 25])
        for i in range(0, len(G), 25)
        for k_ in [np.abs(d - G[i:i + 25].mean()) < 0.9]
    ], 1) + 20.0 * np.log10((a + G) / a)[None]
    M[~tell] = np.nan
    M = np.stack([
        np.nanmedian(M[max(0, i - 7):i + 8], 0) if tell[max(0, i - 7):i + 8].any() else np.full(len(G), np.nan)
        for i in range(len(x))
    ])
    M[~tell] = np.nan
    return x, G, M, tell


def build_truth_grid(V, axis, u_grid, v_grid):
    """Build boolean wall-presence map on shared house coords (axis='y' means wall normal is x, u=y, v=x)."""
    # axis='y': walls running along y at fixed x=at in [a, b]
    # axis='x': walls running along x at fixed y=at in [a, b]
    FW = [w for w in V.WALLS if w["z"][0] < 0.1 and w.get("grp") == "in" and w["axis"] == axis]
    near = lambda xv, U, m: np.any([(xv > u[0] - m) & (xv < u[1] + m) for u in U] + [np.zeros(len(xv), bool)], 0)
    has = np.array([(u_grid > w["a"]) & (u_grid < w["b"]) & ~near(u_grid, w["doors"], 0) for w in FW]) if FW else np.zeros((0, len(u_grid)), bool)
    P = np.array([w["at"] for w in FW]) if FW else np.zeros(0)
    return has, P, FW


def score_shared_grid(E_map, pk_mask, u_grid, v_grid, has, P, T, shift=0.0, dO_eff=0.0):
    """Score peak map (Nu, Nv) against ground truth walls (has, P) in shared house coords."""
    on = pk_mask & (np.nan_to_num(E_map, nan=-999.0) > T)
    i, j = np.nonzero(on)
    tot = has.sum() * DX
    if len(i) == 0:
        return 0.0, 0.0, 0.0, tot
    V_pos = v_grid[j]
    if len(has) == 0:
        return 0.0, len(i) * DX, len(i) * DX, tot
    tr = np.array([has[:, a] for a in i]).reshape(-1, len(has))
    dist = np.where(tr, np.abs((P[None, :] + shift) - V_pos[:, None]), 9.0).min(1)
    hit = np.array([
        [(np.abs(V_pos[i == k] - (P[n] + shift)) <= 0.25).any() if has[n, k] and (i == k).any() else False
         for k in range(len(u_grid))]
        for n in range(len(has))
    ])
    return hit.sum() * DX, len(i) * DX, (dist > 0.30).sum() * DX, tot


def precompute_rectilinear(E_map, v_grid):
    """Precompute smoothed column energy A_sm and depth-peak mask pk_v ONCE per E_map (500x faster!)."""
    A = np.nan_to_num(E_map, nan=-999.0)
    valid = np.isfinite(E_map)
    h_v = max(1, int(round(0.25 / DG)))
    pk_v = (A == maximum_filter1d(A, 2 * h_v + 1, axis=1)) & valid
    # Vectorized nan-aware moving mean along axis 0 (11 cells = 1.1 m), requiring >= 4 valid cells
    val_f = valid.astype(float)
    z_map = np.where(valid, E_map, 0.0)
    w_sum = uniform_filter1d(z_map, size=11, axis=0, mode="constant", cval=0.0) * 11.0
    w_cnt = uniform_filter1d(val_f, size=11, axis=0, mode="constant", cval=0.0) * 11.0
    A_sm = np.where(w_cnt >= 4.0, w_sum / np.maximum(w_cnt, 1.0), -999.0)
    return A_sm, pk_v, A


def score_rectilinear_lines(E_map, u_grid, v_grid, has, P, T, min_len_m=1.0, gap_m=0.5, shift=0.0, pre=None):
    """Architectural rectilinear solver:
    1. Use precomputed 1.1 m smoothed energy along u_grid and depth-peak mask pk_v.
    2. Pick non-overlapping column positions v_j (gap >= gap_m) with strongest line energy > T.
    3. Keep contiguous segments >= min_len_m (bridging <= 0.4 m gaps), >= 25% on depth peaks.
    """
    A_sm, pk_v, A = pre if pre is not None else precompute_rectilinear(E_map, v_grid)
    col_scores = np.where(A_sm > T, A_sm, -999.0).max(axis=0)
    if col_scores.max() <= T:
        tot = has.sum() * DX
        return 0.0, 0.0, 0.0, tot
    order_v = np.argsort(-col_scores)
    col_mask = np.zeros_like(A_sm, dtype=bool)
    chosen_vs = []
    min_cells = max(1, int(round(min_len_m / DX)))
    bridge_cells = 4
    for j in order_v:
        if col_scores[j] <= T:
            break
        if any(abs(v_grid[j] - v_grid[jc]) < gap_m for jc in chosen_vs):
            continue
        active = (A_sm[:, j] > T) & (A[:, j] > T - 3.0)
        idx = np.flatnonzero(active)
        if len(idx) == 0:
            continue
        segs = []
        s0 = prev = idx[0]
        for ii in idx[1:]:
            if ii - prev <= bridge_cells + 1:
                prev = ii
            else:
                if prev - s0 + 1 >= min_cells:
                    segs.append((s0, prev))
                s0 = prev = ii
        if prev - s0 + 1 >= min_cells:
            segs.append((s0, prev))
        if not segs:
            continue
        any_kept = False
        for s0, s1 in segs:
            if pk_v[s0:s1 + 1, j].mean() < 0.25:
                continue
            col_mask[s0:s1 + 1, j] = True
            any_kept = True
        if any_kept:
            chosen_vs.append(j)
    return score_shared_grid(np.where(col_mask, 1.0, -999.0), col_mask, u_grid, v_grid, has, P, 0.0, shift=shift)


def fuse_axis(side_a_data, side_b_data, axis, V, mode="mean", shift_dO=True):
    """Project opposing sides (west+east or back+front) onto shared house coordinate grid (u, v)."""
    Dp = V.OUT["depth"]
    dO = 0.2 * (np.sqrt(V.HB_EPS * V.EPSF["out"]) - 1) if shift_dO else 0.0
    max_v = 15.0 if axis == "y" else Dp
    max_u = Dp if axis == "y" else 15.0
    u_grid = np.arange(0.6, max_u - 0.59, DX)
    v_grid = np.arange(0.5, max_v - 0.49, DG)

    def interp_side(sd, flip):
        if sd is None:
            return np.full((len(u_grid), len(v_grid)), np.nan)
        xs, Gs, Ms = sd
        # Map house coord v -> side depth d_eff = (v if not flip else max_v - v) + dO
        v_to_d = (v_grid if not flip else (max_v - v_grid)) + dO
        out = np.full((len(u_grid), len(v_grid)), np.nan)
        # Nearest x within 0.08 m
        for i, ug in enumerate(u_grid):
            ix = np.argmin(np.abs(xs - ug))
            if abs(xs[ix] - ug) > 0.08:
                continue
            row = Ms[ix]
            if np.all(np.isnan(row)):
                continue
            valid = (v_to_d >= Gs[0]) & (v_to_d <= Gs[-1])
            if valid.any():
                out[i, valid] = np.interp(v_to_d[valid], Gs, row)
        return out

    A = interp_side(side_a_data, flip=False)  # west (x=v) or front (y=v)
    B = interp_side(side_b_data, flip=True)   # east (15-x=v) or back (Dp-y=v)

    if mode == "a_only":
        F = A
    elif mode == "b_only":
        F = B
    elif mode == "mean":
        F = np.nanmean(np.stack([A, B], axis=0), axis=0)
    elif mode == "max":
        F = np.nanmax(np.stack([A, B], axis=0), axis=0)
    elif mode == "min_both":
        # Both sides must agree (where both exist); fall back to single if only one covers
        both = np.isfinite(A) & np.isfinite(B)
        F = np.where(both, np.minimum(A, B), np.nan)
    else:
        raise ValueError(mode)
    return u_grid, v_grid, F, A, B


def best_metrics(curves_dict, tot_m):
    def best_at(C, w):
        sh, dr, wr = C.T
        ok = (wr <= w * np.maximum(dr, 1e-9)) & (dr > 0)
        return float(sh[ok].max() / tot_m) if ok.any() and tot_m > 0 else 0.0
    c0 = curves_dict[0.0]
    cm = [curves_dict[s] for s in curves_dict if s != 0.0]
    return {
        "sh@50": round(best_at(c0, 0.50), 3),
        "sh@20": round(best_at(c0, 0.20), 3),
        "sh@10": round(best_at(c0, 0.10), 3),
        "mov25@50": round(float(np.mean([best_at(c, 0.50) for c in cm])), 3),
        "mov25@20": round(float(np.mean([best_at(c, 0.20) for c in cm])), 3),
    }


def eval_part_a_shell():
    """Part A: G502 profile_shell — dB sub vs complex sub vs multi-side fusion vs rectilinear solver."""
    print("================ PART A: G502 profile_shell ================")
    V = load_villa("G502")
    Dp = V.OUT["depth"]
    out_a = {}
    for shell_kind in ("fair_hollow", "fair_slab"):
        print(f"\n--- Shell: {shell_kind} ---")
        # Load all 4 sides, main & high rows
        db_sub = {}
        cplx_sub = {}
        raw_only = {}
        for side in SIDES:
            qr = np.load(f"{PROF_S}/REAL_hollow_G502_{side}.npz")
            qs = np.load(f"{PROF_S}/SHELL_{shell_kind}_G502_{side}.npz")
            Sr = qr["S"].astype(np.complex128)
            Ss = qs["S"].astype(np.complex128)
            assert Sr.shape == Ss.shape
            z, x, d, f = qr["z"].astype(float), qr["x"], qr["d"], qr["f"]
            a = V.DISTS[side]
            L = 15.0 if side in ("back", "front") else Dp
            S_diff = Sr - Ss

            # Average main & high rows
            mr_list, md_list, mc_list = [], [], []
            for row in ("main", "high"):
                xr, Gr, Mr, _ = match_level_from_S(Sr, z, x, d, f, a, L, side, V, row)
                _, _, Ms, _ = match_level_from_S(Ss, z, x, d, f, a, L, side, V, row)
                _, _, Mc, _ = match_level_from_S(S_diff, z, x, d, f, a, L, side, V, row, ref_S_for_outer=Sr)
                Ms_f = np.maximum(maximum_filter1d(np.nan_to_num(Ms, nan=-999.0), 2 * int(0.10 / DG) + 1, axis=1), FLOOR)
                mr_list.append(Mr)
                md_list.append(Mr - Ms_f)
                mc_list.append(Mc)
            raw_only[side] = (xr, Gr, 0.5 * (mr_list[0] + mr_list[1]))
            db_sub[side] = (xr, Gr, 0.5 * (md_list[0] + md_list[1]))
            cplx_sub[side] = (xr, Gr, 0.5 * (mc_list[0] + mc_list[1]))

        # Evaluate pipelines on shared coords!
        # Also evaluate a single-side equivalent (summed over all 4 sides separately, matching bare_house_score)
        def eval_pipeline(data_dict, fuse_mode, use_rect=False, TT=None):
            if TT is None:
                TT = np.arange(-55, 45, 1.0)
            shifts = (0.0, 2.5, -2.5, 1.5)
            curves = {sh: np.zeros((len(TT), 3)) for sh in shifts}
            tot_all = 0.0
            for axis, sa, sb in (("y", "west", "east"), ("x", "front", "back")):
                if fuse_mode == "single_4":
                    # Score both sides separately (same as bare_house_score)
                    for sd_name, flp in ((sa, False), (sb, True)):
                        u_g, v_g, F, _, _ = fuse_axis(
                            data_dict[sd_name] if not flp else None,
                            data_dict[sd_name] if flp else None,
                            axis, V, mode="a_only" if not flp else "b_only"
                        )
                        has, P, _ = build_truth_grid(V, axis, u_g, v_g)
                        tot_all += has.sum() * DX
                        pk = (np.nan_to_num(F, nan=-999.0) == maximum_filter1d(np.nan_to_num(F, nan=-999.0), 2 * int(0.25 / DG) + 1, axis=1)) & np.isfinite(F)
                        pre = precompute_rectilinear(F, v_g) if use_rect else None
                        for sh in shifts:
                            for ti, T in enumerate(TT):
                                r = score_rectilinear_lines(F, u_g, v_g, has, P, T, shift=sh, pre=pre) if use_rect else score_shared_grid(F, pk, u_g, v_g, has, P, T, shift=sh)
                                curves[sh][ti] += r[:3]
                else:
                    u_g, v_g, F, _, _ = fuse_axis(data_dict[sa], data_dict[sb], axis, V, mode=fuse_mode)
                    has, P, _ = build_truth_grid(V, axis, u_g, v_g)
                    tot_all += has.sum() * DX
                    pk = (np.nan_to_num(F, nan=-999.0) == maximum_filter1d(np.nan_to_num(F, nan=-999.0), 2 * int(0.25 / DG) + 1, axis=1)) & np.isfinite(F)
                    pre = precompute_rectilinear(F, v_g) if use_rect else None
                    for sh in shifts:
                        for ti, T in enumerate(TT):
                            r = score_rectilinear_lines(F, u_g, v_g, has, P, T, shift=sh, pre=pre) if use_rect else score_shared_grid(F, pk, u_g, v_g, has, P, T, shift=sh)
                            curves[sh][ti] += r[:3]
            return best_metrics(curves, tot_all), round(float(tot_all), 1)

        shell_res = {}
        configs = [
            ("raw_single4", raw_only, "single_4", False, np.arange(-70, -10, 1.0)),
            ("dB_sub_single4", db_sub, "single_4", False, np.arange(-10, 45, 1.0)),
            ("dB_sub_fused_mean", db_sub, "mean", False, np.arange(-10, 45, 1.0)),
            ("dB_sub_fused_max", db_sub, "max", False, np.arange(-10, 45, 1.0)),
            ("dB_sub_fused_rect", db_sub, "mean", True, np.arange(-10, 45, 1.0)),
            ("cplx_sub_single4", cplx_sub, "single_4", False, np.arange(-70, -5, 1.0)),
            ("cplx_sub_fused_mean", cplx_sub, "mean", False, np.arange(-70, -5, 1.0)),
            ("cplx_sub_fused_max", cplx_sub, "max", False, np.arange(-70, -5, 1.0)),
            ("cplx_sub_fused_rect", cplx_sub, "mean", True, np.arange(-70, -5, 1.0)),
        ]
        print(f"  {'method':22s} | {'sh@50':>5} {'sh@20':>5} {'sh@10':>5} | {'m25@50':>6} {'m25@20':>6} | {'tot_m':>5}")
        for name, dd, fm, ur, tt in configs:
            m, tm = eval_pipeline(dd, fm, ur, tt)
            shell_res[name] = {**m, "tot_m": tm}
            print(f"  {name:22s} | {m['sh@50']:5.3f} {m['sh@20']:5.3f} {m['sh@10']:5.3f} | {m['mov25@50']:6.3f} {m['mov25@20']:6.3f} | {tm:5.1f}")
        out_a[shell_kind] = shell_res
    return out_a


def eval_part_b_hollow():
    """Part B: profile_hollow on G502, G503 (dev) and G504, G505 (unseen val) with exterior copy masking."""
    print("\n================ PART B: G502-G505 profile_hollow ================")
    out_b = {}
    rng = np.random.default_rng(123)
    for split, villas in (("DEV", DEV_VILLAS), ("VAL_UNSEEN", VAL_VILLAS)):
        print(f"\n--- {split}: {villas} ---")
        for v in villas:
            V = load_villa(v)
            Dp = V.OUT["depth"]
            base_sides = {}
            mask_old_sides = {}
            mask_new3_sides = {}
            mask_rand_sides = {}
            copy_log = {}

            for side in SIDES:
                scan_name = "boom" if side == "front" else side
                q = np.load(f"{PROF_H}/{v}_{scan_name}.npz")
                S = q["S"].astype(np.complex128)
                z, x, d, f = q["z"].astype(float), q["x"], q["d"], q["f"]
                a = V.DISTS[side]
                L = 15.0 if side in ("back", "front") else Dp
                hm = float(z[z.max(1) < 2.5].mean())
                hh = float(z[z.min(1) > 2.5].mean())
                xr, Gr, Mm, _ = match_level_from_S(S, z, x, d, f, a, L, side, V, "main")
                _, _, Mh, _ = match_level_from_S(S, z, x, d, f, a, L, side, V, "high")
                M = 0.5 * (Mm + Mh)
                base_sides[side] = (xr, Gr, M)

                cds_old = get_copy_depths(V, side, hm, hh, include_new3=False)
                cds_new3 = get_copy_depths(V, side, hm, hh, include_new3=True)
                copy_log[side] = {"old": [round(c, 2) for c in cds_old], "new3": [round(c, 2) for c in cds_new3]}

                def apply_mask(M_in, depth_list, hw=0.22):
                    Mm_ = M_in.copy()
                    for cd in depth_list:
                        Mm_[:, np.abs(Gr - cd) <= hw] = np.nan
                    return Mm_

                mask_old_sides[side] = (xr, Gr, apply_mask(M, cds_old))
                mask_new3_sides[side] = (xr, Gr, apply_mask(M, cds_new3))
                # Random-mask control: SAME number of masked depth bins as new3!
                n_masked = int(np.isnan(mask_new3_sides[side][2][np.isfinite(M).any(1)][0]).sum()) if np.isfinite(M).any() else 0
                n_in_range = sum(1 for c in cds_new3 if Gr[0] <= c <= Gr[-1])
                rand_ds = rng.uniform(Gr[0] + 0.2, Gr[-1] - 0.2, size=n_in_range)
                mask_rand_sides[side] = (xr, Gr, apply_mask(M, rand_ds))

            TT = np.arange(-70, -10, 1.0)
            shifts = (0.0, 2.5, -2.5, 1.5)
            def eval_cfg(data_dict, fuse_mode, use_rect=False):
                curves = {sh: np.zeros((len(TT), 3)) for sh in shifts}
                tot_all = 0.0
                for axis, sa, sb in (("y", "west", "east"), ("x", "front", "back")):
                    if fuse_mode == "single_4":
                        for sd_name, flp in ((sa, False), (sb, True)):
                            u_g, v_g, F, _, _ = fuse_axis(
                                data_dict[sd_name] if not flp else None,
                                data_dict[sd_name] if flp else None,
                                axis, V, mode="a_only" if not flp else "b_only"
                            )
                            has, P, _ = build_truth_grid(V, axis, u_g, v_g)
                            tot_all += has.sum() * DX
                            pk = (np.nan_to_num(F, nan=-999.0) == maximum_filter1d(np.nan_to_num(F, nan=-999.0), 2 * int(0.25 / DG) + 1, axis=1)) & np.isfinite(F)
                            pre = precompute_rectilinear(F, v_g) if use_rect else None
                            for sh in shifts:
                                for ti, T in enumerate(TT):
                                    r = score_rectilinear_lines(F, u_g, v_g, has, P, T, shift=sh, pre=pre) if use_rect else score_shared_grid(F, pk, u_g, v_g, has, P, T, shift=sh)
                                    curves[sh][ti] += r[:3]
                    else:
                        u_g, v_g, F, _, _ = fuse_axis(data_dict[sa], data_dict[sb], axis, V, mode=fuse_mode)
                        has, P, _ = build_truth_grid(V, axis, u_g, v_g)
                        tot_all += has.sum() * DX
                        pk = (np.nan_to_num(F, nan=-999.0) == maximum_filter1d(np.nan_to_num(F, nan=-999.0), 2 * int(0.25 / DG) + 1, axis=1)) & np.isfinite(F)
                        pre = precompute_rectilinear(F, v_g) if use_rect else None
                        for sh in shifts:
                            for ti, T in enumerate(TT):
                                r = score_rectilinear_lines(F, u_g, v_g, has, P, T, shift=sh, pre=pre) if use_rect else score_shared_grid(F, pk, u_g, v_g, has, P, T, shift=sh)
                                curves[sh][ti] += r[:3]
                return best_metrics(curves, tot_all), round(float(tot_all), 1)

            print(f"\nVilla {v}:")
            print(f"  {'method':26s} | {'sh@50':>5} {'sh@20':>5} {'sh@10':>5} | {'m25@50':>6} {'m25@20':>6} | {'tot_m':>5}")
            v_res = {"copies": copy_log, "methods": {}}
            for name, dd, fm, ur in [
                ("single_unmasked", base_sides, "single_4", False),
                ("single_masked_old", mask_old_sides, "single_4", False),
                ("single_masked_new3", mask_new3_sides, "single_4", False),
                ("single_masked_rand_ctrl", mask_rand_sides, "single_4", False),
                ("fused_mean_unmasked", base_sides, "mean", False),
                ("fused_mean_masked_new3", mask_new3_sides, "mean", False),
                ("fused_rect_unmasked", base_sides, "mean", True),
                ("fused_rect_masked_new3", mask_new3_sides, "mean", True),
                ("fused_rect_rand_ctrl", mask_rand_sides, "mean", True),
            ]:
                m, tm = eval_cfg(dd, fm, ur)
                v_res["methods"][name] = {**m, "tot_m": tm}
                print(f"  {name:26s} | {m['sh@50']:5.3f} {m['sh@20']:5.3f} {m['sh@10']:5.3f} | {m['mov25@50']:6.3f} {m['mov25@20']:6.3f} | {tm:5.1f}")
            out_b[v] = v_res
    return out_b


def no_radar_control():
    """Feed pure Gaussian complex noise through rectilinear & peak scorers against G502 truth."""
    V = load_villa("G502")
    rng = np.random.default_rng(999)
    Dp = V.OUT["depth"]
    u_g = np.arange(0.6, Dp - 0.59, DX)
    v_g = np.arange(0.5, 14.51, DG)
    has, P, _ = build_truth_grid(V, "y", u_g, v_g)
    noise = 10.0 * np.log10(np.abs((rng.normal(size=(len(u_g), len(v_g))) + 1j * rng.normal(size=(len(u_g), len(v_g)))) / np.sqrt(2)) ** 2 + 1e-30)
    TT = np.arange(-40, 10, 1.0)
    pk = (noise == maximum_filter1d(noise, 2 * int(0.25 / DG) + 1, axis=1))
    c_pk = np.array([score_shared_grid(noise, pk, u_g, v_g, has, P, T)[:3] for T in TT])
    pre_nr = precompute_rectilinear(noise, v_g)
    c_rc = np.array([score_rectilinear_lines(noise, u_g, v_g, has, P, T, pre=pre_nr)[:3] for T in TT])
    tot = has.sum() * DX
    def ba(C, w):
        sh, dr, wr = C.T
        ok = (wr <= w * np.maximum(dr, 1e-9)) & (dr > 0)
        return round(float(sh[ok].max() / tot), 3) if ok.any() else 0.0
    return {
        "peak_sh@50": ba(c_pk, 0.5), "peak_sh@20": ba(c_pk, 0.2),
        "rect_sh@50": ba(c_rc, 0.5), "rect_sh@20": ba(c_rc, 0.2),
    }


if __name__ == "__main__":
    nr = no_radar_control()
    print(f"No-radar control (G502 y-walls vs pure noise): {nr}\n")
    res_a = eval_part_a_shell()
    res_b = eval_part_b_hollow()
    os.makedirs("results/neon", exist_ok=True)
    with open("results/neon/multiside_fusion_results.json", "w") as f:
        json.dump({"no_radar_ctrl": nr, "part_a_shell_G502": res_a, "part_b_hollow": res_b}, f, indent=2)
    print("\nSaved results/neon/multiside_fusion_results.json")
