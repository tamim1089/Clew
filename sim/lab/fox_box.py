"""Fox: blind flat boxes for low furniture, no places given. SIMULATED. Rule (docs/debate/agents/fox/furniture.md):
rows 0.5 and 0.8 m propose (local peak >= LIMIT dB against the outer wall in its row, >= 0.6 m behind it), a fall of >= 10 dB to the 2.0 m row
confirms "stops below 2 m", a spot at a wall mark of Crane's (crane_factory.py, frozen limit, high rows) is a wall. Box = front edge and width.
  fox_box.py pict <villa> <side> <dir>   pictures of one side     fox_box.py run <villa> <dir> [sweep]   boxes and score, both sides"""
import sys, os, numpy as np
from scipy.ndimage import maximum_filter
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), "sim"]
import things_score as T
LIMIT = -40.0
FALL, DMIN = 10.0, 0.6
mode, villa = sys.argv[1:3]
Hs = T.house_from_villa(villa); W, D = Hs["W"], Hs["D"]
raw = lambda side, tag: f"results/neon/raw_hollow_{villa}_{side}_{tag}.npz"

def pict(side, out):
    u = np.arange(0, D + 1e-9, 0.08); d = np.arange(0.5, W - 0.5, 0.05); res = {}
    for h, tag in ((0.5, "low_v1_base"), (0.8, "low_v1_base"), (2.0, "d100_noext_fb40")):
        S = T.load(raw(side, tag), 1)
        m = (np.abs(S["tx"][:, 2] - h) < 0.01) & (np.abs(S["rx"][:, 2] - h) < 0.01)
        P, dL, f0 = T.compress(S["H"][m], S["f"]); tx, rx = S["tx"][m], S["rx"][m]; every = np.ones(len(tx), bool)
        f = lambda ui, dd: np.abs(T.focus_column([P], dL, f0, tx, rx, S["a"], ui, dd, np.full(len(dd), h), every)[0]) ** 2
        ref = np.median([f(x, np.arange(-0.05, 0.051, 0.01)).max() for x in np.arange(1.0, D - 1.0, 0.25)])
        res[f"r{int(h * 10)}"] = 10 * np.log10(np.stack([f(x, d) for x in u]) / ref + 1e-30)
    np.savez(f"{out}/box_{villa}_{side}.npz", u=u, d=d, **res)

def wall_marks():
    import crane_factory as F
    u, v, A, _ = F.load(villa, [raw(s, "d100_noext_fb40") for s in ("west", "east")])
    on = F.C.on_at(A, F.LIMIT); i, j = np.nonzero(on)
    return u[i], v[j]                                                   # along the side, distance from the west wall

def boxes(Z, side, limit, walls, use_fall=True, use_wall=True):
    u, d = Z["u"], Z["d"]; low = np.maximum(Z["r5"], Z["r8"]); high = maximum_filter(Z["r20"], size=(3, 5))
    top = (low == maximum_filter(low, size=(7, 7))) & (low >= limit) & (d[None, :] >= DMIN)
    out = []
    for i, j in sorted(zip(*np.nonzero(top)), key=lambda q: -low[q]):
        if use_fall and low[i, j] - high[i, j] < FALL: continue
        x = d[j] if side == "west" else W - d[j]
        if use_wall and np.any((np.abs(walls[0] - u[i]) <= 0.3) & (np.abs(walls[1] - x) <= 0.25)): continue
        lit = low[:, max(j - 1, 0):j + 2].max(1) >= low[i, j] - 6; a = b = i
        while a > 0 and lit[a - 1]: a -= 1
        while b < len(u) - 1 and lit[b + 1]: b += 1
        if any(abs(o["d"] - d[j]) <= 0.3 and min(o["b"], u[b]) >= max(o["a"], u[a]) for o in out): continue
        out.append(dict(side=side, d=float(d[j]), a=float(u[a]), b=float(u[b]), level=float(low[i, j])))
    return out

def score(bx, shift=(0.0, 0.0)):
    used = set()
    for q in bx:
        mid = (q["a"] + q["b"]) / 2; best = None
        for k, p in enumerate(Hs["pieces"]):
            if k in used: continue
            x0, x1, y0, y1 = p["box"][0] + shift[0], p["box"][1] + shift[0], p["box"][2] + shift[1], p["box"][3] + shift[1]
            face = x0 if q["side"] == "west" else W - x1
            if abs(q["d"] - face) <= 0.3 and y0 - 0.2 <= mid <= y1 + 0.2 and (best is None or abs(q["d"] - face) < best[0]): best = (abs(q["d"] - face), k)
        if best: used.add(best[1])
    return used

if mode == "pict":
    pict(sys.argv[3], sys.argv[4]); sys.exit()
Z = {s: np.load(f"{sys.argv[3]}/box_{villa}_{s}.npz") for s in ("west", "east")}; walls = wall_marks()

def line(label, limit, f=True, w=True):
    bx = [q for s in Z for q in boxes(Z[s], s, limit, walls, f, w)]
    used = set(); right = 0
    for s in Z:                                                        # each side scored on its own, a piece counts once
        h = score([q for q in bx if q["side"] == s]); right += len(h); used |= h
    luck = np.mean([sum(len(score([q for q in bx if q["side"] == s], sh)) for s in Z) for sh in ((1.5, 0), (-1.5, 0), (0, 1.5), (0, -1.5))])
    print(f"{label:28s} limit {limit:4.0f} dB: boxes {len(bx):3d}, right {right:2d}, wrong {len(bx) - right:3d}, pieces {len(used):2d} of {len(Hs['pieces'])}, luck {luck:.1f}"
          + (f" | {', '.join(Hs['pieces'][k]['name'] for k in sorted(used))}" if len(used) else ""))
    return bx
if "sweep" in sys.argv:
    print(f"wall marks of Crane's: {len(walls[0])}")
    for t in range(-60, -19, 5):
        line("peaks only", t, False, False); line("+ fall", t, True, False); line("+ fall + wall", t)
else:
    assert LIMIT is not None
    for q in line("frozen rule", LIMIT): print(f"  box from {q['side']}: front {q['d']:.2f} m behind that wall, {q['a']:.2f} to {q['b']:.2f} m along, {q['level']:.0f} dB")
