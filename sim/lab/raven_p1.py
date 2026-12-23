"""Pile 1 runs on stored 20 m G502 scans, 23 December. Simulated, one house. Modes: mean <side> | wob <side> <mm> | noise <side> <dB against the median reading> | cheat <side> | fold west.
Scored with crane_far_v4 (rule C -32, not tuned here). Scan copies live in /dev/shm and are deleted."""
import sys, os, shutil, tempfile, atexit, io, contextlib; sys.path[:0] = ["sim", "sim/lab"]
import numpy as np
mode, side = sys.argv[1], sys.argv[2]; tmp = tempfile.mkdtemp(prefix="raven_", dir="/dev/shm"); atexit.register(shutil.rmtree, tmp, True)
quiet = lambda: contextlib.redirect_stdout(io.StringIO())
with quiet(): import crane_far_v4 as V4
V = V4.V; V.S.OWN = tmp; BOTH = ("ground", "up")
src = f"results/neon/raw_hollow_G502_{side}_far20_pole{'_fine' if mode == 'fold' else '_aim'}.npz"
def save(z, sub, name=None):
    os.makedirs(f"{tmp}/{sub}", exist_ok=True); p = f"{tmp}/{sub}/{name or os.path.basename(src)}"; np.savez(p, **z); return p
def score(p):
    with quiet(): q, M = V.face(p); a = V.score(q, M, BOTH); m = V.score(q, M, BOTH, 2.5)
    return q, M, f"true {a[0] * .1:.1f} of {a[1] * .1:.1f} m, false {a[2] * .1:.1f}, drawn {a[3] * .1:.1f}, walls moved 2.5 m {m[0] * .1:.1f}"
def level(p):
    gap = dict(west=2.49, front=1.82)[side]
    with quiet(): q = V4._load(p); P = V.R.places(q)
    x = np.array([q["Az"][k, np.abs(q["v"] - gap) <= .2].max() for k in range(len(q["u"])) if not any(abs(z - gap) <= .4 for z in P[k])])
    return f"copy at {gap} m, middle wall-free lane {np.median(x[x > -900]):.0f} dB"
if mode == "mean":
    with quiet(): import raven_remove as M_
    print(f"P2.8.4 {side} untouched: {score(src)[2]}"); print(f"P2.8.4 {side} average over places off: {score(save(M_.removed(src, 'mean6'), 'm'))[2]}")
elif mode == "wob":
    with quiet(): import raven_remove as M_
    mm = float(sys.argv[3]); z = dict(np.load(src)); f = z["freqs"].astype(float); P = np.round(z["tx"].astype(float), 3); u, inv = np.unique(P, axis=0, return_inverse=True)
    e = np.random.default_rng(1).normal(0, mm * 1e-3, len(u))[inv.ravel()]; z["H_hollow"] = (z["H_hollow"] * np.exp(-4j * np.pi * np.outer(e, f) / 299792458.)).astype(np.complex64)
    p = save(z, "w"); r = save(M_.removed(p, "mean6"), "m")
    print(f"P3.3.12 {side} wobble {mm:g} mm rms toward the house, unknown, then average off: {level(r)}; {score(r)[2]}")
elif mode == "noise":
    db = float(sys.argv[3]); z = dict(np.load(src)); H = z["H_hollow"].astype(complex); g = np.random.default_rng(1)
    s = np.median(np.abs(H)) * 10 ** (db / 20) / np.sqrt(2); z["H_hollow"] = (H + s * (g.normal(size=H.shape) + 1j * g.normal(size=H.shape))).astype(np.complex64)
    print(f"P3.3.13 {side} noise {db:g} dB against the median reading (median {20 * np.log10(np.median(np.abs(H))):.0f} dB re sent): {score(save(z, 'n'))[2]}")
elif mode == "cheat":
    q, M, t = score(src); print(f"P2.10.19 {side} radar: {t}")
    for h in ("G503", "G504", "G505"):
        with quiet(): W = V.R.S.walls_of(h, side) + V.R.S.walls_of(h, side, True); P = V.R.places(dict(q, W=W))
        G = [(k, p) for k, m in enumerate(P) for p in m if V.from_face(q, p) >= V4.NEAR]
        with quiet(): a = V.score(q, G, BOTH)
        print(f"P2.10.19 {side} no radar, plan of {h} drawn as the answer: true {a[0] * .1:.1f} of {a[1] * .1:.1f} m, false {a[2] * .1:.1f}, drawn {a[3] * .1:.1f}", flush=True)
else:
    z = dict(np.load(src)); a = save(z, "full"); z["H_hollow"], z["freqs"] = z["H_hollow"][:, ::2], z["freqs"][::2]; b = save(z, "half")
    out = {}
    for label, p in (("4 MHz steps", a), ("8 MHz steps, same trace", b)):
        q, M, t = score(p); out[label] = {(k, round(float(x), 1)) for k, x in M}; print(f"P2.10.10 {side} {label}: {t}")
    x, y = out.values(); print(f"P2.10.10 {side} marks only with 4 MHz {len(x - y) * .1:.1f} m, only with 8 MHz {len(y - x) * .1:.1f} m, both {len(x & y) * .1:.1f} m")
