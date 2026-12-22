"""The line about 1.05 m behind the face in the 20 m files: folding, ringing in the hollow block, roof or floor edge? (1) ringing: the G502 outer block's own echo, from the same block solver the scan used;
(2) the line as it is in the two files (antenna pairs under 0.15 m apart, straight-on distance); (3) how much of it is the same all along the face, i.e. could be subtracted. Simulated / calculated. Run: ... ant_ridge.py"""
import os, sys, numpy as np
os.environ.update(HARD="1", VILLA="G502", SIDE="west"); sys.path[:0] = ["sim", "sim/lab"]
import villa as V, hollow as H, block_shape as B
C0 = 299792458.0; n = 8192; f = np.linspace(1.6e9, 4.8e9, 401); df = f[1] - f[0]; dd = C0 / (2 * n * df)       # metres of depth per bin
def profile(x): p = np.fft.ifft(x * np.blackman(len(f)), n=n, axis=-1); return p
def table(p, L):
    fc = f[::4]; v = np.array([B.layers([(d, [(w, e(q)) for w, e in cc]) for d, cc in L], q, p["period"], 0., N=6)[0] for q in fc]).conj()
    return np.interp(f, fc, v.real) + 1j * np.interp(f, fc, v.imag)
D = np.arange(.3, 1.81, .15)
def show(name, p, ref):                                  # p: complex profile(s); level per depth against the face, best within +-7 cm, middle of all
    a = np.abs(np.atleast_2d(p)); vals = []
    for d in D:
        k = np.arange(int(round((d - .075) / dd)), int(round((d + .075) / dd))); vals.append(20 * np.log10(np.median(a[:, k % n].max(1) / ref)))
    print(f"{name:34s}", " ".join(f"{x:5.0f}" for x in vals))
print(f"{'dB against the face, at depth (m)':34s}", " ".join(f"{d:5.2f}" for d in D))
L, p = H.draw("out", "G502", V.HARD_INFO.get("damp_db", 0.)); R = profile(table(p, L)); show("block alone, hollow (calculated)", R, np.abs(R).max())
solid = [(.2, [(1., B.eps(p["eps"] * .6 + .4, p["loss"]))])]
R2 = profile(table(p, solid)); show("same wall as an even slab", R2, np.abs(R2).max())
for side in ("west", "front"):
    z = np.load(f"results/neon/raw_hollow_G502_{side}_far20_pole.npz"); X = z["H_hollow"].astype(complex); tx, rx = z["tx"].astype(float), z["rx"].astype(float); a = float(z["dist"])
    c = np.abs(rx[:, 0] - tx[:, 0]) < .15; P = profile(X[c]); L0 = np.sqrt((rx[c, 0] - tx[c, 0]) ** 2 + (rx[c, 2] - tx[c, 2]) ** 2 + (2 * a) ** 2)
    idx = (L0[:, None] / (2 * dd) + np.arange(n)[None, :]) % n; i = idx.astype(int); w = idx - i
    Q = (1 - w) * np.take_along_axis(P, i % n, 1) + w * np.take_along_axis(P, (i + 1) % n, 1)          # zero = straight-on echo of the face
    Q = Q * np.exp(2j * np.pi * f[0] * L0[:, None] / C0)                                              # same carrier phase for every pair
    face = np.abs(Q[:, np.arange(-40, 41) % n]).max(1); keep = face > .5 * np.median(face)
    show(f"{side} file, {keep.sum()} pairs", Q[keep] / face[keep, None], 1.0)
    for d in (0.0, 0.3, 0.6, 1.05, 1.2):
        k = int(round(d / dd)); v = Q[keep, k] / face[keep]; tot = np.mean(np.abs(v) ** 2); com = np.abs(np.mean(v)) ** 2
        print(f"   {side}: at {d} m, share of the power that is the same on all pairs {com / tot:.2f}; left after subtracting the common part {10 * np.log10(max(1 - com / tot, 1e-6)):.1f} dB")
g = V.GAPS; Dp = float(V.OUT["depth"]); period = C0 / (2 * 8e6)
print(f"\nfolding, tones 8 MHz apart (repeat {period:.3f} m of depth): far garden wall seen from west {15 + g['east'] - period:.2f} m, from front {Dp + g['back'] - period:.2f} m; far house wall {15 - period:.2f} / {Dp - period:.2f} m")
for name, h in (("first floor slab edge", 3.5), ("roof edge", 7.0)):
    for hr in (2.3, 2.8): print(f"{name}, antenna {hr} m: {np.hypot(a, h - hr) - a:.2f} m of depth")

print("\nby antenna heights (tx, rx): where the line peaks between 0.85 and 1.30 m, its level, and the same-on-all-pairs share there; and across places along the face")
for side in ("west", "front"):
    z = np.load(f"results/neon/raw_hollow_G502_{side}_far20_pole.npz"); X = z["H_hollow"].astype(complex); tx, rx = z["tx"].astype(float), z["rx"].astype(float); a = float(z["dist"])
    c = np.abs(rx[:, 0] - tx[:, 0]) < .15; P = profile(X[c]); L0 = np.sqrt((rx[c, 0] - tx[c, 0]) ** 2 + (rx[c, 2] - tx[c, 2]) ** 2 + (2 * a) ** 2); T, R_ = tx[c], rx[c]
    ks = np.arange(-40, int(2 / dd)); idx = (L0[:, None] / (2 * dd) + ks[None, :]) % n; i = idx.astype(int); w = idx - i
    Q = ((1 - w) * np.take_along_axis(P, i % n, 1) + w * np.take_along_axis(P, (i + 1) % n, 1)) * np.exp(2j * np.pi * f[0] * L0[:, None] / C0)
    face = np.abs(Q[:, :80]).max(1); keep = face > .5 * np.median(face); Q = Q / face[:, None]; dep = ks * dd
    win = (dep >= .85) & (dep <= 1.3)
    for h1, h2 in sorted({(round(float(p), 1), round(float(q), 1)) for p, q in zip(T[:, 2], R_[:, 2])}):
        m = keep & (np.abs(T[:, 2] - h1) < .05) & (np.abs(R_[:, 2] - h2) < .05); A = np.median(np.abs(Q[m][:, win]), 0); j = int(A.argmax()); v = Q[m][:, win][:, j]
        print(f"  {side} {h1}->{h2} m, {m.sum()} pairs: peak at {dep[win][j]:.2f} m, {20 * np.log10(A[j]):.0f} dB, same share {abs(v.mean()) ** 2 / np.mean(abs(v) ** 2):.2f}")
    m = keep & (np.abs(T[:, 2] - 2.3) < .05) & (np.abs(R_[:, 2] - 2.3) < .05); along = 0 if side == "front" else 1; u = T[m, along]; v = Q[m][:, win]; j = int(np.median(np.abs(v), 0).argmax())
    lv = [20 * np.log10(np.median(np.abs(v[(u >= s) & (u < s + 1), j]))) for s in np.arange(0, 11, 1.0) if ((u >= s) & (u < s + 1)).any()]
    print(f"  {side} along the face, 1 m steps, dB:", " ".join(f"{x:.0f}" for x in lv))
