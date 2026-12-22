"""Neon 4-Row Depth-Invariance + Exterior-Copy Masking + 2D House-Frame Fusion
on EXISTING raw hollow-block profiles (G502-G505, ZERO shell subtraction, ZERO ML training).

Physics:
1. True inner walls stay at the EXACT same depth across all 4 height rows:
   foot (0.35/0.65m), low (1.5/1.8m), main (2.0/2.3m), high (2.9/3.2m).
2. Ground bounces move with antenna height h:
   d_gnd(h) = sqrt(a^2 + h^2) - a, d_gg(h) = sqrt((a+g)^2 + h^2) - a.
   Taking multi-height consistency (e.g. 2nd-lowest / median of 4 rows) kills ground bounces!
3. Height-independent exterior mirror copies occur at calculable depths from a, g, n:
   g, 2g-a, 2g, n-a, n, 2n-a, 2n-g-2a (and folded across-street echoes mod 18.737 m).
   Masking those depths on the affected side marks that side BLIND at that depth, letting the
   opposite side (which has DIFFERENT g and n!) view that interior coordinate cleanly!
4. Opposite-side house-coordinate fusion: project west+east and front+back into shared (x_h, y_h),
   plus line-length continuity along the wall axis (>= 1.0 m).

Pre-registered prediction:
  Beats lines4_echo (0.138 shown / 0.479 wrong) on G502-G505 raw hollow scans.
Kill criterion:
  If unseen G504-G505 stays < 0.25 shown at <= 0.20 wrong, standoff a=1.6..3.3 m software filtering
  is dead and hardware/geometry change (flush-wall a=0.05 m, FB=40 dB) is proven mandatory.
"""
import os, sys, importlib
os.environ["HARD"] = "1"
os.environ.setdefault("SIDE", "west")
sys.path[:0] = ["sim", "sim/lab"]

import numpy as np
from scipy.ndimage import maximum_filter1d

P_DIR = "results/oneside/around/profile_hollow/"
DG = 0.03
SIDES = ("west", "east", "back", "front")

def load_villa_4rows(vname):
    os.environ["VILLA"] = vname
    import villa as V
    importlib.reload(V)
    from garden_sub import tones, outer
    from up_subtract_test import match

    Dp = V.OUT["depth"]
    dO = 0.2 * (np.sqrt(V.HB_EPS * V.EPSF["out"]) - 1)
    dI = 0.1 * (np.sqrt(V.HB_EPS * V.EPSF["in"]) - 1)
    place = dict(west=lambda q: q, east=lambda q: 15. - q, back=lambda q: Dp - q, front=lambda q: q)
    near = lambda x, U, m: np.any([(x > u[0] - m) & (x < u[1] + m) for u in U] + [np.zeros(len(x), bool)], 0)

    UN = {s: [] for s in SIDES}
    for u in V.FURNITURE:
        if u["cls"] == "unit":
            b = u["box"]
            k = "front" if b[2] < 0 else "back" if b[3] > Dp else "west" if b[0] < 0 else "east"
            UN[k].append((b[0], b[1]) if k in ("front", "back") else (b[2], b[3]))

    def get_row(side, row):
        fname = dict(
            foot=f"{vname}_{side}foot.npz",
            low=f"{vname}_{side}low.npz",
            main=f"{vname}_{'boom' if side=='front' else side}.npz",
            high=f"{vname}_{'boom' if side=='front' else side}.npz",
        )[row]
        q = np.load(P_DIR + fname)
        z, x, d, f, a = q["z"].astype(float), q["x"], q["d"], q["f"] * 1e9, float(q["dist"])
        L = 15. if side in ("back", "front") else Dp
        if row == "main":
            lo = z.max(1) < 2.5
        elif row == "high":
            lo = z.min(1) > 2.5
        else:
            lo = np.ones(len(z), bool)
        S = q["S"][lo].astype(complex); z = z[lo]; F = tones(f)
        o = next(w for w in V.WALLS if w["name"] == dict(front="facade").get(side, side))
        wi = [u for u in o["windows"] if u[2] - .2 < z.max() and u[3] + .2 > z.min()]
        ins = (x > .6) & (x < L - .6)
        plain = ins & ~near(x, wi, .5) & ~near(x, o["doors"], .5)
        tell = ins & ~near(x, o["doors"], .3)
        if row == "foot":
            tell &= ~near(x, UN[side], .3) & (x > 1.2) & (x < L - 1.2)
        T0 = outer(S, d, F)[:, plain]
        T0 = (np.median(T0.real, 1) + 1j * np.median(T0.imag, 1))[:, None] * np.hanning(len(F) + 2)[1:-1][:, None]
        T0 = np.broadcast_to(T0, (len(S), len(x), *F.shape))
        G = np.arange(.45, min(d[-1] - .5, (Dp if side in ("back", "front") else 15.) - .6), DG)
        M = np.concatenate([match(S[:, :, k_], x, d[k_], F, T0, G[i:i + 25])
                            for i in range(0, len(G), 25)
                            for k_ in [np.abs(d - G[i:i + 25].mean()) < .9]], 1) + 20 * np.log10((a + G) / a)[None]
        M[~tell] = np.nan
        # Smooth along wall axis by 1.1 m median (11 bins)
        M = np.stack([np.nanmedian(M[max(0, i - 5):i + 6], 0) if tell[max(0, i - 5):i + 6].any()
                      else np.full(len(G), np.nan) for i in range(len(x))])
        M[~tell] = np.nan
        h_mean = float(z.mean())
        return x, G, M, a, h_mean

    def copy_depths(side, a, h_mean):
        g = V.GAPS[side]
        nb = (V.OUT["neighbours"].get(side) or {}).get("d")
        gh = V.HARD_INFO["garden_wall_m"]
        # Height-independent & height-dependent calculable exterior copies
        c = [g, 2*g - a, 2*g, np.sqrt(a**2 + h_mean**2) - a, np.sqrt((a+g)**2 + h_mean**2) - a]
        if nb:
            c += [nb - a, nb, 2*nb - a, 2*nb - g - 2*a]
        # Slab/ceiling & ground height bounce
        c += [np.sqrt(a**2 + (3.5 - h_mean)**2) - a]
        return [val for val in c if val > 0.3]

    # Build per-side fused score across 4 rows (foot, low, main, high)
    side_maps = {}
    for s in SIDES:
        rows = {r: get_row(s, r) for r in ("foot", "low", "main", "high")}
        x0, G0 = rows["main"][0], rows["main"][1]
        a_s = rows["main"][3]
        # Align lengths
        nx = min(len(rows[r][0]) for r in rows)
        ng = min(len(rows[r][1]) for r in rows)
        x = x0[:nx]; G = G0[:ng]
        # Stack (4, nx, ng) with +-0.09m tolerance per row, masking height-specific copies per row!
        stack = np.full((4, nx, ng), np.nan)
        stack_unmasked = np.full((4, nx, ng), np.nan)
        for ri, r in enumerate(("foot", "low", "main", "high")):
            M = rows[r][2][:nx, :ng].copy()
            # Local max +-0.06m (2 bins) for slight depth jitter across heights
            Mm = maximum_filter1d(np.nan_to_num(M, nan=-999.), 5, axis=1)
            Mm = np.where(Mm < -900, np.nan, Mm)
            stack_unmasked[ri] = Mm
            # Mask calculable exterior copies for THIS height row (+-0.25m)
            cds = copy_depths(s, a_s, rows[r][4])
            mask = np.zeros(ng, bool)
            for cd in cds:
                mask |= (np.abs(G - cd) < 0.28)
            Mm_m = Mm.copy()
            Mm_m[:, mask] = np.nan
            stack[ri] = Mm_m

        # A real wall is present in ALL height rows (except doors in foot/low!).
        # So use 2nd-strongest across (low, main, high) OR median of valid unmasked rows!
        # Even better: check min(low, main, high) [requires wall at all 3 heights 1.5..3.2m, kills ground!]
        # AND check unmasked vs copy-masked!
        lmh_unm = np.nanmin(stack_unmasked[1:4], axis=0)   # min of low, main, high (unmasked)
        lmh_msk = np.nanmin(stack[1:4], axis=0)            # min of low, main, high (masked)
        med4_msk = np.nanmedian(stack, axis=0)             # median of all 4 rows (masked)
        # Keep only cells where at least 2 unmasked rows are valid
        n_val = np.sum(np.isfinite(stack), axis=0)
        med4_msk[n_val < 2] = np.nan
        lmh_msk[np.sum(np.isfinite(stack[1:4]), axis=0) < 2] = np.nan
        side_maps[s] = dict(x=x, G=G, lmh_unm=lmh_unm, lmh_msk=lmh_msk, med4_msk=med4_msk)

    return V, Dp, dO, dI, place, near, side_maps

def peaks1d(M):
    A = np.nan_to_num(M, nan=-999.)
    h = int(0.25 / DG)
    return (A == maximum_filter1d(A, 2 * h + 1, axis=1)) & (A > -900)

def score_house(V, Dp, dO, near, side_maps, key="lmh_msk", mode="2side_max", min_run_m=1.0, shift=0.0):
    # Project into shared house (u, v) for Y-walls (west+east) and X-walls (front+back)
    tot_true = 0.0; tot_hit = 0.0; tot_drawn = 0.0; tot_wrong = 0.0
    res_curves = []
    TT = np.arange(-55, -10, 1.0)
    curves = np.zeros((len(TT), 3))

    for s1, s2, axis, La, Lc in [("west", "east", "y", Dp, 15.0), ("front", "back", "x", 15.0, Dp)]:
        x1, G1, M1 = side_maps[s1]["x"], side_maps[s1]["G"], side_maps[s1][key]
        x2, G2, M2 = side_maps[s2]["x"], side_maps[s2]["G"], side_maps[s2][key]
        us = np.arange(0.5, La - 0.5, 0.1)
        vs = np.arange(0.6, Lc - 0.6, DG)
        A1 = np.full((len(us), len(vs)), np.nan)
        A2 = np.full((len(us), len(vs)), np.nan)
        for iu, u in enumerate(us):
            i1, i2 = np.argmin(np.abs(x1 - u)), np.argmin(np.abs(x2 - u))
            if abs(x1[i1] - u) < 0.11:
                A1[iu] = np.interp(vs + dO, G1, M1[i1], left=np.nan, right=np.nan)
            if abs(x2[i2] - u) < 0.11:
                A2[iu] = np.interp((Lc - vs) + dO, G2, M2[i2], left=np.nan, right=np.nan)

        # Fuse opposite sides:
        # 2side_max: best unmasked side (if one side is masked NaN by its garden/neighbour copy, use the other!)
        # 2side_mean: average of available unmasked sides (or single if other is masked)
        # 2side_min: require BOTH sides (strict coincidence, falls back to NaN if either missing)
        if mode == "2side_max":
            F = np.fmax(A1, A2)
        elif mode == "2side_mean":
            cnt = np.isfinite(A1).astype(float) + np.isfinite(A2).astype(float)
            F = np.where(cnt > 0, (np.nan_to_num(A1) + np.nan_to_num(A2)) / np.maximum(cnt, 1), np.nan)
        elif mode == "2side_min":
            # Allow +-0.12m offset between opposite sides (inner wall thickness + delay)
            A1m = maximum_filter1d(np.nan_to_num(A1, nan=-999.), 9, axis=1)
            A2m = maximum_filter1d(np.nan_to_num(A2, nan=-999.), 9, axis=1)
            F = np.minimum(A1m, A2m)
            F = np.where(F < -900, np.nan, F)

        pk = peaks1d(F)
        TW = [w for w in V.WALLS if w["z"][0] < .1 and w.get("grp") == "in" and w["axis"] == axis]
        has = np.array([(us > w["a"]) & (us < w["b"]) & ~near(us, w["doors"], 0) for w in TW])
        at = np.array([[w["at"]] * len(us) for w in TW])
        tot_true += has.sum() * 0.1

        # Also enforce minimum contiguous wall length min_run_m along u (at each depth bin +-2)
        min_pts = int(round(min_run_m / 0.1))
        for ti, T in enumerate(TT):
            on = pk & (np.nan_to_num(F, nan=-999.) > T)
            if min_pts > 1:
                # Keep pixels supported by >= min_pts detections within +-2 depth bins in a contiguous u-run
                band = maximum_filter1d(on.astype(np.uint8), 5, axis=1)
                # Count run length along axis 0
                keep = np.zeros_like(on)
                for j in range(on.shape[1]):
                    col = band[:, j]
                    if col.sum() < min_pts: continue
                    # Contiguous runs allowing 1-bin (0.1m) gap
                    idx = np.flatnonzero(col)
                    splits = np.where(np.diff(idx) > 2)[0] + 1
                    for grp in np.split(idx, splits):
                        if len(grp) >= min_pts:
                            keep[grp, j] = True
                on = on & keep
            i, j = np.nonzero(on)
            D = vs[j]
            if len(i):
                tr = np.array([has[:, a] for a in i]).reshape(-1, len(has))
                dist = np.where(tr, np.abs((at[:, i].T + shift) - D[:, None]), 9.).min(1)
                hit = np.array([[(np.abs(D[i == k] - (at[n, k] + shift)) <= .20).any()
                                 if has[n, k] and (i == k).any() else False
                                 for k in range(has.shape[1])] for n in range(len(has))])
                curves[ti] += (hit.sum() * 0.1, len(i) * 0.1, (dist > 0.30).sum() * 0.1)

    return tot_true, TT, curves

if __name__ == "__main__":
    villas = ("G502", "G503", "G504", "G505")
    loaded = {v: load_villa_4rows(v) for v in villas}
    for key, mode in [("lmh_unm", "2side_max"), ("lmh_msk", "2side_max"), ("lmh_msk", "2side_mean"), ("lmh_msk", "2side_min"), ("med4_msk", "2side_min")]:
        print(f"\n=== {key} | {mode} (min_run=1.0m, RAW hollow scans, NO shell) ===", flush=True)
        tot_all = 0.0; C_all = None; C_mv = None
        for v in villas:
            V, Dp, dO, dI, place, near, sm = loaded[v]
            tot, TT, C = score_house(V, Dp, dO, near, sm, key=key, mode=mode, min_run_m=1.0, shift=0.0)
            _, _, Cmv = score_house(V, Dp, dO, near, sm, key=key, mode=mode, min_run_m=1.0, shift=2.5)
            tot_all += tot
            C_all = C if C_all is None else C_all + C
            C_mv = Cmv if C_mv is None else C_mv + Cmv
            sh, dr, wr = C.T
            def b(w):
                ok = (wr <= w * np.maximum(dr, 1e-9)) & (dr >= 1.0)
                return sh[ok].max() / tot if ok.any() else 0.0
            print(f"  {v} ({tot:4.1f}m): shown@50%={b(0.5):.3f} @20%={b(0.2):.3f} @10%={b(0.1):.3f} @1%={b(0.01):.3f}", flush=True)
        sh, dr, wr = C_all.T
        sh_m, dr_m, wr_m = C_mv.T
        def ball(arr, w):
            s, d, r = arr.T
            ok = (r <= w * np.maximum(d, 1e-9)) & (d >= 4.0)
            return s[ok].max() / tot_all if ok.any() else 0.0
        print(f"  ALL 4 ({tot_all:.1f}m): shown@50%={ball(C_all,0.5):.3f} @20%={ball(C_all,0.2):.3f} @10%={ball(C_all,0.1):.3f} @1%={ball(C_all,0.01):.3f} | CTRL(mv 2.5m)@20%={ball(C_mv,0.2):.3f}", flush=True)
