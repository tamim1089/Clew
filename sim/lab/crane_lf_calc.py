"""Numbers the rule needs for a 0.5 to 1.5 GHz scan, from the hollow block tables only, no scan and no truth. Calculated.
Limit: the frozen -32 dB (against the house face, 1.6 to 4.8 GHz) moved by what "there and back through the house wall, off an inner wall, against the face's own echo" changes from that band to this one.
Drawing shift: the frozen 0.15 m moved by what the same echo path's lateness changes. Mean of G501 to G504. Also ground doorway against the wall beside it at this band.
  python sim/lab/crane_lf_calc.py"""
import os, sys, subprocess, numpy as np
C = 299792458.
if len(sys.argv) > 1:
    v = sys.argv[1]; sys.path[:0] = ["sim", "sim/lab"]; import villa as V, block_shape as B, hollow as H
    for lo, hi in ((1.6e9, 4.8e9), (.5e9, 1.5e9)):
        f = np.linspace(lo, hi, 201); fc = (lo + hi) / 2; lag = np.arange(-.4, 2., .005); E = np.exp(2j * np.pi * np.outer(lag, f) / C) * np.blackman(len(f)); E /= np.blackman(len(f)).sum(); got = {}
        for k in ("out", "in"):
            L, p = H.draw(k, v, V.HARD_INFO.get("damp_db", 0.)); r, t = H.layers_many(L, f, p["period"], [0.], 6); th = (.10 if k == "in" else .20) + 2 * p["plaster"]
            for n, x in (("R", r[:, 0].conj()), ("T", t[:, 0].conj() * np.exp(2j * np.pi * (f - fc) * th / C))): got[k + n] = x
        def peak(x): a = np.abs(E @ x); return 20 * np.log10(a.max()), lag[a.argmax()]
        a, b = peak(got["outT"] ** 2 * got["inR"]), peak(got["outR"])
        print("BAND", lo, a[0] - b[0], (a[1] - b[1]) / 2)
    sys.exit()
r = {}
for v in ("G501", "G502", "G503", "G504"):
    out = subprocess.run([sys.executable, __file__, v], env=dict(os.environ, VILLA=v, HARD="1"), capture_output=True, text=True, check=True).stdout
    for l in out.split("\n"):
        if l.startswith("BAND"): _, lo, db, m = l.split(); r.setdefault(float(lo), []).append((float(db), float(m))); print(v, l)
h, l = (np.mean(r[k], 0) for k in (1.6e9, .5e9))
print(f"inner echo against face: {h[0]:.1f} dB at 1.6-4.8, {l[0]:.1f} dB at 0.5-1.5 -> LIMIT {-32 + l[0] - h[0]:.1f} dB | lateness {h[1]:.3f} and {l[1]:.3f} m of depth -> SHIFT {.15 + l[1] - h[1]:.3f} m")
def strip(z1, z2, a, R, F):
    z = np.arange(z1, z2, .01) + .005; ex = np.sqrt(R ** 2 + (z - a) ** 2) - R; d = np.arange(-.3, .8, .01); g = np.exp(-4j * np.pi * np.outer(F, ex) / .299792458).sum(1) * .01 * np.sqrt(F / F.mean())
    return np.abs((g * np.hanning(len(F))) @ np.exp(4j * np.pi * np.outer(F, d) / .299792458)).max() / np.hanning(len(F)).sum()
for a in (1.2, 1.6):
    for R in (29., 36.):
        for n, F in (("0.5-1.5", np.linspace(.5, 1.5, 81)), ("1.6-4.8", np.linspace(1.6, 4.8, 81))): print(f"ground door, antenna {a} m, wall {R:.0f} m, {n} GHz, walk fully focused: {20 * np.log10(strip(2.1, 2.96, a, R, F) / strip(0, 2.96, a, R, F)):+.1f} dB")
