#!/bin/bash
# Shown and false marks by the project's own score (0.10 m). Version 3, frozen, on two or more sets of maps. Usage: echo5_score.sh <out folder> <villa> <name> <street maps> <strict> <soft>
cd "$(dirname "$0")/../.."; export HARD=1 PYTHONPATH=$PWD/sim:$PWD/sim/lab OMP_NUM_THREADS=1 FOOT=0 VILLA=$2; mkdir -p $1
taskset -c 0-2 nice -n 10 .venv/bin/python -W ignore sim/lab/audit4_plan.py $4 $5 $6 $1/$3_$2.npz >/dev/null && .venv/bin/python - $1/$3_$2.npz $2 $3 <<'P'
import sys, json, numpy as np
z = np.load(sys.argv[1]); m = json.loads(str(z["meta"])); shown = true = wrong = drawn = 0; far = []; S = m["S"]; ok = sum(S[a][0] for a in "xy"); al = sum(S[a][1] for a in "xy"); fm = sum(S[a][2] for a in "xy") / max(1, sum(S[a][3] for a in "xy"))
for a in "xy":
    P = z[a]; W = m["DEPTH"] if a == "x" else m["W"]; T = m["T"][a]
    for t, sp in T: q = P[abs(P[:, 1] - t) <= .15, 0]; n = [c + .025 + .05 * i for c, d in sp for i in range(int((d - c) / .05))]; true += len(n) * .05; shown += .05 * sum(len(q) > 0 and abs(q - x).min() <= .06 for x in n)
    bad = np.array([not any(abs(q[1] - t) <= .3 and any(c - .1 <= q[0] <= d + .1 for c, d in sp) for t, sp in T) for q in P], bool); c = P[bad]; drawn += len(np.unique(np.round(P / [.05, .3]), axis=0)) * .05
    for y in np.unique(np.round(c[:, 1] / .3) * .3):
        s = c[abs(c[:, 1] - y) <= .15]; n = len(np.unique(np.round(s[:, 0] / .05))) * .05; wrong += n
        if n > 1: far.append((a, round(float(np.median(s[:, 1])), 2), round(float(W - np.median(s[:, 1])), 2), round(n, 1)))
print(sys.argv[2], f"{sys.argv[3]:10s}", f"shown {ok:.1f} of {al:.1f} m, false marks {fm:.3f}, wrong {wrong:.1f} of {drawn:.1f} m drawn; wrong lines (axis, depth, from the far side, metres):", far)
P
