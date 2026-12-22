"""Does the place where an inner wall meets the outer wall show from outside, on the side where that wall is seen end on? Picture of the inside face of the outer wall (0.2 m deep) from the judge test's full-field runs (cross6.py): senders and receivers on the same side, 1 to 2 GHz, G502, with inner walls (shut) and without (none). Simulated, field upright, view from above.
Pairs whose flat echo off the wall comes less than SEP later or earlier than the path over the point are left out, so the flat faces themselves do not count. Windows and outside doors are seen from outside, so their edges are known and left out within 0.5 m.
PREDICTION 13:41, before the first run: with inner walls the joints stand at least 6 dB over the 90 % level of the other places at 2 of 2 joints (front 13.37 m, west 5.55 m), and nothing stands there without inner walls.
RESULT 13:42: FAILED. The pictures with and without inner walls are the same within 0.1 dB at front and west and within 1.1 dB at the back; the joints stand -2.0, +1.0 and -3.2 dB against the 90 % level. An inner wall seen end on does not show from outside.
Usage: VILLA=G502 python sim/lab/joint_image.py results/oneside/around/v10/cross"""
import os, sys; sys.path[:0] = ["sim", "sim/lab"]
from cross6 import *
SEP = float(os.environ.get("SEP", .35)); er = OUT[0]; J = dict(west=[], east=[], front=[], back=[])
for w in V.WALLS:
    if w["grp"] == "out" or not w["z"][0] <= Z < w["z"][1]: continue
    if w["axis"] == "x": J["west"] += [w["at"]] * (w["a"] < .3); J["east"] += [w["at"]] * (w["b"] > W - .3)
    else: J["front"] += [w["at"]] * (w["a"] < .3); J["back"] += [w["at"]] * (w["b"] > D - .3)
def leg(h, a):      # one way through air and 0.2 m of wall to a point h aside on the inside face
    lo, hi = np.zeros_like(h), np.full_like(h, .99999)
    for _ in range(50): p = (lo + hi) / 2; x = a * p / np.sqrt(1 - p * p) + .2 * p / np.sqrt(er - p * p); m = x < h; lo, hi = np.where(m, p, lo), np.where(m, hi, p)
    return a / np.sqrt(1 - p * p) + .2 * er / np.sqrt(er - p * p)
def image(folder, kind, s, u):
    a = A[s]; w = np.hanning(len(F) + 2)[1:-1]; I = np.zeros((len(u), len(F)), complex); n = np.zeros(len(u)); idx = [i for i, r in enumerate(RECV) if r[0] == s]; v = np.array([RECV[i][1] for i in idx])
    for k, (t, p) in enumerate(SEND):
        f = f"{folder}/{kind}_{k}.npz"
        if t != s or not os.path.exists(f): continue
        X = np.load(f)["X"][idx]; L = leg(np.abs(u - p), a)[:, None] + leg(np.abs(u[:, None] - v), a); flat = np.sqrt((v - p) ** 2 + 4 * a * a); g = (L - flat[None] > SEP + 2 * .2 * er ** .5 * 0) & (np.abs(v - p) > .3) & (np.abs(u[:, None] - v) < 4); amp = np.sqrt(np.maximum(np.abs(u - p), a))[:, None] * np.sqrt(np.maximum(np.abs(u[:, None] - v), a))
        for i in range(len(u)): q = g[i]; I[i] += ((amp[i, q, None] * np.exp(2j * np.pi * F * L[i, q, None] / C)) * X[q]).sum(0); n[i] += q.sum()
    return 20 * np.log10(np.abs((I * w).sum(1)) / np.maximum(n, 1) / w.sum() + 1e-12), n
if __name__ == "__main__":
    print(f"{os.environ['VILLA']}, separation {SEP} m; joints seen end on:", {k: np.round(sorted(q), 2).tolist() for k, q in J.items()})
    for s in ("front", "west", "back", "east"):
        L = W if s in ("front", "back") else D; u = np.arange(.6, L - .6, .05); o = next(w for w in V.WALLS if w["name"] == dict(front="facade").get(s, s)); ok = np.ones(len(u), bool)
        for q in [x[:2] for x in o["windows"] if x[2] < Z < x[3]] + [x[:2] for x in o["doors"]]: ok &= (u < q[0] - .5) | (u > q[1] + .5)
        for kind in ("shut", "none"):
            if not any(t == s and os.path.exists(f"{sys.argv[1]}/{kind}_{k}.npz") for k, (t, p) in enumerate(SEND)): continue
            I, n = image(sys.argv[1], kind, s, u); I = np.where(n > 5, I, np.nan); near = np.array([min([abs(x - j) for j in J[s]] or [9]) for x in u]); r = ok & (near > .5) & ~np.isnan(I); b90, b50 = np.percentile(I[r], (90, 50)); pk = sorted([(I[i], u[i]) for i in range(1, len(u) - 1) if ok[i] and I[i] >= I[i - 1] and I[i] >= I[i + 1]], reverse=True)[:6]
            print(f"  {s:5s} {kind}: middle {b50:.1f} dB, 90 % {b90:.1f} dB | at the joints over 90 %: " + ", ".join(f"{j:.2f} m {np.nanmax(np.where(np.abs(u - j) < .2, I, np.nan)) - b90:+.1f} dB" for j in J[s] if .6 < j < L - .6) + " | strongest places: " + ", ".join(f"{x:.2f} ({y - b90:+.1f})" for y, x in pk))
