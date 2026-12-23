"""Of the wrong wall lines that lie in a doorway of a true wall: is a real shut door leaf there, or is the doorway open? Same scans, rule C and judged lines as claude_wrong_kinds.py. Simulated, seen houses, a look made after the scores: no pass mark moves.
About 0.7 of inner doors are shut in these houses (villa_hard.py), so the drawn share is given for shut and for open doorway places: if a leaf makes the line, shut places are drawn more often.
  python sim/lab/claude_shut_leaf.py"""
import sys, os; sys.path[:0] = ["sim", "sim/lab"]
import claude_far_pair as P
V = P.V; tot = [0, 0, 0, 0]
for h in ("G501", "G502", "G503", "G504", "G505"):
    for s in ("front", "back"):
        if not os.path.exists(f"results/neon/raw_hollow_{h}_{s}_far20_pole_back10_over.npz"): continue
        q, M, _ = P.side(h, s, "_over", 0); import villa                                  # the plan now loaded is this house
        L = {}
        for f in villa.FURNITURE:
            if f["name"].startswith("door_"): L.setdefault("_".join(f["name"].split("_")[1:-1]), []).append(f["box"])
        n = [0, 0, 0, 0]                                                                  # shut drawn, shut places, open drawn, open places
        for w in q["W"]:
            if V.unseen_depth(q, V.from_face(q, w["at"])): continue                       # not judged by the exam either
            for a, b in w["doors"]:
                shut = any(l[0] < (a + b) / 2 < l[1] for l in L.get(w["name"], [])) if w["axis"] == "x" else any(l[2] < (a + b) / 2 < l[3] for l in L.get(w["name"], []))
                for k, u in enumerate(q["u"]):
                    if a <= u <= b and w["a"] < u < w["b"] and not any(abs(o["at"] - w["at"]) <= .5 and o["a"] < u < o["b"] and not any(c <= u <= e for c, e in o["doors"]) for o in q["W"]):   # no solid wall of the other floor there
                        n[0 if shut else 2] += any(kk == k and abs(p - w["at"]) <= .3 for kk, p in M); n[1 if shut else 3] += 1
        tot = [x + y for x, y in zip(tot, n)]
        print(f"{h} {s:5s} shut doorways: {n[0] * .1:.1f} of {n[1] * .1:.1f} m drawn as wall | open doorways: {n[2] * .1:.1f} of {n[3] * .1:.1f} m drawn as wall")
solid = [0, 0]
for h, s in [(h, s) for h in ("G501", "G502", "G503", "G504", "G505") for s in ("front", "back") if os.path.exists(f"results/neon/raw_hollow_{h}_{s}_far20_pole_back10_over.npz")]:
    q, M, _ = P.side(h, s, "_over", 0); a_ = V.score(q, M, P.BOTH); solid = [solid[0] + a_[0], solid[1] + a_[1]]
print(f"solid wall places drawn, same scans: {solid[0] / solid[1]:.2f}")
print(f"all        shut {tot[0] / max(tot[1], 1):.2f} drawn ({tot[1] * .1:.1f} m), open {tot[2] / max(tot[3], 1):.2f} drawn ({tot[3] * .1:.1f} m)")
