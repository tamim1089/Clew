"""Bee: what can two men on the street side alone ever face? Geometry only, calculated from the true plans (ground floor). No scan, no echo.
The men walk the street between the lines where the neighbours' plots begin (house 0..W plus the west and east garden gaps). d = metres from the house face.
A flat wall throws an echo straight back only when looked at square on (0 degrees). Usage: python sim/lab/bee_streetside.py G501 (also R01, R02)"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.dirname(HERE), HERE]
v = sys.argv[1]; os.environ.update(VILLA=v, HARD="1", SIDE="front")
import numpy as np; from scipy import ndimage
if v[0] == "R": import bee_real; bee_real.install()
import villa as V
W, D = float(V.OUT["width"]), float(V.OUT["depth"]); G = [w for w in V.WALLS if w.get("grp") == "in" and w["z"][0] < .1 and w["axis"] in "xy"]
left, right = -V.GAPS["west"], W + V.GAPS["east"]; st = 0.1
sq = [w for w in G if w["axis"] == "x"]; side = [w for w in G if w["axis"] == "y"]; L = lambda S: sum(w["b"] - w["a"] for w in S)
behind = [0, 0, 0]                                                           # street-facing metres with 0, 1, 2+ other inner walls in front
for w in sq:
    for x in np.arange(w["a"] + st / 2, w["b"], st):
        n = sum(q["a"] < x < q["b"] and q["at"] < w["at"] - .05 for q in sq); behind[min(n, 2)] += st
ang = {}
for d in (22.0, 12.0):
    a = [np.degrees(np.arctan((d + y) / max(abs(left - w["at"]), abs(right - w["at"])))) for w in side for y in np.arange(w["a"] + st / 2, w["b"], st)]; ang[d] = (min(a), float(np.median(a)))
g = np.ones((int(round(D / st)), int(round(W / st))), bool); xx = (np.arange(g.shape[1]) + .5) * st; yy = (np.arange(g.shape[0]) + .5) * st
if v[0] == "R":
    for r in [o for o in bee_real.make(int(v[1:]))["OUT"].get("outside", [])]: pass
    for x0, x1, y0, y1 in bee_real.PLANS[int(v[1:])]["outside"]: g[np.ix_((yy > y0) & (yy < y1), (xx > x0) & (xx < x1))] = False
for w in G:
    across = (xx if w["axis"] == "y" else yy); along = (yy if w["axis"] == "y" else xx); i = np.abs(across - w["at"]) <= .11; j = (along > w["a"] - .1) & (along < w["b"] + .1)
    g[np.ix_(j, i) if w["axis"] == "y" else np.ix_(i, j)] = False
lab, n = ndimage.label(g); touch = set(); rooms = [k for k in range(1, n + 1) if (lab == k).sum() * st * st >= 1.5]
for w in sq:
    j = (xx > w["a"]) & (xx < w["b"])
    for dy in (-.2, .2):
        r = int((w["at"] + dy) / st)
        if 0 <= r < g.shape[0]: k, c = np.unique(lab[r, j], return_counts=True); touch |= {int(q) for q, m in zip(k, c) if q and m * st >= .6}
none = [k for k in rooms if k not in touch]
cz = L([w for w in side if any(abs(q["at"] - e) < .15 and q["a"] - .15 < w["at"] < q["b"] + .15 for e in (w["a"], w["b"]) for q in sq)])
print(f"{v}: inner walls {L(G):.1f} m | face the street {L(sq):.1f} m ({100 * L(sq) / L(G):.0f} %): {behind[0]:.1f} with nothing in front, {behind[1]:.1f} behind one wall, {behind[2]:.1f} behind two or more | sideways {L(side):.1f} m, best angle from square at 22 m: least {ang[22.][0]:.0f}, median {ang[22.][1]:.0f} deg (at 12 m: {ang[12.][0]:.0f}, {ang[12.][1]:.0f}) | rooms {len(rooms)}, with no street-facing inner wall {len(none)} | sideways walls with an end corner on a street-facing inner wall {cz:.1f} m")
