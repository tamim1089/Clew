"""Edge-echo removal before surface imaging (CLEAN, Hogbom 1974; greedy matching pursuit, Mallat and Zhang 1993).

Why: with diffraction on, wall ends, door frames and window frames send point-like echoes about as strong as the
wall echoes inside the house (simulated, round 7). The plane imager smears them into false surfaces.
Physics used to tell them apart: a flat wall returns energy only to pairs whose midpoint faces the reflecting spot,
so over the whole walk its echoes do not add in phase at any one point. An edge returns energy to every pair in
the beam, so a point image over the whole walk focuses it, with a high coherence factor across pairs.
Method, per round: (1) point image over x 0 to 15 m, y 0.35 to 12 m (0.05 m grid) at the panel's mean height,
summing every pair, with the coherence factor CF = |sum v|^2 / (N sum |v|^2); (2) pick up to PER_ROUND local
maxima at least 0.3 m apart with CF >= CF_EDGE; (3) for each, fit one complex amplitude to the whole data set
with a point model (spherical spreading and a 65 degree element pattern on both legs, path delay through the
known facade) and subtract GAIN times it. Noise is added once at the start, as the radar would record it.
The edges found are kept as their own layer (they mark wall ends and door frames).
Usage: python sim/lab/edge_clean.py <case> <out_case>   (env ROUNDS, PER_ROUND, GAIN, CF_EDGE, VILLA)
Writes data/oneside/walk_<out_case>.npz (noisy H, flag noisy=1) and results/oneside/edges_<out_case>.json
"""
import os, sys, time, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.dirname(HERE)]
import numpy as np, oneside as O, villa as V
from multiprocessing import Pool

CASE, OUT = sys.argv[1], sys.argv[2]
ROUNDS = int(os.environ.get("ROUNDS", "3")); PER_ROUND = int(os.environ.get("PER_ROUND", "40"))
GAIN = float(os.environ.get("GAIN", "0.7")); CF_EDGE = float(os.environ.get("CF_EDGE", "0.002"))   # whole-walk CF: noise median 0.0002, p99 0.0033 (measured, villa A chest)
t0 = time.time()
H, TX, RX, F = O.load(CASE)
O.STATICS[CASE], _ = O.facade_statics(H, TX, RX, F, CASE); W = O.walls_known(CASE)
rng = np.random.default_rng(7); Hn = np.empty_like(H)
for zlo in O.passes_of(TX):
    m = O.pass_mask(TX, RX, zlo); Hn[m] = O.add_noise(H[m], F, O.t_eq(TX, m), rng)[0]
Y0, Y1 = float(os.environ.get("Y0", "-0.05")), float(os.environ.get("Y1", "0.25"))   # default: the facade, front to back face
OFFSPEC = float(os.environ.get("OFFSPEC", "0.8"))   # pairs whose midpoint is this close in x see the flat facade itself: leave them out
XS, YS = np.arange(-1.0, 16.0, 0.05), np.arange(Y0, Y1 + 1e-9, 0.05); ZC = float(np.mean(np.r_[TX[:, 2], RX[:, 2]]))
GX, GY = np.meshgrid(XS, YS, indexing="ij"); PTS = np.stack([GX.ravel(), GY.ravel(), np.full(GX.size, ZC)], 1)
PROF = DL = None


def legs(p):
    """Path length (with the facade delay) and model amplitude for every pair, for points p (n, 3)."""
    pp = p[None]; t = TX[:, None]; r = RX[:, None]
    dt, dr = pp - t, pp - r; Rt, Rr = np.linalg.norm(dt, axis=-1), np.linalg.norm(dr, axis=-1)
    L = Rt + Rr + O.wall_extra(t, pp, W) + O.wall_extra(pp, r, W)
    def pat(d, R):                                  # tr38901-like element facing +y: 12 (angle / 65 deg)^2 dB, 30 dB floor
        az = np.degrees(np.arctan2(d[..., 0], d[..., 1])); el = np.degrees(np.arcsin(np.clip(d[..., 2] / R, -1, 1)))
        return 10 ** (-np.minimum(12 * (az / 65) ** 2 + 12 * (el / 65) ** 2, 30) / 20) / R
    return L, pat(dt, Rt) * pat(dr, Rr)


XM = (TX[:, 0] + RX[:, 0]) / 2


def image_chunk(c):
    p = PTS[c:c + 1500]; L, _ = legs(p); v = O.sample(PROF, DL, F[0], L)
    v = v * (np.abs(XM[:, None] - p[None, :, 0]) > OFFSPEC)                 # off-specular pairs only
    n = (np.abs(XM[:, None] - p[None, :, 0]) > OFFSPEC).sum(0)
    return np.abs(v.sum(0)) ** 2, (np.abs(v) ** 2).sum(0) * np.maximum(n, 1)


edges, log = [], []
for rnd in range(ROUNDS):
    PROF, DL = O.profiles(Hn, F)
    with Pool(6) as pool:
        parts = pool.map(image_chunk, range(0, len(PTS), 1500))
    I = np.concatenate([a for a, _ in parts]); E = np.concatenate([b for _, b in parts])
    CF = I / (E + 1e-300)                                    # E already carries the pair count
    img = I.reshape(GX.shape); cf = CF.reshape(GX.shape)
    if rnd == 0:
        np.savez(os.path.join(O.DATA, f"edges_{OUT}_img0.npz"), img=img, cf=cf, xs=XS, ys=YS)   # for looking at the first image
    pk = [tuple(k) for k in O.local_peaks(np.where(CF >= CF_EDGE, I, 0.0), GX.shape + (1,), 0.0, min_sep=0.3, step=(0.05, 0.05, 1.0))]
    pk = sorted(pk, key=lambda k: -img[k[0], k[1]])[:PER_ROUND]
    e0 = float((np.abs(Hn) ** 2).sum())
    for i, j, *_ in pk:
        p = np.array([[XS[i], YS[j], ZC]]); L, a = legs(p)
        M = a * np.exp(-2j * np.pi * F[None, :] * L / O.C0) * (np.abs(XM - p[0, 0]) > OFFSPEC)[:, None]   # (pairs, tones)
        A = (np.conj(M) * Hn).sum() / (np.abs(M) ** 2).sum()
        Hn = Hn - GAIN * A * M
        edges.append(dict(x=round(float(XS[i]), 2), y=round(float(YS[j]), 2), z=round(ZC, 2), cf=round(float(cf[i, j]), 3),
                          level_db=round(float(10 * np.log10(img[i, j] / I.max())), 1), round=rnd))
    log.append(dict(round=rnd, picked=len(pk), energy_removed_db=round(float(10 * np.log10(e0 / (np.abs(Hn) ** 2).sum())), 3),
                    cf_median=round(float(np.median(CF)), 4), cf_p99=round(float(np.percentile(CF, 99)), 4)))
    print(f"round {rnd}: {len(pk)} edges removed, {log[-1]}, {time.time() - t0:.0f} s", flush=True)

# evaluation only (not used above): distance from each picked edge to the nearest true vertical edge in the model
tru = []
for w in V.WALLS:
    for s0, s1, z0, z1 in V.wall_pieces(w):
        if z0 <= ZC <= z1:
            tru += [(s0, w["at"]), (s1, w["at"])] if w["axis"] == "x" else [(w["at"], s0), (w["at"], s1)]
    for s0, s1, z0, z1, _ in V.windows(w):
        if z0 <= ZC <= z1:
            tru += [(s0, w["at"]), (s1, w["at"])] if w["axis"] == "x" else [(w["at"], s0), (w["at"], s1)]
for _, bx in O.scene_objects(0.0, 3.5):
    if bx[4] <= ZC <= bx[5] + 0.3:
        tru += [(bx[0], bx[2]), (bx[1], bx[2]), (bx[0], bx[3]), (bx[1], bx[3])]
tru = np.array(tru)
d = [float(np.min(np.hypot(tru[:, 0] - e["x"], tru[:, 1] - e["y"]))) for e in edges]
near = float(np.mean(np.array(d) <= 0.3)) if d else float("nan")
print(f"{len(edges)} edges; {near:.2f} of them within 0.3 m of a true wall end, door or window frame or furniture corner")
np.savez(os.path.join(O.DATA, f"walk_{OUT}.npz"), H=Hn.astype(np.complex64), tx=TX, rx=RX, freqs=F, noisy=1)
json.dump(dict(status="simulated", case=CASE, rounds=log, edges=edges, edges_near_true_edge_0p3m=round(near, 3),
               settings=dict(ROUNDS=ROUNDS, PER_ROUND=PER_ROUND, GAIN=GAIN, CF_EDGE=CF_EDGE), runtime_s=round(time.time() - t0)),
          open(os.path.join(O.RES, f"edges_{OUT}.json"), "w"), indent=1)
