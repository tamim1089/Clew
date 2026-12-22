"""How different are the made-up villas from each other? Outline, rooms and wall places over G600 to G799 (never scanned). Rooms = closed areas between walls on a 5 cm grid, doors counted as wall, stairs and hall included; pieces under 0.8 m2 dropped. Usage: python plan_spread.py"""
import sys, numpy as np, json; sys.path[:0] = ["sim", "sim/lab"]; import guess_walls as W_
from scipy.ndimage import label, find_objects
Q = lambda x: "min %.2f  5%% %.2f  middle %.2f  95%% %.2f  max %.2f  spread(sd) %.2f" % (*np.percentile(x, [0, 5, 50, 95, 100]), np.std(x)); g = .05; R = dict(width=[], depth=[], area=[], rooms_floor=[], room_area=[], short=[], long=[], hall1=[], wall_m=[], front=[], cover=[])
for n in range(600, 800):
    v = W_.make(n); D = v["OUT"]["depth"]; X = v["OUT"]["width"]; R["width"].append(X); R["depth"].append(D); R["area"].append(2 * X * D)
    for fl in (0, 1):
        z = fl * 3.5 + 1.; M = np.ones((int(X / g), int(D / g)), bool)
        for w in v["WALLS"]:
            if not w["z"][0] <= z <= w["z"][1]: continue
            h = max(w["t"] / 2, g); s = [slice(max(int((w["at"] - h) / g), 0), int(np.ceil((w["at"] + h) / g))), slice(max(int((w["a"] - h) / g), 0), int(np.ceil((w["b"] + h) / g)))]; M[tuple(s if w["axis"] == "y" else s[::-1])] = False
        L, k = label(M); rooms = [(int((L[o] == i + 1).sum()) * g * g, *sorted(((o[0].stop - o[0].start) * g, (o[1].stop - o[1].start) * g))) for i, o in enumerate(find_objects(L))]; rooms = [r for r in rooms if r[0] > .8]
        R["rooms_floor"].append(len(rooms)); R["room_area"] += [r[0] for r in rooms]; R["short"] += [r[1] for r in rooms]; R["long"] += [r[2] for r in rooms]; I = [w for w in v["WALLS"][4:] if w["z"][0] <= z <= w["z"][1]]; R["wall_m"].append(sum(w["b"] - w["a"] for w in I)); R["hall1"] += [w["at"] for w in I if w["axis"] == "x" and w["name"].endswith("hall1")]
        R["cover"].append(np.mean([any(abs(w["at"] - y) < .3 for w in I if w["axis"] == "x" and w["b"] - w["a"] > 10) for y in np.arange(4.5, 7, .1)]))
for k, x in R.items(): print(f"{k:12s} n {len(x):5d}  {Q(x)}" if len(x) else k)
xs = [round(w["at"], 2) for n in range(600, 800) for w in W_.make(n)["WALLS"][4:] if w["axis"] == "x"]; print("x-walls, distance from the street front, share per metre:", np.round(np.histogram(xs, range(0, 14))[0] / len(xs), 3)); h = np.histogram(R["hall1"], np.arange(3, 9, .5))[0]; print("street-side hall wall per 0.5 m from 3 m:", h)
