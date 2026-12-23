"""Heron round 3: rows P11.4.7 (are walls seen twice less often wrong) and P11.7.5 (does any true room get all sides drawn). Stored line files only, simulated G502.
Kill lines, written before the run: 4.7 show 'likely' only if the wrong share of twice-seen line points is at most half that of once-seen ones, on both pairs.
7.5 room labels only if at least one true room has all four sides 50 % drawn. Run: python3 sim/lab/heron_batch.py"""
import os, sys, json
import numpy as np
os.environ.update(HARD="1", VILLA="G502", SIDE="front"); sys.path.insert(0, "sim"); import villa as V
load = lambda n: json.load(open(f"docs/debate/agents/crane/far_lines_G502_{n}.json"))


def wrong(l, axis):
    return not any(w["axis"] == axis and abs(l["v"] - w["at"]) <= .2 and w["a"] - .06 <= l["u"] <= w["b"] + .06 for w in V.WALLS)


for axis, one, two in (("x", "front_pole_aim", "front_pole_back10"), ("y", "west_pole_aim", "west_drone")):
    A, B = load(one), load(two)
    tally = {True: [0, 0], False: [0, 0]}
    for l in A:
        seen = any(m["floor"] == l["floor"] and abs(m["v"] - l["v"]) <= .1 and abs(m["u"] - l["u"]) <= .06 for m in B)
        tally[seen][0] += wrong(l, axis); tally[seen][1] += 1
    print("4.7", one, "with", two, {("twice" if k else "once"): f"{a} of {b} wrong" for k, (a, b) in tally.items()})

# 7.5: rooms are read as rectangles between the wall lines of the ground floor
L = {"x": load("front_pole_aim"), "y": load("west_pole_aim")}


def drawn(axis, at, a, b):
    pts = np.arange(a + .05, b, .1)
    return np.mean([any(abs(l["v"] - at) <= .2 and abs(l["u"] - u) <= .06 for l in L[axis]) for u in pts])


from scipy import ndimage
STEP = .1
NX, NY = 150, int(round(V.OUT["depth"] / STEP))


def rooms_of(segs):
    """ground-floor regions cut by segments (axis, at, from, to) inside the closed outer box, 0.1 m cells."""
    g = np.ones((NY, NX), bool)
    for axis, at, a, b in segs:
        i, lo, hi = int(at / STEP), int(a / STEP), int(np.ceil(b / STEP))
        if axis == "x":
            g[max(i - 1, 0):i + 2, lo:hi] = False
        else:
            g[lo:hi, max(i - 1, 0):i + 2] = False
    lab, n = ndimage.label(g)
    return [lab == k for k in range(1, n + 1) if (lab == k).sum() * STEP ** 2 >= 2.0]


true = rooms_of([(w["axis"], w["at"], w["a"], w["b"]) for w in V.WALLS if w.get("grp") == "in" and w["z"][0] < .1])
seen = rooms_of([(ax, l["v"], l["u"] - .05, l["u"] + .05) for ax in L for l in L[ax] if l["floor"] != "upper"])
hit = sum(any((t & r).sum() / (t | r).sum() >= .7 for r in seen) for t in true)
print("7.5 true rooms", len(true), "closed by found walls", hit, "(front and west lines together, outer box given)")
