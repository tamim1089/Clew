# Lynx: does choosing the next place beat a fixed even route? Saved coverage runs s3 (8 body spots a floor, 32 places, simulated, -7 dBsm).
# A body counts as found when the strengths from the chosen places add to 60 (the limit of the coverage table).
import numpy as np
D = "results/oneside/around/people/v4/s3/"; rng = np.random.default_rng(0)
def M(v): return np.vstack([np.einsum("pii->pi", np.load(D + f"cover_{v}_{f}.npz")["R"][0]) for f in (0, 1)])   # 16 bodies x 32 places
A, B = M("G501"), M("G502")
found = lambda X, S: np.mean(X[:, list(S)].sum(1) >= 60)
def greedy(X, k, S=()):
    S = list(S)
    while len(S) < k: S.append(max((p for p in range(32) if p not in S), key=lambda p: np.minimum(X[:, S + [p]].sum(1), 60).sum()))
    return S
for name, X in (("G501", A), ("G502", B)): print(name, "all 32 places find", round(found(X, range(32)), 2))
print("places | even route | random route (mean) | list chosen on the other villa | best possible for this villa (cheat)")
for k in (4, 8, 12, 16, 24):
    for name, X, other in (("G501", A, B), ("G502", B, A)):
        even = np.mean([found(X, (np.round(np.arange(k) * 32 / k).astype(int) + o) % 32) for o in range(32)])
        rnd = np.mean([found(X, rng.choice(32, k, replace=False)) for _ in range(2000)])
        print(f"{k:2d} {name}: {even:.2f} | {rnd:.2f} | {found(X, greedy(other, k)):.2f} | {found(X, greedy(X, k)):.2f}")
# one doubtful person: heard from the first places at 20 to 60: which extra place settles it
print("honest follow-up: 8 even places, then 8 more next to where each body was loudest, against 8 more even places")
for name, X in (("G501", A), ("G502", B)):
    for lim in (60,):
        n_f, n_e, n_b = [], [], []
        for o in range(4):
            first = [(4 * i + o) % 32 for i in range(8)]; even2 = [(p + 2) % 32 for p in first]
            for row in X:
                best = sorted(first, key=lambda p: -row[p])[:2]
                near = []
                for step in range(1, 17):
                    for b in best:
                        for q in ((b + step) % 32, (b - step) % 32):
                            if q not in first and q not in near and len(near) < 8: near.append(q)
                n_b.append(row[first].sum() >= lim); n_f.append(row[first + near].sum() >= lim); n_e.append(row[first + even2].sum() >= lim)
        print(f"{name}: after 8 places {np.mean(n_b):.2f} | 8 more even {np.mean(n_e):.2f} | 8 more where it was loudest {np.mean(n_f):.2f}")
