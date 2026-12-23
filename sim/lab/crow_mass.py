"""Crow: four checks on the aimed G502 scans, frozen crane_far_v4. Simulated, one house. argv: cheap | jitter <mm>"""
import sys, os, tempfile, shutil; sys.path[:0] = ["sim", "sim/lab"]
os.environ.update(HARD="1", VILLA="G502", SIDE="west")
import numpy as np, crane_far_v4 as V4
V, T, R = V4.V, V4.T, V4.R
files = [f"results/neon/raw_hollow_G502_{s}_far20_pole_aim.npz" for s in ("west", "front")]
both = ("ground", "up")
def tot(rows):
    a = np.sum(rows, 0); return f"shown {a[0] / max(a[1], 1):.2f} of {a[1] * .1:.1f} m, wrong {a[2] / a[3] if a[3] else 0:.2f} of {a[3] * .1:.1f} m"
def changed(f, fn):
    d = tempfile.mkdtemp(dir="/dev/shm")
    try:
        z = dict(np.load(f)); fn(z); p = os.path.join(d, os.path.basename(f)); np.savez(p, **z)
        heard = V.heard(p)[0]; q, M = T.face(p); return q, (M if heard else []), heard, M
    finally: shutil.rmtree(d, True)
if sys.argv[1] == "cheap":
    got = [V.face(f) for f in files]
    print("plain ", tot([V.score(q, M, both) for q, M in got]))
    for i in (0, 1):
        q, M = got[i]; o = got[1 - i][0]
        print(f"lines of {q['side']} on {o['side']} walls:", tot([V.score(o, [(k, p) for k, p in M if k < len(o['u'])], both)]))
    for near in (.09, .20):
        hit = n = 0
        for q, M in got:
            for k, m in enumerate(R.places(q)):
                for z in m:
                    n += 1; hit += any(a == k and abs(p - z) <= near for a, p in M)
        print(f"wall places with a line within {near:.2f} m: {hit / n:.2f} of {n * .1:.1f} m")
    g = np.random.default_rng(1)
    for f in files:
        def noise(z):
            H = z["H_hollow"]; s = np.median(np.abs(H)) * 1e-3
            z["H_hollow"] = ((g.standard_normal(H.shape) + 1j * g.standard_normal(H.shape)) * s).astype(H.dtype)
        q, M, heard, raw = changed(f, noise); print(f"noise only {q['side']}: face heard {heard}, lines drawn {len(M) * .1:.1f} m (gate off {len(raw) * .1:.1f} m)")
else:
    mm = float(sys.argv[2]); g = np.random.default_rng(7); rows = []
    for f in files:
        def jit(z):
            fr = z["freqs"].astype(float); tot_ = 0
            for k in ("tx", "rx"):
                u, inv = np.unique(np.round(z[k].astype(float), 3), axis=0, return_inverse=True)
                tot_ = tot_ + (g.standard_normal(len(u)) * mm / 1000)[inv.ravel()]     # each antenna spot off in depth
            z["H_hollow"] = (z["H_hollow"] * np.exp(-2j * np.pi * fr[None, :] * tot_[:, None] / 299792458.)).astype(z["H_hollow"].dtype)
        q, M, heard, raw = changed(f, jit); rows.append(V.score(q, M, both))
    print(f"antenna spots off {mm:g} mm rms in depth:", tot(rows))
