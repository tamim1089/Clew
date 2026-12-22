"""Mole: can a step comb find G502's stair in the stored front scan (rows 2.0 and 2.3 m)? Simulated scan, 1 microwatt noise added.
PREDICTION, written before the run: true stair position ranks in the best 10 % of front positions; kill if under the best 20 %, or if a wrong comb does as well.
Run: PYTHONPATH=sim:sim/lab .venv/bin/python sim/lab/mole_stair_find.py [scan.npz [same_scan_without_stair.npz]]
The second file adds the case "stair alone" (first minus second)."""
import sys
import numpy as np
import things_score as S

X = (6.979 + 8.579) / 2
F = sys.argv[1] if len(sys.argv) > 1 else "results/neon/raw_hollow_G502_front_hood05_fb40.npz"
R = S.load(F, 1)
CASES = [("same-everywhere part removed", S.remove_same_everywhere(R)), ("raw", R["H"])]
if len(sys.argv) > 2:
    B = S.load(sys.argv[2], 1)
    assert np.allclose(B["tx"], R["tx"]) and np.allclose(B["rx"], R["rx"]), "the two scans do not have the same positions"
    CASES.append(("stair alone (first minus second)", R["H"] - B["H"]))
u = np.arange(0.8, 14.21, 0.1)
for label, H in CASES:
    P, dL, f0 = S.compress(H, R["f"])
    mask = np.ones(len(R["tx"]), bool)
    cache = {}

    def amp(y0, run, rise, n=7):
        d = y0 + run * np.arange(1, n + 1); z = rise * np.arange(1, n + 1)
        return np.array([np.abs(S.focus_column([P], dL, f0, R["tx"], R["rx"], R["a"], ui, d, z, mask)[0]) ** 2 for ui in u])

    def score(A):
        L = 10 * np.log10(A + 1e-30); L = L - np.median(L, 0)          # each corner against the same depth and height elsewhere along the front
        s = L.mean(1)
        return np.array([s[np.abs(u - q) <= 0.45].mean() for q in u])   # the flight is 1.6 m wide

    def rank(s):
        i = np.argmin(np.abs(u - X))
        return 100 * np.mean(s > s[i]), u[np.argmax(s)], s[i]

    print(label)
    for name, y0, run, rise in (("true stair", .6, .28, .25), ("wrong start +14 cm", .74, .28, .25), ("wrong start +1 m", 1.6, .28, .25),
                                ("wrong start +2.5 m", 3.1, .28, .25), ("flat row, no rise", .6, .28, .0), ("wrong run 0.40", .6, .40, .25), ("UAE rise 0.175", .6, .28, .175)):
        r, best, val = rank(score(amp(y0, run, rise)))
        print(f"  {name:20s}: true x beaten by {r:4.0f} % of positions, best position x = {best:4.1f} (stair {X:.2f}), score there {val:+.1f} dB")
