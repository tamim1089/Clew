"""Surface spray: put every radar echo on the surface it came from, as a LiDAR puts a dot where its beam hits.

Physics: at 1.6 to 4.8 GHz (wavelength 6 to 19 cm) walls are smooth, so they reflect like mirrors. A pair at heights
z_t and z_r, both on the walk line, sees a street-facing surface only at its specular point: x halfway between the two
elements and z = (z_t + z_r) / 2 (common-midpoint geometry, as in seismic reflection surveys, Mayne 1962). Each pass has
two element rows 0.4 m apart, so one pass gives three midpoint heights (z, z + 0.2, z + 0.4); the chest and pole walks
give 12 heights from 1.1 to 5.0 m.
Method: split each pass by midpoint height, form the facing-surface map M(x, y) for that height with O.mirror_map
(coherent per 5 cm specular bin and 2.5 m stretch), then pick surfaces along depth with O.detect (13 dB over the
column noise floor and 8 dB over its neighbours, rules fixed before this test). Every pick is one dot (x, y, z).
Check: against the villa model at each height. hit = true wall cells (5 cm of wall) with a dot within 0.10 m;
ghost = dots inside the house (y > 0.3) with no true wall within 0.15 m. Door test: where the 5 m wall has its doors.
Usage: python sim/lab/surface_spray.py   -> results/oneside/spray_A.json, app/data/spray_A.bin (float32 x, y, z, level, kind)
"""
import os, sys, json, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.dirname(HERE)]
import zlib
import numpy as np, oneside as O, villa as V

CF_MIN = float(os.environ.get("CF", "0"))              # coherence-factor gate; 0 = off (baseline)


def mirror_map_cf(P, dL, f0, tx, rx, ys, x_edges, walls, win=0.5):
    """O.mirror_map plus the coherence factor CF = |sum v|^2 / (n sum |v|^2) per cell (Mallart and Fink 1994):
    1 when every pair's echo adds in phase (a surface at its specular point), small for sidelobes and noise."""
    sid = O.stretch_ids(tx, rx); us, sinv = np.unique(sid, return_inverse=True)
    nx = len(x_edges) - 1; k = max(1, int(round(win / O.XBIN))); o = (k - 1) // 2
    M = np.zeros((nx, len(ys))); Mi = np.zeros((nx, len(ys)))
    box = lambda a: (lambda cs: cs[:, k:] - cs[:, :-k])(np.cumsum(np.pad(a, ((0, 0), (1, 0))), axis=1))
    for j, y in enumerate(ys):
        s = (y - tx[:, 1]) / (2 * y - tx[:, 1] - rx[:, 1])
        sp = tx + (rx - tx) * s[:, None]; sp[:, 1] = y
        L = (np.sqrt((rx[:, 0] - tx[:, 0]) ** 2 + (rx[:, 2] - tx[:, 2]) ** 2 + (2 * y - tx[:, 1] - rx[:, 1]) ** 2)
             + O.wall_extra(tx, sp, walls) + O.wall_extra(sp, rx, walls))
        v = O.sample(P, dL, f0, L[:, None])[:, 0]
        xb = np.digitize(sp[:, 0], x_edges) - 1; ok = (xb >= 0) & (xb < nx)
        acc = np.zeros((len(us), nx), np.complex128); np.add.at(acc, (sinv[ok], xb[ok]), v[ok])
        e = np.zeros((len(us), nx)); np.add.at(e, (sinv[ok], xb[ok]), np.abs(v[ok]) ** 2)
        n = np.zeros((len(us), nx)); np.add.at(n, (sinv[ok], xb[ok]), 1.0)
        pw = np.zeros((len(us), nx)); pi = np.zeros((len(us), nx))
        pw[:, o:o + nx - k + 1] = np.abs(box(acc)) ** 2; pi[:, o:o + nx - k + 1] = box(n) * box(e)
        M[:, j] = pw.sum(0); Mi[:, j] = pi.sum(0)
    return M, M / (Mi + 1e-300)


REPEAT = os.environ.get("REPEAT", "0") == "1"


BND_H = float(os.environ.get("BND_H", "2.5"))   # boundary wall height: an operator input (tape, or the pole row sees its top), not read from the model


def drop_repeats(det, M, z=None, yp=-3.0, side="front"):
    """Drop echoes that are copies of the facade echo (seismic multiple prediction, Verschuur 1992), with the shifts
    predicted from geometry the radar measures, not from the model villa.
    1. Facade to boundary reverberation: k * gap (minus the 0.17 m the imager adds behind the facade block), k = 1, 2.
       The gap comes from the data: per column, strongest cell in y -2.6 to -0.5 m (boundary) against the strongest in
       -0.3 to 0.3 m (facade), median over columns.
    2. Diffraction over the top edge of the boundary wall (round 8): panel -> top edge -> facade -> top edge -> panel,
       and the one-leg version. The edge runs parallel to the walk, so its echo is flat in x and looks like a wall
       behind the facade (simulated: bands at y 0.38 and 2.32 m for z 1.1 m). Shift = (L_edge - L_facade - 2 d_fac) / 2,
       with d = t (sqrt(eps) - 1) the extra path through one block wall, plus the same shifts + k * gap.
    A pick is dropped if a pick 3 dB stronger sits in the same column at y - shift, within 0.08 m (0.10 m for edge shifts)."""
    b = (ys > -2.6) & (ys < -0.5); fz = (ys > -0.3) & (ys < 0.3)
    gap = float(np.median(ys[fz][M[:, fz].argmax(1)] - ys[b][M[:, b].argmax(1)]))
    c = V.EXT_T * (np.sqrt(V.HB_EPS) - 1)
    if V.OUT: gap = float(np.median(ys[fz][M[:, fz].argmax(1)])) + V.GAPS[side] - 0.1 * (yp > V.BOUNDARY_Y)          # G401 on: the tape says how far the garden wall stands; the 0.1 m less is the frozen rule's own habit (1.9 for 2.0 m)
    elif yp > -2.0:                                  # antennas inside the garden wall: it stands behind them, at a distance the pole sets (BACK)
        gap = float(np.median(ys[fz][M[:, fz].argmax(1)])) - yp + float(os.environ.get("BACK", "0.1"))
    shifts = [(k * gap - cc, 0.08) for k in (1, 2) for cc in (0.0, c)]
    if z is not None:
        yb = -gap; dfac = c; dbnd = V.BND_T * (np.sqrt(V.HB_EPS) - 1)
        L0 = 2 * (0 - yp) + 2 * dbnd                                       # facade, both legs through the boundary wall
        for zt, zr in {(z, z), (z - 0.2, z + 0.2)}:
            st, sr = np.hypot(yb - yp, BND_H - zt), np.hypot(yb - yp, BND_H - zr)
            for L in (st + sr + 2 * (0 - yb), st + (0 - yb) + (0 - yp) + dbnd, sr + (0 - yb) + (0 - yp) + dbnd):
                e = (L - L0 - 2 * dfac) / 2
                shifts += [(e + k * gap - cc, 0.10) for k in (0, 1, 2) for cc in ((0.0,) if k == 0 else (0.0, c)) if e + k * gap - cc > 0.12]
    col = {}
    for i, y, lv in det:
        col.setdefault(i, []).append((y, lv))
    return [(i, y, lv) for i, y, lv in det
            if not any(lv0 > lv + 3 and any(abs((y - y0) - g) < tol for g, tol in shifts) for y0, lv0 in col[i])]


VCONS_MODE = int(os.environ.get("VCONS", "0")); VCONS = VCONS_MODE > 0
SHIFT_LO, SHIFT_HI = float(os.environ.get("SHIFT_LO", "0.10")), float(os.environ.get("SHIFT_HI", "0.30"))
STRIP = os.environ.get("STRIP", "0") == "1"
POL_BANDS = os.environ.get("POL_BANDS", "0") == "1"   # drop edge-like dots only in predicted boundary-top bands
POL_DB = float(os.environ.get("POL_DB", "0"))      # dual-pol walks: drop dots whose |VV/HH| exceeds this (dB); 0 = off
CF_LABEL = os.environ.get("CF_LABEL", f"{CF_MIN:g}")   # file-name label only (verify_tonight.py reads the _cf0.3 names); the gate is CF
DET_SNR = float(os.environ.get("DET_SNR", "13"))   # detector threshold over the column noise floor (dB); 13 = the fixed rule
POL_RESCUE = float(os.environ.get("POL_RESCUE", "0"))   # >0: a dot that fails the pol test stays if another height of the pass has a (pre-test) dot within this many m in y, +-1 x bin (furniture is tall, an edge copy moves with height)
WALL_DY = float(os.environ.get("WALL_DY", "0.087"))   # depth bias per interior wall crossed: t (sqrt(eps) - 1) for 0.10 m block, eps 3.5 (building prior, not read from the scene)


def strip_layers(det):
    """Layer stripping (08-B005): an echo from behind a wall arrives late by t (sqrt(eps) - 1) per crossing each way, so the
    imager puts it WALL_DY too deep per wall. Walls are runs at least 1 m long found in this same height's dots; each dot
    moves up by WALL_DY for every such run in front of it (0.3 m or more nearer, overlapping its x)."""
    runs = [sg for sg in O.segments(det, xc) if (sg[2] - sg[1]) + O.XBIN >= 1.0 and sg[0] > 0.3]
    fac = [sg for sg in O.segments(det, xc) if (sg[2] - sg[1]) + O.XBIN >= 1.0 and -0.3 <= sg[0] <= 0.3]
    bf = V.EXT_T * np.sqrt(V.HB_EPS)           # the facade's back face arrives t sqrt(eps) after its front face
    out = []
    for i, y, lv in det:
        n = sum(1 for yw, a, b, *_ in runs if yw < y - 0.3 and a - 1e-6 <= xc[i] <= b + 1e-6)
        # the imager applies the facade delay only to points beyond the block, so the block's own back face lands
        # t (sqrt(eps) - 1) = 0.17 m too deep (0.37 m instead of 0.20 m); put it back on the back face
        back = any(abs(y - (yf + bf)) <= 0.10 and a - 1e-6 <= xc[i] <= b + 1e-6 for yf, a, b, *_ in fac)
        out.append((i, y - n * WALL_DY - (V.EXT_T * (np.sqrt(V.HB_EPS) - 1) if back else 0.0), lv))
    return out


def vertical_check(det_z, dy=0.06, dx=1):
    """Keep a dot only if the pass's other single-row height sees a dot within dy in y and dx bins in x
    (moveout test, as seismic separates primaries from multiples by moveout: Hampson 1986).
    A vertical wall sits at the same y from every panel height; an echo off a horizontal edge (sill, lintel,
    slab edge, boundary top) or its repeat moves 0.13 to 0.22 m in y between rows 0.4 m apart (modelled).
    The cross-row height (middle) must be seen by both single-row heights."""
    zs = sorted(det_z); lo, hi = zs[0], zs[-1]
    ref = {z: {} for z in (lo, hi)}
    for z in (lo, hi):
        for i, y, lv in det_z[z]:
            ref[z].setdefault(i, []).append(y)
    near = lambda z, i, y: any(abs(y - y2) <= dy for j in range(i - dx, i + dx + 1) for y2 in ref[z].get(j, []))
    out = {}
    if VCONS_MODE == 2:
        # mode 2: drop a dot only when the other row has an echo SHIFTED by an edge moveout (SHIFT_LO to SHIFT_HI m) and
        # none at the same depth. A dot with no counterpart at all stays: low furniture is often seen only by the row
        # below its top (the row above gets a weak top-edge echo), so a missing partner is not evidence of a ghost.
        shifted = lambda z, i, y: any(SHIFT_LO <= abs(y - y2) <= SHIFT_HI for j in range(i - dx, i + dx + 1) for y2 in ref[z].get(j, []))
        for z in zs:
            others = [hi] if z == lo else [lo] if z == hi else [lo, hi]
            out[z] = [(i, y, lv) for i, y, lv in det_z[z] if not any(shifted(q, i, y) and not near(q, i, y) for q in others)]
        return out
    for z in zs:
        need = [hi] if z == lo else [lo] if z == hi else [lo, hi]
        out[z] = [(i, y, lv) for i, y, lv in det_z[z] if all(near(q, i, y) for q in need)]
    return out


OBJ = O.scene_objects(0.0, 3.5) + O.scene_objects(3.5, 7.0)
t0 = time.time(); rng = np.random.default_rng(1)
ys = np.arange(-2.6, 12.6, 0.02); xe = np.arange(-1.0, 16.0 + 1e-9, O.XBIN); xc = (xe[:-1] + xe[1:]) / 2
dots, per_h = [], {}
VIL = os.environ.get("VILLA", "A"); SUF = "_vB" if VIL == "B" else ""      # villa B is the held-out check
DOOR_Y = 4.25 if VIL == "B" else 5.0                                        # the wall whose door gaps are checked
CASES = os.environ.get("CASES", "A_bnd_dir,A_bnd_mast_dir").split(","); TAGC = os.environ.get("OUTTAG", "")
# hardware questions (GOALS.md D2, D4, D5): extra noise for fewer receive chains, band start, pose error on the imager only
NOISE_DB = float(os.environ.get("NOISE_DB", "0")); F_START = float(os.environ.get("F_START", "0")) * 1e9
POS_SIG = float(os.environ.get("POS_SIG", "0")); POS_DRIFT = float(os.environ.get("POS_DRIFT", "0"))


def pose_err(xm, rng_p, sig=POS_SIG, drift=POS_DRIFT, corr=0.3):
    """Pose error along the walk (m) in x, y, z for pair midpoints xm: smooth Gaussian error with correlation length corr
    and rms sig per axis, plus a drift of `drift` times the distance walked (along x and y)."""
    g = np.arange(xm.min() - 1, xm.max() + 1, 0.05); k = np.exp(-0.5 * (np.arange(-60, 61) * 0.05 / corr) ** 2)
    e = []
    for ax in range(3):
        n = np.convolve(rng_p.standard_normal(len(g)), k, "same"); n = n / (n.std() + 1e-12) * sig
        e.append(np.interp(xm, g, n) + (drift * (xm - xm.min()) if str(ax) in os.environ.get("DRIFT_AX", "01") else 0.0))
    return np.stack(e, 1)


for case in [c + SUF for c in CASES]:
    H, tx, rx, f = O.load(case)
    if F_START:
        keep = f >= F_START; H, f = H[..., keep], f[keep]
    DUAL = H.ndim == 3                                # walk.py POL=VH: (pair, [VV, HH], freq)
    O.STATICS[case], _ = O.facade_statics(H[:, 0] if DUAL else H, tx, rx, f, case)
    noisy = "noisy" in np.load(os.path.join(O.DATA, f"walk_{case}.npz")).files   # edge_clean output already carries the radar noise
    for zlo in O.passes_of(tx):
        m = O.pass_mask(tx, rx, zlo)
        if DUAL:   # each polarisation gets its own noise; the map is the power sum, the ratio tests each dot
            Pv, dL = O.profiles(O.add_noise(H[m][:, 0], f, O.t_eq(tx, m) * 10 ** (-NOISE_DB / 10), rng)[0], f)
            Ph, _ = O.profiles(O.add_noise(H[m][:, 1], f, O.t_eq(tx, m) * 10 ** (-NOISE_DB / 10), rng)[0], f); P = Pv
        else:
            Hn = H[m] if noisy else O.add_noise(H[m], f, O.t_eq(tx, m) * 10 ** (-NOISE_DB / 10), rng)[0]; P, dL = O.profiles(Hn, f)
        t, r = tx[m].copy(), rx[m].copy()
        if POS_SIG or POS_DRIFT:                     # the imager believes positions with pose error; the data came from the true ones
            pe = pose_err((t[:, 0] + r[:, 0]) / 2, np.random.default_rng([11, zlib.crc32(case.encode())] if os.environ.get("POS_OWN") == "1" else 11)); t += pe; r += pe     # POS_OWN=1: every walk has its own error
        zmid = np.round((tx[m][:, 2] + rx[m][:, 2]) / 2, 2)   # rows are fixed on the panel: group by nominal height, not the pose estimate
        det_z = {}; det_pre = {}; Ms = {}
        for z in np.unique(zmid):
            s = zmid == z
            if DUAL:
                Mv, CFv = mirror_map_cf(Pv[s], dL, f[0], t[s], r[s], ys, xe, O.walls_known(case))
                Mh, CFh = mirror_map_cf(Ph[s], dL, f[0], t[s], r[s], ys, xe, O.walls_known(case))
                M, CF = Mv + Mh, (CFv + CFh) / 2
            else:
                M, CF = mirror_map_cf(P[s], dL, f[0], t[s], r[s], ys, xe, O.walls_known(case))
            det = [(i, y, lv) for i, y, lv in O.detect(M, ys, snr_db=DET_SNR) if CF[i, int(round((y - ys[0]) / 0.02))] >= CF_MIN]
            det_pre[z] = det; Ms[z] = (M, t[s])
            if DUAL and POL_DB:
                # edge test (Kouyoumjian and Pathak 1974): a horizontal edge returns E parallel and E normal to it with
                # different strength, a wall or furniture face about equally. Threshold fixed before the run.
                iy = lambda y: int(round((y - ys[0]) / 0.02))
                edge = lambda i, y: abs(10 * np.log10((Mv[i, iy(y)] + 1e-30) / (Mh[i, iy(y)] + 1e-30))) > POL_DB
                if POL_BANDS:
                    # drop an edge-like dot only where an outside edge predicts a copy: the boundary-wall top seen over the
                    # wall (one leg or both legs), shift from the operator's wall height BND_H and the measured gap
                    yp = float(np.mean(t[s][:, 1])); yb = -2.0; dbnd = V.BND_T * (np.sqrt(V.HB_EPS) - 1); dfac = V.EXT_T * (np.sqrt(V.HB_EPS) - 1)
                    L0 = 2 * (0 - yp) + 2 * dbnd; band = []
                    for zt, zr in {(z, z), (z - 0.2, z + 0.2)}:
                        st, sr = np.hypot(yb - yp, BND_H - zt), np.hypot(yb - yp, BND_H - zr)
                        band += [(L - L0 - 2 * dfac) / 2 for L in (st + sr + 2 * (0 - yb), st + (0 - yb) + (0 - yp) + dbnd, sr + (0 - yb) + (0 - yp) + dbnd)]
                    det = [(i, y, lv) for i, y, lv in det if not (edge(i, y) and any(abs(y - e) <= 0.15 for e in band))]
                else:
                    det = [(i, y, lv) for i, y, lv in det if not edge(i, y)]
            det_z[z] = det
        if POL_RESCUE:
            for z in list(det_z):
                have = set((i, round(y, 2)) for i, y, lv in det_z[z])
                for i, y, lv in det_pre[z]:
                    if (i, round(y, 2)) not in have and any(abs(y - y2) <= POL_RESCUE for q in det_pre if q != z for j in (i - 1, i, i + 1) for _, y2, _l in [(a, b, c) for a, b, c in det_pre[q] if a == j]):
                        det_z[z].append((i, y, lv))
                det_z[z].sort()
        if REPEAT:
            for z in det_z:
                det_z[z] = drop_repeats(det_z[z], Ms[z][0], z if os.environ.get("EDGE", "0") == "1" else None, float(np.mean(Ms[z][1][:, 1])), next((s for s in ("west", "east", "back") if f"_{s}" in case), "front"))
        if VCONS:
            det_z = vertical_check(det_z)
        if STRIP:
            det_z = {z: strip_layers(d) for z, d in det_z.items()}
        for z in det_z:
            det = det_z[z]
            for i, y, lv in det:
                dots.append((xc[i], y, z, lv))
            # score this height against the model
            truth = O.facing_truth(xc, z); inside = (xc > 0.05) & (xc < 14.95)
            cells = [(i, w) for i in np.where(inside)[0] for w in truth[i]]
            got = {}
            for i, y, lv in det:
                got.setdefault(i, []).append(y)
            hit = np.mean([any(abs(y - w) <= 0.10 for y in got.get(i, [])) for i, w in cells]) if cells else float("nan")
            ins = [(i, y) for i, y, lv in det if y > 0.3 and inside[i]]
            on_obj = lambda x, y: any(bx[0] - 0.3 <= x <= bx[1] + 0.3 and bx[2] - 0.25 <= y <= bx[3] + 0.25 and bx[4] <= z + 0.3 and bx[5] >= z - 0.3 for _, bx in OBJ)
            ghost = np.mean([not any(abs(y - w) <= 0.15 for w in truth[i]) and not on_obj(xc[i], y) for i, y in ins]) if ins else float("nan")
            # the 5 m wall: x spans with a dot within 0.10 m of y = 5 at this height
            on5 = np.zeros(len(xc), bool)
            for i, y, lv in det:
                if abs(y - DOOR_Y) <= 0.10: on5[i] = True
            tr5 = np.array([DOOR_Y in w for w in truth])
            per_h[f"{z:.2f}"] = dict(walk=case, dots=len(det), hit=round(float(hit), 3), ghost=round(float(ghost), 3),
                                     wall5_seen_where_true=round(float(on5[tr5 & inside].mean()), 3) if (tr5 & inside).any() else None,
                                     wall5_seen_in_gaps=round(float(on5[~tr5 & inside].mean()), 3))
            objs_hit = sorted({nm for nm, bx in OBJ for i, y, lv in det if bx[0] - 0.3 <= xc[i] <= bx[1] + 0.3 and bx[2] - 0.25 <= y <= bx[3] + 0.25 and bx[4] <= z + 0.3 and bx[5] >= z - 0.3 and not nm.startswith("step")})
            per_h[f"{z:.2f}"]["objects_with_dots"] = objs_hit
            # per-wall coverage (14-B010): each true facing wall at this height, share of its x bins with a dot within 0.10 m
            per_h[f"{z:.2f}"]["per_wall"] = {f"{w:.2f}": round(float(np.mean([any(abs(y - w) <= 0.10 for y in got.get(i, []))
                                                  for i in np.where(inside)[0] if any(abs(w - v) < 1e-6 for v in truth[i])])), 3)
                                              for w in sorted({round(v, 2) for i in np.where(inside)[0] for v in truth[i]})}
            print(f"z {z:.2f}: {len(det)} dots, hit {hit:.2f}, ghost {ghost:.2f}, objects {objs_hit}, 5 m wall seen {per_h[f'{z:.2f}']['wall5_seen_where_true']} where it is,"
                  f" {per_h[f'{z:.2f}']['wall5_seen_in_gaps']} in its doors, {time.time() - t0:.0f} s", flush=True)

D = np.array(dots, np.float32)
lvl = np.clip((D[:, 3] + 60.0) / 60.0, 0, 1)                       # level: dB from the strongest echo, 60 dB range
out = np.stack([D[:, 0], D[:, 1], D[:, 2], lvl, np.zeros(len(D))], 1).astype(np.float32)
os.makedirs(os.path.join(O.ROOT, "app", "data"), exist_ok=True)
out.tofile(os.path.join(O.ROOT, "app", "data", f"spray_{VIL}{TAGC}_cf{CF_LABEL}{'_rep' if REPEAT else ''}.bin"))
json.dump(dict(status="simulated", villa=VIL, cf_min=CF_MIN, method=__doc__.split("Check:")[0].strip(), heights=per_h, n_dots=len(D),
               runtime_s=round(time.time() - t0)), open(os.path.join(O.RES, f"spray_{VIL}{TAGC}_cf{CF_LABEL}{'_rep' if REPEAT else ''}.json"), "w"), indent=1)
print(f"wrote {len(D)} dots in {time.time() - t0:.0f} s")
