"""How many Fourier waves does the hollow-block solver need? block_shape.layers with N waves against a finite
difference grid of 1 mm (ant_blockcheck.fdfd), 5 block shapes, 4 angles, 33 tones. CALCULATED, 2D, no measurement.
Usage: ant_waves.py <cache folder> ; run again until it prints the table (each run works for about 75 s)."""
import os, sys, time, numpy as np
import block_shape as B, ant_blockcheck as A
NS = (6, 8, 10, 12, 16, 24); ANGS = (0, 5, 20, 40); F = np.arange(1.6e9, 4.81e9, .1e9); d = sys.argv[1]; t0 = time.time(); shapes = A.shapes()
todo = [(i, a) for i in range(len(shapes)) for a in ANGS if not os.path.exists(f"{d}/w_{i}_{a}.npy")]
for i, a in todo:
    if time.time() - t0 > 45: print("more to do:", len(todo)); sys.exit()
    _, per, L = shapes[i]; np.save(f"{d}/w_{i}_{a}.npy", np.array([A.fdfd(L, f, per, a, h=.001) for f in F])); todo = todo[1:]
band = lambda x: np.array([10 * np.log10(np.mean(np.abs(x[(F >= lo - 1e6) & (F <= lo + .8e9 + 1e6)]) ** 2)) for lo in (1.6e9, 2.4e9, 3.2e9, 4.0e9)])
res = {}
for N in NS:
    for a in ANGS:
        bt, br, wt, wr = [], [], [], []
        for i, (_, per, L) in enumerate(shapes):
            v = np.load(f"{d}/w_{i}_{a}.npy"); s = np.array([B.layers([(t, [(w, e(f)) for w, e in c]) for t, c in L], f, per, a, N=N) for f in F])
            bt += list(np.abs(band(s[:, 1]) - band(v[:, 1]))); br += list(np.abs(band(s[:, 0]) - band(v[:, 0])))
            wt += list(np.abs(20 * np.log10(np.abs(s[:, 1] / v[:, 1])))); loud = np.abs(v[:, 0]) > 10 ** (-15 / 20); wr += list(np.abs(20 * np.log10(np.abs(s[loud, 0] / v[loud, 0]))))
        res[N, a] = max(bt), max(br), max(wt), max(wr)
print("waves | deg | worst band: passage, reflection dB | worst tone: passage, reflection (louder than -15 dB) dB")
for (N, a), v in res.items(): print(f"{N:5d} | {a:3d} | {v[0]:5.2f} {v[1]:5.2f} | {v[2]:5.2f} {v[3]:5.2f}")
# time for one villa's table: 4 kinds x 201 tones x 41 angles, on this one core
_, per, L = shapes[0]
for N in NS:
    t = time.time(); n = 0
    for f in F[::2]:
        lay = [(q, [(w, e(f)) for w, e in c]) for q, c in L]
        for a in range(0, 81, 8): B.layers(lay, f, per, a, N=N); n += 1
    print(f"{N:2d} waves: {(time.time() - t) / n * 1000:.2f} ms a solve, one table {(time.time() - t) / n * 4 * 201 * 41:.0f} s on one core")
