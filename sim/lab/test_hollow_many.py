"""hollow.layers_many (all tones and angles in one batch) against block_shape.layers (one at a time), same drawn blocks. Small sample, seconds on one core."""
import os, sys, time, importlib, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.dirname(HERE), HERE]
H = importlib.import_module(sys.argv[1] if len(sys.argv) > 1 else "hollow"); import block_shape as B
f = np.array([1.6e9, 2.404e9, 3.6e9, 4.8e9]); ang = np.array([0., 18., 46., 80.]); worst = 0.; told = tnew = 0.
for villa in ("G501", "G503"):
    for kind in H.KINDS:
        for N in (6, 10):
            L, p = H.draw(kind, villa, 0.); t0 = time.time(); a = np.array([[B.layers([(d, [(w, e(q)) for w, e in cc]) for d, cc in L], q, p["period"], x, N=N) for x in ang] for q in f]); t1 = time.time()
            b = np.stack(H.layers_many(L, f, p["period"], ang, N), -1); t2 = time.time(); assert np.isfinite(a).all() and np.isfinite(b).all() and a.shape == b.shape == (4, 4, 2) and np.ptp(np.abs(b)) > .01; worst = max(worst, np.abs(a - b).max()); told += t1 - t0; tnew += t2 - t1
print(f"largest difference {worst:.1e} (field, 1 = full echo); one at a time {told:.2f} s, batch {tnew:.2f} s"); assert worst < 1e-9
f = np.linspace(1.6e9, 4.8e9, 10); L, p = H.draw("out", "G501", 0.); t0 = time.time(); b = np.stack(H.layers_many(L, f, p["period"], H.ANG, 6), -1); s = time.time() - t0
print(f"10 tones x {len(H.ANG)} angles in {s:.2f} s: a whole table (4 blocks, 201 tones) about {s * 201 / 10 * 4:.0f} s; sample r, t at 1.6 GHz straight on: {b[0, 0]}, one at a time {np.array(B.layers([(d, [(w, e(f[0])) for w, e in cc]) for d, cc in L], f[0], p['period'], 0., N=6))}")
