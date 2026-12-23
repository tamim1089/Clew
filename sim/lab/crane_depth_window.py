"""Does a wider depth window bring the missing doorways back? Simulated, seen houses, truth places the wall (diagnosis). Mark in NIGHT.md written first.
  python sim/lab/crane_depth_window.py <scan file> <row height m> [old]      old = the window of crane_focus.doors (-0.05 to +0.35 m)"""
import sys; sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, crane_focus as F, crane_door_low as D
f, z = sys.argv[1], float(sys.argv[2]); old = "old" in sys.argv; s = F.Scan(f); up = z > 3.5; Ls = (.45, 4., 8.); u = np.arange(.5, 14.5, .1)
boxes = {}
for x in s.V.FURNITURE:
    if x["name"].startswith("door_"): boxes.setdefault("_".join(x["name"].split("_")[1:-1]), []).append(x["box"])
W = [w for w in s.W if (w["z"][0] > 3) == up]; win = (-.05, .35) if old else (-.2, 1.2); views, plain = [], []
for w in W:
    if not w["doors"]: continue
    lanes = [x for x in u if w["a"] < x < w["b"] and not D.other_wall(dict(W=W), w, x)]
    if len(lanes) < 6: continue
    depths = s.depth(w["at"]) + np.arange(win[0], win[1] + .001, .03); L = np.array([s.level(z, x, depths, Ls) for x in lanes]); X = np.array(lanes)
    indoor = lambda x, m: any(c - m <= x <= e + m for c, e in w["doors"])
    def drop(a, b):
        door = np.flatnonzero((X >= a + .15) & (X <= b - .15)); beside = np.array([i for i, x in enumerate(X) if not indoor(x, .15) and not (a <= x <= b) and a - 1.2 <= x <= b + 1.2], int)
        if len(door) < 3 or len(beside) < 3: return None
        out = []
        for j in range(len(Ls)):
            k = int(np.median(L[beside, :, j], 0).argmax()); out.append((20 * np.log10((np.median(L[beside, k, j]) + 1e-30) / (np.median(L[door, k, j]) + 1e-30)), depths[k] - s.depth(w["at"])))
        return out
    for a, b in w["doors"]:
        r = drop(a, b)
        if r: views.append((w["name"], a, "shut" if any(l[0] < (a + b) / 2 < l[1] and (l[4] > 3) == up for l in boxes.get(w["name"], [])) else "open", r))
        width = b - a
        for c in np.arange(w["a"] + .1, w["b"] - width, width):
            if not any(c - .15 < e and c + width + .15 > d_ for d_, e in w["doors"]) and (w["name"], round(c, 1)) not in [(p[0], p[1]) for p in plain]:
                r = drop(c, c + width)
                if r: plain.append((w["name"], round(c, 1), r))
tag = f"{s.h} row {z:.1f} m, window {win[0]:+.2f} to {win[1]:+.2f}"
for n, a, t, r in views: print(f"   {tag}: {n} x {a:.1f} {t}: " + " | ".join(f"{L:g} m {d:+5.1f} dB at {o:+.2f}" for L, (d, o) in zip(Ls, r)))
for j, L in enumerate(Ls):
    o = [r[j][0] for *_, t, r in views if t == "open"]; h = [r[j][0] for *_, t, r in views if t == "shut"]; p = [r[j][0] for *_, r in plain]; off = [r[j][1] for *_, r in views] + [r[j][1] for *_, r in plain]
    print(f"SUM {s.h} {z:.1f} {'old' if old else 'new'} {L:g} open {sum(x >= 6 for x in o)} {len(o)} shut {sum(x >= 6 for x in h)} {len(h)} plain {sum(x >= 6 for x in p)} {len(p)} peak {np.median(off) if off else 0:+.2f}")
