"""Table for wall_foot.txt: rows alone and together, limit set per choice so that the wanted share of depths without a wall comes out. Usage: python sim/lab/wall_foot.py G502"""
import sys, pickle, numpy as np
P = "/tmp/claude-1000/s/314614984985/scratchpad/wcb_"; v = sys.argv[1]; D = {r: pickle.load(open(f"{P}{v}_0123{t}.pkl", "rb")) for r, t in (("2.0/2.3 m", "_r2"), ("foot", "_rf"))}; NOISE = float(sys.argv[2]) if len(sys.argv) > 2 else -999.
g = lambda t: t[4] - t[5][0] if t[5] and t[4] >= max(t[5][1], NOISE) else (-999. if t[5] else None); key = lambda t: (t[0], t[1], t[6]); every = {key(t) for W, _ in D.values() for t in W}; none = {(t[0], t[1], t[6]) for _, C in D.values() for t in C}; m = {r: {key(t): g(t) for t in W} for r, (W, _) in D.items()}; n = {r: {key(t): g(t) for t in C} for r, (_, C) in D.items()}; both = lambda a, k: max([a[r][k] for r in D if a[r].get(k) is not None], default=None)
print(v, "noise", NOISE, f"| wall metres asked, each side counted: {len(every) / 10:.1f}"); 
for r in D: print(f"  {r}: plain {np.mean([t[3] == 'plain' for t in D[r][0]]):.2f} of its metres, can be judged {sum(x is not None for x in m[r].values()) / len(every):.2f} of all")
for q in (.03, .01, .003):
    o = []
    for nm, w, c in [(r, m[r], n[r]) for r in D] + [("together", {k: both(m, k) for k in every}, {k: both(n, k) for k in none})]:
        e = np.array([x for x in c.values() if x is not None]); T = max(np.quantile(e, 1 - q), 0); o.append(f"{nm}: {sum(x is not None and x > T for x in w.values()) / len(every):.2f} of all (limit {T:.1f} dB)")
    print(f"  false {q:.1%} per depth |", " | ".join(o))
