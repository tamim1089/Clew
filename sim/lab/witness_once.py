"""Frozen two-witness test of three_tests.py on another villa, plus plain bookkeeping of the same kept places: metres of real wall confirmed (each wall counted once) and wrong share of the kept places. No setting changed. Usage: VILLA=G503 python sim/lab/witness_once.py"""
from three_tests import *
Z = {s: scan(s) for s in SIDES}; print(v, "simulated, even slabs"); witness(Z); opp = dict(west="east", east="west", back="front", front="back"); kept = {1: 0., 0: 0., -1: 0.}; seen = {}; tot = {}; per = {}
for s, (x, d, M, O, pk, runs, has, at) in Z.items():
    x2, d2, _, _, pk2, *_ = Z[opp[s]]; W = Dp if s in ("back", "front") else 15.; m = min(len(x), len(x2)); FW = [w["name"] if "name" in w else i for i, w in enumerate(V.WALLS) if w["z"][0] < .1 and w.get("grp") == "in" and w["axis"] == ("x" if s in ("back", "front") else "y")]; ax = s in ("back", "front")
    for n in range(len(has)): tot[ax, n] = has[n].sum() * .1
    for u in runs:
        for a, j in u:
            if a >= m: continue
            q = W - (d[j] - dO) + dO; D = d2[pk2[a]]
            if not (.7 < q < W - .7 and len(D) and np.abs(D - q).min() <= .20): continue
            k = kind(a, d[j], has, at); kept[k] += .1; per[s, k] = per.get((s, k), 0) + .1
            if k == 1: n = np.where(has[:, a], np.abs(at[:, a] - d[j]), 9.).argmin(); seen.setdefault((ax, n), set()).add(a)
T = sum(tot.values()); S_ = sum(len(q) for q in seen.values()) * .1
print(f"kept places: true {kept[1]:.1f} m, between {kept[0]:.1f} m, false {kept[-1]:.1f} m, wrong share {kept[-1] / max(sum(kept.values()), 1e-9):.2f} | real wall confirmed {S_:.1f} of {T:.1f} m = {S_ / T:.2f}, on {len(seen)} of {len(tot)} walls"); print("  wall by wall (confirmed / length):", " ".join(f"{len(seen.get(k, ())) * .1:.1f}/{t:.1f}" for k, t in tot.items())); print("  by side:", {k: round(q, 1) for k, q in per.items()})
