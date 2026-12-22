"""Re-score the kept plans of audit4_plan.py in the ways an opponent would. Simulated.
Usage: python audit4_stats.py <folder of plans>"""
import sys, json, itertools
import numpy as np
F = sys.argv[1]; XB = .05; VS = [f"G{i}" for i in range(111, 121)]
def load(v, k): z = np.load(f"{F}/{v}_{k}.npz"); return json.loads(str(z["meta"])), {a: z[a] for a in "xy"}
def truth(m, low): return {a: [(at, sp) for at, sp in m["LOW" if low else "T"][a]] for a in "xy"}
def shown(D, T, W, DEP, tol):
    s = n = 0
    for a in "xy":
        g = np.arange(XB / 2, W if a == "x" else DEP, XB); d = D[a]
        for at, sp in T[a]:
            on = np.zeros(len(g), bool)
            for p, q in sp: on |= (g >= p) & (g <= q)
            k = d[np.abs(d[:, 1] - at) <= tol, 0] if len(d) else np.zeros(0); cov = np.zeros(len(g), bool)
            if len(k): cov = np.abs(g[:, None] - k[None]).min(1) <= XB * .6 + 1e-9
            s += (on & cov).sum() * XB; n += on.sum() * XB
    return s, n
def false(D, T, m, excuse, tol=.15):
    b = n = 0
    for a in "xy":
        for s, q in D[a]:
            ok = any(abs(q - at) <= tol and any(p - .05 <= s <= r + .05 for p, r in sp) for at, sp in T[a]); x, y = (s, q) if a == "x" else (q, s)
            if excuse: ok = ok or any(o[0] - .3 <= x <= o[1] + .3 and o[2] - .25 <= y <= o[3] + .25 and o[4] <= 3.0 and o[5] >= 2.4 for o in m["obj"])
            b += not ok; n += 1
    return b, n
def walls_found(D, T, m, tol, share):
    f = n = 0; none = np.zeros((0, 2))
    for a in "xy":
        for w in T[a]: s, t = shown({"x": D["x"] if a == "x" else none, "y": D["y"] if a == "y" else none}, {"x": [w] if a == "x" else [], "y": [w] if a == "y" else []}, m["W"], m["DEPTH"], tol); f += s >= share * t; n += 1
    return f, n
P = {k: {v: load(v, k) for v in VS} for k in ("v3", "v2")}; sh_ = lambda k, v, low, t, u=None: np.divide(*shown(P[k][u or v][1], truth(P[k][v][0], low), P[k][v][0]["W"], P[k][v][0]["DEPTH"], t))
S = {k: np.array([sh_(k, v, 0, .1) for v in VS]) for k in P}
A = {k: np.array([sum(P[k][v][0]["S"][a][0] for a in "xy") / sum(P[k][v][0]["S"][a][1] for a in "xy") for v in VS]) for k in P}
print("my scorer against theirs", {k: (S[k].mean().round(4), A[k].mean().round(4)) for k in P})
r = np.random.default_rng(1); a, b = A["v3"], A["v2"]; d = a - b; I = r.integers(0, 10, (100000, 10)); q = lambda x: np.percentile(x[I].mean(1), [2.5, 97.5]).round(3); ti = lambda x: (x.mean() + np.array([-1, 1]) * 2.262 * x.std(ddof=1) / 10 ** .5).round(3)
p = np.mean([abs(np.mean(d * np.array(s))) >= abs(d.mean()) - 1e-12 for s in itertools.product((1, -1), repeat=10)])
for n, x in (("v3", a), ("v2", b), ("difference", d)): print(n, x.round(2), "mean", x.mean().round(3), "bootstrap 95 %", q(x), "t 95 %", ti(x))
print("sign-flip test, two-sided p =", p, "better in", (d > 0).sum(), "of 10")
M = {k: np.array([[sum(P[k][v][0]["S"][x][i] for x in "xy") for i in range(4)] for v in VS]) for k in P}
for k in P: m = M[k]; bs = m[I].sum(1); print(k, "pooled metres shown", (m[:, 0].sum() / m[:, 1].sum()).round(3), np.percentile(bs[:, 0] / bs[:, 1], [2.5, 97.5]).round(3), "false pooled", (m[:, 2].sum() / m[:, 3].sum()).round(3), np.percentile(bs[:, 2] / bs[:, 3], [2.5, 97.5]).round(3), "false, mean of villas", np.mean(m[:, 2] / np.maximum(m[:, 3], 1)).round(3))
damp = np.array([P["v3"][v][0]["damp"] for v in VS]); print("damp dB", damp, "dry", a[damp == 0].mean().round(3), "damp", a[damp > 0].mean().round(3))
for k in P:
    print("==", k)
    for low in (0, 1): print(" truth at", "1.0 m (doorways are holes)" if low else "2.7 m (above the doors)", "| shown by tolerance", {t: float(np.mean([sh_(k, v, low, t) for v in VS]).round(3)) for t in (.05, .1, .15, .3)}, "| false, furniture excused / not", [float((lambda z: (z[:, 0].sum() / z[:, 1].sum()).round(3))(np.array([false(P[k][v][1], truth(P[k][v][0], low), P[k][v][0], e) for v in VS]))) for e in (1, 0)])
    print(" x walls, y walls shown (pooled)", [round(sum(P[k][v][0]["S"][x][0] for v in VS) / sum(P[k][v][0]["S"][x][1] for v in VS), 3) for x in "xy"])
    for sh in (.5, .8): w = np.array([walls_found(P[k][v][1], truth(P[k][v][0], 0), P[k][v][0], .1, sh) for v in VS]); print(f" whole walls with {sh:.0%} of their length:", w.sum(0), "mean over villas", np.mean(w[:, 0] / w[:, 1]).round(3))
    print(" another villa's plan scored on this villa (luck):", np.mean([sh_(k, v, 0, .1, u) for u in VS for v in VS if u != v]).round(3))
    for n, key in (("raw runs", "tr"), ("tidy", "tq")): m = np.array([P[k][v][0][key] for v in VS]); print(f" tidy.score, {n}: shown mean {np.mean(m[:,0]/m[:,1]):.3f}, wrong {m[:,3].sum():.1f} of {m[:,2].sum():.1f} m = {m[:,3].sum()/m[:,2].sum():.3f}")
