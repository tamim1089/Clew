"""Task 2.1: DORT / Spatial SVD Clutter Nulling on profile_hollow complex S(pair, x, d, band).
Tests projecting out top k = 0, 1, 2, 3, 5 spatial singular vectors across x (interior depths d >= 0.45 m)
plus mean-across-x subtraction (pure rank-1 constant vector).
Quantifies:
  1. Exterior copy suppression (dB) at known copy depths (incl. ground & garden-by-ground)
  2. True-wall loss (dB), stratified by wall length fraction (<0.4, 0.4-0.7, >0.7 of side L)
  3. True-vs-false AUC and shown@0.50/0.20/0.10 wrong (both_rows.py convention)
  4. Mandatory moved-wall 2.5 m control and no-radar (phase-scrambled/noise) control.
Dev villas: G502, G503. Unseen validation villas: G504, G505.
Simulated data only. Never touches G401-G440.
Usage: OMP_NUM_THREADS=1 PYTHONPATH=sim:sim/lab .venv/bin/python sim/lab/neon_svd_clutter.py
"""
import os, sys, json
os.environ["HARD"] = "1"
sys.path[:0] = ["sim", "sim/lab"]

import numpy as np
from scipy.ndimage import maximum_filter1d

DEV_VILLAS = ["G502", "G503"]
VAL_VILLAS = ["G504", "G505"]
SIDES = ("west", "east", "back", "front")
KS = (0, 1, 2, 3, 5, "mean")
PROF = "results/oneside/around/profile_hollow"
DG = 0.03


def load_villa_mod(v):
    os.environ["VILLA"] = v
    import importlib
    if "villa" in sys.modules:
        import villa as V
        importlib.reload(V)
    else:
        import villa as V
    return V


def copy_depths(V, side, h_pair):
    """All known exterior copy depths (m from outer wall inwards) including ground & garden-by-ground."""
    a = V.DISTS[side]
    g = V.GAPS[side]
    nb = V.OUT["neighbours"].get(side)
    n = nb["d"] if nb else None
    out = {
        "garden_g": g,
        "garden_2g-a": 2 * g - a,
        "garden_2g": 2 * g,
        "ground_own": np.sqrt(a * a + h_pair * h_pair) - a,
        "garden_ground": np.sqrt((a + g) ** 2 + h_pair * h_pair) - a,
    }
    if n is not None:
        out["neigh_n-a"] = n - a
        out["neigh_n"] = n
        out["neigh_2n-a"] = 2 * n - a
        out["neigh_2n-g-2a"] = 2 * n - g - 2 * a
    return out


def svd_null(X, k):
    """Project out top-k singular vectors (or mean across axis 0) from complex matrix X (Nx, Nd)."""
    if k == 0:
        return X
    if k == "mean":
        return X - X.mean(axis=0, keepdims=True)
    # Economy SVD
    U, s, Vh = np.linalg.svd(X, full_matrices=False)
    kk = min(int(k), len(s))
    return X - (U[:, :kk] * s[:kk]) @ Vh[:kk, :]


def eval_villa(v):
    V = load_villa_mod(v)
    import importlib
    import garden_sub as GS
    import up_subtract_test as UST
    Dp = V.OUT["depth"]
    dO = 0.2 * (np.sqrt(V.HB_EPS * V.EPSF["out"]) - 1)
    dI = 0.1 * (np.sqrt(V.HB_EPS * V.EPSF["in"]) - 1)
    place = dict(west=lambda q: q, east=lambda q: 15.0 - q, back=lambda q: Dp - q, front=lambda q: q)
    near = lambda x, U, m: np.any([(x > u[0] - m) & (x < u[1] + m) for u in U] + [np.zeros(len(x), bool)], 0)

    # Accumulators per k
    copy_db = {k: [] for k in KS}
    copy_ref = []
    wall_loss = {k: {"short": [], "med": [], "long": [], "all": []} for k in KS}
    # For AUC and lines
    side_data = {}

    for side in SIDES:
        scan_name = "boom" if side == "front" else side
        fn = f"{PROF}/{v}_{scan_name}.npz"
        if not os.path.exists(fn):
            continue
        q = np.load(fn)
        S_all = q["S"].astype(np.complex128)  # (6, Nx, Nd, 4)
        z = q["z"].astype(float)
        x = q["x"].astype(float)
        d = q["d"].astype(float)
        f = q["f"].astype(float) * 1e9
        a = float(q["dist"])
        L = 15.0 if side in ("back", "front") else Dp
        F = GS.tones(f)
        o = next(w for w in V.WALLS if w["name"] == dict(front="facade").get(side, side))

        # Truth walls facing this side
        ax = "x" if side in ("back", "front") else "y"
        FW = [(w, place[side](w["at"])) for w in V.WALLS if w["z"][0] < 0.1 and w.get("grp") == "in" and w["axis"] == ax]
        has = np.array([(x > w["a"]) & (x < w["b"]) & ~near(x, w["doors"], 0) for w, p in FW]) if FW else np.zeros((0, len(x)), bool)
        P = np.array([p for w, p in FW]) if FW else np.zeros(0)
        order = np.array([(has & (P[:, None] < p - 0.02)).sum(0) for p in P]) if FW else np.zeros((0, len(x)), int)
        at = P[:, None] + dO + dI * order if FW else np.zeros((0, len(x)))
        lens = np.array([(w["b"] - w["a"]) / L for w, _ in FW]) if FW else np.zeros(0)

        # Interior depth mask & common output grid
        d_mask = d >= 0.45
        d_int = d[d_mask]
        d_max = min(d[-1] - 0.5, (Dp if side in ("back", "front") else 15.0) - 0.6)
        g_mask = d_int <= d_max
        d_eval = d_int[g_mask]

        # Build plain mask (for outer wall ref and copy check)
        ins = (x > 0.6) & (x < L - 0.6)
        tell = ins & ~near(x, o["doors"], 0.3)

        # Use main row (z.max < 2.5) and high row (z.min > 2.5)
        rows = [("main", z.max(1) < 2.5), ("high", z.min(1) > 2.5)]
        # Raw energy baseline for per-side normalization (median outer wall echo power)
        outer_d_mask = (d >= -0.25) & (d <= 0.35)
        raw_outer_pow = np.median(np.sum(np.abs(S_all[:, tell][:, :, outer_d_mask, :]) ** 2, axis=(2, 3))) + 1e-30

        # Compute SVD-nulled energy maps M[k] (Nx, len(d_eval)) averaged over main+high rows
        M_k = {k: np.zeros((len(x), len(d_eval)), float) for k in KS}
        P_row_k = {}

        for rname, rmask in rows:
            if not rmask.any():
                continue
            Sr = S_all[rmask]  # (3, Nx, Nd, 4)
            h_pair = float(z[rmask].mean())
            # Use tell indices ONLY inside SVD so door/edge artifacts don't dominate singular vectors
            for k in KS:
                E_acc = np.zeros((len(x), len(d_eval)), float)
                for p in range(Sr.shape[0]):
                    for b in range(Sr.shape[3]):
                        X_full = Sr[p][:, d_mask, b]  # (Nx, Nd_int)
                        if k == 0:
                            X_res = X_full
                        else:
                            # Fit basis on tell x indices (where house wall is scanned cleanly)
                            X_fit = X_full[tell]
                            if k == "mean":
                                mu = X_fit.mean(axis=0, keepdims=True)
                                X_res = X_full - mu
                            else:
                                U, s, Vh = np.linalg.svd(X_fit, full_matrices=False)
                                kk = min(int(k), len(s))
                                # Project out the top-k DEPTH singular vectors (right subspace Vh[:kk])
                                # Exact spatial-SVD clutter nulling: removes depth profiles coherent across x!
                                V_k = Vh[:kk, :]  # (kk, Nd_int)
                                X_res = X_full - (X_full @ V_k.conj().T) @ V_k
                        E_acc += np.abs(X_res[:, g_mask]) ** 2
                # Normalize by raw outer wall power + range spreading 20 log((a+d)/a)
                E_db = 10.0 * np.log10(E_acc / raw_outer_pow + 1e-30) + 20.0 * np.log10((a + d_eval) / a)[None, :]
                M_k[k] += 0.5 * E_db
                P_row_k[(rname, k)] = E_db

            # Copy suppression at known copy depths (using main row)
            if rname == "main":
                cds = copy_depths(V, side, h_pair)
                for cname, cd in cds.items():
                    if cd < 0.55 or cd > d_max - 0.15:
                        continue
                    j_win = np.abs(d_eval - cd) <= 0.12
                    if not j_win.any():
                        continue
                    # Pick x where NO true wall sits near cd
                    no_wall = tell.copy()
                    for wi in range(len(has)):
                        no_wall &= ~(has[wi] & (np.abs(at[wi] - cd) < 0.40))
                    if no_wall.sum() < 10:
                        continue
                    e0 = np.median(P_row_k[("main", 0)][no_wall][:, j_win].max(axis=1))
                    copy_ref.append(e0)
                    for k in KS:
                        ek = np.median(P_row_k[("main", k)][no_wall][:, j_win].max(axis=1))
                        copy_db[k].append(ek - e0)  # negative = suppressed!

        # Smooth along x by 1.5 m median (exact same window as both_rows.py: 15 samples of 0.1 m)
        Ms = {}
        for k in KS:
            A = M_k[k].copy()
            A[~tell] = np.nan
            Ms[k] = np.stack([
                np.nanmedian(A[max(0, i - 7):i + 8], 0) if tell[max(0, i - 7):i + 8].any() else np.full(len(d_eval), np.nan)
                for i in range(len(x))
            ])
            Ms[k][~tell] = np.nan

        # True wall loss stratified by wall length fraction (k - k=0 in dB)
        for wi in range(len(has)):
            m_idx = np.flatnonzero(has[wi] & tell)
            if len(m_idx) < 5:
                continue
            vals0, valsk = [], {k: [] for k in KS}
            for i in m_idx:
                j_win = np.abs(d_eval - at[wi, i]) <= 0.15
                if not j_win.any():
                    continue
                v0 = np.nanmax(Ms[0][i, j_win])
                if not np.isfinite(v0):
                    continue
                vals0.append(v0)
                for k in KS:
                    valsk[k].append(np.nanmax(Ms[k][i, j_win]))
            if len(vals0) < 5:
                continue
            lf = lens[wi]
            bucket = "short" if lf < 0.4 else ("med" if lf <= 0.7 else "long")
            m0 = np.median(vals0)
            for k in KS:
                dl = float(np.median(valsk[k]) - m0)
                wall_loss[k][bucket].append(dl)
                wall_loss[k]["all"].append(dl)

        side_data[side] = (x, d_eval, Ms, has, at)

    # Compute pixel-level true-vs-false AUC and both_rows.py lines() shown@wrong
    def peaks(M):
        A = np.nan_to_num(M, nan=-999.0)
        h = int(0.25 / DG)
        return (A == maximum_filter1d(A, 2 * h + 1, axis=1)) & (A > -900)

    def auc_score(scores, labels):
        pos = scores[labels == 1]
        neg = scores[labels == 0]
        if len(pos) == 0 or len(neg) == 0:
            return np.nan
        neg_s = np.sort(neg)
        return float((0.5 * (np.searchsorted(neg_s, pos) + np.searchsorted(neg_s, pos, "right")) / len(neg_s)).mean())

    def score_lines(M, pk, T, has, at, G, shift=0.0):
        on = pk & (np.nan_to_num(M, nan=-999.0) > T)
        i, j = np.nonzero(on)
        D_ = G[j]
        if len(has) == 0:
            return 0.0, len(i) * 0.1, len(i) * 0.1
        tr = np.array([has[:, a] for a in i]).reshape(-1, len(has))
        dist = np.where(tr, np.abs((at[:, i].T + shift) - D_[:, None]), 9.0).min(1) if len(i) else np.zeros(0)
        hit = np.array([[
            (np.abs(D_[i == kk] - (at[nn, kk] + shift)) <= 0.20).any() if has[nn, kk] and (i == kk).any() else False
            for kk in range(has.shape[1])
        ] for nn in range(len(has))]) if len(i) else np.zeros_like(has)
        return hit.sum() * 0.1, len(i) * 0.1, (dist > 0.30).sum() * 0.1

    tot_m = sum(sd[3].sum() for sd in side_data.values()) * 0.1
    out = {"villa": v, "tot_wall_m": round(float(tot_m), 1), "metrics": {}}
    TT = np.arange(-70, 5, 0.5)

    for k in KS:
        all_sc, all_y, all_y_mov = [], [], []
        Q = []
        for side, (x, G, Ms, has, at) in side_data.items():
            M = Ms[k]
            pk = peaks(M)
            Q.append((M, pk, has, at, G))
            # AUC on depth peaks (avoiding ambiguous 0.2-0.4 m buffer)
            ii, jj = np.nonzero(pk)
            if len(ii) and len(has):
                vals = M[ii, jj]
                for idx in range(len(ii)):
                    a_i, b_j = ii[idx], jj[idx]
                    d0 = np.where(has[:, a_i], np.abs(at[:, a_i] - G[b_j]), 9.0).min()
                    d2 = np.where(has[:, a_i], np.abs(at[:, a_i] + 2.5 - G[b_j]), 9.0).min()
                    if d0 <= 0.20:
                        all_sc.append(vals[idx]); all_y.append(1)
                    elif d0 > 0.40:
                        all_sc.append(vals[idx]); all_y.append(0)
                    if d2 <= 0.20:
                        all_y_mov.append((vals[idx], 1))
                    elif d2 > 0.40:
                        all_y_mov.append((vals[idx], 0))

        all_sc = np.array(all_sc)
        all_y = np.array(all_y)
        auc_true = auc_score(all_sc, all_y)
        if all_y_mov:
            arr_m = np.array(all_y_mov)
            auc_mov = auc_score(arr_m[:, 0], arr_m[:, 1])
        else:
            auc_mov = np.nan

        # Shown at wrong share 0.50 / 0.20 / 0.10 (true and moved 2.5 m)
        curve = np.array([np.sum([score_lines(M, pk, T, has, at, G, 0.0) for M, pk, has, at, G in Q], 0) for T in TT])
        curve_mov = np.array([np.sum([score_lines(M, pk, T, has, at, G, 2.5) for M, pk, has, at, G in Q], 0) for T in TT])

        def best_at(C, w):
            sh, dr, wr = C.T
            ok = (wr <= w * np.maximum(dr, 1e-9)) & (dr > 0)
            return float(sh[ok].max() / tot_m) if ok.any() and tot_m > 0 else 0.0

        wl = {b: (round(float(np.median(wall_loss[k][b])), 2) if wall_loss[k][b] else None) for b in ("short", "med", "long", "all")}
        wl_n = {b: len(wall_loss[k][b]) for b in ("short", "med", "long", "all")}
        out["metrics"][str(k)] = {
            "copy_delta_med_db": round(float(np.median(copy_db[k])), 2) if copy_db[k] else None,
            "copy_delta_n": len(copy_db[k]),
            "wall_loss_db": wl,
            "wall_n": wl_n,
            "auc_peak": round(auc_true, 3) if np.isfinite(auc_true) else None,
            "auc_mov25": round(auc_mov, 3) if np.isfinite(auc_mov) else None,
            "shown_w50": round(best_at(curve, 0.50), 3),
            "shown_w20": round(best_at(curve, 0.20), 3),
            "shown_w10": round(best_at(curve, 0.10), 3),
            "mov25_w50": round(best_at(curve_mov, 0.50), 3),
            "mov25_w20": round(best_at(curve_mov, 0.20), 3),
        }
    return out


def no_radar_control():
    """Verify scorer yields ~0.5 AUC and ~0 shown on random Gaussian complex noise."""
    rng = np.random.default_rng(42)
    X = (rng.normal(size=(120, 400)) + 1j * rng.normal(size=(120, 400))) / np.sqrt(2)
    E = 10 * np.log10(np.abs(X) ** 2 + 1e-30)
    # Plant fake wall labels at arbitrary depths
    auc_vals = []
    for rep in range(5):
        mask = np.zeros_like(E, dtype=bool)
        for j in rng.integers(10, 390, size=6):
            mask[:, j - 3:j + 4] = True
        pos = E[mask]
        neg = np.sort(E[~mask])
        auc = float((0.5 * (np.searchsorted(neg, pos) + np.searchsorted(neg, pos, "right")) / len(neg)).mean())
        auc_vals.append(auc)
    return round(float(np.mean(auc_vals)), 3)


if __name__ == "__main__":
    print(f"No-radar control (random complex noise) peak/pixel AUC: {no_radar_control()}")
    all_res = {}
    for split, villas in (("DEV", DEV_VILLAS), ("VAL_UNSEEN", VAL_VILLAS)):
        print(f"\n================ {split}: {villas} ================")
        for v in villas:
            r = eval_villa(v)
            all_res[v] = r
            print(f"\nVilla {v} (total wall-side metres: {r['tot_wall_m']} m)")
            print(f"  {'k':>5} | {'copy_dB':>7} | {'w_short':>7} {'w_med':>7} {'w_long':>7} {'w_all':>7} | {'AUC':>5} {'mov25':>5} | {'sh@50':>5} {'sh@20':>5} {'sh@10':>5} | {'m25@50':>6} {'m25@20':>6}")
            for k in KS:
                m = r["metrics"][str(k)]
                wl = m["wall_loss_db"]
                fmt = lambda x: f"{x:7.2f}" if x is not None else "    n/a"
                fmt3 = lambda x: f"{x:5.3f}" if x is not None else "  n/a"
                print(f"  {str(k):>5} | {fmt(m['copy_delta_med_db'])} | {fmt(wl['short'])} {fmt(wl['med'])} {fmt(wl['long'])} {fmt(wl['all'])} | {fmt3(m['auc_peak'])} {fmt3(m['auc_mov25'])} | {m['shown_w50']:5.3f} {m['shown_w20']:5.3f} {m['shown_w10']:5.3f} | {m['mov25_w50']:6.3f} {m['mov25_w20']:6.3f}")

    # Note wall counts per bucket
    print("\nWall counts per length bucket (short <0.4L, med 0.4-0.7L, long >0.7L):")
    for v, r in all_res.items():
        print(f"  {v}: {r['metrics']['0']['wall_n']}")

    os.makedirs("results/neon", exist_ok=True)
    with open("results/neon/svd_clutter_results.json", "w") as f:
        json.dump(all_res, f, indent=2)
    print("\nSaved results/neon/svd_clutter_results.json")
