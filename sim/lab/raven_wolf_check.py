"""Second look at Wolf's place rows: the same geometry as sim/lab/wolf_far.py (front and back units, 3 places each), written again here. Calculated from plan geometry."""
import os, importlib, sys, numpy as np; sys.path[:0] = ["sim"]; rng = np.random.default_rng(7); two, best, far_err, n_err = [], [], 0, 0; err = np.random.default_rng(11)
def walls(W, p, q):
    n = 0
    for w in W:
        k = 1 if w["axis"] == "x" else 0; d = q[k] - p[k]
        if abs(d) < 1e-9: continue
        t = (w["at"] - p[k]) / d
        if 0.01 < t < 0.999 and w["a"] <= p[1 - k] + t * (q[1 - k] - p[1 - k]) <= w["b"]: n += 1
    return n
for v in ("G501", "G502", "G503", "G504", "G505"):
    os.environ.update(VILLA=v, HARD="1"); import villa as V; importlib.reload(V)
    D = float(next(w["at"] for w in V.WALLS if w["name"] == "back")); W = [w for w in V.WALLS if w["z"][0] < 1]
    places = [(a, -22.1) for a in (-2.5, 7.5, 17.5)] + [(a, D + 22.1) for a in (-2.5, 7.5, 17.5)]
    inner = [w for w in W if 0.2 < w["at"] < (15 if w["axis"] == "y" else D) - 0.2]
    for _ in range(120):
        p = np.array([rng.uniform(.4, 14.6), rng.uniform(.4, D - .4)]); face = rng.uniform(0, 2 * np.pi); e = np.array([np.cos(face), np.sin(face)]); f = []
        for u in places:
            u = np.array(u); r = np.hypot(*(u - p)); n = max(walls(W, p, u) - 1, 0); f.append(r ** -4 * 10 ** (-1.4 * n) * (.2 + .8 * max(float((u - p) @ e / r), 0)) ** 2)
        f = np.sort(f)[::-1]; two.append(f[:2].sum() / f.sum()); best.append(10 * np.log10(f[0] / f.mean()))
        for _ in range(5):          # a mark up to 1.5 m off, any direction
            m = p + 1.5 * np.sqrt(err.uniform()) * np.array([np.cos(t := err.uniform(0, 2 * np.pi)), np.sin(t)]); n_err += 1; far_err += walls(inner, p, m) > 0
print(f"best 2 of 6 places hold {np.median(two):.2f} of the summed echo (middle); best place over average {np.median(best):.1f} dB (middle); inner wall between person and mark {far_err / n_err:.2f}")
print(f"spread loss 27 m against 6 m: {40 * np.log10(27 / 6):.1f} dB; range cell of 83.5 MHz: {299792458 / 2 / 83.5e6:.2f} m")
