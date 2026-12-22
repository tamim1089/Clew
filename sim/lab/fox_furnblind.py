"""Fox: blind furniture marks, one scan, depth by depth. Rule fixed in docs/debate/agents/fox/furniture.md before the first run.
Usage: fox_furnblind.py <villa> <side> <cache.npz of v1_base made by things_score.py images>. SIMULATED data."""
import sys, os, numpy as np
from scipy.ndimage import maximum_filter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import things_score as T
LIFT, DMIN, LONG, NMAX = 15.0, 0.4, 1.5, 18
villa, side, path = sys.argv[1:4]
Z = np.load(path); Hs = T.house_from_villa(villa)
u, d = Z["u"], Z["d"]
P = (np.abs(Z["img_bg"]) ** 2).mean((0, 1)); Pdb = 10 * np.log10(P + 1e-30)
lift = Pdb - np.median(Pdb, axis=0, keepdims=True)
top = (lift == maximum_filter(lift, size=(int(round(0.5 / T.DU)) + 1, int(round(0.35 / T.DD)) + 1))) & (lift >= LIFT) & (d[None, :] >= DMIN)
marks = []
for i, j in zip(*np.nonzero(top)):
    lit = Pdb[:, max(j - 1, 0):j + 2].max(1) >= Pdb[i, j] - 6
    a = b = i
    while a > 0 and lit[a - 1]: a -= 1
    while b < len(u) - 1 and lit[b + 1]: b += 1
    if u[b] - u[a] <= LONG: marks.append((float(lift[i, j]), float(u[i]), float(d[j]), float(Pdb[i, j] - 10 * np.log10(float(Z["ref"])))))
marks = T.merge_marks({side: sorted(marks, reverse=True)}, Hs)[:NMAX]
r = T.furniture_report(Hs, marks, "depth by depth")
for m in marks: print(f"  lift {m['score']:.0f} dB, {m['d']:.2f} m behind the face, {m['u']:.2f} m along, level {m['level']:.0f} dB")
