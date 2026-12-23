"""One scan, one line list, three ways to count it (simulated, stored scans, frozen rules untouched). Rule C, -32 dB, lines inside the two garden-depth strips never drawn.
seen   : what the officer sees. A line is right if any true wall stands within 0.20 m of it, wrong if none within 0.30 m.
strict : crane_far_v3. True walls inside a strip do not count, so a line just outside the strip that stands on such a wall is called wrong.
open   : crane_far_v4. Such a line is not judged.
Then the same lines with the picture blanked within 0.40 m of every true wall (R.walls_cut), by depth. The echoes stay in, so a line that goes away is NOT proven to be that wall (Ibis, 04:25).
  python sim/lab/claude_g503_count.py"""
import sys, os; sys.path[:0] = ["sim", "sim/lab"]
os.environ.update(HARD="1", VILLA="G502", SIDE="west")
import numpy as np, collections as C, crane_far_v3 as V3
T, R = V3.T, V3.R
hist = lambda q, L: {k: round(v * .1, 1) for k, v in sorted(C.Counter(round(float(T.from_face(q, p)), 1) for _, p in L).items())}
for h, side, tail in (("G502", "west", "_aim"), ("G502", "front", "_aim"), ("G502", "front", ""), ("G503", "front", "")):
    f = f"results/neon/raw_hollow_{h}_{side}_far20_pole{tail}.npz"
    if not os.path.exists(f): print("missing", f); continue
    os.environ.update(VILLA=h, SIDE=side); q = V3.R.load(f); P = R.places(q); hid = lambda z: T.unseen_depth(q, T.from_face(q, z))
    allL = [(k, p) for k, p in R.lines(q, "C") if not hid(p)]; n = sum(map(len, P)) * .1
    print(f"== {h} {side}{tail}: garden {q['gap']:.2f} m, true inner wall {n:.1f} m, of it in a strip {sum(hid(z) for m in P for z in m) * .1:.1f} m")
    for name, L in (("all depths", allL), ("1.2 m and deeper", [(k, p) for k, p in allL if T.from_face(q, p) >= 1.2])):
        near = lambda k, p, S, lim: any(abs(z - p) <= lim for z in S)
        hits = lambda S: sum(any(kk == k and abs(z - p) <= .2 for kk, p in L) for k, m in enumerate(S) for z in m) * .1
        Q = [[z for z in m if not hid(z)] for m in P]; d = len(L) * .1
        ws, wt = (sum(not near(k, p, S[k], .3) for k, p in L) * .1 for S in (P, Q)); nj = wt - ws
        print(f"  {name}: drawn {d:.1f} m | seen: shown {hits(P) / n:.2f}, wrong {ws:.1f} m = {ws / d:.2f} | strict: shown {hits(Q) / n:.2f}, wrong {wt:.1f} m = {wt / d:.2f} | open: wrong {ws:.1f} of {d - nj:.1f} m = {ws / (d - nj):.2f}, not judged {nj:.1f} m")
    cut = [(k, p) for k, p in R.lines(q, "C", cut=R.walls_cut(q)) if not hid(p)]
    print("  lines by depth, m :", hist(q, allL)); print("  walls blanked, m  :", hist(q, cut))
