"""Fox: settle test rows from files already here. A: hollow block slant loss and ringing (block_shape solver, G502 outer and inner block as drawn).
B: furniture place, size, material from v1 minus v2 (pictures of fox_furnpix.py). Every threshold swept. SIMULATED / calculated."""
import os, sys, numpy as np
os.environ.update(VILLA="G502", HARD="1"); sys.path[:0] = ["sim", "sim/lab"]
import villa as V, hollow as H, block_shape as B
C0 = 299792458.0; S = sys.argv[1]
f = np.arange(1.6e9, 4.81e9, 16e6); n = 8192; dep = np.arange(n) * C0 / (2 * n * 16e6)
def ring(R):
    h = np.abs(np.fft.ifft(R * np.hanning(len(f)), n)); h /= h[dep < 0.15].max()
    return " ".join(f"beyond {x:.2f} m {20 * np.log10(h[(dep > x) & (dep < 3)].max()):.0f} dB" for x in (0.25, 0.5, 0.75, 1.0))
for kind in ("out", "in"):
    L, p = H.draw(kind, "G502", 0.0); per = p["period"]; tt = p["t"] + 2 * p["plaster"]
    for a in (0.0, 45.0):
        v = np.array([[B.layers([(d, [(w, e(q)) for w, e in cc]) for d, cc in L], q, per, a, N=6)[k] for k in (0, 1)] for q in f]).conj()
        print(f"A {kind:3s} block {tt * 100:.0f} cm, {a:.0f} deg: one-way loss mean {-20 * np.log10(np.mean(np.abs(v[:, 1]))):.1f} dB (1.6-2.4: {-20 * np.log10(np.mean(np.abs(v[f < 2.4e9, 1]))):.1f}, 4.0-4.8: {-20 * np.log10(np.mean(np.abs(v[f > 4.0e9, 1]))):.1f}) | ringing {ring(v[:, 0])}", flush=True)
import things_score as T
Z = [np.load(f"{S}/pix{i}.npz") for i in range(4)]; u = Z[0]["u"]; d = np.concatenate([z["d"] for z in Z]); ref = float(Z[0]["ref"]); I = np.concatenate([z["img"] for z in Z], axis=-1)
own = 10 * np.log10((np.abs(I[2] - I[3]) ** 2).mean(0).max(0) / ref + 1e-30)
Hs = T.house_from_villa("G502"); P = Hs["pieces"]; mat = {q["name"]: q.get("mat", "?") for q in V.FURNITURE}
from scipy.ndimage import maximum_filter
pk = own == maximum_filter(own, size=(9, 9))
for lim in (-70, -60, -50, -45, -40):                                   # B1: mark places on the difference picture
    m = sorted(((own[i, j], u[i], d[j]) for i, j in zip(*np.nonzero(pk & (own >= lim)))), reverse=True)
    marks = T.merge_marks({"west": [(a, b, c, a) for a, b, c in m]}, Hs)
    for N in (18, 999):
        top = marks[:N]; h = T.match(top, P, "mid"); hf = T.match(top, P, "foot"); luck = np.mean([len(T.match(top, P, "mid", s)) for s in ((1.5, 0), (-1.5, 0), (0, 1.5), (0, -1.5))])
        print(f"B1 base minus empty, limit {lim}, at most {N}: marks {len(top)}, pieces within 0.4 m of middle {len(h)}, face on footprint {len(hf)}, luck {luck:.1f}")
peak = {}; errs = {3: [], 6: [], 10: []}
for q in P:                                                             # B2: width of the lit run, pieces whose own echo is above -50 dB, places given
    x0, x1, y0, y1 = q["box"][:4]; iu = np.flatnonzero((u >= y0 - 0.1) & (u <= y1 + 0.1)); jd = np.flatnonzero((d >= x0 - 0.15) & (d <= x0 + 0.35))
    sub = own[np.ix_(iu, jd)]; i, j = np.unravel_index(np.argmax(sub), sub.shape); i, j = iu[i], jd[j]; peak[q["name"]] = own[i, j]
    if own[i, j] < -50: continue
    for drop in errs:
        lit = own[:, max(j - 1, 0):j + 2].max(1) >= own[i, j] - drop; a = b = i
        while a > 0 and lit[a - 1]: a -= 1
        while b < len(u) - 1 and lit[b + 1]: b += 1
        errs[drop].append((q["name"], u[b] - u[a], y1 - y0))
for drop, e in errs.items():
    r = [abs(w - t) / t for _, w, t in e]
    print(f"B2 width from the run within {drop} dB: {len(e)} pieces, error over half the size for {sum(x > 0.5 for x in r)}, median error {np.median(r):.0%} | " + ", ".join(f"{n} {w:.2f}/{t:.2f}" for n, w, t in e))
met = np.array([mat[n].endswith("metal") for n in peak]); lv = np.array(list(peak.values()))
acc = max((np.mean((lv >= t) == met), t) for t in np.arange(-95, -20, 1))
print(f"B3 metal or not from own-echo level, best threshold picked with truth: {acc[0]:.0%} right at {acc[1]} dB; calling everything not metal: {np.mean(~met):.0%}")
