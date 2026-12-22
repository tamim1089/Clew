"""What the practice villas G501 to G540 and the generator G600 to G799 hold. Geometry only, no scans."""
import sys, numpy as np; sys.path.insert(0, "sim")
import villa as V, villa_gen as G, villa_hard as H
R = []
for s in range(501, 541):
    g = G.make(s); b = dict(g); o = g["OUT"]; b.update(CUSTOM=V.CUSTOM, BOUNDARY=dict(V.BOUNDARY, doors=[])); h = H.make(b, s, V.HB_EPS); h["OUT"] = o; h["FURNITURE"] = h.get("FURNITURE", g["FURNITURE"]); R.append(h)
def q(x): x = np.array(x, float); return f"min {x.min():.2f} median {np.median(x):.2f} max {x.max():.2f}"
print("keys", sorted(R[0].keys())); print("OUT keys", sorted(R[0]["OUT"].keys()))
for k in ("garden_wall_m", "block_db", "damp_db", "glass_db", "door_db", "ceiling_m"): print(k, q([h["HARD_INFO"][k] for h in R]))
print("depth", q([h["OUT"]["depth"] for h in R]))
nb = [n["d"] for h in R for n in h["OUT"]["neighbours"].values() if n and "d" in n]; print("neighbour distance", q(nb), "sides with neighbour per house", np.mean([sum(bool(n) for n in h["OUT"]["neighbours"].values()) for h in R]))
print("windows per house", q([sum(len(w.get("windows", [])) for w in h["WALLS"]) for h in R]))
F = [[f["cls"] for f in h["FURNITURE"]] for h in R]; from collections import Counter; c = Counter(x for f in F for x in f); print("things per house by class", {k: round(v / 40, 1) for k, v in c.most_common()})
print("floor things under 0.3 m high per house", np.mean([sum(f["box"][5] - f["box"][4] < .3 and f["box"][4] % 3.5 < .1 for f in h["FURNITURE"]) for h in R]), "shoes", np.mean([len(h.get("SHOES", [])) for h in R]))
M = [h["MATS"] if "MATS" in h else None for h in R]
print("wall materials", Counter(w.get("mat") for h in R for w in h["WALLS"]), "thickness", Counter(w.get("t") for h in R for w in h["WALLS"]))
W = [G.make(s) for s in range(600, 800)]
print("generator: depth", q([g["OUT"]["depth"] for g in W]), "inner walls per house", q([sum(w["name"] not in ("facade", "back", "west", "east") for w in g["WALLS"]) for g in W]))
def plan(g): return tuple(sorted((w["axis"], round(w["at"] * 2) / 2) for w in g["WALLS"][4:] if w["z"][0] < .1))
P = [set(plan(g)) for g in W]; J = [len(a & b) / len(a | b) for i, a in enumerate(P) for b in P[i + 1:]]; print("share of inner wall lines (0.5 m steps) two villas have in common: mean", round(np.mean(J), 2), "identical pairs", sum(j == 1 for j in J))
