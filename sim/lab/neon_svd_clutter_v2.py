"""Task 2.1 follow-up (v2): DORT / Spatial SVD Clutter Nulling WITH proper outer-wall matched filtering.
Uses the exact same outer-wall template match_level_from_S (bare_house_score convention) for BOTH k=0 and k>0,
so k=0 is a fair baseline and true-wall loss / copy suppression / AUC are apples-to-apples!
Also tests a RANK-1 DEPTH-PRESERVING variant (SVD on interior d >= 0.45 m, projecting out top-k across x).
Dev: G502, G503. Unseen val: G504, G505.
Usage: OMP_NUM_THREADS=1 PYTHONPATH=sim:sim/lab .venv/bin/python sim/lab/neon_svd_clutter_v2.py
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


def load_villa(v):
    os.environ["VILLA"] = v
    import importlib
    if "villa" in sys.modules:
        import villa as V
        importlib.reload(V)
    else:
        import villa as V
    return V


def apply_svd_interior(S_all, d, tell, k):
    """Apply spatial SVD clutter nulling along x for interior depths d >= 0.45 m, keeping d < 0.45 m untouched
    so the outer wall template T0 is preserved identically for k=0 and k>0."""
    if k == 0:
        return S_all
    out = S_all.copy()
    d_mask = d >= 0.45
    for p in range(S_all.shape[0]):
        for b in range(S_all.shape[3]):
            X_full = S_all[p][:, d_mask, b]
            X_fit = X_full[tell]
            if k == "mean":
                mu = X_fit.mean(axis=0, keepdims=True)
                out[p][:, d_mask, b] = X_full - mu
            else:
                _, s, Vh = np.linalg.svd(X_fit, full_matrices=False)
                kk = min(int(k), len(s))
                V_k = Vh[:kk, :]
                out[p][:, d_mask, b] = X_full - (X_full @ V_k.conj().T) @ V_k
    return out


def eval_villa(v):
    V = load_villa(v)
    import garden_sub as GS
    from up_subtract_test import match
    Dp = V.OUT["depth"]
    dO = 0.2 * (np.sqrt(V.HB_EPS * V.EPSF["out"]) - 1)
    dI = 0.1 * (np.sqrt(V.HB_EPS * V.EPSF["in"]) - 1)
    place = dict(west=lambda q: q, east=lambda q: 15.0 - q, back=lambda q: Dp - q, front=lambda q: q)
    near = lambda xv, U, m: np.any([(xv > u[0] - m) & (xv < u[1] + m) for u in U] + [np.zeros(len(xv), bool)], 0)

    copy_db = {k: [] for k in KS}
    wall_loss = {k: {"short": [], "med": [], "long": [], "all": []} for k in KS}
    wall_loss_clean = {k: [] for k in KS}  # walls whose k=0 peak stands >= -48 dB
    side_data = {}

    for side in SIDES:
        scan_name = "boom" if side == "front" else side
        q = np.load(f"{PROF}/{v}_{scan_name}.npz")
        S_raw = q["S"].astype(np.complex128)
        z, x, d, f_ghz = q["z"].astype(float), q["x"].astype(float), q["d"].astype(float), q["f"].astype(float)
        a = V.DISTS[side]
        g_gap = V.GAPS[side]
        nb = V.OUT["neighbours"].get(side)
        n_dist = nb["d"] if nb else None
        L = 15.0 if side in ("back", "front") else Dp
        F = GS.tones(f_ghz * 1e9)
        o = next(w for w in V.WALLS if w["name"] == dict(front="facade").get(side, side))
        ins = (x > 0.6) & (x < L - 0.6)
        tell = ins & ~near(x, o["doors"], 0.3)

        ax = "x" if side in ("back", "front") else "y"
        FW = [(w, place[side](w["at"])) for w in V.WALLS if w["z"][0] < 0.1 and w.get("grp") == "in" and w["axis"] == ax]
        has = np.array([(x > w["a"]) & (x < w["b"]) & ~near(x, w["doors"], 0) for w, p in FW]) if FW else np.zeros((0, len(x)), bool)
        P = np.array([p for w, p in FW]) if FW else np.zeros(0)
        order = np.array([(has & (P[:, None] < p - 0.02)).sum(0) for p in P]) if FW else np.zeros((0, len(x)), int)
        at = P[:, None] + dO + dI * order if FW else np.zeros((0, len(x)))
        lens = np.array([(w["b"] - w["a"]) / L for w, _ in FW]) if FW else np.zeros(0)

        G = np.arange(0.45, min(d[-1] - 0.5, (Dp if side in ("back", "front") else 15.0) - 0.6), DG)

        # Precompute outer-wall templates T0 per row from S_raw
        row_info = []
        for rname, rmask in (("main", z.max(1) < 2.5), ("high", z.min(1) > 2.5)):
            if not rmask.any():
                continue
            zr = z[rmask]
            wi = [u for u in o["windows"] if u[2] - 0.2 < zr.max() and u[3] + 0.2 > zr.min()]
            plain = ins & ~near(x, wi, 0.5) & ~near(x, o["doors"], 0.5)
            T0 = GS.outer(S_raw[rmask], d, F)[:, plain]
            T0 = (np.median(T0.real, 1) + 1j * np.median(T0.imag, 1))[:, None] * np.hanning(len(F) + 2)[1:-1][:, None]
            T0 = np.broadcast_to(T0, (int(rmask.sum()), len(x), *F.shape))
            row_info.append((rname, rmask, float(zr.mean()), T0))

        # Matched filter per k
        Ms = {}
        M_main_k = {}
        for k in KS:
            S_mod = apply_svd_interior(S_raw, d, tell, k)
            M_rows = []
            for rname, rmask, hp, T0 in row_info:
                Sr = S_mod[rmask]
                M = np.concatenate([
                    match(Sr[:, :, k_], x, d[k_], F, T0, G[i:i + 25])
                    for i in range(0, len(G), 25)
                    for k_ in [np.abs(d - G[i:i + 25].mean()) < 0.9]
                ], 1) + 20.0 * np.log10((a + G) / a)[None]
                M[~tell] = np.nan
                if rname == "main":
                    M_main_k[k] = M
                M_rows.append(M)
            Mm = np.mean(M_rows, axis=0)
            # 1.5 m median along wall (both_rows convention)
            Msm = np.stack([
                np.nanmedian(Mm[max(0, i - 7):i + 8], 0) if tell[max(0, i - 7):i + 8].any() else np.full(len(G), np.nan)
                for i in range(len(x))
            ])
            Msm[~tell] = np.nan
            Ms[k] = Msm

        # Copy suppression on main row (incl. ground & garden-by-ground)
        hm = row_info[0][2]
        cds = [g_gap, 2 * g_gap - a, 2 * g_gap, np.sqrt(a * a + hm * hm) - a, np.sqrt((a + g_gap) ** 2 + hm * hm) - a]
        if n_dist is not None:
            cds += [n_dist - a, n_dist, 2 * n_dist - a]
        for cd in cds:
            if cd < 0.55 or cd > G[-1] - 0.15:
                continue
            jw = np.abs(G - cd) <= 0.12
            if not jw.any():
                continue
            no_wall = tell.copy()
            for wi in range(len(has)):
                no_wall &= ~(has[wi] & (np.abs(at[wi] - cd) < 0.40))
            if no_wall.sum() < 10:
                continue
            e0 = np.nanmedian(M_main_k[0][no_wall][:, jw].max(axis=1))
            for k in KS:
                ek = np.nanmedian(M_main_k[k][no_wall][:, jw].max(axis=1))
                copy_db[k].append(float(ek - e0))

        # True wall loss stratified by length
        for wi in range(len(has)):
            mi = np.flatnonzero(has[wi] & tell)
            if len(mi) < 5:
                continue
            v0s = [np.nanmax(Ms[0][i, np.abs(G - at[wi, i]) <= 0.15]) for i in mi if (np.abs(G - at[wi, i]) <= 0.15).any()]
            v0s = [z_ for z_ in v0s if np.isfinite(z_)]
            if len(v0s) < 5:
                continue
            m0 = float(np.median(v0s))
            bkt = "short" if lens[wi] < 0.4 else ("med" if lens[wi] <= 0.7 else "long")
            for k in KS:
                vks = [np.nanmax(Ms[k][i, np.abs(G - at[wi, i]) <= 0.15]) for i in mi if (np.abs(G - at[wi, i]) <= 0.15).any()]
                vks = [z_ for z_ in vks if np.isfinite(z_)]
                dl = float(np.median(vks) - m0)
                wall_loss[k][bkt].append(dl)
                wall_loss[k]["all"].append(dl)
                if m0 >= -48.0:
                    wall_loss_clean[k].append(dl)

        side_data[side] = (x, G, Ms, has, at)

    def peaks(M):
        A = np.nan_to_num(M, nan=-999.0)
        h = int(0.25 / DG)
        return (A == maximum_filter1d(A, 2 * h + 1, axis=1)) & (A > -900)

    def auc_s(sc, y):
        p = sc[y == 1]; n = np.sort(sc[y == 0])
        if not len(p) or not len(n): return np.nan
        return float((0.5 * (np.searchsorted(n, p) + np.searchsorted(n, p, "right")) / len(n)).mean())

    def lines_s(M, pk, T, has, at, G, sh=0.0):
        on = pk & (np.nan_to_num(M, nan=-999.0) > T)
        i, j = np.nonzero(on)
        if not len(has): return 0.0, len(i) * 0.1, len(i) * 0.1
        D_ = G[j]
        tr = np.array([has[:, aa] for aa in i]).reshape(-1, len(has))
        dist = np.where(tr, np.abs((at[:, i].T + sh) - D_[:, None]), 9.0).min(1) if len(i) else np.zeros(0)
        hit = np.array([[(np.abs(D_[i == kk] - (at[nn, kk] + sh)) <= 0.20).any() if has[nn, kk] and (i == kk).any() else False for kk in range(has.shape[1])] for nn in range(len(has))]) if len(i) else np.zeros_like(has)
        return hit.sum() * 0.1, len(i) * 0.1, (dist > 0.30).sum() * 0.1

    tot = sum(sd[3].sum() for sd in side_data.values()) * 0.1
    TT = np.arange(-70, -10, 0.5)
    res = {"villa": v, "tot_m": round(float(tot), 1), "metrics": {}}
    for k in KS:
        sc, y, shm = [], [], []
        Q = []
        for s, (x, G, Ms, has, at) in side_data.items():
            M = Ms[k]; pk = peaks(M); Q.append((M, pk, has, at, G))
            ii, jj = np.nonzero(pk)
            if len(ii) and len(has):
                for a_i, b_j in zip(ii, jj):
                    d0 = np.where(has[:, a_i], np.abs(at[:, a_i] - G[b_j]), 9.0).min()
                    d2 = np.where(has[:, a_i], np.abs(at[:, a_i] + 2.5 - G[b_j]), 9.0).min()
                    if d0 <= 0.20: sc.append(M[a_i, b_j]); y.append(1)
                    elif d0 > 0.40: sc.append(M[a_i, b_j]); y.append(0)
                    if d2 <= 0.20: shm.append((M[a_i, b_j], 1))
                    elif d2 > 0.40: shm.append((M[a_i, b_j], 0))
        auc_t = auc_s(np.array(sc), np.array(y))
        am = np.array(shm) if shm else np.zeros((0, 2))
        auc_m = auc_s(am[:, 0], am[:, 1]) if len(am) else np.nan
        c0 = np.array([np.sum([lines_s(M, pk, T, has, at, G, 0.0) for M, pk, has, at, G in Q], 0) for T in TT])
        cm = np.array([np.sum([lines_s(M, pk, T, has, at, G, 2.5) for M, pk, has, at, G in Q], 0) for T in TT])
        def ba(C, w):
            sh, dr, wr = C.T; ok = (wr <= w * np.maximum(dr, 1e-9)) & (dr > 0)
            return float(sh[ok].max() / tot) if ok.any() and tot > 0 else 0.0
        wl = {b: (round(float(np.median(wall_loss[k][b])), 2) if wall_loss[k][b] else None) for b in ("short", "med", "long", "all")}
        res["metrics"][str(k)] = {
            "copy_dB": round(float(np.median(copy_db[k])), 2) if copy_db[k] else None,
            "wl": wl,
            "wl_loud": round(float(np.median(wall_loss_clean[k])), 2) if wall_loss_clean[k] else None,
            "auc": round(auc_t, 3) if np.isfinite(auc_t) else None,
            "mov25": round(auc_m, 3) if np.isfinite(auc_m) else None,
            "sh50": round(ba(c0, 0.50), 3),
            "sh20": round(ba(c0, 0.20), 3),
            "sh10": round(ba(c0, 0.10), 3),
            "m25_50": round(ba(cm, 0.50), 3),
            "m25_20": round(ba(cm, 0.20), 3),
        }
    return res


if __name__ == "__main__":
    all_r = {}
    for sp, vs in (("DEV", DEV_VILLAS), ("VAL_UNSEEN", VAL_VILLAS)):
        print(f"\n================ MATCHED-FILTER SVD — {sp}: {vs} ================")
        for v in vs:
            r = eval_villa(v); all_r[v] = r
            print(f"\nVilla {v} (tot {r['tot_m']} m)")
            print(f"  {'k':>5} | {'copy_dB':>7} | {'w_short':>7} {'w_med':>7} {'w_long':>7} {'w_all':>7} {'w_loud':>7} | {'AUC':>5} {'mov25':>5} {'gap':>6} | {'sh@50':>5} {'sh@20':>5} {'sh@10':>5} | {'m25@50':>6} {'m25@20':>6}")
            for k in KS:
                m = r["metrics"][str(k)]; wl = m["wl"]
                f = lambda x: f"{x:7.2f}" if x is not None else "    n/a"
                g = (m["auc"] - m["mov25"]) if (m["auc"] is not None and m["mov25"] is not None) else np.nan
                print(f"  {str(k):>5} | {f(m['copy_dB'])} | {f(wl['short'])} {f(wl['med'])} {f(wl['long'])} {f(wl['all'])} {f(m['wl_loud'])} | {m['auc']:5.3f} {m['mov25']:5.3f} {g:+6.3f} | {m['sh50']:5.3f} {m['sh20']:5.3f} {m['sh10']:5.3f} | {m['m25_50']:6.3f} {m['m25_20']:6.3f}")
    os.makedirs("results/neon", exist_ok=True)
    with open("results/neon/svd_clutter_v2_results.json", "w") as f:
        json.dump(all_r, f, indent=2)
    print("\nSaved results/neon/svd_clutter_v2_results.json")
