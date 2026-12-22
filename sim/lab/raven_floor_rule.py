"""Raven: which floor is each line of Crane's rule C on? Frozen before any drone or hand-mast file of G502 west or front was opened. Simulated; truth only scores.
  Lines: crane_far_c rule C on the pole file (2.3 and 2.8 m). For each line: the strongest sample within 0.2 m of its peak (drawn depth plus the 0.15 m shift) in the pole map and in the second file's map, same lane, both against the house face.
  change = second minus pole.  change <= -6 dB: "ground".  change >= +6 dB: "upstairs".  Else "not known".
  python sim/lab/raven_floor_rule.py <pole far20 file> <second-height far20 file>"""
import sys; sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, crane_far_c as K, crane_far_score as S
STEP = 6.
def label(a, b):
    M = K.lines(a, "C"); out = []
    for k, p in M:
        raw = p + (-.15 if a["flip"] else .15); m = np.abs(a["v"] - raw) <= .2; x = a["Az"][k, m].max()
        i = int(np.argmin(np.abs(b["u"] - a["u"][k]))); y = b["Az"][i, np.abs(b["v"] - raw) <= .2].max()
        d = y - x; out.append((k, p, "not known" if y < -900 else "ground" if d <= -STEP else "upstairs" if d >= STEP else "not known", d))
    return out
if __name__ == "__main__":
    a, b = K.load(sys.argv[1]), K.load(sys.argv[2]); out = label(a, b); floors = dict(ground=S.walls_of(a["h"], a["side"]), upstairs=S.walls_of(a["h"], a["side"], True))
    def on(f, k, p, shift=0.): return any(w["a"] < a["u"][k] < w["b"] and abs(w["at"] + shift - p) <= .3 for w in floors[f])
    for shift in (0., 1.):
        right = wrong = 0
        for k, p, t, d in out:
            if t == "not known" or not (on("ground", k, p, shift) or on("upstairs", k, p, shift)): continue
            if on(t, k, p, shift): right += 1
            else: wrong += 1
        n = {t: sum(q[2] == t for q in out) * .1 for t in ("ground", "upstairs", "not known")}
        print(f"{a['h']} {a['side']}{' CONTROL walls moved 1.0 m' if shift else ''}: {len(out)*.1:.1f} m of lines | labelled ground {n['ground']:.1f}, upstairs {n['upstairs']:.1f}, not known {n['not known']:.1f} | on a wall with the right floor {right*.1:.1f} m, wrong floor {wrong*.1:.1f} m")
    for f in ("ground", "upstairs"):
        q = [d for k, p, t, d in out if on(f, k, p) and not on("upstairs" if f == "ground" else "ground", k, p)]
        if q: print(f"  lines only on a {f} wall: {len(q)*.1:.1f} m, change median {np.median(q):+.1f} dB (10th to 90th {np.percentile(q,10):+.1f} to {np.percentile(q,90):+.1f})")
