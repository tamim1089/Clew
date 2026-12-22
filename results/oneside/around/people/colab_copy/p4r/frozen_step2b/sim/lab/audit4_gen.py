"""Does the villa generator avoid what our filters delete? Counts over seeds 1 to 200, ground floor, no radar data. Usage: PYTHONPATH=sim python audit4_gen.py"""
import numpy as np, villa_gen as G
W = 15.0; own, pairs, plen, dw, gapf, gapo = dict(street=[], back=[], side=[]), [], dict(x=[], y=[]), [], [], []
for s in range(1, 201):
    v = G.make(s); ws = v["WALLS"]; D = ws[1]["at"]; g = [w for w in ws[4:] if w["z"][0] == 0]
    for w in g:
        plen[w["axis"]].append(w["b"] - w["a"]); dw += [b - a for a, b in w["doors"]]
        if w["axis"] == "x": own["street"].append(w["at"]); own["back"].append(D - w["at"])
        else: own["side"] += [w["at"], W - w["at"]]
    for i, w in enumerate(g):
        for q in g[i + 1:]:
            if w["axis"] == q["axis"] and min(w["b"], q["b"]) - max(w["a"], q["a"]) > .5: pairs.append(abs(w["at"] - q["at"]))
    for f in v["FURNITURE"]:
        b = f["box"]
        if b[4] < 3 and f["cls"] == "wardrobe" or "fridge" in f["name"] or "washer" in f["name"]:
            d = [max(b[2] - w["at"], w["at"] - b[3]) for w in g if w["axis"] == "x" and w["a"] < b[1] and w["b"] > b[0]] + [max(b[0] - w["at"], w["at"] - b[1]) for w in g if w["axis"] == "y" and w["a"] < b[3] and w["b"] > b[2]] + [b[0], W - b[1], b[2], D - b[3]]; gapf.append(min(d))
sh = lambda x, a, b: f"{np.mean((np.array(x) >= a) & (np.array(x) <= b)):.3f}"
for k, x in own.items(): x = np.array(x); print(f"inner walls, own depth from {k}: n {len(x)}, smallest {x.min():.2f} m, share under 2.3 m {np.mean(x < 2.3):.3f}, in 2.3-2.95 {sh(x, 2.3, 2.95)}, in 3.6-3.93 {sh(x, 3.6, 3.93)}, in 5.7-5.93 {sh(x, 5.7, 5.93)}")
p = np.array(pairs); print(f"parallel inner walls that overlap: n {len(p)}, smallest spacing {p.min():.2f} m; under 0.35 (tidy DUP) {np.mean(p < .35):.3f}; 1.75-2.05 (tidy COPY) {sh(p, 1.75, 2.05)}; 1.82-2.18 (lines copy rule at 2.0) {sh(p, 1.82, 2.18)}; under 2.2 {np.mean(p < 2.2):.3f}")
for k, x in plen.items(): x = np.array(x); print(f"length of {k} walls: n {len(x)}, smallest {x.min():.2f}, middle {np.median(x):.2f}, share 15 m wide {np.mean(x > 14.9):.2f}, share under 2.5 m {np.mean(x < 2.5):.3f}, share of the metres in 15 m walls {x[x > 14.9].sum() / sum(map(sum, plen.values())):.2f}")
print(f"door widths {min(dw):.2f} to {max(dw):.2f} m, share under 0.9 {np.mean(np.array(dw) < .9):.2f}; tall or metal furniture to the nearest wall: smallest {min(gapf):.2f}, middle {np.median(gapf):.2f}, share under 0.15 {np.mean(np.array(gapf) < .15):.3f}")
