"""Quick diagnostic for Task 2.3 Part B: AUC, least_wrong_share, and masked-copy false-peak drop
for old copies vs new3 copies (ground, garden-by-ground, folded across-street) vs random-depth mask control.
Also checks G502 profile_shell fair_hollow with 7 wall shifts to double-check mov controls on 0.392@0.20!
"""
import os, sys, json
os.environ["HARD"] = "1"
sys.path[:0] = ["sim", "sim/lab"]
import numpy as np
from scipy.ndimage import maximum_filter1d
import neon_multiside_fusion as N

def auc_s(sc, y):
    p = sc[y == 1]; n = np.sort(sc[y == 0])
    if not len(p) or not len(n): return np.nan
    return float((0.5 * (np.searchsorted(n, p) + np.searchsorted(n, p, "right")) / len(n)).mean())

def diag_hollow():
    print("=== Task 2.3 Part B Diagnostic: AUC, least wrong share (>=2m drawn), copy-bin false peak share ===")
    rng = np.random.default_rng(123)
    out = {}
    for v in ["G502", "G503", "G504", "G505"]:
        V = N.load_villa(v); Dp = V.OUT["depth"]
        res_v = {}
        false_drop = {"old": [], "new3": [], "rand": []}
        base_s, old_s, new3_s, rand_s = {}, {}, {}, {}
        for side in N.SIDES:
            sn = "boom" if side == "front" else side
            q = np.load(f"{N.PROF_H}/{v}_{sn}.npz")
            S, z, x, d, f = q["S"].astype(np.complex128), q["z"].astype(float), q["x"], q["d"], q["f"]
            a = V.DISTS[side]; L = 15.0 if side in ("back", "front") else Dp
            hm = float(z[z.max(1) < 2.5].mean()); hh = float(z[z.min(1) > 2.5].mean())
            xr, Gr, Mm, _ = N.match_level_from_S(S, z, x, d, f, a, L, side, V, "main")
            _, _, Mh, _ = N.match_level_from_S(S, z, x, d, f, a, L, side, V, "high")
            M = 0.5 * (Mm + Mh)
            base_s[side] = (xr, Gr, M)
            c_old = N.get_copy_depths(V, side, hm, hh, include_new3=False)
            c_new3 = N.get_copy_depths(V, side, hm, hh, include_new3=True)
            def mk(ds):
                m = M.copy()
                for c in ds: m[:, np.abs(Gr - c) <= 0.22] = np.nan
                return m
            old_s[side] = (xr, Gr, mk(c_old))
            new3_s[side] = (xr, Gr, mk(c_new3))
            n_in = sum(1 for c in c_new3 if Gr[0] <= c <= Gr[-1])
            rand_s[side] = (xr, Gr, mk(rng.uniform(Gr[0] + 0.2, Gr[-1] - 0.2, size=n_in)))
            # Measure fraction of TOP-10% loudest false peaks eliminated by each mask
            ax = "x" if side in ("back", "front") else "y"
            has_s, P_s, _ = N.build_truth_grid(V, ax, xr, Gr)
            pk0 = (np.nan_to_num(M, nan=-999.0) == maximum_filter1d(np.nan_to_num(M, nan=-999.0), 2 * int(0.25 / N.DG) + 1, axis=1)) & np.isfinite(M)
            # Only look at peaks > -45 dB rel outer wall (loud false peaks!)
            loud_fp = pk0 & (np.nan_to_num(M, nan=-999.0) > -45.0)
            # Drop true wall pixels (within 0.35 m of any inner wall)
            dO = 0.2 * (np.sqrt(V.HB_EPS * V.EPSF["out"]) - 1)
            FW = [w for w in V.WALLS if w["z"][0] < 0.1 and w.get("grp") == "in" and w["axis"] == ax]
            place = dict(west=lambda q: q, east=lambda q: 15.0 - q, back=lambda q: Dp - q, front=lambda q: q)
            for w in FW:
                xw = (xr > w["a"]) & (xr < w["b"])
                dw = place[side](w["at"]) + dO
                loud_fp[np.ix_(xw, np.abs(Gr - dw) < 0.35)] = False
            n_fp = loud_fp.sum()
            if n_fp > 0:
                false_drop["old"].append(np.isnan(old_s[side][2][loud_fp]).sum() / n_fp)
                false_drop["new3"].append(np.isnan(new3_s[side][2][loud_fp]).sum() / n_fp)
                false_drop["rand"].append(np.isnan(rand_s[side][2][loud_fp]).sum() / n_fp)

        print(f"\nVilla {v} — loud (> -45 dB) false peaks removed by mask: old={np.mean(false_drop['old']):.3f}, new3={np.mean(false_drop['new3']):.3f}, rand_ctrl={np.mean(false_drop['rand']):.3f}")
        TT = np.arange(-70, -10, 0.5)
        for nm, dd, fm, ur in [
            ("single_unmasked", base_s, "single_4", False),
            ("single_old", old_s, "single_4", False),
            ("single_new3", new3_s, "single_4", False),
            ("single_rand", rand_s, "single_4", False),
            ("fused_unmasked", base_s, "mean", False),
            ("fused_new3", new3_s, "mean", False),
            ("rect_unmasked", base_s, "mean", True),
            ("rect_new3", new3_s, "mean", True),
        ]:
            sc, y, ym = [], [], []
            curves = np.zeros((len(TT), 3))
            tot = 0.0
            for ax, sa, sb in (("y", "west", "east"), ("x", "front", "back")):
                pairs = [(sa, False), (sb, True)] if fm == "single_4" else [(sa, sb)]
                for pr in pairs:
                    if fm == "single_4":
                        sdn, flp = pr
                        ug, vg, F, _, _ = N.fuse_axis(dd[sdn] if not flp else None, dd[sdn] if flp else None, ax, V, mode="a_only" if not flp else "b_only")
                    else:
                        ug, vg, F, _, _ = N.fuse_axis(dd[pr[0]], dd[pr[1]], ax, V, mode=fm)
                    has, P, _ = N.build_truth_grid(V, ax, ug, vg); tot += has.sum() * N.DX
                    pk = (np.nan_to_num(F, nan=-999.0) == maximum_filter1d(np.nan_to_num(F, nan=-999.0), 2 * int(0.25 / N.DG) + 1, axis=1)) & np.isfinite(F)
                    ii, jj = np.nonzero(pk)
                    if len(ii) and len(has):
                        for a_i, b_j in zip(ii, jj):
                            d0 = np.where(has[:, a_i], np.abs(P - vg[b_j]), 9.0).min()
                            d2 = np.where(has[:, a_i], np.abs(P + 2.5 - vg[b_j]), 9.0).min()
                            if d0 <= 0.25: sc.append(F[a_i, b_j]); y.append(1)
                            elif d0 > 0.40: sc.append(F[a_i, b_j]); y.append(0)
                            if d2 <= 0.25: ym.append((F[a_i, b_j], 1))
                            elif d2 > 0.40: ym.append((F[a_i, b_j], 0))
                    pre = N.precompute_rectilinear(F, vg) if ur else None
                    for ti, T in enumerate(TT):
                        r = N.score_rectilinear_lines(F, ug, vg, has, P, T, pre=pre) if ur else N.score_shared_grid(F, pk, ug, vg, has, P, T)
                        curves[ti] += r[:3]
            sh, dr, wr = curves.T
            ok2 = dr >= 2.0
            min_w = float((wr[ok2] / dr[ok2]).min()) if ok2.any() else np.nan
            auc_t = auc_s(np.array(sc), np.array(y))
            am = np.array(ym) if ym else np.zeros((0, 2))
            auc_m = auc_s(am[:, 0], am[:, 1]) if len(am) else np.nan
            res_v[nm] = {"auc": round(auc_t, 3), "mov25": round(auc_m, 3), "min_wrong_2m": round(min_w, 3)}
            print(f"  {nm:16s}: AUC={auc_t:.3f}  mov25={auc_m:.3f}  gap={auc_t-auc_m:+.3f}  least_wrong(>=2m)={min_w:.3f}")
        out[v] = {"false_drop_loud": {k: round(float(np.mean(val)), 3) for k, val in false_drop.items()}, "methods": res_v}
    return out

def check_shell_7shifts():
    """Verify G502 fair_hollow dB_sub_fused_rect 0.392@0.20 against 7 wall shifts (1.5, 2.0, 2.5, 3.0, -1.5, -2.0, -2.5 m)
    AND report exact metres drawn / wall breakdown!"""
    print("\n=== G502 fair_hollow dB_sub_fused_mean vs dB_sub_fused_rect (7 wall shifts) ===")
    V = N.load_villa("G502"); Dp = V.OUT["depth"]
    db_sub = {}
    for side in N.SIDES:
        qr = np.load(f"{N.PROF_S}/REAL_hollow_G502_{side}.npz")
        qs = np.load(f"{N.PROF_S}/SHELL_fair_hollow_G502_{side}.npz")
        Sr, Ss = qr["S"].astype(np.complex128), qs["S"].astype(np.complex128)
        z, x, d, f = qr["z"].astype(float), qr["x"], qr["d"], qr["f"]
        a = V.DISTS[side]; L = 15.0 if side in ("back", "front") else Dp
        md = []
        for row in ("main", "high"):
            xr, Gr, Mr, _ = N.match_level_from_S(Sr, z, x, d, f, a, L, side, V, row)
            _, _, Ms, _ = N.match_level_from_S(Ss, z, x, d, f, a, L, side, V, row)
            Ms_f = np.maximum(maximum_filter1d(np.nan_to_num(Ms, nan=-999.0), 2 * int(0.10 / N.DG) + 1, axis=1), N.FLOOR)
            md.append(Mr - Ms_f)
        db_sub[side] = (xr, Gr, 0.5 * (md[0] + md[1]))
    shifts = (0.0, 1.5, 2.0, 2.5, 3.0, -1.5, -2.0, -2.5)
    TT = np.arange(-10, 45, 0.5)
    out = {}
    for nm, ur in (("dB_sub_fused_mean", False), ("dB_sub_fused_rect", True)):
        curves = {sh: np.zeros((len(TT), 3)) for sh in shifts}; tot = 0.0
        for ax, sa, sb in (("y", "west", "east"), ("x", "front", "back")):
            ug, vg, F, _, _ = N.fuse_axis(db_sub[sa], db_sub[sb], ax, V, mode="mean")
            has, P, _ = N.build_truth_grid(V, ax, ug, vg); tot += has.sum() * N.DX
            pk = (np.nan_to_num(F, nan=-999.0) == maximum_filter1d(np.nan_to_num(F, nan=-999.0), 2 * int(0.25 / N.DG) + 1, axis=1)) & np.isfinite(F)
            pre = N.precompute_rectilinear(F, vg) if ur else None
            for sh in shifts:
                for ti, T in enumerate(TT):
                    r = N.score_rectilinear_lines(F, ug, vg, has, P, T, shift=sh, pre=pre) if ur else N.score_shared_grid(F, pk, ug, vg, has, P, T, shift=sh)
                    curves[sh][ti] += r[:3]
        def ba(C, w):
            sh, dr, wr = C.T; ok = (wr <= w * np.maximum(dr, 1e-9)) & (dr > 0)
            if not ok.any(): return 0.0, 0.0, 0.0, np.nan
            idx = np.flatnonzero(ok)[np.argmax(sh[ok])]
            return float(sh[idx] / tot), float(sh[idx]), float(dr[idx]), float(TT[idx])
        r20 = ba(curves[0.0], 0.20)
        r50 = ba(curves[0.0], 0.50)
        r10 = ba(curves[0.0], 0.10)
        m20s = [ba(curves[s], 0.20)[0] for s in shifts if s != 0.0]
        m50s = [ba(curves[s], 0.50)[0] for s in shifts if s != 0.0]
        print(f"  {nm:18s}: sh@50={r50[0]:.3f} ({r50[1]:.1f}/{r50[2]:.1f}m @ T={r50[3]:.1f}dB) | sh@20={r20[0]:.3f} ({r20[1]:.1f}/{r20[2]:.1f}m @ T={r20[3]:.1f}dB) | sh@10={r10[0]:.3f} ({r10[1]:.1f}/{r10[2]:.1f}m @ T={r10[3]:.1f}dB)")
        print(f"    7-shift control @0.20: mean={np.mean(m20s):.3f}, max={np.max(m20s):.3f}, all={[round(x,3) for x in m20s]}")
        print(f"    7-shift control @0.50: mean={np.mean(m50s):.3f}, max={np.max(m50s):.3f}, all={[round(x,3) for x in m50s]}")
        out[nm] = {"sh50": round(r50[0], 3), "sh20": round(r20[0], 3), "sh10": round(r10[0], 3), "ctrl20_mean": round(float(np.mean(m20s)), 3), "ctrl20_max": round(float(np.max(m20s)), 3), "ctrl50_mean": round(float(np.mean(m50s)), 3)}
    return out

if __name__ == "__main__":
    s7 = check_shell_7shifts()
    dh = diag_hollow()
    with open("results/neon/partb_diag_results.json", "w") as f:
        json.dump({"shell_7shifts": s7, "hollow_diag": dh}, f, indent=2)
    print("\nSaved results/neon/partb_diag_results.json")
