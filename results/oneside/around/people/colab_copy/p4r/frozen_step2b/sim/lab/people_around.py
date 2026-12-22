"""Can people standing still be found from all four sides, and told from a cat or a shoe? Simulated, one villa.
Method and body strength as in people_points.py: a point at chest height (1.2 m) with the measured echo of a standing person (Schultz 1958, weak end -7 dBsm), swaying 5 mm
between two 3 s looks; subtracting the looks removes all that stands still, so a shoe gives nothing by construction (steady radar assumed). The cat is a point at 0.2 m with
CAT dBsm (default -15, my estimate from its size, no measurement found), moving the same 5 mm. Ten standing places: 3 front, 3 back, 2 west, 2 east; 8 antennas at 2.0 m and 8 at 0.6 m,
so the height of an echo can be told. Decision: PERSON if the strongest spot is over the alarm level (1 false alarm per 1000 empty pictures) and fits 1.2 m better than 0.2 m.
Usage: VILLA=G101 HARD=1 NOPEOPLE=1 ELEMENT=tr38901 DIFFRACTION=1 FB_DB=20 python people_around.py trace|score"""
import os, sys, json, time; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.dirname(HERE), HERE]
import numpy as np, villa as V, walk as W, oneside as O, around as A
C0, F = 299792458.0, W.FREQS; ANT = np.linspace(-0.7, 0.7, 8); TX, RX = [0, 2, 5, 7], [1, 3, 4, 6]; ZA = (2.0, 0.6); ZP = dict(person=1.2, cat=0.2); DSW = 0.005
NAME = os.environ["VILLA"]; OUT = os.path.join(W.DATA, f"around_people_{NAME}.npz"); D = A.DEPTH
STOPS = [(s, q) for s, L in (("front", (3.0, 7.5, 12.0)), ("back", (3.0, 7.5, 12.0)), ("west", (D * .25, D * .75)), ("east", (D * .25, D * .75))) for q in L]
if os.environ.get("SMOKE"): STOPS = STOPS[:1]; OUT = OUT.replace("around_people", "smoke_people")          # quick check of the code: one stop, two spots


def spots():
    """Points about 2 m apart on the ground floor, 0.35 m clear of walls and 0.25 m clear of furniture."""
    P = []; rng = np.random.default_rng([2026, 12, 22, int(NAME[1:])])
    for y0 in np.arange(0.5, D - 0.5, 2.0):
        for x0 in np.arange(0.5, 14.5, 2.0):
            for _ in range(20):
                x, y = x0 + 1.5 * rng.random(), y0 + 1.5 * rng.random()
                if y > D - 0.4 or x > 14.6: continue
                wall = any(w["z"][0] < 1 and abs((y if w["axis"] == "x" else x) - w["at"]) < 0.35 and w["a"] - 0.35 < (x if w["axis"] == "x" else y) < w["b"] + 0.35 for w in V.WALLS)
                if not wall and not any(b[0] - .25 < x < b[1] + .25 and b[2] - .25 < y < b[3] + .25 and b[4] < 1.8 for b in (f["box"] for f in V.FURNITURE)): P.append((x, y)); break
    return np.array(P)[:2] if os.environ.get("SMOKE") else np.array(P)


def ants(side, q, z): return A.to_house(side, [(q + a, -A.DIST, z) for a in ANT])


def free():
    import gc, drjit as dr; gc.collect(); dr.sync_thread(); dr.flush_malloc_cache()


def window(xml, objs, a, q, n):
    """One trace; waits and tries again when the other jobs on the GPU leave no memory."""
    for k in range(12):
        try: return W.run_window(xml, objs, a, q, 6, 200000)[0]
        except RuntimeError as e:
            print("no room, waiting:", str(e)[:60], flush=True); n[0] += n[0] % 2; free(); time.sleep(15)          # keep the array counter even: antenna first, body second
        finally: free()
    raise SystemExit("no GPU memory after 12 tries")


def trace():
    import sionna.rt as R
    h = V.HARD_INFO["garden_wall_m"]; base = dict(z=(0, h), t=0.2, mat="hollow_block", doors=[], windows=[], grp="bnd", rc_s=[], rc_z=[])
    if not V.OUT: V.BEHIND += [dict(base, name="plot_w", axis="y", at=-2.0, a=-1.9, b=D + 2), dict(base, name="plot_e", axis="y", at=17.0, a=-1.9, b=D + 2), dict(base, name="plot_b", axis="x", at=D + 2, a=-2.0, b=17.0)]
    P = spots(); os.environ["VILLA"] += "_people"; xml, objs = W.build("A_bnd"); W.PANEL_W = 99.0; W.COUPLING_RESIDUAL_DB = -400.0; keep, n = R.PlanarArray, [0]; t0 = time.time(); G = []
    def arr(**k): n[0] += 1; return keep(**(dict(k, pattern="iso", polarization="V") if n[0] % 2 == 0 else k))     # second array of each window is the body's side
    R.PlanarArray = arr; NB = 4          # spots per batch. Both looks and both bodies of a spot go in ONE batch: the tracer loses other paths in every batch, and that would look like motion
    for side, q in STOPS:
        W.YAW_DEG = A.YAW[side]; g = []
        for z in ZA:
            a = [(*p, "p") for p in ants(side, q, z)]; h = []
            for s in range(0, len(P), NB):
                b = P[s:s + NB]; q_ = [(x, y + d, zp, "p") for zp in ZP.values() for d in (0.0, DSW) for x, y in b]; h.append(np.concatenate([window(xml, objs, a[k:k + 4], q_, n).reshape(2, 2, len(b), 4, -1) for k in (0, 4)], 3))     # 4 antennas at a time: half the GPU memory
            g.append(np.concatenate(h, 2))
        G.append(np.concatenate(g, 3)); print(NAME, side, q, f"{time.time() - t0:.0f} s", flush=True)
    np.savez(OUT + ".tmp.npz", P=P, G=np.array(G).astype(np.complex64)); os.replace(OUT + ".tmp.npz", OUT); print("saved", OUT, np.array(G).shape)      # stop, class, look, spot, antenna, tone


def score(T=float(os.environ.get("T", 6)), rcs=float(os.environ.get("RCS", -7)), cat=float(os.environ.get("CAT", -15))):
    Z = np.load(OUT); P, G = Z["P"], Z["G"]; rng = np.random.default_rng(int(NAME[1:])); ex = V.EXT_T * (np.sqrt(V.HB_EPS) - 1); GA = 10 ** (-14 / 20); gx, gy = np.meshgrid(np.arange(0.2, 15, 0.12), np.arange(0.2, D, 0.12)); v = np.c_[gx.ravel(), gy.ravel()]
    pairs = [(i + 8 * r, j + 8 * r) for r in (0, 1) for i in TX for j in RX]; _, sig = O.add_noise(np.zeros((1, len(F)), np.complex64), F, T / 2 / len(pairs), rng); noise = lambda: (rng.standard_normal((len(pairs), len(F))) + 1j * rng.standard_normal((len(pairs), len(F)))).astype(np.complex64) * sig
    best = np.zeros((2, len(P), len(STOPS), 4))
    for s, (side, q) in enumerate(STOPS):
        a = np.concatenate([ants(side, q, z) for z in ZA]); LL = []
        for z in ZP.values(): r = np.sqrt((v[:, None, 0] - a[None, :, 0]) ** 2 + (v[:, None, 1] - a[None, :, 1]) ** 2 + (z - a[None, :, 2]) ** 2) + ex; LL.append(np.array([r[:, i] + r[:, j] for i, j in pairs], np.float32))
        def image(X): Pf, dL = O.profiles(X, F); return [np.abs(O.sample(Pf, dL, F[0], L).sum(0)) ** 2 for L in LL]
        e = np.array([max(q.max() for q in image(noise())) for _ in range(40)]); b = e.std() * np.sqrt(6) / np.pi; thr = e.mean() - 0.5772 * b - b * np.log(-np.log(0.999))
        for c, db in enumerate((rcs, cat)):
            amp = GA * np.sqrt(4 * np.pi * 10 ** (db / 10)) * F / C0
            for p in range(len(P)):
                g0, g1 = G[s, c, 0, p], G[s, c, 1, p]; I = image(np.array([amp * (g1[i] * g1[j] - g0[i] * g0[j]) for i, j in pairs]) + noise()); k = int(np.argmax([q.max() for q in I])); m = int(I[k].argmax()); best[c, p, s] = I[k][m] / thr, *v[m], I[0].max() / I[1].max()
    rms = lambda x: np.sqrt((np.abs(x) ** 2).mean(-1)); jump = rms(G[:, :, 1] - G[:, :, 0]) / np.maximum(rms(G[:, :, 0]), 1e-30)      # 5 mm can change the echo by at most 2 pi 5 mm / wavelength = 0.15 to 0.5
    R = dict(status="simulated", villa=NAME, look_change=[round(float(np.quantile(jump, q)), 2) for q in (0.5, 0.95, 0.99)], T=T, rcs=rcs, cat_dbsm=cat, spots=len(P)); front = [i for i, (s, _) in enumerate(STOPS) if s == "front"]
    for nm, use in (("street", front), ("all", list(range(len(STOPS))))):
        for c, cl in enumerate(ZP):
            B = best[c][:, use]; k = B[:, :, 0].argmax(1); b = B[np.arange(len(P)), k]; seen = b[:, 0] > 1; right = np.hypot(b[:, 1] - P[:, 0], b[:, 2] - P[:, 1]) <= 1; R[f"{nm}_{cl}"] = dict(seen=round(float(seen.mean()), 3), right_place=round(float((seen & right).mean()), 3), called_person=round(float((seen & (b[:, 3] > 1)).mean()), 3))
            if nm == "all": R["dots_" + cl] = np.c_[P, b[:, 1:3], 10 * np.log10(b[:, 0]), 10 * np.log10(b[:, 3])].round(2).tolist()
    print(json.dumps(R))


if __name__ == "__main__": dict(trace=trace, score=score)[sys.argv[1]]()
