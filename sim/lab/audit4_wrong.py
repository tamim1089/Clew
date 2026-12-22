"""Own depth of every wrong drawn line in the gap tests, from both sides that look at it. Usage: HARD=1 PYTHONPATH=sim:sim/lab python audit4_wrong.py <file> <modes>    (VILLA must match the file)"""
import sys, json, os
import plan4 as P, around as A
T = {a: [(t, sp) for _, t, sp in P.truth(a)] for a in "xy"}
for l in open(sys.argv[1]):
    r = json.loads(l)
    if r["mode"] not in sys.argv[2].split(","): continue
    for a in "xy":
        far = A.DEPTH if a == "x" else A.W
        for at, p, q in r["runs"][a]:
            good = sum(max(0, min(q, d) - max(p, c)) for t, sp in T[a] if abs(t - at) <= .3 for c, d in sp)
            if q - p - good > 1: print(r["villa"], "gap", r["gap"], r["mode"], a, "own depth", ("front" if a == "x" else "west"), round(at, 2), ("back" if a == "x" else "east"), round(far - at, 2), "wrong %.1f m" % (q - p - good), "real walls from there:", [round(t, 2) for t, _ in T[a]])
