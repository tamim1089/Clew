"""Counts from decided files, with intervals over villas (whole villas drawn again 4000 times). Simulated. Usage: python people_v3_table.py <name> <files .d or .jsonl>      GRADE=sure counts only marks heard from two places or more"""
import sys, json, os, collections, numpy as np
near = lambda a, b: np.hypot(a[0] - b[0], a[1] - b[1]) <= 1; S = os.environ.get("GRADE") == "sure"; C = collections.defaultdict(collections.Counter)
for fn in sys.argv[2:]:
    for l in open(fn):
        r = json.loads(l); c = C[r["villa"]]; m = [(f, f[4] >= 1) for f, i in zip(r["found"], r.get("info") or [{}] * len(r["found"])) if not S or i["grade"] == "sure"]; real, cat = r["people"], r["cat"]
        c["houses"] += 1; c["people"] += len(real); c["seen"] += sum(any(near(f, p) for f, _ in m) for p in real); c["found"] += sum(any(near(f, p) and t for f, t in m) for p in real)
        far = [t for f, t in m if not any(near(f, p) for p in real + [cat])]; c["false"] += sum(far); c["low"] += len(far) - sum(far); c["none"] += not any(far)
        if cat[0] > 0: c["cats"] += 1; c["catseen"] += any(near(f, cat) for f, _ in m); c["catperson"] += any(near(f, cat) and t and not any(near(f, p) for p in real) for f, t in m)
        c["shoe"] += any(near(f, r["shoe"]) and t and not any(near(f, p) for p in real + [cat]) for f, t in m)
V = sorted(C); K = ["houses", "people", "seen", "found", "false", "low", "none", "cats", "catseen", "catperson", "shoe"]; M = np.array([[C[v][k] for k in K] for v in V], float); T = M.sum(0); rng = np.random.default_rng(0); B = np.array([M[rng.integers(0, len(V), len(V))].sum(0) for _ in range(4000)])
def ci(a, b): return "" if not T[K.index(b)] or len(V) < 4 else "[{:.2f}, {:.2f}]".format(*np.quantile(B[:, K.index(a)] / np.maximum(B[:, K.index(b)], 1), [.025, .975]))
g = lambda a, b: f"{T[K.index(a)]:.0f}/{T[K.index(b)]:.0f} = {T[K.index(a)] / max(T[K.index(b)], 1):.2f} {ci(a, b)}"
print(f"{sys.argv[1]}{' SURE' if S else ''}: villas {len(V)}, people seen {g('seen', 'people')}, called person {g('found', 'people')}, false people per house {g('false', 'houses')}, low false marks {T[5]:.0f}, houses with no false person {g('none', 'houses')}" + (f", cat seen {g('catseen', 'cats')}, cat called person {g('catperson', 'cats')}" if T[7] else "") + f", false person within 1 m of the shoe {T[10]:.0f}")
if os.environ.get("EACH"): [print("  ", v, dict((k, int(C[v][k])) for k in K)) for v in V]
