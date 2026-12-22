# 2026-12-22 23:4x: copy with one bug fixed, nothing else: the range repeat (18.74 m) is now wrapped; the original clipped far paths.
"""Fox: the frozen box rule (fox_box.py) moved to 20 m outside the garden wall. SIMULATED. Changed by geometry only:
  - focus at floor height z = 0 (a face below the antenna answers only by its corner with the floor), outer wall reference at antenna height;
  - walk-along half-width 0.6 x range with no 2 m cap (same angle as at 1 m);
  - where the straight line passes under the 2 m garden wall (20 m from the antenna) the block's extra path is added a second time;
  - every antenna height in the file is one picture, the brightest counts; the "falls by 2.0 m" test is dropped (no height there can give it).
Kept: peak 40 dB or less under the outer wall, 0.6 m or more behind it, width lit within 6 dB, match of score() (face 0.3 m, middle within width + 0.2).
  fox_far.py <villa> <tag: far20_pole | far20_low | far20_drone>          west and east"""
import sys, os, inspect, numpy as np
from scipy.ndimage import maximum_filter
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), "sim"]
import things_score as T
LIMIT, DMIN = -40.0, 0.6
villa, tag = sys.argv[1:3]
Hs = T.house_from_villa(villa); W, D = Hs["W"], Hs["D"]

code = inspect.getsource(T.focus_column)
for old, new in (("    i0 = np.clip(idx.astype(np.int32), 0, Ps_in[0].shape[1] - 2); fr = idx - i0\n", "    i0 = np.floor(idx).astype(np.int64); fr = (idx - i0).astype(np.float32); i0 = i0 % Ps_in[0].shape[1]\n"),
                 ("P.ravel()[flat + 1] * fr", "P.ravel()[sel[:, None] * Ps_in[0].shape[1] + (i0 + 1) % Ps_in[0].shape[1]] * fr"),
                 ("np.clip(0.6 * (a + d), 0.5, 2.0)", "np.clip(0.6 * (a + d), 0.5, 40.0)"),
                 ("L = L + leg + np.float32(T_OUT) * (np.sqrt(np.float32(EPS_OUT - 1) + c * c) - c)",
                  "cross = ant[:, 2:3] - (ant[:, 2:3] - z[None, :]) * np.float32(20.0) / Y\n        L = L + leg + np.float32(T_OUT) * (np.sqrt(np.float32(EPS_OUT - 1) + c * c) - c) * (1 + (cross < 2.0))")):
    assert code.count(old) == 1, old
    code = code.replace(old, new)
ns = dict(T.__dict__); exec(code, ns); focus = ns["focus_column"]

def side_boxes(side):
    S = T.load(f"results/neon/raw_hollow_{villa}_{side}_{tag}.npz", 1)
    u = np.arange(0, D + 1e-9, 0.08); d = np.arange(DMIN - 0.3, W - 0.5, 0.05); best = None
    for h in np.unique(np.round(S["tx"][:, 2], 2)):
        m = (np.abs(S["tx"][:, 2] - h) < 0.01) & (np.abs(S["rx"][:, 2] - h) < 0.01)
        P, dL, f0 = T.compress(S["H"][m], S["f"]); tx, rx = S["tx"][m], S["rx"][m]; every = np.ones(len(tx), bool)
        f = lambda ui, dd, z: np.abs(focus([P], dL, f0, tx, rx, S["a"], ui, dd, np.full(len(dd), z), every)[0]) ** 2
        ref = np.median([f(x, np.arange(-0.05, 0.051, 0.01), h).max() for x in np.arange(1.0, D - 1.0, 0.25)])
        img = 10 * np.log10(np.stack([f(x, d, 0.0) for x in u]) / ref + 1e-30)
        best = img if best is None else np.maximum(best, img)
        print(f"  {side} row {h} m: {m.sum()} pairs, antennas {S['a']} m out, along {tx[:, 0].min():.1f} to {tx[:, 0].max():.1f} m", flush=True)
    top = (best == maximum_filter(best, size=(7, 7))) & (best >= LIMIT) & (d[None, :] >= DMIN)
    out = []
    for i, j in sorted(zip(*np.nonzero(top)), key=lambda q: -best[q]):
        lit = best[:, max(j - 1, 0):j + 2].max(1) >= best[i, j] - 6; a = b = i
        while a > 0 and lit[a - 1]: a -= 1
        while b < len(u) - 1 and lit[b + 1]: b += 1
        if any(abs(o["d"] - d[j]) <= 0.3 and min(o["b"], u[b]) >= max(o["a"], u[a]) for o in out): continue
        out.append(dict(d=float(d[j]), a=float(u[a]), b=float(u[b]), level=float(best[i, j])))
    print(f"  {side}: strongest spot behind the outer wall {best[:, d >= DMIN].max():.0f} dB")
    return out

def hits(bx, side, shift=(0.0, 0.0)):
    used = set()
    for q in bx:
        mid = (q["a"] + q["b"]) / 2; best = None
        for k, p in enumerate(Hs["pieces"]):
            if k in used: continue
            x0, x1, y0, y1 = p["box"][0] + shift[0], p["box"][1] + shift[0], p["box"][2] + shift[1], p["box"][3] + shift[1]
            face = x0 if side == "west" else W - x1
            if abs(q["d"] - face) <= 0.3 and y0 - 0.2 <= mid <= y1 + 0.2 and (best is None or abs(q["d"] - face) < best[0]): best = (abs(q["d"] - face), k)
        if best: used.add(best[1])
    return used

B = {s: side_boxes(s) for s in ("west", "east")}
n = sum(len(b) for b in B.values()); right = sum(len(hits(B[s], s)) for s in B)
luck = np.mean([sum(len(hits(B[s], s, sh)) for s in B) for sh in ((1.5, 0), (-1.5, 0), (0, 1.5), (0, -1.5))])
print(f"{villa} {tag}: boxes {n}, right {right}, wrong {n - right}, of {len(Hs['pieces'])} pieces, luck {luck:.1f} | "
      + ", ".join(Hs["pieces"][k]["name"] for s in B for k in hits(B[s], s)))
