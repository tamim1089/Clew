"""M4 people test with the same physics, data and rule as oneside.m4, restructured for speed (simulated).

oneside.m4 recomputes every path length through every wall for each of its 576 noisy images (11.5 s each,
82% of it path lengths; measured). Path lengths do not depend on the noise, so here they are computed once per
stop and pass and reused for every trial (levers 12 and 22), and the 12 stop-passes run on separate cores.
Noise for each (jitter, kind, trial, pass, stop) comes from its own seed, so any single image can be rebuilt.

Usage: python sim/lab/people_fast.py check   # one stop, old code path against new, same noise
       python sim/lab/people_fast.py run     # writes results/oneside/m4.json
"""
import os, sys, json, time
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import numpy as np, oneside as O
from multiprocessing import Pool

N_TRIALS, CHUNK = 12, 40000
JITTERS = tuple(float(v) for v in os.environ.get("JITTERS", "0.3e-3,1e-3").split(","))
SHAKEFIX = os.environ.get("SHAKEFIX") == "1"   # estimate and undo the panel shift from the static echo
TAGP = os.environ.get("PTAG", "")           # e.g. _mast5_diffr: frames walk_A_bnd<TAG> and walk_B_bnd<TAG>
HA, TX, RX, F = O.load("A_bnd" + TAGP); HB = O.load("B_bnd" + TAGP)[0]
LAGS = int(os.environ.get("LAGS", "1"))      # 2: Martone et al. 2011 multi-lag, min over |B - A| and |B - C| (frame C from walk.py)
HC = O.load("C_bnd" + TAGP)[0] if LAGS == 2 else None
FLOORM = os.environ.get("FLOORM") == "1"     # floor by measured vs predicted pole/chest ratio (floor_model)
CIRCLE = os.environ.get("CIRCLE") == "1" and LAGS == 2   # RCS from the three-frame circle fit, class rule classify3
V2 = os.environ.get("V2") == "1"            # one blob per person (wide z footprint), extent-based class, diagnostics
PTS, SHAPE, AXES = O.grid3()
WALLS = O.walls_known("A_bnd")
GOOD = np.ones(len(HA), bool)
if os.environ.get("DROP_MISS") == "1":
    # Simulator repair, not radar processing: echoes shorter than 5.5 m come from outside the house and are the same in
    # both frames. Where the ray tracer found an outside path in one frame and missed it in the other (a sampling miss,
    # 21 to 33 pairs of 7512), the pair is left out of both frames. Real hardware has no such miss.
    _PA, _dL = O.profiles(HA, F); _PD = O.profiles(HA - HB, F)[0]; _L = np.arange(_PA.shape[1]) * _dL
    GOOD = (abs(_PD[:, _L < 5.5]) ** 2).sum(1) <= 1e-3 * np.median((abs(_PA) ** 2).sum(1))
    if LAGS == 2:
        GOOD &= (abs(O.profiles(HA - HC, F)[0][:, _L < 5.5]) ** 2).sum(1) <= 1e-3 * np.median((abs(_PA) ** 2).sum(1))
    print(f"DROP_MISS: {int((~GOOD).sum())} of {len(GOOD)} pairs left out (tracer missed an outside echo in one frame)", flush=True)
    del _PA, _PD


def peaks_v2(img, thr, xy_sep=0.6, z_sep=1.4):
    """Local maxima with a footprint of +-xy_sep in x and y and +-z_sep in z: one blob per person per floor
    (a standing person spans 1.75 m, more than the 0.35 m z step; floors are 3.5 m apart)."""
    from scipy.ndimage import maximum_filter
    I = img.reshape(SHAPE); fp = (2 * int(xy_sep / 0.1) + 1, 2 * int(xy_sep / 0.1) + 1, 2 * int(z_sep / 0.35) + 1)
    return np.argwhere((I == maximum_filter(I, size=fp, mode="nearest")) & (I > thr))


def extent(img, ijk, r=(15, 15, 6)):
    """Size of the blob: the connected region above a quarter of its peak (-6 dB) within 1.5 m in x, y and 2.1 m in z.
    Returns (horizontal extent m, vertical extent m, top height m)."""
    from scipy.ndimage import label
    I = img.reshape(SHAPE); lo = [max(0, ijk[a] - r[a]) for a in range(3)]
    sub = I[tuple(slice(lo[a], ijk[a] + r[a] + 1) for a in range(3))] >= I[tuple(ijk)] / 4
    lab, _ = label(sub); idx = np.argwhere(lab == lab[tuple(ijk[a] - lo[a] for a in range(3))])
    exy = max(np.ptp(idx[:, 0]), np.ptp(idx[:, 1])) * 0.1 + 0.1; ez = np.ptp(idx[:, 2]) * 0.35 + 0.35
    return float(exy), float(ez), float(AXES[2][lo[2] + idx[:, 2].max()])


def floor_up(per, ijk):
    """Floor by which pass hears the target's column louder (rule fixed before the run, 2026-12-13): a ground-floor
    target is in direct view of the lower rows; an upstairs one reaches them only through the slab (17 to 51 dB one way,
    audit 03-B001), while the upper rows see it through the first-floor facade. Two rows 0.4 m apart cannot fix height
    (grating lobes every 0.23 in sin(elevation) at 3.2 GHz), so the peak's own z is not used."""
    passes = sorted({zl for _, zl, _, _ in per})
    col = [np.ravel_multi_index((int(ijk[0]), int(ijk[1]), k), SHAPE) for k in range(SHAPE[2])]
    E = {zl: max(sum(float(abs(s[c]) ** 2) for _, z2, _, s in per if z2 == zl) for c in col) for zl in passes}
    return E[passes[-1]] > E[passes[0]]


RELTHR = [float(v) for v in os.environ["RELTHR"].split(",")] if os.environ.get("RELTHR") else None   # "K,R": drop a peak K dB under a kept peak within R m (exploratory, 2026-12-14)
STOPSUP = [float(v) for v in os.environ["STOPSUP"].split(",")] if os.environ.get("STOPSUP") else None   # "N,F": keep a peak heard by N stops at F x their empty power (exploratory, 2026-12-14)
CONSIST = os.environ.get("CONSIST") == "1"   # drop a peak whose floor_model floor disagrees with its own height (exploratory, 2026-12-14)
PATTERN = os.environ.get("PATTERN") == "1"   # take the panel's two-way element pattern out of RCS and floor predictions (2026-12-14)
EL_MAX = float(os.environ.get("EL_MAX", "90"))   # no "animal" call when the weighted look-down angle exceeds this (deg)


def pat_db(x0, zp, x, y, z):
    """One-way loss (dB) of the 3GPP TR 38.901 element (65 deg beams, 30 dB floor) of a panel at (x0, walk, zp) looking
    along +y (YAW env turns it toward +x, as in walk.py) toward (x, y, z). 0 when PATTERN is off."""
    if not PATTERN:
        return 0.0
    dx, dy, dz = x - x0, y - O.V.WALK_Y, z - zp
    el = np.degrees(np.arctan2(dz, np.hypot(dx, dy))); az = np.degrees(np.arctan2(dx, dy)) - float(os.environ.get("YAW", "0"))
    return min(min(12 * (el / 65) ** 2, 30) + min(12 * (az / 65) ** 2, 30), 30)


def line_loss_db(x0, zp, x, y, z, dets_y):
    """Two-way loss (dB) along the straight line from the panel (x0, walk, zp) to (x, y, z), from what the processor
    knows: the boundary wall only if the line passes it below its top, the facade, the slab only where the line
    crosses 3.5 m inside the house footprint, and the inner walls the M1 imager found at this x."""
    L = O.LOSS_1W_DB; yw = O.V.WALK_Y; n = 0.0
    zb = zp + (z - zp) * (O.V.BOUNDARY_Y - yw) / (y - yw)
    n += L["outer"] if zb < O.V.BOUNDARY_H else 0.0
    n += L["outer"]
    if (z - 3.5) * (zp - 3.5) < 0:
        t = (3.5 - zp) / (z - zp); yc, xc = yw + t * (y - yw), x0 + t * (x - x0)
        n += L["slab"] if (0 <= yc <= 12 and 0 <= xc <= 15) else 0.0
    ds = sorted(yd for yd in dets_y.get(round(x * 2) / 2, []) if 0.3 < yd < y - 0.3)
    n += L["inner"] * sum(1 for k, yd in enumerate(ds) if k == 0 or yd - ds[k - 1] > 0.3)
    return 2 * n


def floor_model(per, ijk, dets_y, noise_per, z):
    """Floor by the pole-to-chest energy ratio compared with the ratio the wall model predicts for each floor (rule
    fixed before the point-body run, 2026-12-14). The older floor_up called a target upstairs whenever the pole rows
    heard it louder, but the pole rows look over the 2.5 m boundary wall that the chest rows must cross, so ground-
    floor targets also sound louder from the pole. Hypotheses: ground z 0.9 m, upstairs z 4.3 m. Each pass's column
    energy has its noise floor (empty scans at the same voxels) taken off; if either pass is under 3x its floor the
    ratio says nothing, and the floor comes from the image height instead (across 1.6 to 4.8 GHz the two pole rows
    separate 30 deg down from 4 deg; review 2026-12-14)."""
    x, y = AXES[0][ijk[0]], AXES[1][ijk[1]]
    passes = sorted({zl for _, zl, _, _ in per}); lo, hi = passes[0], passes[-1]
    col = [np.ravel_multi_index((int(ijk[0]), int(ijk[1]), k), SHAPE) for k in range(SHAPE[2])]
    E, N = {}, {}
    for zl in passes:
        e = [sum(float(abs(s[c]) ** 2) for _, z2, _, s in per if z2 == zl) for c in col]
        nz = [sum(float(nk[c]) for (_, z2, _, _), nk in zip(per, noise_per) if z2 == zl) for c in col]
        k = int(np.argmax(np.subtract(e, nz))); E[zl], N[zl] = e[k] - nz[k], nz[k]
    if E[lo] < 3 * N[lo] or E[hi] < 3 * N[hi]:
        return z > 3.5
    meas = 10 * np.log10(E[hi] / E[lo])
    def pred(zf):
        e = {zl: sum((np.hypot(np.hypot(x - x0, y - O.V.WALK_Y), zf - zl - 0.2) ** -4) * 10 ** (-(line_loss_db(x0, zl + 0.2, x, y, zf, dets_y) + 2 * pat_db(x0, zl + 0.2, x, y, zf)) / 10)
                     for x0, z2, _, _ in per if z2 == zl) for zl in (lo, hi)}
        return 10 * np.log10(e[hi] / e[lo])
    return abs(meas - pred(4.3)) < abs(meas - pred(0.9))


def classify2(rcs_db, exy, ez, ztop):
    """Rule fixed before the run (2026-12-13, from lit_people.md): a person is at least 1 m long or tall (standing 1.7 m,
    lying 1.7 m); a cat is under 0.8 m and under 0 dBsm (side-on about -10 dBsm, modelled). Anything else is 'unsure'."""
    size = max(exy, ez)
    if size >= 1.0:
        return "human"
    if size < 0.8 and rcs_db < 0.0:
        return "animal"
    return "unsure"


def circ_radius(d1, d2):
    """Radius of the circle through s_B, s_A = s_B - d1, s_C = s_B - d2; the longest side when the three are nearly on a line."""
    L = sorted([abs(d1), abs(d2), abs(d1 - d2)]); area2 = abs((d1 * d2.conjugate()).imag)
    if L[2] == 0 or (L[0] + L[1] - L[2]) / L[2] < 0.03:
        return L[2]
    return min(L[0] * L[1] * L[2] / (2 * area2), 1.5 * L[2])


def rcs_circle(per, per2, ijk, zf, dets_y, noise_per, n_fft=4096):
    """Body RCS (dBsm) from three frames (rule fixed before the point-body run, 2026-12-14). At one voxel the frames give
    s_A, s_B, s_C = clutter + body * exp(j phase); the body's phase moves, the clutter stays, so the three points lie
    on a circle whose radius is the body echo whatever the motion (centre estimation in Doppler vital-sign radar,
    Zakrzewski et al. 2012). From the lag images d1 = s_B - s_A, d2 = s_B - s_C: R = |d1| |d2| |d1 - d2| / (2 |Im(d1
    conj d2)|). Only when the points are nearly on a line (largest angle over about 170 deg: the echo is in one frame
    only, as for a walker who stepped away, or the arc is under about 0.4 rad per step) R is the longest side.
    Per stop: y_k = (R^2 - empty-scan power at the voxel) scaled as O.rcs_est; p_k = the radar-equation gain per unit
    RCS with the stop's own straight-line wall loss at floor zf (line_loss_db); sigma = sum(p y) / sum(p^2), so stops
    with little predicted signal carry little weight and their noise little bias (code review 2026-12-14)."""
    xs, ys, zs = AXES; p = np.array([xs[ijk[0]], ys[ijk[1]], zf]); flat = np.ravel_multi_index(tuple(ijk), SHAPE)
    lam = O.C0 / 3.2e9; wsum = np.hanning(len(F)).sum() / n_fft; num = den = elw = 0.0
    for (x0, zlo, n, s1), (_, _, _, s2), nk in zip(per, per2, noise_per):
        R = circ_radius(complex(s1[flat]), complex(s2[flat]))
        yk = max(R * R - float(nk[flat]), 0.0) / (n * wsum) ** 2
        Rng = np.linalg.norm(p - np.array([x0, O.V.WALK_Y, zlo + 0.2]))
        pk = lam ** 2 / ((4 * np.pi) ** 3 * Rng ** 4) * 10 ** (-(line_loss_db(x0, zlo + 0.2, p[0], p[1], zf, dets_y) + 2 * pat_db(x0, zlo + 0.2, p[0], p[1], zf)) / 10)
        num += pk * yk; den += pk * pk
        elw += pk * pk * np.degrees(np.arcsin((zlo + 0.2 - zf) / Rng))
    rcs_circle.el = elw / den       # look-down angle (deg) weighted as the estimate weights the stops
    return 10 * np.log10(num / den + 1e-30)


def classify3(rcs_db, exy, ez, el=0.0):
    """Rule fixed before the hybrid run (2026-12-14): measured adult RCS at S-band is -8.5 to +0.2 dBsm (Schultz 1958,
    lit_people.md); the cat side-on is about -12 dBsm (ellipsoid model, point_bodies.py). Human at or above -9 dBsm;
    animal below -9 dBsm and under 1 m in size; otherwise unsure.
    Added before the second point-body run (2026-12-14 03:10): the measurements are at 0 deg elevation, and the
    ellipsoid model of a standing person falls 3.9 dB by 10 deg and 13 dB by 45 deg look-down while the cat stays
    near -12 to -14 dBsm, so a weak echo seen mostly from above (weighted look-down angle over EL_MAX) cannot rule
    a person out: it is "unsure", never "animal". Calling a person a cat is the costly error in a raid."""
    if rcs_db >= -9.0:
        return "human"
    if el > EL_MAX:
        return "unsure"
    return "animal" if max(exy, ez) < 1.0 else "unsure"


def targets_at(frame):
    """O.TARGETS moved to frame B (one move) or C (two), as walk.build and point_bodies move the bodies; the walker P2
    moves WALK_MOVE (default 0.3 m, the point-body default) along x. Added 2026-12-14 03:25 as a scoring fix: with two
    lags the image shows each person where it stands in frame B."""
    k = {"A": 0, "B": 1, "C": 2}[frame]; out = []
    for (n, c, x, y, z), p in zip(O.TARGETS, O.V.PEOPLE):
        dx, dy, dz = p.get("move", (0, 0, 0))
        if n.startswith("P2"):
            dx = float(os.environ.get("WALK_MOVE", "0.3"))
        out.append((n, c, x + k * dx, y + k * dy, z + k * dz))
    return out


def rng_for(jit, kind, t, zlo, x0):
    return np.random.default_rng(np.random.SeedSequence([int(jit * 1e7), kind, t, int(zlo * 10), int(x0 * 10)]))


def path_lengths(m, pts):
    p = pts[None]; t = TX[m][:, None]; r = RX[m][:, None]
    return (np.linalg.norm(p - t, axis=-1) + np.linalg.norm(p - r, axis=-1) + O.wall_extra(t, p, WALLS)
            + O.wall_extra(p, r, WALLS) + O.slab_extra(t, p) + O.slab_extra(p, r))


def frames(m, jit, kind, t, zlo, x0):
    """Noisy difference profile of one stop, drawn in the same order as oneside.motion_image."""
    rng = rng_for(jit, kind, t, zlo, x0)
    tp = O.STOP_S / 2 * 128 / 8 / m.sum()
    A = O.add_noise(HA[m], F, tp, rng)[0]
    B = O.add_noise((HA if kind == 0 else HB)[m], F, tp, rng)[0]
    d = rng.standard_normal() * jit
    B = B * np.exp(-2j * np.pi * F[None, :] * 2 * d / O.C0)
    if SHAKEFIX:
        B = O.shake_fix(A, B, F)[0]
    if LAGS == 1:
        return [O.profiles(A - B, F)]
    C = O.add_noise((HA if kind == 0 else HC)[m], F, tp, rng)[0]
    C = C * np.exp(-2j * np.pi * F[None, :] * 2 * rng.standard_normal() * jit / O.C0)
    if SHAKEFIX:
        C = O.shake_fix(A, C, F)[0]
    return [O.profiles(B - A, F), O.profiles(B - C, F)]     # the current frame is B


def stop_job(arg):
    zlo, x0 = arg
    m = O.pass_mask(TX, RX, zlo) & O.stop_pairs(TX, RX, x0) & GOOD
    if m.sum() < 4:
        return arg, 0, None
    L = np.concatenate([path_lengths(m, PTS[c:c + CHUNK]) for c in range(0, len(PTS), CHUNK)], 1)
    out = {}
    for jit in JITTERS:
        emp = np.zeros((LAGS, N_TRIALS, len(PTS)), np.float32); real = np.zeros((LAGS, N_TRIALS, len(PTS)), np.complex64)
        for kind in (0, 1):
            for t in range(N_TRIALS):
                for g, (P, dL) in enumerate(frames(m, jit, kind, t, zlo, x0)):
                    s = np.concatenate([O.sample(P, dL, F[0], L[:, c:c + CHUNK]).sum(0) for c in range(0, len(PTS), CHUNK)])
                    if kind == 0:
                        emp[g, t] = np.abs(s) ** 2
                    else:
                        real[g, t] = s
        out[jit] = (emp, real)
    return arg, int(m.sum()), out


def check():
    zlo, x0, jit = 1.1, 6.0, 0.3e-3
    m = O.pass_mask(TX, RX, zlo) & O.stop_pairs(TX, RX, x0); sub = PTS[::17]
    P, dL = frames(m, jit, 1, 3, zlo, x0)[0]
    old = O.bp_points(P, dL, F[0], TX[m], RX[m], sub, WALLS)        # the original routine, path lengths inside
    new = O.sample(P, dL, F[0], path_lengths(m, sub)).sum(0)
    rel = np.abs(new - old) / (np.abs(old).max())
    print(f"points {len(sub)}, max difference / image peak = {rel.max():.2e}")
    assert rel.max() < 1e-5, "restructured image differs from oneside.bp_points"
    print("PASS: same image as the original code")


def run():
    t0 = time.time()
    md = np.load(os.path.join(O.DATA, "m1_map_A_bnd.npz"))
    dets_y = {}
    for i, y, _ in md["dets"]:
        dets_y.setdefault(round(md["xc"][int(i)] * 2) / 2, []).append(float(y))
    jobs = [(zlo, float(x0)) for zlo in (O.passes_of(TX) if TAGP else (1.1, 1.8)) for x0 in O.STOPS]
    with Pool(6) as pool:
        res = [r for r in pool.imap_unordered(stop_job, jobs) if r[2] is not None]
    res.sort(key=lambda r: (r[0][0], r[0][1]))
    print(f"images done in {time.time() - t0:.0f} s", flush=True)
    out = {"status": "simulated", "scene": "A_bnd vs B_bnd", "stops_x_m": O.STOPS.tolist(), "stop_s": O.STOP_S,
           "rule": "human if differential RCS >= -14 dBsm, else animal if peak below 1 m, else human",
           "notes": "frames A and B differ only by people motion (breath 5 mm, walk 5 cm, cat 3 cm); the shoes do not "
                    "move, so they never form a motion blob; P3 lies on a bed and breathes vertically",
           "method": "sim/lab/people_fast.py: oneside.m4 with path lengths reused across trials (check mode compares "
                     "against oneside.bp_points)", "by_jitter": {}}
    for jit in JITTERS:
        empty_max = [np.min([sum(r[2][jit][0][g, t] for r in res) for g in range(LAGS)], 0).max() for t in range(N_TRIALS)]
        thr = float(np.percentile(empty_max, 95))
        noise_per = [r[2][jit][0][0].mean(0) for r in res]      # empty-scan power per stop and voxel (lag 0)
        def score(T):
            hits = {n: 0 for n, *_ in T}; cls_ok = {n: 0 for n, *_ in T}; floor_ok = {n: 0 for n, *_ in T}
            rcs_log = {n: [] for n, *_ in T}; extras = []; pos_err = {n: [] for n, *_ in T}
            diag = {"extras": [], "targets": {}}
            for t in range(N_TRIALS):
                per = [(r[0][1], r[0][0], r[1], r[2][jit][1][0, t]) for r in res]
                per2 = [(r[0][1], r[0][0], r[1], r[2][jit][1][LAGS - 1, t]) for r in res]
                img = np.min([sum(np.abs(r[2][jit][1][g, t].astype(np.complex128)) ** 2 for r in res) for g in range(LAGS)], 0)
                pk = peaks_v2(img, thr) if V2 else O.local_peaks(img, SHAPE, thr); used = set(); n_extra = 0
                if CONSIST and V2 and FLOORM:
                    pk = [ijk for ijk in pk if floor_model(per, ijk, dets_y, noise_per, AXES[2][ijk[2]]) == (AXES[2][ijk[2]] > 3.5)]
                if STOPSUP:
                    Nst, Fst = STOPSUP
                    def heard(q):
                        f = np.ravel_multi_index(tuple(q), SHAPE)
                        return sum(1 for (_, _, _, s1), nk in zip(per, noise_per) if abs(complex(s1[f])) ** 2 > Fst * float(nk[f]))
                    pk = [q for q in pk if heard(q) >= Nst]
                if RELTHR:
                    K, Rm = RELTHR; val = lambda q: img[np.ravel_multi_index(tuple(q), SHAPE)]
                    xyz = lambda q: np.array([AXES[0][q[0]], AXES[1][q[1]], AXES[2][q[2]]]); kept = []
                    for q in sorted(pk, key=val, reverse=True):
                        if not any(np.linalg.norm(xyz(q) - xyz(k)) <= Rm and val(k) > val(q) * 10 ** (K / 10) for k in kept):
                            kept.append(q)
                    pk = kept
                for ijk in pk:
                    x, y, z = AXES[0][ijk[0]], AXES[1][ijk[1]], AXES[2][ijk[2]]
                    cand = [(np.hypot(x - tx_, y - ty_), n, c, tz) for n, c, tx_, ty_, tz in T if n not in used]
                    cand = [c for c in cand if c[0] <= 0.5]
                    if not cand:
                        n_extra += 1
                        if V2 and t < 3:
                            diag["extras"].append([round(float(x), 2), round(float(y), 2), round(float(z), 2), round(float(10 * np.log10(img[np.ravel_multi_index(tuple(ijk), SHAPE)] / thr)), 1),
                                                   round(float(min(np.hypot(x - tx_, y - ty_) for _, _, tx_, ty_, _ in T)), 2)])
                        continue
                    dist, n, c, tz = min(cand); used.add(n); hits[n] += 1; pos_err[n].append(round(float(dist), 2))
                    up = (floor_model(per, ijk, dets_y, noise_per, z) if FLOORM else floor_up(per, ijk)) if V2 else z > 3.5; zf = (4.3 if up else 0.9) if V2 else z
                    r = O.rcs_est(per, ijk, AXES, F) + O.wall_loss_db(x, y, zf, "A_bnd", dets_y, zp=float(np.mean(O.passes_of(TX))) + 0.2)
                    if V2:
                        exy, ez, ztop = extent(img, ijk)
                        if CIRCLE:
                            r = rcs_circle(per, per2, ijk, zf, dets_y, noise_per)
                        k2 = classify3(r, exy, ez, getattr(rcs_circle, "el", 0.0)) if CIRCLE else classify2(r, exy, ez, ztop); diag["targets"].setdefault(n, []).append([round(exy, 2), round(ez, 2), round(ztop, 2), round(r, 1), k2, round(float(getattr(rcs_circle, "el", 0.0)), 1)])
                        rcs_log[n].append(round(r, 1)); cls_ok[n] += k2 == c
                    else:
                        rcs_log[n].append(round(r, 1)); cls_ok[n] += O.classify(r, z) == c
                    floor_ok[n] += up == (tz > 3.5)
                extras.append(n_extra)
            nt, tot = N_TRIALS, sum(hits.values())
            r = {"threshold_from_empty_p95": thr, "false_alarm_empty": 0.05,
                 "per_target": {n: {"hit": hits[n] / nt, "class_right": cls_ok[n] / max(hits[n], 1),
                                    "floor_right": floor_ok[n] / max(hits[n], 1), "rcs_db": rcs_log[n],
                                    "xy_error_m": pos_err[n]} for n in hits},
                 "hit_0p5m": round(tot / (nt * len(T)), 3),
                 "human_animal_object_right": round(sum(cls_ok.values()) / max(tot, 1), 3),
                 "floor_right": round(sum(floor_ok.values()) / max(tot, 1), 3),
                 "extra_blobs_per_scan": round(float(np.mean(extras)), 2)}
            if V2:
                r["diag"] = diag
            return r
        r = score(O.TARGETS)
        if LAGS == 2:   # the current frame is B, so people stand at their frame-B places (the walker 0.3 m on); score that too
            rb = score(targets_at("B"))
            r["truth_B"] = {k: rb[k] for k in ("per_target", "hit_0p5m", "human_animal_object_right", "floor_right", "extra_blobs_per_scan")}
        out["by_jitter"][f"{jit * 1e3:.1f}mm"] = r
        print(jit, json.dumps(r), flush=True)
    best = out["by_jitter"][f"{JITTERS[0] * 1e3:.1f}mm"]
    out.update({k: best[k] for k in ("hit_0p5m", "human_animal_object_right", "false_alarm_empty", "floor_right")})
    out["runtime_s"] = round(time.time() - t0)
    out["shake_fix"] = SHAKEFIX
    json.dump(out, open(os.path.join(O.RES, f"m4{TAGP}{os.environ.get('OUTP', '')}.json" if SHAKEFIX else f"m4_noshakefix{TAGP}{os.environ.get('OUTP', '') if (RELTHR or STOPSUP) else ''}.json"), "w"), indent=1)   # OUTP kept out of older no-shake-fix names
    print(f"done in {time.time() - t0:.0f} s")


if __name__ == "__main__":
    {"check": check, "run": run}[sys.argv[1]]()
