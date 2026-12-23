"""Wolf: sums for wave_wolf.txt. CALCULATED. (1) six places, two opposite units 20 m outside the garden wall: share of the echo in the best two, best over average; geometry and chest facing only, as wolf_far.py, no walls' loss difference beyond 14 dB per inner wall. (2) 10 cm block: from fox pile1_out."""
import os, sys, importlib, numpy as np
sys.path[:0] = ["sim"]; rng = np.random.default_rng(7)
def walls(W, p, q):
    n = 0
    for w in W:
        k = 1 if w["axis"] == "x" else 0; d = q[k] - p[k]
        if abs(d) < 1e-9: continue
        t = (w["at"] - p[k]) / d
        if 0.01 < t < 0.999 and w["a"] <= p[1 - k] + t * (q[1 - k] - p[1 - k]) <= w["b"]: n += 1
    return n
S = []
for v in ("G501", "G502", "G503", "G504", "G505"):
    os.environ.update(VILLA=v, HARD="1"); import villa as V; importlib.reload(V)
    D = float(next(w["at"] for w in V.WALLS if w["name"] == "back")); W = [w for w in V.WALLS if w["z"][0] < 1]
    U = [np.array((a, y)) for y in (-22.1, D + 22.1) for a in (-2.5, 7.5, 17.5)]
    for _ in range(120):
        p = np.array([rng.uniform(.4, 14.6), rng.uniform(.4, D - .4)]); face = rng.uniform(0, 2 * np.pi); e = np.array([np.cos(face), np.sin(face)])
        f = []
        for u in U:
            r = np.hypot(*(u - p)); n = max(walls(W, p, u) - 1, 0); br = .2 + .8 * max(float((u - p) @ e / r), 0); f.append(r ** -4 * 10 ** (-1.4 * n) * br ** 2)
        S.append(sorted(f, reverse=True))
S = np.array(S)
print(f"{len(S)} body spots, G501 to G505 ground floors, 6 places (3 each on two opposite sides): best 2 hold {np.median(S[:, :2].sum(1) / S.sum(1)):.2f} of the summed echo (middle value); best place over average place {np.median(10 * np.log10(S[:, 0] / S.mean(1))):.1f} dB")
