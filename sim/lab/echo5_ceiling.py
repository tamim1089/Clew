"""Ceiling by geometry (simulated villas, no scan): how many metres of ground floor inner wall stand where an outside echo is heard, if those depths were simply marked "cannot be seen"?
Bands: outer wall heard again after 1, 2, 3 trips to the garden wall (k g, k g - C) and after one trip to the neighbour (d, d + C). A wall is blind only if it is in a band from both sides it can be seen from.
Usage: python echo5_ceiling.py [first last]"""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import numpy as np, villa_gen as G
a, b = (int(q) for q in (sys.argv[1:] or (501, 540))); C = .20 * (3.5 ** .5 - 1); assert not (a < 441 and b > 400), "final test villas stay closed"
def bands(O, s, trips, house): g = O["gap"][s]; n = O["neighbours"].get(s); return [k * g - e for k in range(1, trips + 1) for e in (0, C)] + ([n["d"] + e for e in (0, C)] if n and house else [])
for trips, house in ((1, False), (2, False), (3, False), (3, True)):
    for tol in (.10, .20):
        one = two = T = 0
        for n in range(a, b + 1):
            v = G.make(n); O = v["OUT"]
            for w in v["WALLS"][4:]:
                if w["z"][0]: continue
                m = w["b"] - w["a"] - sum(q[1] - q[0] for q in w["doors"]); S = (("west", w["at"]), ("east", 15 - w["at"])) if w["axis"] == "y" else (("front", w["at"]), ("back", O["depth"] - w["at"]))
                h = [any(abs(d - q) < tol for q in bands(O, s, trips, house)) for s, d in S]; near = [d for _, d in S]; T += m; one += m * h[int(np.argmin(near))]; two += m * all(h)
        print(f"trips {trips} neighbour {house!s:5} +-{tol:.2f} m: in a band from the nearer side {one / T:.3f}, from both sides {two / T:.3f} of {T:.0f} m ({b - a + 1} villas, simulated)")
