"""How many true wall metres face a side, stand where a copy stands (garden wall or neighbour, within 0.15 m in depth) and run along at least SHARE of that side? One sum over the villas, no places. From the house data the score run saved.
Usage: python whole_side_metres.py <clean folder> <villa> ..."""
import sys, json, numpy as np; HB = 0
import os; os.environ.setdefault("HARD", "1"); os.environ.setdefault("VILLA", "G502"); sys.path[:0] = ["sim", "sim/lab"]
import villa as V
dO, dI = .2 * (np.sqrt(V.HB_EPS * V.EPSF["out"]) - 1), .1 * (np.sqrt(V.HB_EPS * V.EPSF["in"]) - 1); H = {v: json.loads(str(np.load(f"{sys.argv[1]}/{v}.npz")["house"])) for v in sys.argv[2:]}
def metres(h, share):
    W, D, hit, al = h["W"], h["DEPTH"], {}, 0.
    for side in ("front", "back", "west", "east"):
        ax, L, P = ("x", W, D) if side in ("front", "back") else ("y", D, W); w = [((t if side in ("front", "west") else P - t), i, sp) for i, (t, sp) in enumerate(h["T"][ax])]; g, a, n = h["GAPS"][side], h["DISTS"][side], h["NB"].get(side); C = [g, 2 * g - a, 2 * g] + ([n - a, n, 2 * n - a] if n else [])
        for p, i, sp in w:
            if p < .15 or p > P - .15: continue
            k = sum(.02 < q < p - .02 and any(min(e, f) - max(b, c) > .5 for b, e in s2 for c, f in sp) for q, _, s2 in w); run = sum(e - b for b, e in sp)
            if run >= share * L and min(abs(p + dO + dI * k - c) for c in C) < .15: hit[ax, i] = run
    return sum(hit.values())
tot = sum(e - b for h in H.values() for a in "xy" for t, sp in h["T"][a] for b, e in sp); print(f"true metres in all: {tot:.0f} (the score's own total stands in its log)")
for s in (.8, .5): print(f"along at least {s:.0%} of a side and within 0.15 m of a copy's depth: {sum(metres(h, s) for h in H.values()):.1f} m")
