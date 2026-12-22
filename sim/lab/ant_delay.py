"""Extra one-way path of the G502 walls (the depth error), from the simulator's even slab and from the solved hollow block with plaster (sim/hollow.py, block_shape.py), and whether the block's two faces can be told apart in its own echo. Simulated / calculated."""
import os, sys, numpy as np; os.environ.update(VILLA="G502", HARD="1"); sys.path[:0] = ["sim", "sim/lab"]
import villa as V, hollow as H, block_shape as B
c0 = 299792458.; F = np.arange(1.55e9, 4.851e9, 10e6); damp = V.HARD_INFO.get("damp_db", 0.)
print(f"G502: HB_EPS {V.HB_EPS:.2f}, factors {V.EPSF}, drawn damp {damp:.1f} dB")
for k, t in (("out", .2), ("in", .1)):
    es = V.HB_EPS * V.EPSF.get(k, 1.); print(f"even slab {k}: eps {es:.2f}, shift " + ", ".join(f"{a} deg {100 * t * (np.sqrt(es - np.sin(np.radians(a)) ** 2) - np.cos(np.radians(a))):.1f} cm" for a in (0, 30, 45)))
def tr(L, per, ang, F=F): return np.array([B.layers([(d, [(w, e(f)) for w, e in cc]) for d, cc in L], f, per, ang, N=6) for f in F]).conj()
def shift(T, tt, ang):   # group delay minus the same way through air, in cm of one-way path
    ph = np.unwrap(np.angle(T)); return 100 * (-np.gradient(ph, F) / (2 * np.pi) * c0 - tt * np.cos(np.radians(ang)))
def pulse(T, tt, lo, hi):   # where a radar using only lo..hi GHz sees the peak, cm of extra one-way path
    k = (F >= lo * 1e9) & (F <= hi * 1e9); d = np.arange(-.2, 1.2, .002); w = np.hanning(k.sum()); A = np.abs(np.exp(2j * np.pi * np.outer(d, F[k]) / c0) @ (w * T[k] * np.exp(2j * np.pi * F[k] * tt / c0) * np.exp(-2j * np.pi * F[k] * tt / c0)))
    return A
for kind, dmp in (("out", damp), ("out", 0.), ("in", 0.)):
    L, p = H.draw(kind, "G502", dmp); tt = p["t"] + 2 * p["plaster"]
    print(f"\nsolved block '{kind}' (damp {dmp:.1f} dB): shell {p['shell'] * 100:.1f} cm, concrete share {p['share']:.2f}, eps {p['eps']:.1f}, plaster {p['plaster'] * 100:.1f} cm eps {p['plaster_eps']:.1f}")
    for ang in (0, 30):
        T = tr(L, p["period"], ang)[:, 1]
        d = np.arange(-.1, 1.0, .002)
        def peak(lo, hi):
            k = (F >= lo * 1e9) & (F <= hi * 1e9); E = np.exp(2j * np.pi * np.outer(d, F[k]) / c0) @ (np.hanning(k.sum()) * T[k]) * 1.0
            x = d[np.abs(E).argmax()] - tt * np.cos(np.radians(ang)); return 100 * x
        g = shift(T, tt, ang); w = np.abs(T) ** 2
        print(f"  {ang:2d} deg: whole band 1.6-4.8 pulse {peak(1.6, 4.8):5.1f} cm | 1.6-2.4 {peak(1.55, 2.45):5.1f} | 2.4-3.2 {peak(2.4, 3.2):5.1f} | 3.2-4.0 {peak(3.2, 4.0):5.1f} | 4.0-4.8 {peak(3.95, 4.85):5.1f} | strength-weighted group delay {np.sum(g * w) / w.sum():5.1f} | single tones 1.6 and 4.8: {np.interp(1.6e9, F, g):5.1f}, {np.interp(4.8e9, F, g):5.1f}")
    R = tr(L, p["period"], 0)[:, 0]; k = (F >= 1.6e9) & (F <= 4.8e9); d = np.arange(-.15, 1.2, .005); E = np.abs(np.exp(-4j * np.pi * np.outer(d, F[k]) / c0) @ (np.hanning(k.sum()) * R[k])); E2 = np.abs(np.exp(4j * np.pi * np.outer(d, F[k]) / c0) @ (np.hanning(k.sum()) * R[k])); E = E if E.max() > E2.max() else E2
    pk = [i for i in range(1, len(d) - 1) if E[i] >= E[i - 1] and E[i] > E[i + 1] and E[i] > E.max() * .1]
    print("  its own echo, peaks (depth cm, dB under strongest): " + ", ".join(f"{100 * d[i]:.0f} ({20 * np.log10(E[i] / E.max()):.0f})" for i in pk))
