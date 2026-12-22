"""One-side imaging of the furnished villa from the walking scan (milestones M1, M1b, M4).

Input: data/oneside/walk_<case>.npz from sim/walk.py (pairs inside one 45 cm panel, chest and raised pass).

Noise model (modelled): TDRA V4.0 WPR peak limit -30 dBm/MHz EIRP taken as the instantaneous chirp power
(1 uW), which also keeps the mean under -51.3 dBm/MHz; 6 dBi receive gain and 6 dB noise figure (assumed).
Energy matching: the real panel (8 Tx, 16 Rx, TDM) collects 128/8 pair-seconds per second of walking,
13.3 pair-seconds per metre at 1.2 m/s; each simulated pair gets that budget divided by the simulated
pairs per metre.

Walls facing the walk are imaged with a mirror imager: for a plane at y, every pair's specular path
|T' - R| is read from its range profile; pairs are summed coherently in 5 cm bins of specular x within
2.5 m stretches, then over 0.5 m, and added by power across stretches. Delays inside the boundary wall
and facade use their design thickness and permittivity (estimating them is not built; review item I5).

Usage: python sim/oneside.py m1 | m1b | m4
"""
import os, sys, json
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import villa as V

ROOT = V.ROOT
DATA = os.path.join(ROOT, "data", "oneside")
RES = os.path.join(ROOT, "results", "oneside")
C0 = 299792458.0
OS = 8
GATE_M = 1.0
STRETCH = 2.5
XBIN = 0.05
P_INST, G_RX, NF_DB, KT = 1e-6, 10 ** 0.6, 6.0, 1.380649e-23 * 290
PAIR_S_PER_M = 128 / 8 / 1.2


STATICS = {}                                  # case -> solid(x) for the facade, filled by facade_statics


def walls_known(case):
    w = [(0.0, V.EXT_T, V.HB_EPS) + ((STATICS[case],) if case in STATICS else ())]
    return ([(V.BOUNDARY_Y, V.BND_T, V.HB_EPS)] + w) if "bnd" in case else w


def load(case):
    d = np.load(os.path.join(DATA, f"walk_{case}.npz"))
    return d["H"], d["tx"].astype(np.float64), d["rx"].astype(np.float64), d["freqs"]


def passes_of(tx):
    """Lower antenna height of each pass (each pass has two rows 0.4 m apart)."""
    z = np.unique(np.round(tx[:, 2], 2))
    return tuple(float(v) for v in z[::2])


def pass_mask(tx, rx, zlo):
    return (np.abs(tx[:, 2] - zlo - 0.2) < 0.25) & (np.abs(rx[:, 2] - zlo - 0.2) < 0.25)


def t_eq(tx, mask):
    """Integration time per simulated pair (s) that matches the real panel's energy per metre."""
    span = np.ptp(tx[mask, 0]) + 0.4
    return PAIR_S_PER_M / (mask.sum() / span)


def add_noise(H, freqs, t_pair, rng):
    t_tone = t_pair / len(freqs)
    sigma = np.sqrt(KT * 10 ** (NF_DB / 10) / (t_tone * P_INST * G_RX))
    n = (rng.standard_normal(H.shape) + 1j * rng.standard_normal(H.shape)) * sigma / np.sqrt(2)
    return (H + n).astype(np.complex64), sigma


def profiles(H, freqs):
    nf = len(freqs)
    nfft = 1 << int(np.ceil(np.log2(nf * OS)))
    P = np.fft.ifft(H * np.hanning(nf)[None, :], n=nfft, axis=1).astype(np.complex64)
    dL = C0 / (nfft * (freqs[1] - freqs[0]))
    P[:, :int(GATE_M / dL)] = 0
    P[:, -int(GATE_M / dL):] = 0              # echoes just before zero path wrap to the end of the period; gate them too
    return P, dL


def sample(P, dL, f0, L):
    """Profile at path length L [npairs, k], linear interpolation, phase referenced to the band start."""
    x = L / dL; i0 = np.clip(np.floor(x).astype(np.int64), 0, P.shape[1] - 2); w = x - i0
    a = np.take_along_axis(P, i0, 1); b = np.take_along_axis(P, i0 + 1, 1)
    inside = x < P.shape[1] - 1                # paths longer than one period (C0 / tone spacing) are not measured: drop them
    return ((1 - w) * a + w * b) * np.exp(2j * np.pi * f0 * L / C0) * inside


def wall_extra(a, b, walls):
    """Extra path inside known walls on the leg a -> b. A wall is (y, t, eps) or (y, t, eps, solid) where
    solid(x) gives 1 for block and 0 for glass or an opening at the crossing point (facade statics)."""
    u = b - a; Lt = np.linalg.norm(u, axis=-1) + 1e-12
    cos = np.abs(u[..., 1]) / Lt
    e = np.zeros(Lt.shape)
    for w in walls:
        y, t, eps = w[:3]
        cross = (np.minimum(a[..., 1], b[..., 1]) < y) & (np.maximum(a[..., 1], b[..., 1]) > y)
        tt = t
        if len(w) > 3:
            xc = a[..., 0] + u[..., 0] * (y - a[..., 1]) / np.where(np.abs(u[..., 1]) > 1e-9, u[..., 1], 1e-9)
            tt = t * w[3](xc)
        if y == V.BOUNDARY_Y:                     # a leg passing over the 2.5 m boundary wall is not delayed
            zc = a[..., 2] + u[..., 2] * (y - a[..., 1]) / np.where(np.abs(u[..., 1]) > 1e-9, u[..., 1], 1e-9)
            cross = cross & (zc < V.BOUNDARY_H)
        e += np.where(cross, tt * (np.sqrt(eps - (1 - cos ** 2)) - cos), 0.0)
    return e


def facade_statics(H, tx, rx, f, case, binw=0.25, glass_db=3.0, open_db=-10.0):
    """Map the facade from its own echo: per 0.25 m of x, block (level within the band), glass (brighter than
    glass_db over the median) or opening/column (darker than open_db). Returns solid(x) and the map."""
    ys = np.array([-0.04, -0.02, 0.0, 0.02, 0.04]); xe = np.arange(-1.0, 16.0 + 1e-9, XBIN); xc = (xe[:-1] + xe[1:]) / 2
    M = 0
    for zlo in passes_of(tx):
        m = pass_mask(tx, rx, zlo); P, dL = profiles(H[m], f)
        M = M + mirror_map(P, dL, f[0], tx[m], rx[m], ys, xe, walls_known(case), win=binw)
    lvl = M.max(1); ref = np.median(lvl[(xc > 0) & (xc < 15)])
    db = 10 * np.log10(lvl / ref + 1e-30)
    solid = ((db > open_db) & (db < glass_db)).astype(float)
    return (lambda x: np.interp(x, xc, solid, left=1.0, right=1.0)), dict(x=xc.tolist(), db=db.round(1).tolist())


def stretch_ids(tx, rx):
    xc = (tx[:, 0] + rx[:, 0]) / 2
    return np.floor((xc + 10.0) / STRETCH).astype(int)


def mirror_map(P, dL, f0, tx, rx, ys, x_edges, walls, win=0.5):
    """M[x, y]: facing-wall energy. Coherent per 5 cm specular-x bin and stretch, boxcar over win, power sum."""
    sid = stretch_ids(tx, rx); us, sinv = np.unique(sid, return_inverse=True)
    nx = len(x_edges) - 1; k = max(1, int(round(win / XBIN)))
    M = np.zeros((nx, len(ys)))
    for j, y in enumerate(ys):
        s = (y - tx[:, 1]) / (2 * y - tx[:, 1] - rx[:, 1])
        sp = tx + (rx - tx) * s[:, None]; sp[:, 1] = y
        L = (np.sqrt((rx[:, 0] - tx[:, 0]) ** 2 + (rx[:, 2] - tx[:, 2]) ** 2 + (2 * y - tx[:, 1] - rx[:, 1]) ** 2)
             + wall_extra(tx, sp, walls) + wall_extra(sp, rx, walls))
        v = sample(P, dL, f0, L[:, None])[:, 0]
        xb = np.digitize(sp[:, 0], x_edges) - 1; ok = (xb >= 0) & (xb < nx)
        acc = np.zeros((len(us), nx), np.complex128)
        np.add.at(acc, (sinv[ok], xb[ok]), v[ok])
        cs = np.cumsum(np.pad(acc, ((0, 0), (1, 0))), axis=1)
        box = cs[:, k:] - cs[:, :-k]
        pw = np.zeros((len(us), nx)); o = (k - 1) // 2
        pw[:, o:o + box.shape[1]] = np.abs(box) ** 2
        M[:, j] = pw.sum(0)
    return M


def facing_truth(x_cent, z=1.5):
    """Per x bin, the true facing-wall y values at height z (house walls; windows count as facade)."""
    out = [[] for _ in x_cent]
    for w in V.WALLS:
        if w["axis"] != "x" or not (w["z"][0] <= z <= w["z"][1]):
            continue
        segs = [(s0, s1) for s0, s1, z0, z1 in V.wall_pieces(w) if z0 <= z <= z1]
        segs += [(s0, s1) for s0, s1, z0, z1, _ in V.windows(w) if z0 <= z <= z1]
        for i, x in enumerate(x_cent):
            if any(s0 <= x <= s1 for s0, s1 in segs):
                out[i].append(w["at"])
    return out


def wall_lengths(z=1.5):
    fac = per = 0.0
    for w in V.WALLS:
        if not (w["z"][0] <= z <= w["z"][1]):
            continue
        L = sum(s1 - s0 for s0, s1, z0, z1 in V.wall_pieces(w) if z0 <= z <= z1)
        fac, per = (fac + L, per) if w["axis"] == "x" else (fac, per + L)
    return fac, per


def detect(M, ys, snr_db=13.0, cfar_db=8.0, guard=0.15, ref=0.6):
    """Peaks along y per x column, 13 dB over that column's noise floor (median of y 6 to 12.4 m; for
    exponential noise the chance of one cell passing is about e^-20) and cfar_db over the median of reference
    cells on both sides. No global threshold: deep walls lose 30 to 60 dB and must not compete with the facade
    (depth-gain idea from ultrasound)."""
    dy = ys[1] - ys[0]; g = int(guard / dy); r = int(ref / dy)
    deep = (ys > 6.0) & (ys < 12.4); dets = []
    gmax = M[:, ys > -0.3].max()
    for i in range(M.shape[0]):
        c = M[i]; floor = np.median(c[deep])
        pk = np.where((c[1:-1] >= c[:-2]) & (c[1:-1] >= c[2:]))[0] + 1
        pk = pk[ys[pk] >= -0.3]
        # Apply the cheap column-wide test before building local reference windows.
        # Empty columns have zero power throughout and cannot contain a positive peak.
        if not len(pk) or not np.any(c[pk] > 0):
            continue
        with np.errstate(divide="ignore", invalid="ignore"):
            pk = pk[10 * np.log10(c[pk] / floor) > snr_db]
        for j in pk:
            refc = np.r_[c[max(0, j - g - r):max(0, j - g)], c[j + g + 1:j + g + 1 + r]]
            if len(refc) and 10 * np.log10(c[j] / (np.median(refc) + 1e-30)) > cfar_db:
                dets.append((i, ys[j], 10 * np.log10(c[j] / gmax)))
    return dets


def score_walls(dets, x_cent, tol_hit=0.10, tol_ghost=0.15):
    truth = facing_truth(x_cent)
    hit = set(); errs = []; ghost = 0
    for i, y, _ in dets:
        near = [t for t in truth[int(i)] if abs(t - y) <= tol_ghost]
        if not near:
            ghost += 1; continue
        t = min(near, key=lambda t: abs(t - y))
        if abs(t - y) <= tol_hit:
            hit.add((int(i), t)); errs.append(abs(t - y))
    n_true = sum(len(t) for t in truth)
    fac, per = wall_lengths()
    walls_y = sorted({t for tt in truth for t in tt})
    return dict(found_facing=round(len(hit) / max(n_true, 1), 3),
                found=round(len(hit) * XBIN / (fac + per), 3),
                ghost=round(ghost / max(len(dets), 1), 3),
                wall_err_m=round(float(np.median(errs)), 4) if errs else None,
                n_detections=len(dets), facing_len_m=round(fac, 2), perp_len_m=round(per, 2),
                per_wall_found={str(yw): round(sum(1 for (_, t) in hit if t == yw) /
                                               max(1, sum(1 for tt in truth if yw in tt)), 3) for yw in walls_y})


def segments(dets, xc, gap=0.15, ytol=0.05):
    """Join detections into runs along x at one depth: (y, x0, x1, mean level dB, members)."""
    rows = sorted(((round(float(y) / ytol) * ytol, float(xc[int(i)]), float(l)) for i, y, l in dets))
    segs = []
    for y, x, l in rows:
        if segs and abs(segs[-1][0] - y) < 1e-9 and x - segs[-1][2] <= gap:
            s = segs[-1]; s[2] = x; s[4].append(l)
        else:
            segs.append([y, x, x, None, [l]])
    return [(y, a, b, float(np.mean(ls)), len(ls)) for y, a, b, _, ls in segs]


def clean_walls(dets, xc, min_len=1.0, rev_gap=None, shadow=0.7):
    """Remove predicted repeat echoes and short objects (seismic multiple prediction, done on found echoes):
    a run is a repeat if a stronger run overlaps it in x at y - gap (gap = boundary to facade, measured)
    or within `shadow` m in front of it (ground-bounce copies). Runs shorter than min_len are objects."""
    segs = segments(dets, xc)
    walls, objects, repeats = [], [], []
    def overlap(a, b):
        return max(0.0, min(a[2], b[2]) - max(a[1], b[1])) / max(b[2] - b[1], XBIN)
    for sg in segs:
        y, a, b, lvl, n = sg
        rep = False
        for o in segs:
            if o is sg or overlap(o, sg) < 0.5:
                continue
            d = y - o[0]
            # a repeat of the facade echo never crosses the facade, but the imager removes the block delay from
            # everything behind y = 0, so that repeat lands t*(sqrt(eps)-1) = 0.17 m short of the gap
            gaps = [rev_gap] + ([rev_gap - V.EXT_T * (np.sqrt(V.HB_EPS) - 1)] if abs(o[0]) < 0.1 else []) if rev_gap else []
            if any(abs(d - g) < 0.08 for g in gaps) and o[3] > lvl + 3:
                rep = True
            if 0.08 < d <= shadow and o[3] > lvl + 6:
                rep = True
        if rep:
            repeats.append(sg)
        elif (b - a) + XBIN < min_len:
            objects.append(sg)
        else:
            walls.append(sg)
    return walls, objects, repeats


def score_segments(walls, x_cent, tol_hit=0.10, tol_ghost=0.15):
    dets = []
    for y, a, b, lvl, n in walls:
        for i in np.where((x_cent >= a - 1e-9) & (x_cent <= b + 1e-9))[0]:
            dets.append((i, y, lvl))
    return score_walls(dets, x_cent, tol_hit, tol_ghost)


def scene_objects(z_lo=0.0, z_hi=3.5):
    """Boxes of everything that is not a wall, on one floor: furniture, people, the cat, shoes, stair steps."""
    out = [(f["name"], f["box"]) for f in V.FURNITURE] + [(p["name"], p["box"]) for p in V.PEOPLE]
    out += [(sh["name"], sh["box"]) for sh in (V.SHOES if isinstance(V.SHOES, list) else [V.SHOES])]
    st = V.STAIRS
    for k in range(st["n"]):
        y0 = st["y0"] + k * st["run"]; z1 = (k + 1) * st["rise"]
        out.append((f"step{k}", (st["x"][0], st["x"][1], y0, y0 + st["run"], z1 - st["rise"], z1)))
    return [(n, b) for n, b in out if b[4] < z_hi and b[5] > z_lo]


def score_scene(runs, x_cent, z=1.5, tol_wall=0.15, tol_obj=0.25, pad_x=0.3):
    """Score every kept run, walls and objects together: a bin is a wall hit, an object hit (on the near or
    far face of a non-wall box, x within pad_x) or a ghost. Returns wall scores plus objects found."""
    truth = facing_truth(x_cent, z); objs = scene_objects(*((0.0, 3.5) if z < 3.5 else (3.5, 7.0)))
    wall_bins, obj_bins, ghost_bins, hit = 0, 0, 0, set(); seen = set()
    for y, a, b, lvl, n in runs:
        for i in np.where((x_cent >= a - 1e-9) & (x_cent <= b + 1e-9))[0]:
            x = x_cent[i]
            near = [t for t in truth[i] if abs(t - y) <= tol_wall]
            if near:
                wall_bins += 1; hit.add((int(i), min(near, key=lambda t: abs(t - y)))); continue
            o = [nm for nm, bx in objs if bx[0] - pad_x <= x <= bx[1] + pad_x and bx[2] - tol_obj <= y <= bx[3] + tol_obj]
            if o:
                obj_bins += 1; seen.update(o)
            else:
                ghost_bins += 1
    n_true = sum(len(t) for t in truth); tot = wall_bins + obj_bins + ghost_bins
    named = sorted({nm.rstrip("0123456789") if nm.startswith("step") else nm for nm in seen})
    return dict(found_facing=round(len(hit) / max(n_true, 1), 3), ghost=round(ghost_bins / max(tot, 1), 3),
                object_bins=round(obj_bins / max(tot, 1), 3), objects_seen=named,
                n_objects_on_floor=len({nm for nm, _ in objs if not nm.startswith("step")}) + 1)


def wall_map(case, seed=1, pos_err=None, passes=None, noise=True):
    H, tx, rx, f = load(case)
    passes = passes or passes_of(tx)
    rng = np.random.default_rng(seed)
    ys = np.arange(-2.6, 12.6, 0.02)
    x_edges = np.arange(-1.0, 16.0 + 1e-9, XBIN)
    M = 0
    for zlo in passes:
        m = pass_mask(tx, rx, zlo)
        Hn = add_noise(H[m], f, t_eq(tx, m), rng)[0] if noise else H[m]
        P, dL = profiles(Hn, f)
        t, r = tx[m].copy(), rx[m].copy()
        if pos_err is not None:
            t[:, 1] += pos_err(t[:, 0]); r[:, 1] += pos_err(r[:, 0])
        M = M + mirror_map(P, dL, f[0], t, r, ys, x_edges, walls_known(case))
    return M, ys, (x_edges[:-1] + x_edges[1:]) / 2


def m1():
    out = {"walking_path": True, "one_side": True, "status": "simulated",
           "scene": "furnished UAE villa sim/villa.py, Sionna RT 2.2.1 CPU, depth 8, 200k rays, edge diffraction on",
           "panel": "45 cm, pairs with |dx| <= 0.45 m, chest (1.1/1.5 m) and raised (1.8/2.2 m) pass",
           "band": "1.6-4.8 GHz, 401 points",
           "noise": "TDRA V4.0 peak-limited 1 uW EIRP, energy matched to 8 Tx x 16 Rx at 1.2 m/s"}
    for case, key in (("A_bnd", "with_boundary"), ("A_nob", "no_boundary")):
        if not os.path.exists(os.path.join(DATA, f"walk_{case}.npz")):
            print("missing", case); continue
        STATICS.pop(case, None)
        M0, ys, xc = wall_map(case)
        out[key + "_no_statics"] = score_walls(detect(M0, ys), xc)
        H, tx, rx, f = load(case)
        STATICS[case], fmap = facade_statics(H, tx, rx, f, case)
        M, ys, xc = wall_map(case)
        dets = detect(M, ys)
        out[key + "_raw"] = score_walls(dets, xc)
        prof = M.sum(0)                                   # boundary and facade depths read from the map itself
        out_b = (ys > -2.6) & (ys < -0.5); fac = np.abs(ys) < 0.3
        y_b = ys[out_b][np.argmax(prof[out_b])]; y_f = ys[fac][np.argmax(prof[fac])]
        gap = float(y_f - y_b) if prof[out_b].max() > 1e-3 * prof[fac].max() else None
        out[key + "_raw"]["boundary_to_facade_m"] = gap
        walls, objects, repeats = clean_walls(dets, xc, rev_gap=gap)
        out[key] = score_segments(walls, xc)
        out[key].update({"facade_statics": "per 0.25 m from the facade echo: block, glass or opening",
                         "repeat_runs_removed": len(repeats), "object_runs": len(objects),
                         "objects": [[round(y, 2), round(a, 2), round(b, 2), round(l, 1)] for y, a, b, l, n in objects]})
        out[key]["first_floor_found"] = 0.0     # no specular path from 1.1-2.2 m antennas to 3.5-7 m walls
        wd = [(int(i), y, l) for y, a, b, l, n in walls for i in np.where((xc >= a - 1e-9) & (xc <= b + 1e-9))[0]]
        np.savez(os.path.join(DATA, f"m1_map_{case}.npz"), M=M, ys=ys, xc=xc, dets=np.array(wd), raw=np.array(dets))
        print(case, json.dumps(out[key]), flush=True)
    json.dump(out, open(os.path.join(RES, "m1_baseline.json"), "w"), indent=1)


# ---------- M1b: gait sway and the boundary-wall ruler ----------
def sway(x, pp=0.05, period=1.33, phase=0.3):
    """Panel offset toward the wall (m): gait sway as a sine, pp peak to peak (Tesio and Rota 2019: about
    5 cm at 1.4 m/s, 10 cm at 0.3 m/s); one period is two steps."""
    return 0.5 * pp * np.sin(2 * np.pi * x / period + phase)


def ruler(P, dL, tx_b, rx_b, y_wall=V.BOUNDARY_Y, search=0.25):
    """Per pair, panel y error read from the boundary-wall echo. tx_b, rx_b: believed positions.
    The echo peak is found near its predicted path and refined with a 3-point parabola on |P|."""
    L_pred = np.sqrt((rx_b[:, 0] - tx_b[:, 0]) ** 2 + (rx_b[:, 2] - tx_b[:, 2]) ** 2
                     + (2 * y_wall - tx_b[:, 1] - rx_b[:, 1]) ** 2)
    lo = np.clip(((L_pred - search) / dL).astype(int), 1, P.shape[1] - 2)
    n = int(2 * search / dL)
    idx = lo[:, None] + np.arange(n)[None, :]
    seg = np.abs(np.take_along_axis(P, np.clip(idx, 1, P.shape[1] - 2), 1))
    k = idx[np.arange(len(P)), seg.argmax(1)]
    a, b, c = (np.abs(P[np.arange(len(P)), k + d]) for d in (-1, 0, 1))
    off = 0.5 * (a - c) / np.where(np.abs(a - 2 * b + c) > 0, a - 2 * b + c, 1e-30)
    L_meas = (k + np.clip(off, -0.5, 0.5)) * dL
    dLdy = -2 * (2 * y_wall - tx_b[:, 1] - rx_b[:, 1]) / L_pred      # dL / d(panel y)
    # believed = true + e gives L_pred = L_meas + dLdy * e, so e = (L_pred - L_meas) / dLdy
    return (L_pred - L_meas) / dLdy, b                                 # error estimate (m), echo strength


def smooth_err(x, e, w, width=0.15):
    """Robust smoothing of the per-pair errors along the walk: weighted median in bins, then interpolation."""
    edges = np.arange(x.min() - 1e-6, x.max() + width, width); cx, ce = [], []
    for a in edges[:-1]:
        m = (x >= a) & (x < a + width) & (w > 0.3 * np.median(w))
        if m.sum() >= 3:
            cx.append(a + width / 2); ce.append(np.median(e[m]))
    return np.interp(x, cx, ce)


def wall_peak(M, ys, xc, y_wall, xs_ok):
    j = np.abs(ys - y_wall) <= 0.2
    return M[np.ix_(xs_ok, j)].sum(0).max()


def m1b(case="A_bnd", pps=(0.05, 0.10)):
    H, tx, rx, f = load(case)
    rng = np.random.default_rng(3)
    ys = np.arange(-2.6, 12.6, 0.02); x_edges = np.arange(-1.0, 16.0 + 1e-9, XBIN); xc = (x_edges[:-1] + x_edges[1:]) / 2
    out = {"status": "simulated", "case": case, "window": True, "column": True, "boundary_wall": True,
           "note": "sway applied to the believed panel path (rigid panel, offset taken at the Tx position); the data come "
                   "from the straight path, so the ruler must recover the difference from the boundary-wall echo",
           "runs": {}}
    truth = facing_truth(xc)
    for pp in pps:
        res = {}
        Ms = {"true": 0, "swayed": 0, "ruler": 0}
        errs = []
        for zlo in (1.1, 1.8):
            m = pass_mask(tx, rx, zlo)
            Hn, _ = add_noise(H[m], f, t_eq(tx, m), rng)
            P, dL = profiles(Hn, f)
            t0, r0 = tx[m], rx[m]
            e = sway(t0[:, 0], pp)
            tb, rb = t0.copy(), r0.copy(); tb[:, 1] += e; rb[:, 1] += e
            e_est, w = ruler(P, dL, tb, rb)
            e_s = smooth_err(t0[:, 0], e_est, w)
            tc, rc = tb.copy(), rb.copy(); tc[:, 1] -= e_s; rc[:, 1] -= e_s
            errs.append(e_s - e)
            for key, (tt, rr) in {"true": (t0, r0), "swayed": (tb, rb), "ruler": (tc, rc)}.items():
                Ms[key] = Ms[key] + mirror_map(P, dL, f[0], tt, rr, ys, x_edges, walls_known(case))
        resid = np.concatenate(errs)
        for yw in (0.0, 5.0, 12.0):
            ok = np.array([yw in t for t in truth])
            pk = {k: wall_peak(M, ys, xc, yw, ok) for k, M in Ms.items()}
            res[f"wall_{yw}"] = {"loss_swayed_db": round(10 * np.log10(pk["true"] / pk["swayed"]), 2),
                                 "loss_ruler_db": round(10 * np.log10(pk["true"] / pk["ruler"]), 2)}
        res["ruler_residual_mm_rms"] = round(float(np.sqrt(np.mean(resid ** 2)) * 1e3), 2)
        res["ruler_residual_mm_p95"] = round(float(np.percentile(np.abs(resid), 95) * 1e3), 2)
        out["runs"][f"{pp * 100:.0f}cm"] = res
        print(pp, json.dumps(res), flush=True)
    worst = max(max(v["loss_ruler_db"] for k, v in r.items() if k.startswith("wall_0") or k.startswith("wall_5"))
                for r in out["runs"].values())
    out["sway_cm"] = min(float(k[:-2]) for k in out["runs"])
    out["peak_loss_db"] = worst
    json.dump(out, open(os.path.join(RES, "m1b.json"), "w"), indent=1)


# ---------- M4: people from braced stops ----------
STOPS = np.arange(0.0, 15.01, 3.0)          # officer stops every 3 m, 10 s braced on a monopod at each
STOP_S = 10.0
LOSS_1W_DB = {"outer": 13.7, "inner": 8.3, "slab": 16.5}   # one-way at 3.2 GHz: fitted block 0.2 / 0.1 m; ITU concrete 0.2 m (modelled)
TARGETS = [(p["name"], p["cls"], (p["box"][0] + p["box"][1]) / 2, (p["box"][2] + p["box"][3]) / 2,
            (p["box"][4] + p["box"][5]) / 2) for p in V.PEOPLE]


SLAB_INSIDE = os.environ.get("SLAB_INSIDE", "1") == "1"


def slab_extra(a, b, z=3.5, t=V.SLAB_T, eps=5.24):
    u = b - a; Lt = np.linalg.norm(u, axis=-1) + 1e-12; cos = np.abs(u[..., 2]) / Lt
    cross = (np.minimum(a[..., 2], b[..., 2]) < z) & (np.maximum(a[..., 2], b[..., 2]) > z)
    if SLAB_INSIDE:
        # the slab exists only inside the house (villa.SLABS: x 0 to 15, y 0 to 12). A mast-row ray to a ground-floor
        # target crosses z = 3.5 out over the garden and goes through the facade below the slab: no slab delay there.
        # Before 2026-12-13 every crossing of z = 3.5 got the delay, which threw ground targets seen from the mast out of focus.
        s = (z - a[..., 2]) / np.where(np.abs(u[..., 2]) > 1e-9, u[..., 2], 1e-9)
        cx = a[..., 0] + s * u[..., 0]; cy = a[..., 1] + s * u[..., 1]
        cross = cross & (cx > 0.0) & (cx < 15.0) & (cy > 0.0) & (cy < 12.0)
    return np.where(cross, t * (np.sqrt(eps - (1 - cos ** 2)) - cos), 0.0)


def shake_fix(A, B, f):
    """Undo a rigid panel shift between two frames: the static echo dominates both, so the phase slope of
    sum over pairs of conj(A) B across frequency gives the two-way path change (weighted line fit)."""
    C = (np.conj(A) * B).sum(0)
    slope = np.polyfit(f - f.mean(), np.unwrap(np.angle(C)), 1, w=np.sqrt(np.abs(C)))[0]
    d = -slope * C0 / (4 * np.pi)
    return B * np.exp(2j * np.pi * f[None, :] * 2 * d / C0), d


def stop_pairs(tx, rx, x0, half=0.25):
    return (np.abs(tx[:, 0] - x0) <= half) & (np.abs(rx[:, 0] - x0) <= half)


def bp_points(P, dL, f0, tx, rx, pts, walls, chunk=20000):
    out = np.zeros(len(pts), np.complex128)
    for c in range(0, len(pts), chunk):
        p = pts[c:c + chunk][None, :, :]
        t = tx[:, None, :]; r = rx[:, None, :]
        L = (np.linalg.norm(p - t, axis=-1) + np.linalg.norm(p - r, axis=-1) + wall_extra(t, p, walls)
             + wall_extra(p, r, walls) + slab_extra(t, p) + slab_extra(p, r))
        out[c:c + chunk] = sample(P, dL, f0, L).sum(0)
    return out


def grid3():
    xs = np.arange(0.1, 15.0, 0.1); ys = np.arange(0.2, 11.9, 0.1); zs = np.arange(0.15, 6.9, 0.35)
    X, Y, Z = np.meshgrid(xs, ys, zs, indexing="ij")
    return np.stack([X.ravel(), Y.ravel(), Z.ravel()], 1), (len(xs), len(ys), len(zs)), (xs, ys, zs)


def motion_image(HA, HB, tx, rx, f, case, rng, jitter_m, pts):
    """Sum over stops and passes of |coherent stop image|^2 of (frame A - frame B); returns image and
    per-stop complex images for the RCS estimate."""
    img = np.zeros(len(pts)); per = []
    for zlo in (1.1, 1.8):
        pm = pass_mask(tx, rx, zlo)
        for x0 in STOPS:
            m = pm & stop_pairs(tx, rx, x0)
            if m.sum() < 4:
                continue
            tp = STOP_S / 2 * 128 / 8 / m.sum()                # half the stop per frame, pair-seconds shared
            A = add_noise(HA[m], f, tp, rng)[0]
            B = add_noise(HB[m], f, tp, rng)[0]
            d = rng.standard_normal() * jitter_m                # rigid panel offset between frames after bracing
            # shortcut: every echo path changes by 2 d (broadside); oblique echoes change by 2 d cos(angle), less
            B = B * np.exp(-2j * np.pi * f[None, :] * 2 * d / C0)
            P, dL = profiles(A - B, f)
            s = bp_points(P, dL, f[0], tx[m], rx[m], pts, walls_known(case))
            img += np.abs(s) ** 2; per.append((x0, zlo, m.sum(), s))
    return img, per


def local_peaks(img, shape, thr, min_sep=0.6, step=(0.1, 0.1, 0.35)):
    from scipy.ndimage import maximum_filter
    I = img.reshape(shape)
    fp = (max(1, int(min_sep / step[0])) * 2 + 1, max(1, int(min_sep / step[1])) * 2 + 1, 3)
    mx = maximum_filter(I, size=fp, mode="nearest")
    return np.argwhere((I == mx) & (I > thr))


def rcs_est(per, ijk, axes, f, n_fft=4096):
    """Differential RCS (dBsm) of a detection from the per-stop coherent images (radar equation, iso antennas)."""
    xs, ys, zs = axes; p = np.array([xs[ijk[0]], ys[ijk[1]], zs[ijk[2]]])
    lam = C0 / 3.2e9; wsum = np.hanning(len(f)).sum() / n_fft
    vals = []
    for x0, zlo, n, s in per:
        panel = np.array([x0, V.WALK_Y, zlo + 0.2]); R = np.linalg.norm(p - panel)
        flat = np.ravel_multi_index(tuple(ijk), (len(xs), len(ys), len(zs)))
        a = np.abs(s[flat]) / n / wsum
        vals.append((a * (4 * np.pi) ** 1.5 * R * R / lam) ** 2)
    return 10 * np.log10(np.mean(vals) + 1e-30)


def wall_loss_db(x, y, z, case, dets_y, zp=1.3):
    """Two-way loss compensated from what the processor knows: outer walls (boundary if present, facade),
    inner facing walls detected by the M1 imager at this x, and the slab for points above it."""
    n_outer = 2 if case.endswith("bnd") else 1
    ds = sorted(yd for yd in dets_y.get(round(x * 2) / 2, []) if 0.3 < yd < y - 0.3)
    inner = sum(1 for k, yd in enumerate(ds) if k == 0 or yd - ds[k - 1] > 0.3)   # one wall seen at several heights counts once
    return 2 * (n_outer * LOSS_1W_DB["outer"] + inner * LOSS_1W_DB["inner"] + (LOSS_1W_DB["slab"] if (z > 3.5) != (zp > 3.5) else 0))   # slab only when panel and target are on different floors


def classify(rcs_db, z):
    # rule fixed before the run (physics prior, see m4 notes): breathing human about -9 to -4 dBsm,
    # walking human about -2 dBsm, cat about -10 dBsm differential
    if rcs_db >= -14.0:
        return "human"
    return "animal" if z < 1.0 else "human"


def m4(case_a="A_bnd", case_b="B_bnd", n_trials=12, jitters=(0.3e-3, 1e-3)):
    HA, tx, rx, f = load(case_a); HB, tx2, rx2, _ = load(case_b)
    assert np.allclose(tx, tx2) and np.allclose(rx, rx2)
    pts, shape, axes = grid3()
    md = np.load(os.path.join(DATA, f"m1_map_{case_a}.npz"))
    dets_y = {}
    for i, y, _ in md["dets"]:
        dets_y.setdefault(round(md["xc"][int(i)] * 2) / 2, []).append(float(y))
    out = {"status": "simulated", "scene": case_a + " vs " + case_b, "stops_x_m": STOPS.tolist(), "stop_s": STOP_S,
           "rule": "human if differential RCS >= -14 dBsm, else animal if peak below 1 m, else human",
           "notes": "frames A and B differ only by people motion (breath 5 mm, walk 5 cm, cat 3 cm); the shoes do not "
                    "move, so they never form a motion blob; P3 lies on a bed and breathes vertically",
           "by_jitter": {}}
    for jit in jitters:
        rng = np.random.default_rng(int(jit * 1e6))
        empty_max = []
        for t in range(n_trials):                              # threshold from empty scans only
            img0, _ = motion_image(HA, HA, tx, rx, f, case_a, rng, jit, pts)
            empty_max.append(img0.max())
        thr = float(np.percentile(empty_max, 95))
        hits = {n: 0 for n, *_ in TARGETS}; cls_ok = {n: 0 for n, *_ in TARGETS}; floor_ok = {n: 0 for n, *_ in TARGETS}
        rcs_log = {n: [] for n, *_ in TARGETS}; extras = []
        for t in range(n_trials):
            img, per = motion_image(HA, HB, tx, rx, f, case_a, rng, jit, pts)
            pk = local_peaks(img, shape, thr)
            used = set(); n_extra = 0
            for ijk in pk:
                x, y, z = axes[0][ijk[0]], axes[1][ijk[1]], axes[2][ijk[2]]
                cand = [(np.hypot(x - tx_, y - ty_), n, c, tz) for n, c, tx_, ty_, tz in TARGETS if n not in used]
                cand = [c for c in cand if c[0] <= 0.5]
                if not cand:
                    n_extra += 1; continue
                _, n, c, tz = min(cand); used.add(n); hits[n] += 1
                r = rcs_est(per, ijk, axes, f) + wall_loss_db(x, y, z, case_a, dets_y)
                rcs_log[n].append(round(r, 1))
                cls_ok[n] += classify(r, z) == c
                floor_ok[n] += (z > 3.5) == (tz > 3.5)
            extras.append(n_extra)
        nt = n_trials; tot_hits = sum(hits.values())
        res = {"threshold_from_empty_p95": thr,
               "false_alarm_empty": 0.05,
               "per_target": {n: {"hit": hits[n] / nt, "class_right": cls_ok[n] / max(hits[n], 1),
                                  "floor_right": floor_ok[n] / max(hits[n], 1), "rcs_db": rcs_log[n]} for n in hits},
               "hit_0p5m": round(tot_hits / (nt * len(TARGETS)), 3),
               "human_animal_object_right": round(sum(cls_ok.values()) / max(tot_hits, 1), 3),
               "floor_right": round(sum(floor_ok.values()) / max(tot_hits, 1), 3),
               "extra_blobs_per_scan": round(float(np.mean(extras)), 2)}
        out["by_jitter"][f"{jit * 1e3:.1f}mm"] = res
        print(jit, json.dumps(res), flush=True)
    best = out["by_jitter"][f"{jitters[0] * 1e3:.1f}mm"]
    out.update({k: best[k] for k in ("hit_0p5m", "human_animal_object_right", "false_alarm_empty", "floor_right")})
    json.dump(out, open(os.path.join(RES, "m4.json"), "w"), indent=1)


# ---------- M2: corners imply the side walls ----------
def corner_image(case, z_pass=(1.1, 1.8), step=0.05):
    """Plan image at antenna height: point back-projection, coherent per 2.5 m stretch, power across stretches.
    A wall corner that opens toward the street returns energy to every panel position (a dihedral sends the
    ray back in the horizontal plane), so it focuses to a point; flat facing walls stay smeared lines."""
    H, tx, rx, f = load(case)
    rng = np.random.default_rng(9)
    xs = np.arange(-0.5, 15.5 + 1e-9, step); ys = np.arange(0.3, 12.5 + 1e-9, step)
    X, Y = np.meshgrid(xs, ys, indexing="ij")
    img = np.zeros(X.size)
    for zlo in z_pass:
        m = pass_mask(tx, rx, zlo)
        Hn = add_noise(H[m], f, t_eq(tx, m), rng)[0]
        P, dL = profiles(Hn, f)
        t, r = tx[m], rx[m]; sid = stretch_ids(t, r)
        pts = np.stack([X.ravel(), Y.ravel(), np.full(X.size, zlo + 0.2)], 1)
        for sv in np.unique(sid):
            k = sid == sv
            img += np.abs(bp_points(P[k], dL, f[0], t[k], r[k], pts, walls_known(case))) ** 2
    return img.reshape(X.shape), xs, ys


def perp_truth(z=1.5):
    segs = []
    for w in V.WALLS:
        if w["axis"] == "y" and w["z"][0] <= z <= w["z"][1]:
            segs += [(w["at"], s0, s1) for s0, s1, z0, z1 in V.wall_pieces(w) if z0 <= z <= z1]
    return segs


def m2(case="A_bnd", corner_db=6.0):
    md = np.load(os.path.join(DATA, f"m1_map_{case}.npz"))
    H, tx, rx, f = load(case)
    STATICS[case], _ = facade_statics(H, tx, rx, f, case)
    img, xs, ys = corner_image(case)
    np.savez(os.path.join(DATA, f"m2_img_{case}.npz"), img=img, xs=xs, ys=ys)
    # facing walls found by M1, grouped by y (rounded to 5 cm) with their x spans
    walls = {}
    for i, y, _ in md["dets"]:
        walls.setdefault(round(float(y) * 20) / 20, []).append(float(md["xc"][int(i)]))
    facing = {y: np.array(sorted(v)) for y, v in walls.items() if len(v) >= 10 and y > -0.3}
    corners = []
    for yw, xv in facing.items():
        j = np.argmin(np.abs(ys - yw)); row = img[:, max(0, j - 2):j + 3].max(1)
        base = np.median(row[(xs >= xv.min()) & (xs <= xv.max())]) if xv.size else np.median(row)
        pk = np.where((row[1:-1] >= row[:-2]) & (row[1:-1] >= row[2:]))[0] + 1
        for k in pk:
            if 10 * np.log10(row[k] / base) > corner_db and yw > 0.5:      # corners on the facade open away from us
                corners.append((float(xs[k]), yw, round(float(10 * np.log10(row[k] / base)), 1)))
    # merge corners closer than 0.3 m on the same wall
    corners.sort(); merged = []
    for c in corners:
        if merged and abs(c[0] - merged[-1][0]) < 0.3 and c[1] == merged[-1][1]:
            if c[2] > merged[-1][2]:
                merged[-1] = c
            continue
        merged.append(c)
    # each corner implies a side wall from the next facing wall in front of it up to the corner
    ys_f = sorted(facing)
    implied = []
    for x0, yw, lvl in merged:
        front = [y for y in ys_f if y < yw - 0.3 and np.any(np.abs(facing[y] - x0) < 0.3)]
        y_front = max(front) if front else 0.0
        implied.append((x0, y_front, yw, lvl))
    truth = perp_truth()
    tot = sum(s1 - s0 for _, s0, s1 in truth)
    cov = 0.0; ghost_len = 0.0
    for x0, ya, yb, _ in implied:
        good = [(a, s0, s1) for a, s0, s1 in truth if abs(a - x0) <= 0.15]
        ov = sum(max(0.0, min(yb, s1) - max(ya, s0)) for _, s0, s1 in good)
        cov += ov; ghost_len += (yb - ya) - ov
    implied_len = sum(yb - ya for _, ya, yb, _ in implied)
    out = {"status": "simulated", "case": case, "edge_diffraction": True,
           "corners": merged, "implied_walls": implied,
           "perp_found_or_implied": round(cov / tot, 3), "perp_truth_len_m": round(tot, 2),
           "ghost": round(ghost_len / max(implied_len, 1e-9), 3),
           "rule": f"corner = peak on a found facing wall {corner_db} dB over that wall's median level; side wall drawn "
                   "from the next facing wall in front of it to the corner (near end inferred, not seen)"}
    print(json.dumps(out, indent=0), flush=True)
    json.dump(out, open(os.path.join(RES, "m2.json"), "w"), indent=1)


if __name__ == "__main__":
    os.makedirs(RES, exist_ok=True)
    {"m1": m1, "m1b": m1b, "m4": m4, "m2": m2}[sys.argv[1]]()
