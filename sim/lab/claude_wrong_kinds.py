"""What kind of mistake is a wrong wall line? Same scans, same frozen rule C and same counts as crane_far_v3.score; only the wrong lines are split. Simulated, seen houses, made after the scores were known: a look, no new pass mark.
  doorway: a true wall runs through this depth and lane, but the line lies in one of its doorways (door painted shut)      nothing there: no wall of the house at this depth in this lane
  python sim/lab/claude_wrong_kinds.py"""
import sys, os, io, contextlib; sys.path[:0] = ["sim", "sim/lab"]
import claude_far_pair as P
V = P.V
for h in ("G501", "G502", "G503", "G504", "G505"):
    for s in ("front", "back"):
        if not os.path.exists(f"results/neon/raw_hollow_{h}_{s}_far20_pole_back10_over.npz"): continue
        q, M, law = P.side(h, s, "_over", 0); n = len(M)
        if not n: print(f"{h} {s:5s} nothing drawn"); continue
        a = V.score(q, M, P.BOTH); c = a[3]; W = lambda k: [w for w in q["W"] if w["a"] < q["u"][k] < w["b"]]
        good = lambda k, p: any(abs(w["at"] - p) <= .3 and not any(x <= q["u"][k] <= y for x, y in w["doors"]) for w in W(k))
        door = sum(not good(k, p) and any(abs(w["at"] - p) <= .3 for w in W(k)) for k, p in M); none = sum(not any(abs(w["at"] - p) <= .3 for w in W(k)) for k, p in M)
        print(f"{h} {s:5s} drawn {n * .1:4.1f} m, judged {c * .1:4.1f} m: wrong by the frozen count {a[2] / c:.2f} | doorway painted shut {door / c:.2f}, nothing there {none / c:.2f}")
