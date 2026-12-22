"""Mole: split the frozen front-only doorway run (G502 to G505, true wall lines, simulated) by kind of doorway and kind of solid place. No new solving.
share = fraction of solid windows (all four villas) that the doorway window beats on the low rows; 0.5 is a coin toss. mark = score of 3 dB or more (the solver's own mark line).
PREDICTIONS written before the run: double >= 0.75; width 0.8-1.0 >= 0.70; under 0.8 below 0.70; corner doors 0.1 below the rest; nearer than 4 m 0.1 above farther than 6 m;
furniture in front -0.1 for doors; false marks: wall ends 2x the middle, crossing wall 1.5x, furniture in front 1.5x.
Run: PYTHONPATH=sim:sim/lab .venv/bin/python sim/lab/mole_door_classes.py"""
import json, sys, numpy as np
import things_score as S

D, SO = [], []
for v in (502, 503, 504, 505):
    for m in [k for k in sys.modules if k in ("villa", "villa_gen", "hollow", "block_shape") or k.startswith("villa")]:
        del sys.modules[m]
    H = S.house_from_villa(f"G{v}")
    z = json.load(open(f"results/oneside/around/things5/solve_G{v}_front_frozen.json"))
    walls, doors = H["walls"], z["doors"]
    W, deep = H["W"], H["D"]

    def near_views(ax, at):
        return min((at, W - at) if ax == "y" else (at, deep - at))

    def ends(ax, at, lo, hi):
        """wall ends and crossing walls along this line, within the stretch"""
        e = []
        for w in walls:
            if w["axis"] == ax and abs(w["at"] - at) < .05:
                e += [w["a"], w["b"]]
        x = [w["at"] for w in walls if w["axis"] != ax and w["a"] - .1 <= at <= w["b"] + .1]
        return e, x

    def furn(ax, at, lo, hi, sides=(-1, 1)):
        for p in H["pieces"]:
            x0, x1, y0, y1 = p["box"][:4]
            p0, p1, a0, a1 = (x0, x1, y0, y1) if ax == "y" else (y0, y1, x0, x1)
            gap = max(p0 - at, at - p1, 0)
            if gap <= 0.6 and a0 < hi and a1 > lo:
                return True
        return False

    C = z["cands"]
    for k, d in enumerate(doors):
        ax, at, a, b = d["axis"], d["at"], d["a"], d["b"]
        v_ = [c for c in C if c[0] == ax and abs(c[1] - at) < .35 and c[6] in (1, 2) and abs(c[2] - (a + b) / 2) < .16 and abs(c[3] - (b - a)) < .25 and np.isfinite(c[4])]
        e, x = ends(ax, at, a, b)
        D.append(dict(v=v, width=b - a, shut=d["shut"], scores=[c[4] for c in v_], depth=near_views(ax, at),
                      corner=min([abs(a - q) for q in e + x] + [abs(b - q) for q in e + x] + [9]) < .35,
                      furn=furn(ax, at, a, b),
                      opposite=any(o is not d and o["axis"] == ax and abs(o["at"] - at) > .5 and o["a"] < b and o["b"] > a for o in doors),
                      beside=min([max(o["a"] - b, a - o["b"]) for o in doors if o is not d and o["axis"] == ax and abs(o["at"] - at) < .35] + [9]) < .8))
    for c in C:
        if c[6] != -1 or not np.isfinite(c[4]):
            continue
        ax, at, m, w = c[:4]
        e, x = ends(ax, at, m - w / 2, m + w / 2)
        SO.append(dict(score=c[4], end=min([abs(m - w / 2 - q) for q in e] + [abs(m + w / 2 - q) for q in e] + [9]) < .35,
                       cross=any(m - w / 2 - .15 < q < m + w / 2 + .15 for q in x), furn=furn(ax, at, m - w / 2, m + w / 2), depth=near_views(ax, at)))

base = np.sort([s["score"] for s in SO])
share = lambda q: float(np.mean([0.5 * (np.searchsorted(base, x) + np.searchsorted(base, x, "right")) / len(base) for x in q]))
rng = np.random.default_rng(0)


def show(name, pick):
    sel = [d for d in D if pick(d) and d["scores"]]
    if not sel:
        print(f"  {name:28s} no doorway"); return
    s = np.array([share(d["scores"]) for d in sel])
    B = [s[rng.integers(len(s), size=len(s))].mean() for _ in range(2000)]
    mk = np.mean([max(d["scores"]) >= 3 for d in sel])
    print(f"  {name:28s} {len(sel):2d} doorways: share {s.mean():.2f} (range over doorways {np.percentile(B, 2.5):.2f} to {np.percentile(B, 97.5):.2f}), marked {int(round(mk * len(sel)))}")


print(f"DOORWAYS ({len(D)}, of them with a matching window: {sum(bool(d['scores']) for d in D)})")
show("all", lambda d: True); show("open", lambda d: not d["shut"]); show("shut", lambda d: d["shut"])
show("width under 0.8 m", lambda d: d["width"] < .8); show("width 0.8 to 1.05 m", lambda d: .8 <= d["width"] <= 1.05)
show("width over 1.2 m (double)", lambda d: d["width"] > 1.2)
show("in a corner (<0.35 m)", lambda d: d["corner"]); show("not in a corner", lambda d: not d["corner"])
show("under 4 m from a side", lambda d: d["depth"] < 4); show("over 6 m from both sides", lambda d: d["depth"] > 6)
show("furniture within 0.6 m", lambda d: d["furn"]); show("no furniture near", lambda d: not d["furn"])
show("door in a parallel wall", lambda d: d["opposite"]); show("no door opposite", lambda d: not d["opposite"])
show("another door within 0.8 m", lambda d: d["beside"])
print(f"\nSOLID WALL WINDOWS ({len(SO)}): share that would be marked (3 dB or more)")
allm = np.mean([s["score"] >= 3 for s in SO])
print(f"  all {100 * allm:.1f} %")
for key, label in (("end", "at a wall end"), ("cross", "crossing wall meets it"), ("furn", "furniture within 0.6 m")):
    for val in (True, False):
        q = [s["score"] >= 3 for s in SO if s[key] == val]
        print(f"  {label:24s} {'yes' if val else 'no ':3s}: {100 * np.mean(q):5.1f} % of {len(q)}")
for lab, p in (("under 4 m", lambda s: s["depth"] < 4), ("over 6 m", lambda s: s["depth"] > 6)):
    q = [s["score"] >= 3 for s in SO if p(s)]
    print(f"  depth {lab:18s}: {100 * np.mean(q):5.1f} % of {len(q)}")

# open against shut: can the same score tell them apart?  PREDICTION: it cannot (0.5 +- 0.15)
o = [np.mean(d["scores"]) for d in D if not d["shut"] and d["scores"]]; s = [np.mean(d["scores"]) for d in D if d["shut"] and d["scores"]]
auc = lambda a, b: np.mean([(np.sum(np.array(b) < x) + .5 * np.sum(np.array(b) == x)) / len(b) for x in a])
B = [auc(rng.choice(o, len(o)), rng.choice(s, len(s))) for _ in range(2000)]
print(f"\nOPEN against SHUT by dip depth: open beats shut {auc(o, s):.2f} (range {np.percentile(B, 2.5):.2f} to {np.percentile(B, 97.5):.2f}), {len(o)} open, {len(s)} shut; median dip open {np.median(o):.1f} dB, shut {np.median(s):.1f} dB")
