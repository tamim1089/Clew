"""Do the 77 % marks come from inner walls or from the yard mirrored in the house wall? Follows two echoes metre by metre along the facade.
Run: HARD=1 VILLA=G502 SIDE=east PYTHONPATH=sim:sim/lab .venv/bin/python sim/lab/claude_check77.py"""
import numpy as np, villa as V
from scipy.signal.windows import blackmanharris
C = 299792458.; g = V.OUT["gap"]["east"]; nb = V.OUT["neighbours"]["east"]
print("garden wall %.2f m from the house, neighbour %.2f m behind it, from y %.1f to %.1f" % (g, nb["d"], nb["a"], nb["b"]))
print("true inner walls: depth 1.63 (y 0.0-8.0), 3.66 (y 8.0-11.4), 6.25 (y 5.5-8.0)")
for name in ("S1_cp_wide", "S4_drone_pitchdown_cp", "S5_bistatic_elev_cp", "S6b_high76_p32", "S6a_high82_p45", "S6c_high85_p55"):
    q = np.load(f"results/neon/standoff_G502_east_{name}.npz"); f = q["freqs"]; nf = len(f); w = blackmanharris(nf); w /= w.mean(); N = 1 << int(np.ceil(np.log2(nf * 8)))
    tx, rx = q["tx"].astype(float), q["rx"].astype(float); r = np.arange(N) * C / (N * (f[1] - f[0])) / 2; a = float(q["dist"])
    xm = .5 * (tx[:, 0] + rx[:, 0]); dx = rx[:, 0] - tx[:, 0]; z = .5 * (tx[:, 2] + rx[:, 2])
    P = np.abs(np.fft.ifft(q["H_hh"] * w[None], n=N, axis=1)) ** 2; print("==", name)
    for lab, X in (("garden wall foot, mirrored", a + g), ("neighbour foot, mirrored", a + g + nb["d"])):
        R = .5 * np.sqrt(dx ** 2 + 4 * X ** 2 + 4 * z ** 2); far = np.abs(r[None] - R[:, None])
        E = np.where(far < .05, P, 0); B = np.array([np.median(P[i][(far[i] > .15) & (far[i] < .45)]) for i in range(len(R))])
        db = lambda v: 10 * np.log10(np.median(v) + 1e-30)
        print("  %-27s predicted %.2f m, found %+.3f m off | " % (lab, np.median(R), np.median(r[E.argmax(1)] - R)) +
              " ".join("%d:%.0f/%.0f" % (y, db(E.max(1)[s]), db(B[s])) for y in range(12) for s in [(xm >= y) & (xm < y + 1)] if s.any()))
