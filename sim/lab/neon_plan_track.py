"""Separate Track: Known Plan-Library Matching (G501-G505 ONLY; G401-G440 NEVER opened).

Evaluates whether combining three zero-GPU exterior-rejection mechanisms lifts the true plan
rank on the exact 202-plan benchmark of sim/lab/plan_library.py (true plan + 200 generator
plans G600-G799 stretched to true Dp + 1 mirrored true plan):
  (a) Exterior copy-depth masking:
      - standard: g, 2g-a, 2g, n-a, n, 2n-a
      - newly found 3: sqrt(a^2+h^2)-a (ground+own wall), sqrt((a+g)^2+h^2)-a (garden+ground),
        2n-g-2a (neighbour-garden-neighbour), and folded across-street wall mod 18.737 m (back).
  (b) DORT spatial SVD clutter nulling (k=3) along x on interior depths d >= 0.45 m,
      preserving outer-wall template T0 from raw S.
  (c) 4-row (foot, low, main, high; G501 uses available 2-3 rows) depth-consistency +
      2D opposite-side agreement.

Pre-registered prediction (written before first run):
  Combining (a)+(b)+(c) pushes the true plan into Top-5 on >= 4 of 5 villas (G501-G505),
  with ZERO tuning on G504-G505.
Pre-registered kill criterion:
  If median rank across G501-G505 stays > 10 (or if G503/G505 stay > 20), known-plan
  matching on standoff scans without flush-wall/shell removal fails even with
  signal-space cleaning.

Mandatory controls:
  1. Shifted-depth control (+2.5 m) -> true plan must drop to chance (~101 of 202).
  2. Cross-villa scan swap control (cyclic shift) -> true plan must drop to chance (~101 of 202).

Information-theoretic analysis:
  Quantifies UAE villa ground-floor plan entropy (library entropy log2(202) and generative
  prior entropy from villa_real.py quantized to radar range resolution) vs bits of interior
  wall information surviving in G501-G505 standoff scans.

Usage:
  OMP_NUM_THREADS=1 taskset -c 0 nice -n 19 .venv/bin/python sim/lab/neon_plan_track.py
"""
import importlib
import json
import math
import os
import sys
import time

os.environ["HARD"] = "1"
os.environ.setdefault("SIDE", "back")
sys.path[:0] = ["sim", "sim/lab"]

import numpy as np
from scipy.ndimage import maximum_filter1d

import garden_sub as GS
from up_subtract_test import match
import villa_gen as VG

C0 = 299792458.0
R_AMB = C0 / (2.0 * 8e6)  # 18.737028625 m
VILLAS = ["G501", "G502", "G503", "G504", "G505"]
DEV_VILLAS = ["G501", "G502", "G503"]
VAL_VILLAS = ["G504", "G505"]
SIDES = ("west", "east", "back", "front")
ROWS4 = ("foot", "low", "main", "high")
ROWS2 = ("main", "high")
PROF_H = "results/oneside/around/profile_hollow"
DG = 0.03
MASK_HALF = 0.20  # +-0.20 m around each known exterior copy depth
BG_HALF = 1.50    # +-1.50 m local depth median (matches plan_library.py)
PEAK_WIN = 0.10   # +-0.10 m max-filter window (matches plan_library.py)
OUT_JSON = "results/neon/plan_track_results.json"

assert all(int(v[1:]) >= 501 and int(v[1:]) <= 505 for v in VILLAS), "Only G501-G505 allowed!"


def load_villa(v):
    os.environ["VILLA"] = v
    if "villa" in sys.modules:
        V = importlib.reload(sys.modules["villa"])
    else:
        import villa as V
    return V


def near_mask(x, U, m):
    out = np.zeros(len(x), bool)
    for u in U:
        out |= (x > u[0] - m) & (x < u[1] + m)
    return out


def make_plan_list(W, D, Dp):
    out = []
    for w in W:
        if w["z"][0] < 0.1 and w["axis"] in "xy":
            sc = Dp / D if w["axis"] == "x" else 1.0
            sp = 1.0 if w["axis"] == "x" else Dp / D
            doors = [(u[0] * sp, u[1] * sp) for u in w.get("doors", [])]
            out.append((w["axis"], w["at"] * sc, w["a"] * sp, w["b"] * sp, doors))
    return out


def build_candidates(V, Dp, cand_base):
    true_p = make_plan_list([w for w in V.WALLS if w.get("grp") == "in"], Dp, Dp)
    C = []
    for n, raw_w, Dg in cand_base:
        C.append((n, make_plan_list(raw_w, Dg, Dp)))
    mirror_p = [
        (
            a,
            15.0 - at if a == "y" else at,
            15.0 - b if a == "x" else p,
            15.0 - p if a == "x" else b,
            [(15.0 - u[1], 15.0 - u[0]) if a == "x" else u for u in d],
        )
        for a, at, p, b, d in true_p
    ]
    C.append(("mirror", mirror_p))
    assert min(len(q[1]) for q in C) >= 3
    return true_p, C


def get_unit_ranges(V, Dp):
    un = {s: [] for s in SIDES}
    for u in V.FURNITURE:
        if u["cls"] == "unit":
            b = u["box"]
            k = "front" if b[2] < 0 else "back" if b[3] > Dp else "west" if b[0] < 0 else "east"
            un[k].append((b[0], b[1]) if k in ("front", "back") else (b[2], b[3]))
    return un


def scan_path_for_row(v, side, row):
    if row == "foot":
        return f"{PROF_H}/{v}_{side}foot.npz"
    if row == "low":
        return f"{PROF_H}/{v}_{side}low.npz"
    return f"{PROF_H}/{v}_{'boom' if side == 'front' else side}.npz"


def apply_svd_interior(S_all, d, tell, k):
    """Project out top-k spatial singular vectors across x for d >= 0.45 m."""
    if k == 0:
        return S_all
    out = S_all.copy()
    d_mask = d >= 0.45
    for p in range(S_all.shape[0]):
        for b in range(S_all.shape[3]):
            X_full = S_all[p][:, d_mask, b]
            X_fit = X_full[tell]
            if not X_fit.any() or X_fit.shape[0] <= k:
                continue
            _, s, Vh = np.linalg.svd(X_fit, full_matrices=False)
            kk = min(int(k), len(s))
            V_k = Vh[:kk, :]
            out[p][:, d_mask, b] = X_full - (X_full @ V_k.conj().T) @ V_k
    return out


def get_copy_depths(V, side, h_row, include_old=True, include_new3=True):
    a = float(V.DISTS[side])
    g = float(V.GAPS[side])
    Dp = float(V.OUT["depth"])
    nb = V.OUT["neighbours"].get(side)
    n = float(nb["d"]) if nb else None
    ds = []
    if include_old:
        ds += [g, 2.0 * g - a, 2.0 * g]
        if n is not None:
            ds += [n - a, n, 2.0 * n - a]
    if include_new3:
        # 1. ground + own wall
        ds.append(math.sqrt(a * a + h_row * h_row) - a)
        # 2. garden wall by ground
        ds.append(math.sqrt((a + g) ** 2 + h_row * h_row) - a)
        # 3. neighbour-garden-neighbour & folded across-street echoes (mod R_AMB)
        if n is not None:
            ds.append(2.0 * n - g - 2.0 * a)
        info = getattr(V, "HARD_INFO", None) or {}
        if side == "back" and "street_m" in info:
            d_street_garden = Dp + float(V.GAPS["front"]) + float(info["street_m"])
            ds.append(d_street_garden % R_AMB)
        # Also fold any far opposite-side exterior wall (e.g., opposite garden wall or neighbour > R_AMB)
        opp = dict(back="front", front="back", west="east", east="west")[side]
        span = Dp if side in ("back", "front") else 15.0
        opp_g = span + float(V.GAPS[opp])
        if opp_g >= R_AMB:
            ds.append(opp_g % R_AMB)
        opp_nb = V.OUT["neighbours"].get(opp)
        if opp_nb:
            opp_n = span + float(opp_nb["d"])
            if opp_n >= R_AMB:
                ds.append(opp_n % R_AMB)
    return sorted([d for d in ds if 0.35 < d < (Dp if side in ("back", "front") else 15.0) - 0.35])


def compute_level_map(V, v, side, row, k_svd, unit_ranges):
    """Return (x, G, M, h_row, tell) matching bare_house_score.level2 identically for k_svd=0."""
    fn = scan_path_for_row(v, side, row)
    if not os.path.exists(fn):
        return None
    q = np.load(fn)
    z = q["z"].astype(float)
    x = q["x"].astype(float)
    d = q["d"].astype(float)
    f = q["f"].astype(float) * 1e9
    a = float(V.DISTS[side])
    assert abs(float(q["dist"]) - a) < 0.02, (fn, float(q["dist"]), a)
    Dp = float(V.OUT["depth"])
    L = 15.0 if side in ("back", "front") else Dp
    if row == "foot":
        lo = z.max(1) < 1.0
    elif row == "low":
        lo = (z.min(1) >= 1.0) & (z.max(1) < 2.0)
    elif row == "main":
        lo = (z.min(1) >= 1.9) & (z.max(1) < 2.5)
    else:
        lo = z.min(1) > 2.5
    assert lo.sum() == 3, (fn, row, z, lo)

    S_raw = q["S"][lo].astype(complex)
    zr = z[lo]
    h_row = float(zr.mean())
    F = GS.tones(f)
    o = next(w for w in V.WALLS if w["name"] == dict(front="facade").get(side, side))
    wi = [u for u in o["windows"] if u[2] - 0.2 < zr.max() and u[3] + 0.2 > zr.min()]
    ins = (x > 0.6) & (x < L - 0.6)
    plain = ins & ~near_mask(x, wi, 0.5) & ~near_mask(x, o["doors"], 0.5)
    tell = ins & ~near_mask(x, o["doors"], 0.3)
    if row == "foot":
        tell &= ~near_mask(x, unit_ranges[side], 0.3) & (x > 1.2) & (x < L - 1.2)

    # Outer-wall template T0 ALWAYS from raw un-nulled S
    T0 = GS.outer(S_raw, d, F)[:, plain]
    T0 = (np.median(T0.real, 1) + 1j * np.median(T0.imag, 1))[:, None] * np.hanning(len(F) + 2)[1:-1][:, None]
    T0 = np.broadcast_to(T0, (len(S_raw), len(x), *F.shape))

    S_use = apply_svd_interior(S_raw, d, tell, k_svd)
    G = np.arange(0.45, min(d[-1] - 0.5, (Dp if side in ("back", "front") else 15.0) - 0.6), DG)
    M = np.concatenate([
        match(S_use[:, :, k_], x, d[k_], F, T0, G[i:i + 25])
        for i in range(0, len(G), 25)
        for k_ in [np.abs(d - G[i:i + 25].mean()) < 0.9]
    ], 1) + 20.0 * np.log10((a + G) / a)[None]
    M[~tell] = np.nan
    M_sm = np.stack([
        np.nanmedian(M[max(0, i - 7):i + 8], 0) if tell[max(0, i - 7):i + 8].any() else np.full(len(G), np.nan)
        for i in range(len(x))
    ])
    M_sm[~tell] = np.nan
    return x, G, M_sm, h_row, tell


def local_excess(M, G, copy_depths=()):
    """Subtract ±1.5 m local depth median (ignoring NaN and masked copies), apply ±0.10 m max filter."""
    W = M.copy()
    if copy_depths:
        bad = np.zeros(len(G), bool)
        for cd in copy_depths:
            bad |= np.abs(G - cd) <= MASK_HALF
        W[:, bad] = np.nan
    h = int(BG_HALF / DG)
    base = np.full_like(W, np.nan)
    for i in range(W.shape[0]):
        row = W[i]
        if not np.isfinite(row).any():
            continue
        for j in range(len(G)):
            if np.isfinite(row[j]):
                base[i, j] = np.nanmedian(row[max(0, j - h):j + h + 1])
    rel = W - base
    A = maximum_filter1d(np.nan_to_num(rel, nan=-999.0), 2 * int(PEAK_WIN / DG) + 1, axis=1)
    A[A < -900.0] = np.nan
    if copy_depths:
        A[:, bad] = np.nan
    return A


def combine_rows(E_list, mode):
    """Combine per-row excess maps (shape Nx, Ng) using mean, median, or min."""
    if len(E_list) == 1:
        return E_list[0]
    stack = np.stack(E_list, axis=0)
    with np.errstate(all="ignore"):
        if mode == "mean":
            return np.nanmean(stack, axis=0)
        if mode == "median":
            return np.nanmedian(stack, axis=0)
        if mode == "min":
            return np.nanmin(stack, axis=0)
        if mode == "mean_raw_then_bg":
            raise ValueError("use pre-bg combine helper")
    raise ValueError(mode)


def build_evidence(V, side_cache, rows, k_svd, mask_mode, row_mode, pre_bg_mean=False):
    """Build LV dict {side: (x, G, E)} from cached raw level maps."""
    LV = {}
    for side in SIDES:
        avail = [r for r in rows if (side, r, k_svd) in side_cache]
        if not avail:
            continue
        x0, G0 = side_cache[(side, avail[0], k_svd)][:2]
        n = min(len(side_cache[(side, r, k_svd)][0]) for r in avail)
        g_len = min(len(side_cache[(side, r, k_svd)][1]) for r in avail)
        x = x0[:n]
        G = G0[:g_len]
        if pre_bg_mean:
            # Matches plan_library.py exactly when mask_mode='none', row_mode='mean', k_svd=0
            Ms = []
            union_cds = []
            for r in avail:
                _, _, M_r, h_r, _ = side_cache[(side, r, k_svd)]
                M_c = M_r[:n, :g_len].copy()
                if mask_mode != "none":
                    cds = get_copy_depths(
                        V, side, h_r,
                        include_old=(mask_mode in ("old", "all")),
                        include_new3=(mask_mode in ("new3", "all")),
                    )
                    bad = np.zeros(g_len, bool)
                    for cd in cds:
                        bad |= np.abs(G - cd) <= MASK_HALF
                    M_c[:, bad] = np.nan
                    union_cds += cds
                Ms.append(M_c)
            M_comb = combine_rows(Ms, row_mode)
            E = local_excess(M_comb, G, copy_depths=())
            LV[side] = (x, G, E)
        else:
            Es = []
            for r in avail:
                _, _, M_r, h_r, _ = side_cache[(side, r, k_svd)]
                cds = []
                if mask_mode != "none":
                    cds = get_copy_depths(
                        V, side, h_r,
                        include_old=(mask_mode in ("old", "all")),
                        include_new3=(mask_mode in ("new3", "all")),
                    )
                Es.append(local_excess(M_r[:n, :g_len], G, copy_depths=cds))
            LV[side] = (x, G, combine_rows(Es, row_mode))
    return LV


def fit_plan(P_, LV, Dp, dO, dI, shift=0.0, opp_mode="none"):
    place = dict(west=lambda q: q, east=lambda q: 15.0 - q, back=lambda q: Dp - q, front=lambda q: q)
    if opp_mode == "none":
        t = []
        for s, (x, G, E) in LV.items():
            ax = "x" if s in ("back", "front") else "y"
            W = [q for q in P_ if q[0] == ax]
            if not W:
                continue
            at = np.array([place[s](q[1]) for q in W])
            has = np.array([(x > q[2]) & (x < q[3]) & ~near_mask(x, q[4], 0.0) for q in W])
            order = np.array([(has & (at[:, None] < p - 0.02)).sum(0) for p in at])
            dep = at[:, None] + dO + dI * order + shift
            k, i = np.nonzero(has)
            j = np.rint((dep[k, i] - G[0]) / DG).astype(int)
            ok = (j >= 0) & (j < len(G))
            e = E[i[ok], j[ok]]
            t.append(e[np.isfinite(e)])
        t = np.concatenate(t) if t else np.array([np.nan])
        return float(t.mean()) if len(t) > 50 else -99.0

    # 2D opposite-side agreement: align (front, back) for x-walls and (west, east) for y-walls
    t = []
    for ax, s1, s2 in (("x", "front", "back"), ("y", "west", "east")):
        W = [q for q in P_ if q[0] == ax]
        if not W or s1 not in LV or s2 not in LV:
            continue
        x1, G1, E1 = LV[s1]
        x2, G2, E2 = LV[s2]
        n = min(len(x1), len(x2))
        x = x1[:n]
        at1 = np.array([place[s1](q[1]) for q in W])
        at2 = np.array([place[s2](q[1]) for q in W])
        has = np.array([(x > q[2]) & (x < q[3]) & ~near_mask(x, q[4], 0.0) for q in W])
        ord1 = np.array([(has & (at1[:, None] < p - 0.02)).sum(0) for p in at1])
        ord2 = np.array([(has & (at2[:, None] < p - 0.02)).sum(0) for p in at2])
        dep1 = at1[:, None] + dO + dI * ord1 + shift
        dep2 = at2[:, None] + dO + dI * ord2 + shift
        k, i = np.nonzero(has)
        j1 = np.rint((dep1[k, i] - G1[0]) / DG).astype(int)
        j2 = np.rint((dep2[k, i] - G2[0]) / DG).astype(int)
        e1 = np.full(len(k), np.nan)
        e2 = np.full(len(k), np.nan)
        ok1 = (j1 >= 0) & (j1 < len(G1))
        ok2 = (j2 >= 0) & (j2 < len(G2))
        e1[ok1] = E1[i[ok1], j1[ok1]]
        e2[ok2] = E2[i[ok2], j2[ok2]]
        both_ok = np.isfinite(e1) & np.isfinite(e2)
        if opp_mode == "mean":
            val = np.where(both_ok, 0.5 * (e1 + e2), np.where(np.isfinite(e1), e1, e2))
        elif opp_mode == "min":
            val = np.where(both_ok, np.minimum(e1, e2), np.nan)
        elif opp_mode == "geom":
            # Reward when both sides are positive above local median
            p1 = np.maximum(e1, 0.0)
            p2 = np.maximum(e2, 0.0)
            val = np.where(both_ok, np.sqrt(p1 * p2), np.nan)
        else:
            raise ValueError(opp_mode)
        t.append(val[np.isfinite(val)])
    t = np.concatenate(t) if t else np.array([np.nan])
    return float(t.mean()) if len(t) > 50 else -99.0


def score_candidates(true_p, C, LV, Dp, dO, dI, shift=0.0, opp_mode="none"):
    f0 = fit_plan(true_p, LV, Dp, dO, dI, shift=shift, opp_mode=opp_mode)
    wrong = []
    for n, P_ in C:
        wrong.append((fit_plan(P_, LV, Dp, dO, dI, shift=shift, opp_mode=opp_mode), str(n)))
    wrong.sort(key=lambda q: -q[0])
    rank = 1 + sum(1 for val, _ in wrong if val > f0)
    arr = np.array([val for val, _ in wrong if val > -90.0])
    best_wrong, best_id = wrong[0]
    margin_db = float(f0 - best_wrong)
    z = float((f0 - arr.mean()) / max(arr.std(), 1e-9)) if len(arr) else float("nan")
    return dict(
        rank=int(rank),
        n_cands=len(wrong) + 1,
        fit_db=round(f0, 3),
        best_wrong_db=round(best_wrong, 3),
        best_wrong_id=best_id,
        margin_over_best_wrong_db=round(margin_db, 3),
        wrong_mean_db=round(float(arr.mean()), 3) if len(arr) else None,
        wrong_std_db=round(float(arr.std()), 3) if len(arr) else None,
        z_score=round(z, 3),
    )


def estimate_entropy_and_surviving_bits(V, true_p, LV_clean, LV_raw, Dp, dO, dI):
    """Estimate bits of plan entropy vs surviving interior-wall bits in standoff scans."""
    # 1. Empirical library entropy
    H_library_bits = math.log2(202.0)

    # 2. Generative entropy of a UAE villa ground-floor plan (villa_real.py) at resolution delta_m
    def gen_entropy_bits(delta_m):
        # Outer depth D in [10.5, 12.3] (already known from shell) -> inner layout only:
        # Layout kind: corridor (0.5), split (0.3), one (0.2)
        H_kind = -(0.5 * math.log2(0.5) + 0.3 * math.log2(0.3) + 0.2 * math.log2(0.2))
        # Expected bits for cross wall position(s) over ~6.5 m range
        H_cross = (
            0.2 * math.log2(6.5 / delta_m)
            + 0.5 * (math.log2(5.5 / delta_m) + math.log2(0.5 / delta_m) + 1.0)  # +1 bit open/closed corridor + split x
            + 0.3 * (2.0 * math.log2(6.5 / delta_m) + math.log2(7.0 / delta_m))
        )
        # Street side walls: n in {1,2,3} uniform -> log2(3); avg 2 walls in 11.8 m (unordered)
        H_street = math.log2(3) + (2.0 * math.log2(11.8 / delta_m) - math.log2(2.0))
        # Back side walls: n in {1,2,3,4} uniform -> log2(4)=2; avg 2.5 walls in 11.8 m (unordered)
        H_back = 2.0 + (2.5 * math.log2(11.8 / delta_m) - math.log2(math.factorial(2)))
        # Closets / baths: 1..3 per floor (avg 2), 0.5 closet (0.3m range, 4 sides) / 0.5 bath (0.7x0.9m range, 4 corners)
        H_cb = math.log2(3) + 2.0 * (1.0 + 0.5 * (2.0 + math.log2(0.3 / delta_m)) + 0.5 * (2.0 + math.log2(0.7 / delta_m) + math.log2(0.9 / delta_m)))
        # Room assignment / order permutations for selecting which rooms get closets/baths (~3 bits)
        H_assign = 3.0
        # Doorways: ~8 doors * log2(2.5 / delta_m) — separate note (plan_library excludes doors)
        H_walls_only = H_kind + H_cross + H_street + H_back + H_cb + H_assign
        H_doors = 8.0 * (1.0 + math.log2(2.5 / delta_m))  # pos + open/shut
        return dict(
            delta_m=delta_m,
            walls_only_bits=round(H_walls_only, 2),
            with_doors_bits=round(H_walls_only + H_doors, 2),
            components=dict(
                kind=round(H_kind, 2),
                cross=round(H_cross, 2),
                street_y=round(H_street, 2),
                back_y=round(H_back, 2),
                closets_baths=round(H_cb, 2),
                room_assign=round(H_assign, 2),
            ),
        )

    # 3. Empirical surviving wall information in G501-G505 scans (per-bin wall vs non-wall separation!)
    def scan_bin_stats(LV):
        place = dict(west=lambda q: q, east=lambda q: 15.0 - q, back=lambda q: Dp - q, front=lambda q: q)
        wall_vals, bg_vals = [], []
        for s, (x, G, E) in LV.items():
            ax = "x" if s in ("back", "front") else "y"
            W = [q for q in true_p if q[0] == ax]
            at = np.array([place[s](q[1]) for q in W])
            has = np.array([(x > q[2]) & (x < q[3]) & ~near_mask(x, q[4], 0.0) for q in W]) if W else np.zeros((0, len(x)), bool)
            order = np.array([(has & (at[:, None] < p - 0.02)).sum(0) for p in at]) if W else np.zeros((0, len(x)), int)
            dep = at[:, None] + dO + dI * order if W else np.zeros((0, len(x)))
            is_wall = np.zeros_like(E, dtype=bool)
            for k in range(len(W)):
                for i in np.flatnonzero(has[k]):
                    j = int(round((dep[k, i] - G[0]) / DG))
                    if 0 <= j < len(G):
                        is_wall[i, j] = True
            # Non-wall: at least 0.50 m away from any true wall at that x
            near_any = np.zeros_like(E, dtype=bool)
            for k in range(len(W)):
                for i in np.flatnonzero(has[k]):
                    near_any[i] |= np.abs(G - dep[k, i]) <= 0.50
            fin = np.isfinite(E)
            wall_vals.append(E[is_wall & fin])
            bg_vals.append(E[(~near_any) & fin])
        wv = np.concatenate(wall_vals)
        bv = np.concatenate(bg_vals)
        mu_w, sd_w = float(wv.mean()), float(wv.std())
        mu_b, sd_b = float(bv.mean()), float(bv.std())
        d_prime = (mu_w - mu_b) / math.sqrt(0.5 * (sd_w ** 2 + sd_b ** 2) + 1e-12)
        # Estimate effective independent wall-meters (since 1.5 m median smooth correlates along x)
        total_wall_m_4sides = float(len(wv) * 0.10)
        n_indep_seg = max(1.0, total_wall_m_4sides / 1.5)  # ~1.5 m correlation length from nanmedian(i-7:i+8)
        # Effective total SNR^2 and mutual info in Gaussian channel: I = 0.5 * log2(1 + n_eff * d'^2)
        snr_total_sq = n_indep_seg * (d_prime ** 2) if d_prime > 0 else 0.0
        I_gaussian_upper_bits = 0.5 * math.log2(1.0 + snr_total_sq)
        # Also naive per-segment binary channel capacity using signed d' (0 if d'<=0)
        # And empirical exact AUC
        # Subsample for fast AUC
        rng = np.random.default_rng(0)
        ws = wv if len(wv) < 2000 else rng.choice(wv, 2000, replace=False)
        bs = bv if len(bv) < 2000 else rng.choice(bv, 2000, replace=False)
        auc = float((ws[:, None] > bs[None, :]).mean() + 0.5 * (ws[:, None] == bs[None, :]).mean())
        return dict(
            n_wall_bins=int(len(wv)),
            total_wall_m_4sides=round(total_wall_m_4sides, 1),
            n_indep_1p5m_segs=round(n_indep_seg, 1),
            mu_wall_db=round(mu_w, 3),
            sd_wall_db=round(sd_w, 3),
            mu_bg_db=round(mu_b, 3),
            sd_bg_db=round(sd_b, 3),
            d_prime=round(d_prime, 3),
            bin_auc=round(auc, 3),
            est_gaussian_channel_bits=round(I_gaussian_upper_bits, 2),
        )

    return dict(
        library_log2_202_bits=round(H_library_bits, 2),
        villa_prior_entropy=[gen_entropy_bits(dm) for dm in (0.10, 0.20, 0.50)],
        raw_2row_stats=scan_bin_stats(LV_raw),
        clean_4row_stats=scan_bin_stats(LV_clean),
    )


def main():
    t0 = time.time()
    print("=== SEPARATE TRACK: KNOWN PLAN-LIBRARY MATCHING (G501-G505 ONLY) ===")
    print("Note: Requires user decision before counting toward main wall goal.")
    print("Pre-registered prediction: (a)+(b)+(c) pushes true plan into Top-5 on >= 4/5 villas (zero tuning on G504-G505).")
    print("Pre-registered kill criterion: median rank > 10 (or G503/G505 > 20).\n")

    # Pre-build the 200 shared generator candidate plans (G600..G799) ONCE
    cand_base = []
    for n in range(600, 800):
        g = VG.make(n)
        cand_base.append((n, g["WALLS"][4:], float(g["OUT"]["depth"])))
    print(f"Loaded {len(cand_base)} generator decoy plans (G600-G799) in {time.time() - t0:.1f}s\n")

    # Precompute level maps for all 5 villas, all sides, all available rows, k in (0, 3)
    villa_data = {}
    for v in VILLAS:
        tv = time.time()
        V = load_villa(v)
        Dp = float(V.OUT["depth"])
        dO = float(0.2 * (np.sqrt(V.HB_EPS * V.EPSF["out"]) - 1.0))
        dI = float(0.1 * (np.sqrt(V.HB_EPS * V.EPSF["in"]) - 1.0))
        true_p, C = build_candidates(V, Dp, cand_base)
        unit_ranges = get_unit_ranges(V, Dp)
        side_cache = {}
        avail_summary = {}
        for side in SIDES:
            avail_rows = []
            for row in ROWS4:
                fn = scan_path_for_row(v, side, row)
                if not os.path.exists(fn):
                    continue
                avail_rows.append(row)
                for k_svd in (0, 3):
                    res = compute_level_map(V, v, side, row, k_svd, unit_ranges)
                    if res is not None:
                        side_cache[(side, row, k_svd)] = res
            avail_summary[side] = avail_rows
        villa_data[v] = dict(V=V, Dp=Dp, dO=dO, dI=dI, true_p=true_p, C=C, cache=side_cache, avail=avail_summary)
        print(f"  Cached {v}: Dp={Dp:.2f}m, {len(true_p)} inner walls, rows={avail_summary} ({time.time() - tv:.1f}s)")

    # Fixed experiment matrix (NO tuning on G504-G505!)
    # Format: (name, rows, k_svd, mask_mode, row_mode, pre_bg_mean, opp_mode)
    CONFIGS = [
        ("baseline_raw_2row",       ROWS2, 0, "none", "mean",   True,  "none"),
        ("abl_a_mask_all_2row",     ROWS2, 0, "all",  "mean",   True,  "none"),
        ("abl_a_mask_old_2row",     ROWS2, 0, "old",  "mean",   True,  "none"),
        ("abl_b_svd3_2row",         ROWS2, 3, "none", "mean",   True,  "none"),
        ("abl_ab_mask_svd3_2row",   ROWS2, 3, "all",  "mean",   True,  "none"),
        ("abl_c_4row_mean",         ROWS4, 0, "none", "mean",   False, "none"),
        ("abl_c_4row_median",       ROWS4, 0, "none", "median", False, "none"),
        ("abl_c_4row_opp_mean",     ROWS4, 0, "none", "median", False, "mean"),
        ("abl_c_4row_opp_min",      ROWS4, 0, "none", "median", False, "min"),
        ("combined_4row_mean_opp",  ROWS4, 3, "all",  "mean",   False, "mean"),
        ("combined_4row_med_opp",   ROWS4, 3, "all",  "median", False, "mean"),
        ("combined_4row_med_noopp", ROWS4, 3, "all",  "median", False, "none"),
        ("combined_4row_min_opp",   ROWS4, 3, "all",  "min",    False, "min"),
        ("combined_4row_med_geom",  ROWS4, 3, "all",  "median", False, "geom"),
    ]

    results = {
        "track": "Separate Track (Known Building Plan - requires user decision before counting)",
        "villas": VILLAS,
        "dev_villas": DEV_VILLAS,
        "val_villas": VAL_VILLAS,
        "pre_registered_prediction": "Combining (a) exterior copy masking + (b) DORT SVD k=3 + (c) 4-row depth-consistency & 2D opposite-side agreement pushes the true plan into Top-5 on >= 4/5 villas (G501-G505), zero tuning on G504-G505.",
        "pre_registered_kill_criterion": "Median rank > 10 across G501-G505 (or G503/G505 > 20).",
        "configs": {},
        "controls": {},
        "entropy": {},
    }

    # Build LV maps once per config and score
    LV_store = {}
    print("\n=== RANK TABLE (out of 202 plans; lower = better) ===")
    header = f"{'config':26s} | {'G501':>5s} {'G502':>5s} {'G503':>5s} {'G504':>5s} {'G505':>5s} | {'med':>5s} {'<=5':>4s} | {'mean_margin':>11s} {'mean_z':>7s}"
    print(header)
    print("-" * len(header))
    for cfg in CONFIGS:
        cname, rows, k_svd, mask_mode, row_mode, pre_bg_mean, opp_mode = cfg
        per_v = {}
        ranks = []
        margins = []
        zs = []
        for v in VILLAS:
            vd = villa_data[v]
            LV = build_evidence(vd["V"], vd["cache"], rows, k_svd, mask_mode, row_mode, pre_bg_mean)
            LV_store[(cname, v)] = LV
            sc = score_candidates(vd["true_p"], vd["C"], LV, vd["Dp"], vd["dO"], vd["dI"], shift=0.0, opp_mode=opp_mode)
            per_v[v] = sc
            ranks.append(sc["rank"])
            margins.append(sc["margin_over_best_wrong_db"])
            zs.append(sc["z_score"])
        med_r = float(np.median(ranks))
        top5 = int(sum(1 for r in ranks if r <= 5))
        results["configs"][cname] = dict(
            params=dict(rows=list(rows), k_svd=k_svd, mask_mode=mask_mode, row_mode=row_mode, pre_bg_mean=pre_bg_mean, opp_mode=opp_mode),
            per_villa=per_v,
            median_rank=med_r,
            top5_count=top5,
            top1_count=int(sum(1 for r in ranks if r == 1)),
            mean_margin_db=round(float(np.mean(margins)), 3),
            mean_z=round(float(np.mean(zs)), 3),
        )
        print(f"{cname:26s} | {ranks[0]:5d} {ranks[1]:5d} {ranks[2]:5d} {ranks[3]:5d} {ranks[4]:5d} | {med_r:5.1f} {top5:2d}/5 | {np.mean(margins):+11.3f} {np.mean(zs):+7.3f}")

    # Mandatory controls: +2.5 m depth shift AND cyclic cross-villa scan swap
    print("\n=== MANDATORY CONTROLS (+2.5 m depth shift & cross-villa swap; chance ~101/202) ===")
    ctrl_configs = [
        ("baseline_raw_2row",      "none"),
        ("abl_ab_mask_svd3_2row",  "none"),
        ("combined_4row_mean_opp", "mean"),
        ("combined_4row_med_opp",  "mean"),
        ("combined_4row_min_opp",  "min"),
        ("combined_4row_med_geom", "geom"),
    ]
    for cname, opp_mode in ctrl_configs:
        shift_ranks = {}
        swap_ranks = {}
        for idx, v in enumerate(VILLAS):
            vd = villa_data[v]
            sc_sh = score_candidates(vd["true_p"], vd["C"], LV_store[(cname, v)], vd["Dp"], vd["dO"], vd["dI"], shift=2.5, opp_mode=opp_mode)
            shift_ranks[v] = sc_sh
            other_v = VILLAS[(idx + 1) % len(VILLAS)]
            sc_sw = score_candidates(vd["true_p"], vd["C"], LV_store[(cname, other_v)], vd["Dp"], vd["dO"], vd["dI"], shift=0.0, opp_mode=opp_mode)
            swap_ranks[v] = sc_sw
        sh_list = [shift_ranks[v]["rank"] for v in VILLAS]
        sw_list = [swap_ranks[v]["rank"] for v in VILLAS]
        results["controls"][cname] = dict(
            shift_2p5m=shift_ranks,
            shift_2p5m_median=float(np.median(sh_list)),
            cross_villa_swap=swap_ranks,
            cross_villa_swap_median=float(np.median(sw_list)),
        )
        print(f"  {cname:24s} | +2.5m shift: {sh_list} (med {np.median(sh_list):.1f}) | swap: {sw_list} (med {np.median(sw_list):.1f})")

    # Information-theoretic entropy vs surviving bits
    print("\n=== ENTROPY VS SURVIVING INTERIOR-WALL BITS ===")
    for v in VILLAS:
        vd = villa_data[v]
        ent = estimate_entropy_and_surviving_bits(
            vd["V"], vd["true_p"], LV_store[("combined_4row_med_opp", v)], LV_store[("baseline_raw_2row", v)],
            vd["Dp"], vd["dO"], vd["dI"],
        )
        results["entropy"][v] = ent
        r_raw = ent["raw_2row_stats"]
        r_cln = ent["clean_4row_stats"]
        print(
            f"  {v}: raw2 d'={r_raw['d_prime']:+.3f} AUC={r_raw['bin_auc']:.3f} (~{r_raw['est_gaussian_channel_bits']:.2f} bits) | "
            f"clean4 d'={r_cln['d_prime']:+.3f} AUC={r_cln['bin_auc']:.3f} (~{r_cln['est_gaussian_channel_bits']:.2f} bits)"
        )
    ex = results["entropy"]["G502"]
    print(f"  Library entropy log2(202) = {ex['library_log2_202_bits']:.2f} bits")
    for p in ex["villa_prior_entropy"]:
        print(f"  UAE villa prior (delta={p['delta_m']:.2f}m): walls_only={p['walls_only_bits']:.1f} bits, with_doors={p['with_doors_bits']:.1f} bits")

    # Detailed per-villa printout for primary combined_4row_med_opp and baseline
    print("\n=== DETAILED COMPARISON: baseline_raw_2row vs combined_4row_med_opp ===")
    for v in VILLAS:
        b = results["configs"]["baseline_raw_2row"]["per_villa"][v]
        c = results["configs"]["combined_4row_med_opp"]["per_villa"][v]
        print(
            f"  {v}: #{b['rank']:3d} (fit {b['fit_db']:+.2f}, margin {b['margin_over_best_wrong_db']:+.2f}, z {b['z_score']:+.2f}) "
            f"-> #{c['rank']:3d} (fit {c['fit_db']:+.2f}, best_wrong {c['best_wrong_db']:+.2f} [{c['best_wrong_id']}], "
            f"margin {c['margin_over_best_wrong_db']:+.2f} dB, z {c['z_score']:+.2f})"
        )

    # Save JSON
    os.makedirs(os.path.dirname(OUT_JSON), exist_ok=True)
    with open(OUT_JSON, "w") as f:
        json.dump(results, f, indent=2)
    print(f"\nSaved {OUT_JSON} (elapsed {time.time() - t0:.1f}s)")


if __name__ == "__main__":
    main()
