"""Bee: which inner walls (ground floor) can be seen square-on from where two units may really stand. Geometry from the true plans, calculated, losses through walls ignored (upper bound).
Ground side (street, second street, lane, neighbour's garden): a level ray hits the wall face square-on, so every wall parallel to that side counts.
Air over the neighbour: the ray must clear his roof (H 7.5 m), s = 3.3 to 6.5 m between our face and his house, so it comes down at atan(H/s) and only floor corners answer.
It enters our ground floor through the outer wall only while depth x H/s < 3.0 m (ceiling); deeper walls sit behind a concrete slab. Run: python sim/lab/bee_positions.py G501"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.dirname(HERE), HERE]
v = sys.argv[1]; os.environ.update(VILLA=v, HARD="1", SIDE="front")
import numpy as np
if v[0] == "R": import bee_real; bee_real.install()
import villa as V, bee_outline
W, D = float(V.OUT["width"]), float(V.OUT["depth"]); G = [w for w in V.WALLS if w.get("grp") == "in" and w["z"][0] < .1 and w["axis"] in "xy"]
X = sum(w["b"] - w["a"] for w in G if w["axis"] == "x"); Y = [w for w in G if w["axis"] == "y"]; YL = sum(w["b"] - w["a"] for w in Y); T = X + YL
outer = [w for w in V.WALLS if w.get("grp") != "in"]
def near(side, dmax):
    """sideways wall metres within dmax of the outer face in front of them, seen from that side"""
    n = 0.
    for k, w in enumerate(Y):
        u = np.arange(w["a"] + .05, w["b"], .1)
        f = bee_outline.face(V.WALLS, W, D, side, u) if v[0] == "R" else np.zeros(len(u))
        dep = (w["at"] if side == "west" else W - w["at"]) - f
        for p, d in zip(u, dep):
            if d <= dmax: near.seen[side].add((k, round(float(p), 2))); n += .1
    return n
def lv(walls, rev=False):
    r = [0., 0., 0.]
    for w in walls:
        for u in np.arange(w["a"] + .05, w["b"], .1):
            n = sum(q["a"] < u < q["b"] and ((q["at"] > w["at"] + .05) if rev else (q["at"] < w["at"] - .05)) for q in walls); r[min(n, 2)] += .1
    return np.array(r)
x = lv([w for w in G if w["axis"] == "x"]); y = max((lv(Y), lv(Y, True)), key=lambda r: (r[0], r[1]))
f = lambda r, k: f"{100 * r[:k].sum() / T:.0f} %"
print(f"{v} | {f(x, 1)} | {f(x + y, 1)} | {f(x, 2)} | {f(x + y, 2)} | {f(x + y, 3)} |")
raise SystemExit
out = []
for dmax in (3.0 * 3.3 / 7.5, 3.0 * 6.5 / 7.5):
    near.seen = dict(west=set(), east=set()); w_, e_ = near("west", dmax), near("east", dmax); out.append((max(w_, e_), len(near.seen["west"] | near.seen["east"]) * .1))
p = lambda m: f"{100 * m / T:.0f} %"
print(f"{v} | {T:.1f} | {p(X)} | {p(T)} | {p(X + out[0][0])} to {p(X + out[1][0])} | {p(X + out[0][1])} to {p(X + out[1][1])} |")
