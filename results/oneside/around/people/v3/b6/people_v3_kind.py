"""Person or cat: features of a mark and a logistic rule. Simulated. Usage: python people_v3_kind.py fit <files .jsonl> (leave one villa out, then writes the weights fitted on all) """
import sys, json, os, numpy as np
import re
HS = np.arange(0.1, 1.85, 0.1); HI, LO = HS > 0.65, HS < 0.65; W = 15.0
near = lambda a, b: np.hypot(a[0] - b[0], a[1] - b[1]) <= 1
FEAT = ["min_cap", "coh_cap", "min_sum", "coh_sum", "map", "strength"]


def feats(f, i, depth):
    stops = [(x, -1.8) for x in (3.0, 7.5, 12.0)] + [(x, depth + 1.8) for x in (3.0, 7.5, 12.0)] + [(-1.8, depth * q) for q in (.25, .75)] + [(W + 1.8, depth * q) for q in (.25, .75)]
    def ratio(h):
        num = den = 0; T = np.zeros(len(HS))
        for s, p in h.items(): p = np.array(p); w = min(i["own"][int(s)], 40); num += w * np.clip(10 * np.log10((p[HI].max() + 1) / (p[LO].max() + 1)), -8, 8); den += w; T += p
        return (num / den if den else 0.0), (float(np.clip(10 * np.log10((T[HI].max() + 1) / (T[LO].max() + 1)), -8, 8)) if den else 0.0)
    a, a2 = ratio(i["ha"]); b, b2 = ratio(i["hb"]); r = [np.hypot(f[0] - x, f[1] - y) for x, y in stops]; s = 10 * np.log10(max(max(o * q ** 4 for o, q in zip(i["own"], r)), 1)); j = np.array(i["jz"])
    return [a, b, a2, b2, float(np.clip((j[0] - j[1]) / np.sqrt(max(j.max(), 1)), -8, 8)), (s - 50) / 3]


def rows(files):
    X, y, v, m = [], [], [], []
    for fn in files:
        for l in open(fn):
            r = json.loads(l); d = DEPTH(r["villa"])
            for f, i in zip(r["found"], r["info"]):
                p = any(near(f, q) for q in r["people"]); c = near(f, r["cat"])
                if p != c: X.append(feats(f, i, d)); y.append(int(p)); v.append(r["villa"]); m.append((os.path.basename(fn), r["draw"], f, i["rate"]))
    return np.array(X), np.array(y), np.array(v), m


def DEPTH(v, memo={}):
    if v not in memo:
        import subprocess; memo[v] = float(subprocess.run([sys.executable, "-W", "ignore", "-c", "import villa as V; print(next(w['at'] for w in V.WALLS if w['name']=='back'))"], env=dict(os.environ, VILLA=v, HARD="1", PYTHONPATH="sim:sim/lab"), capture_output=True, text=True).stdout.split()[-1])
    return memo[v]


def fit(X, y, l2=0.3):
    """Weighted so people and cats count the same; plain Newton steps with a small ridge."""
    A = np.c_[np.ones(len(X)), X]; w = np.zeros(A.shape[1]); k = np.where(y == 1, 0.5 / max(y.mean(), 1e-9), 0.5 / max(1 - y.mean(), 1e-9)); R = l2 * np.eye(len(w)); R[0, 0] = 0
    for _ in range(50): p = 1 / (1 + np.exp(-A @ w)); H = (A * (k * p * (1 - p))[:, None]).T @ A + R + 1e-6 * np.eye(len(w)); w = w + np.linalg.solve(H, A.T @ (k * (y - p)) - R @ w)
    return w


def score(X, w): return np.c_[np.ones(len(X)), X] @ w


if __name__ == "__main__":
    X, y, v, m = rows(sys.argv[2:]); print(len(y), "marks", y.sum(), "people", (1 - y).sum(), "cats")
    for n, c in enumerate(FEAT):
        o = X[:, n]; print(f"{c:9s} area under curve {np.mean([(a > o[y == 0]).mean() + .5 * (a == o[y == 0]).mean() for a in o[y == 1]]):.2f}  person {np.quantile(o[y == 1], [.1, .5, .9]).round(1)} cat {np.quantile(o[y == 0], [.1, .5, .9]).round(1)}")
    for use in ([0], [0, 1], [0, 1, 2, 3, 4], [0, 1, 2, 3, 4, 5]):
        s = np.zeros(len(y))
        for q in set(v): s[v == q] = score(X[v == q][:, use], fit(X[v != q][:, use], y[v != q]))
        print([FEAT[u] for u in use], "left-out villa:", {t: f"person {(s[y == 1] > t).mean():.2f} cat called person {(s[y == 0] > t).mean():.2f}" for t in (-1, 0, 1)})
    print("weights", fit(X, y).round(3).tolist())
