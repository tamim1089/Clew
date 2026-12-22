"""Can a standing radar find a standing person in a hard villa? Simulated.

The person is a point at chest height with a measured echo strength (Schultz, Burgener and King 1958: -7.0 to -1.4 dBsm at 2.89 GHz; the weak end is used), because
mesh bodies echo 20 to 50 dB too strong in Sionna. The channel from each antenna to the point is traced through the furnished villa (walls, furniture, floor, street),
and the echo is the product of the way in and the way out: H = G_tx G_rx sqrt(4 pi sigma) / wavelength. The person sways: two looks of T/2 with the point 5 mm apart in depth;
their difference removes everything that stands still. Assumed: the radar does not move, the person's body blocks nothing, and one point stands for the body.
The picture is focused with straight lines plus the front wall's delay only, as an officer would have it. Threshold: 1 false alarm in 1000 empty pictures.

Usage: VILLA=G41 HARD=1 NOPEOPLE=1 ELEMENT=tr38901 DIFFRACTION=1 FB_DB=20 python people_points.py trace|score        env T (s, 6), RCS (dBsm, -7), RES (static leftover, dB, none)"""
import os, sys, json, time; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.dirname(HERE)]
import numpy as np, villa as V, walk as W, oneside as O
C0, F = 299792458.0, W.FREQS; STOPS = (1.5, 4.5, 7.5, 10.5, 13.5); ANT = np.linspace(-0.7, 0.7, 8); TX, RX = [0, 2, 5, 7], [1, 3, 4, 6]; YA, ZA, ZP, DSW = -1.8, 2.0, 1.2, 0.005
NB = int(os.environ.get("NB", 8)); NAME = os.environ["VILLA"]; OUT = os.path.join(W.DATA, f"people_{NAME}.npz")


def probes():
    """Points 1 m apart on the ground floor, at least 0.35 m from walls and 0.25 m from anything taller than the knee."""
    D = next(w["at"] for w in V.WALLS if w["name"] == "back"); P = []
    for y in np.arange(0.6, D - 0.3, 1.0):
        for x in np.arange(0.5, 14.8, 1.0):
            near = any(w["z"][0] < 1 and (abs((y if w["axis"] == "x" else x) - w["at"]) < 0.35 and w["a"] - 0.35 < (x if w["axis"] == "x" else y) < w["b"] + 0.35) for w in V.WALLS)
            if not near and not any(b[0] - .25 < x < b[1] + .25 and b[2] - .25 < y < b[3] + .25 and b[4] < 1.8 and b[5] > 0.5 for b in (f["box"] for f in V.FURNITURE)): P.append((x, y))
    return np.array(P)


def free():
    """Give the GPU memory of the last window back; without this the second window already fills 8 GB and stalls."""
    import gc, drjit as dr; gc.collect(); dr.sync_thread(); dr.flush_malloc_cache()


def trace():
    import sionna.rt as R
    P = probes(); xml, objs = W.build("A_bnd"); W.PANEL_W = 99.0; G, S = [], []; t0 = time.time()
    for x0 in STOPS:
        a = [(x0 + q, YA, ZA, "p") for q in ANT]; S.append(W.run_window(xml, objs, [a[i] for i in TX], [a[i] for i in RX], 6, 200000)[0]); free()
    keep, cr, n = R.PlanarArray, W.COUPLING_RESIDUAL_DB, [0]; W.COUPLING_RESIDUAL_DB = -400.0
    def arr(**k):
        n[0] += 1; return keep(**(dict(k, pattern="iso", polarization="V") if n[0] % 2 == 0 else k))      # second array of each window is the person's side
    R.PlanarArray = arr
    for x0 in STOPS:
        a = [(x0 + q, YA, ZA, "p") for q in ANT]; g = []
        for s in range(0, len(P), NB):
            q = P[s:s + NB]; H, _ = W.run_window(xml, objs, a, [(x, y + d, ZP, "p") for d in (0.0, DSW) for x, y in q], 6, 200000); g.append(H.reshape(2, len(q), len(a), -1)); free()
            if x0 == STOPS[0] and s < 4 * NB: print(NAME, "batch", s // NB, f"{time.time()-t0:.0f} s", flush=True)
        G.append(np.concatenate(g, 1)); print(NAME, "stop", x0, f"{time.time()-t0:.0f} s", flush=True)
    np.savez(OUT, P=P, G=np.array(G), S=np.array(S), stops=STOPS); print("saved", OUT, np.array(G).shape)


def score(T=float(os.environ.get("T", 6)), rcs=float(os.environ.get("RCS", -7)), res=os.environ.get("RES")):
    Z = np.load(OUT); P, G, S = Z["P"], Z["G"], Z["S"]; rng = np.random.default_rng(int(NAME[1:])); ex = V.EXT_T * (np.sqrt(V.HB_EPS) - 1); D = next(w["at"] for w in V.WALLS if w["name"] == "back")
    gx, gy = np.meshgrid(np.arange(0.1, 15, 0.1), np.arange(0.2, D, 0.1)); v = np.c_[gx.ravel(), gy.ravel()]; _, sig = O.add_noise(np.zeros((1, len(F)), np.complex64), F, T / 2 / 16, rng); GA = 10 ** (-14 / 20)      # walk.py run() divides by sqrt(8 dBi x 6 dBi) when it saves, so that power means EIRP; run_window() does not
    amp = GA * np.sqrt(4 * np.pi * 10 ** (rcs / 10)) * F / C0
    pairs = [(i, j) for i in TX for j in RX]; noise = lambda sh: (rng.standard_normal(sh) + 1j * rng.standard_normal(sh)).astype(np.complex64) * sig      # two looks, each with variance sig^2, subtracted: 2 sig^2
    best = np.zeros((len(P), len(STOPS), 3))
    for s, x0 in enumerate(STOPS):
        r = [np.sqrt((v[:, 0] - x0 - q) ** 2 + (v[:, 1] - YA) ** 2 + (ZP - ZA) ** 2) + ex for q in ANT]; L = np.array([r[i] + r[j] for i, j in pairs], np.float32)
        def image(X): Pf, dL = O.profiles(X, F); return np.abs(O.sample(Pf, dL, F[0], L).sum(0)) ** 2
        thr = np.sort([image(noise((16, len(F)))).max() for _ in range(60)]); m, b = thr.mean(), thr.std() * np.sqrt(6) / np.pi; thr = m - 0.5772 * b - b * np.log(-np.log(0.999))      # Gumbel fit to the maxima of empty pictures
        for p in range(len(P)):
            g0, g1 = G[s, 0, p], G[s, 1, p]; X = np.array([amp * (g1[i] * g1[j] - g0[i] * g0[j]) for i, j in pairs]) + noise((16, len(F)))
            if res: X = X + GA * S[s].transpose(1, 0, 2).reshape(16, -1) * 10 ** (float(res) / 20) * np.exp(2j * np.pi * rng.random())
            I = image(X); k = int(I.argmax()); best[p, s] = I[k] / thr, *v[k]
    k = best[:, :, 0].argmax(1); b = best[np.arange(len(P)), k]; seen = b[:, 0] > 1; err = np.hypot(b[:, 1] - P[:, 0], b[:, 2] - P[:, 1]); wallsin = [sum(w["axis"] == "x" and w["z"][0] < 1 and 0.1 < w["at"] < y and w["a"] < x < w["b"] for w in V.WALLS) for x, y in P]
    R = dict(status="simulated", villa=NAME, T=T, rcs=rcs, res=res, spots=len(P), seen=round(float(seen.mean()), 3), right_place=round(float((seen & (err <= 1)).mean()), 3), median_margin_db=round(float(10 * np.log10(np.median(b[:, 0]))), 1),
             by_inner_walls={int(n): [int(np.sum(np.array(wallsin) == n)), round(float(seen[np.array(wallsin) == n].mean()), 3), round(float((seen & (err <= 1))[np.array(wallsin) == n].mean()), 3)] for n in sorted(set(wallsin))},
             dots=np.c_[P, b[:, 1:], 10 * np.log10(b[:, 0])].round(2).tolist()); print(json.dumps(R))


if __name__ == "__main__": dict(trace=trace, score=score)[sys.argv[1]]()
