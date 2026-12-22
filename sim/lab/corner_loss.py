"""Measure the outer wall's loss with two units: one sends on one side, the other receives round the corner on the next side. The straight line crosses the outer wall twice and, close to the corner, no inner wall. That is the same two passes as in the echo of an inner wall (wall_strength.py needs them within 3 dB). Full field from above, G502, 1 to 2 GHz (cross6.py runs, already made). Simulated.
Danger: the wave that bends round the outside corner. Its length is known (the corner's place is seen from outside), so both waves are fitted together: level through the walls A, round the corner B.
Error printed = measured two-way loss minus the slab formula, so 0 = right.
PREDICTION 13:34, before the first run: with lines whose two paths differ by more than 0.25 m, doors shut, the middle error is within 3 dB, single lines spread by 5 dB. Near the corner the bent wave wins and the plain peak is more than 10 dB too strong.
RESULT 13:35, G502: with 0.5 to 1 m between the two waves and no inner wall 3.8 dB too much loss (46 lines, spread 3.7 dB), beyond 1 m 5.2 dB (57 lines, spread 2.4), 0.25 to 0.5 m 2.9 dB too little (16 lines). Under 0.25 m useless, the bent wave wins. Limit was 3 dB: FAILED. The house without inner walls shows the same error, so furniture or inner walls do not cause it; cause not known.
BLIND READING, fixed 13:35 before I saw any run of G501: all lines with 0.5 to 1 m between the two waves that meet no window and no outside door (both seen from outside); columns and inner walls stay in, because nobody outside sees them. Loss = middle of the fitted levels. OFFSET = its error on G502 with doors shut and all 18 sender places (fixed 13:36; known then: -3.6 dB in the house without inner walls, 9 places), used unchanged on G501, doors shut, 18 places. PASS: G501 within 3 dB. Then the strength test can use it.
OFFSET read 13:52, G502, doors shut, 18 places: -5.7 dB (129 lines, 49 of them through an inner wall or door). By corner: front west -4.9, front east -10.7, back west -3.4, back east -20.5 dB. The corners differ by 17 dB, so one offset for all is a poor correction. The judgement on G501 stays as fixed: within 3 dB.
Usage: VILLA=G502 python sim/lab/corner_loss.py results/oneside/around/v10/cross"""
import os, sys; sys.path[:0] = ["sim", "sim/lab"]
from cross6 import *
def one(c):
    er = OUT[0] - 1j * OUT[1] / (2 * np.pi * F * 8.8541878128e-12); s = np.sqrt(er - 1 + c * c); r = (c - s) / (c + s); k = 2 * np.pi * F / C; ph = np.exp(-1j * k * s * .2); return (1 - r * r) * ph / (1 - r * r * ph ** 2) * np.exp(1j * k * c * .2)
def seen_out(p, q):
    """window or outside door on the straight line"""
    for w in V.WALLS:
        if w["grp"] != "out" or not w["z"][0] <= Z < w["z"][1]: continue
        i = 1 if w["axis"] == "x" else 0; at = w["at"]
        if (p[i] - at) * (q[i] - at) >= 0: continue
        u = p[1 - i] + (q[1 - i] - p[1 - i]) * (at - p[i]) / (q[i] - p[i])
        if any(a <= u <= b for a, b, *_ in [x for x in w["windows"] if x[2] < Z < x[3]] + list(w["doors"])): return 1
    return 0
def corner(s, t): return np.array([W if "east" in (s, t) else 0., D if "back" in (s, t) else 0.])
def lines(folder, kind):
    out = []
    for k, (s, u) in enumerate(SEND):
        if not os.path.exists(f"{folder}/{kind}_{k}.npz"): continue
        X, A = np.load(f"{folder}/{kind}_{k}.npz")["X"], (np.load(f"{folder}/air_{k}.npz")["X"] if os.path.exists(f"{folder}/air_{k}.npz") else air_of(folder, k)); p = np.array(place(s, u))
        for (t, v), x, a in zip(RECV, X, A):
            if t == s or t == dict(front="back", back="front", west="east", east="west")[s]: continue
            r = np.array(place(t, v)); R = np.hypot(*(r - p)); d = np.abs(r - p) / R; n, door, bad, clear = line(p, r); vis = seen_out(p, r); q = corner(s, t); L2 = np.hypot(*(p - q)) + np.hypot(*(r - q)); ex = one(d[0]) * one(d[1]); y = x / a / ex; w = np.sqrt(np.hanning(len(F) + 2)[1:-1]); g = (F - F.mean()) / np.ptp(F) * 2; e2 = np.exp(-2j * np.pi * F * (L2 - R) / C) / ex
            M = np.stack([w, w * g, w * e2, w * e2 * g], 1); z = np.linalg.lstsq(M, w * y, rcond=1e-3)[0]; dd = np.arange(-.15, .85, .005); pk = np.abs((y * w * w) @ np.exp(2j * np.pi * np.outer(F, dd) / C)).max() / (w * w).sum(); db = lambda q: 20 * np.log10(abs(q) + 1e-9)
            slow = float(np.angle(np.exp(1j * np.diff(np.unwrap(np.angle(ex))))).mean()) / (2 * np.pi * (F[1] - F[0])) * -C; out.append((k, v, n, door, bad, min(np.hypot(*(p - q)), np.hypot(*(r - q))), L2 - R - slow, db(pk), db(z[0]), db(z[2]), db(np.sqrt(np.mean(abs(ex) ** 2))), vis, ("front", "back", "west", "east").index(t)))
    return np.array(out)
def corner_name(k, t):
    a = {SEND[k][0], ("front", "back", "west", "east")[int(t)]}; return " ".join(x for x in ("front", "back", "west", "east") if x in a)
if __name__ == "__main__":
    print("error of the two-way loss in dB; gap = how much later the bent wave comes than the wave through the walls")
    for kind in ("none", "shut", "open"):
        T = lines(sys.argv[1], kind); print(f"{kind}: {len(T)} lines round a corner, {int((T[:, 4] == 0).sum())} through plain wall twice, loss by the formula {T[:, 10].mean():.1f} dB")
        for lo, hi in ((-1, .1), (.1, .25), (.25, .5), (.5, 1.), (1., 9.)):
            for n in (0, 1):
                m = (T[:, 4] == 0) & (T[:, 3] == 0) & (T[:, 2] == n) & (T[:, 6] > lo) & (T[:, 6] <= hi)
                if m.sum() > 3: q = T[m]; print(f"   gap {lo:4.2f} to {hi:4.2f} m, {n} inner walls: {m.sum():3d} lines | peak {np.median(q[:, 7]):6.1f} (spread {q[:, 7].std():4.1f}) | fitted {np.median(q[:, 8]):6.1f} (spread {q[:, 8].std():4.1f}) | bent wave against air {np.median(q[:, 9]):6.1f}")
        m = (T[:, 11] == 0) & (T[:, 6] > .5) & (T[:, 6] <= 1.); q = T[m]; print(f"   BLIND reading: {m.sum()} lines ({int((q[:, 4] > 0).sum())} through a hidden column, {int(((q[:, 2] > 0) | (q[:, 3] > 0)).sum())} through an inner wall or door): error {np.median(q[:, 8]):.1f} dB; by corner " + ", ".join(f"{c} {np.median(q[k_, 8]):.1f} ({k_.sum()})" for c, k_ in ((c, np.array([corner_name(int(a), b) == c for a, b in zip(q[:, 0], q[:, 12])])) for c in ("front west", "front east", "back west", "back east")) if k_.any()))
