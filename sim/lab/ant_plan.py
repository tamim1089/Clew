"""Tests of the house plan match of plan_library.py on cached evidence maps (ant_cache.py). Simulated, hollow blocks, G501 to G505, ground floor, raw scans. Nothing is tuned.
Usage: python sim/lab/ant_plan.py CACHEDIR"""
import sys, pickle, time, numpy as np
from scipy.ndimage import maximum_filter1d, median_filter
sys.path[:0] = ["sim", "sim/lab"]
import villa_gen as VG, villa_wide as VW
D_ = {v: pickle.load(open(f"{sys.argv[1]}/ant_{v}.pkl", "rb")) for v in ("G501", "G502", "G503", "G504", "G505")}
def near(x, U, m): return np.any([(x > u[0] - m) & (x < u[1] + m) for u in U] + [np.zeros(len(x), bool)], 0)
def walls(d, P_, R, ax):                              # per wall of one side axis: places and evidence
    Dp, P = d["Dp"], d["P"]; W = [q for q in P_ if q[0] == ax[0]]; x, G, E = R
    if not W: return []
    s = ax[1]; off, slope = P[s][0], P[s][1] - P[s][0]; at = np.array([off + slope * q[1] for q in W]); has = np.array([(x > q[2]) & (x < q[3]) & ~near(x, q[4], 0) for q in W]); order = np.array([(has & (at[:, None] < p - .02)).sum(0) for p in at]); dep = at[:, None] + d["dO"] + d["dI"] * order
    out = []
    for k in range(len(W)):
        i = np.nonzero(has[k])[0]; j = np.rint((dep[k, i] - G[0]) / d["DG"]).astype(int); ok = (j >= 0) & (j < len(G)); e = E[i[ok], j[ok]]; out.append((k, W[k], e[np.isfinite(e)]))
    return out
AX = dict(back="x", front="x", west="y", east="y")
def fit(d, P_, R=None):
    R = R or d["R"]; t = [e for s in R for _, _, e in walls(d, P_, R[s], (AX[s], s))]; t = np.concatenate(t) if t else np.array([np.nan]); return t.mean() if len(t) > 50 else -99.
def rank(d, P_, C, R=None):
    f0 = fit(d, P_, R); f = np.array([fit(d, q, R) for _, q in C]); return 1 + int((f > f0).sum()), f0, f
def seg(P_, Dp, step=.1):                             # points of solid wall
    out = []
    for a, at, p, b, dd in P_:
        t = np.arange(p, b, step); t = t[~near(t, dd, 0)]; out += [(a, at, u) for u in t]
    return out
def right_wrong(plan, true, Dp, tol=.3):
    A, B = seg(plan, Dp), seg(true, Dp)
    hit = lambda p, S: any(q[0] == p[0] and abs(q[1] - p[1]) <= tol and abs(q[2] - p[2]) <= .2 for q in S)
    return sum(hit(p, A) for p in B) * .1, sum(not hit(p, B) for p in A) * .1, len(B) * .1
import os
def raw(n):                                            # a plan of the other generator (villa_wide, H), as fractions of its own width and depth
    v = VW.make(n); W, D = v["OUT"]["width"], v["OUT"]["depth"]
    return (f"H{n}", W, D, [(str(w["axis"]), w["at"], w["a"], w["b"], w.get("doors", [])) for w in v["WALLS"][4:] if w["z"][0] <= .1 and w["axis"] in "xy"])
def stretch(q, Dp):
    n, W, D, L = q; out = []
    for a, at, p, b, dd in L:
        k, l = (Dp / D, 15. / W) if a == "x" else (15. / W, Dp / D); out.append((a, at * k, p * l, b * l, [(u[0] * l, u[1] * l) for u in dd]))
    return (n, out)
hp = f"{sys.argv[1]}/ant_H.pkl"
if not os.path.exists(hp): pickle.dump([raw(n) for n in list(range(600, 800)) + [541, 542]], open(hp, "wb"))
H = pickle.load(open(hp, "rb"))
rng = np.random.default_rng(1)
PART = sys.argv[2]
for v, d in D_.items():
    if PART != v: continue
    true, C, Dp = d["true"], d["C"], d["Dp"]; t0 = time.time(); r, f0, f = rank(d, true, C); dt = time.time() - t0; o = np.argsort(-f); best = C[o[0]]
    print(f"\n{v}: rank {r} of {len(C)+1}; fit true {f0:.2f}, best rival {f[o[0]]:.2f} ({best[0]}), second rival {f[o[1]]:.2f}; margin true-best {f0-f[o[0]]:+.2f} dB; margin 1st-2nd with true missing {f[o[0]]-f[o[1]]:.2f} dB; time {dt:.2f} s for {len(C)+1} plans")
    half = [rank(d, true, [C[i] for i in rng.choice(200, 100, replace=False)])[0] for _ in range(20)]; print(f"  100 rivals, 20 draws: median rank {np.median(half):.0f}, first in {sum(h == 1 for h in half)}/20")
    O = [stretch(q, Dp) for q in H[:200]]; O = [q for q in O if len(q[1]) >= 3]; ro = rank(d, true, O); R2 = [stretch(q, Dp) for q in H[200:]]; fr = [fit(d, q) for _, q in R2]
    print(f"  rivals from the other generator (H, {len(O)} plans): rank {ro[0]}, best {ro[2].max():.2f} dB; two copied real plans H541 H542 fit {fr[0]:.2f} {fr[1]:.2f} dB (true {f0:.2f})")
    for s in d["R"]:
        rs = rank(d, true, C, {s: d["R"][s]}); print(f"  {s} side alone: rank {rs[0]}")
    ch = "best plan by radar" ; rw = right_wrong(best[1], true, Dp); rt = right_wrong(true, true, Dp)
    pool = [q for _, q in C[:200]]; idx = rng.choice(200, 30, replace=False); med = min(idx, key=lambda i: sum(right_wrong(pool[i], pool[j], Dp)[1] - right_wrong(pool[i], pool[j], Dp)[0] for j in idx[:12]))
    mw = right_wrong(pool[med], true, Dp)
    print(f"  inner wall {rt[2]:.1f} m; {ch} (true absent): {rw[0]:.1f} m right, {rw[1]:.1f} m wrong; average plan, no radar: {mw[0]:.1f} m right, {mw[1]:.1f} m wrong; rank-1 pick if true listed: {'true' if r == 1 else best[0]} {right_wrong(true if r == 1 else best[1], true, Dp)[:2]}")
    for step in (.25, .5, 1.0):
        d_ = []
        for k, w in enumerate(true):
            for sg in (1, -1): d_.append(fit(d, true[:k] + [(w[0], w[1] + sg * step, *w[2:])] + true[k+1:]) - f0)
        d_ = np.array(d_); print(f"  one wall moved {step} m: {len(d_)} cases, moved plan fits better in {(d_ > 0).sum()}, change {np.median(d_):+.2f} dB median, {d_.min():+.2f} to {d_.max():+.2f}")
    dc = [fit(d, true[:k] + [(w[0], w[1], w[2], w[3], [u for j, u in enumerate(w[4]) if j != n])] + true[k+1:]) - f0 for k, w in enumerate(true) for n in range(len(w[4]))]
    print(f"  one doorway closed: {len(dc)} cases, change {min(dc):+.2f} to {max(dc):+.2f} dB")
if PART != "rest": sys.exit()
print("\nradar of house (row) against plan of house (column): rank of that plan among the 201 others")
for v, d in D_.items():
    out = []
    for u, e in D_.items():
        P_ = e["true"]; k, Dp = e["Dp"], d["Dp"]; P_ = [(a, at * Dp / k if a == "x" else at, p if a == "x" else p * Dp / k, b if a == "x" else b * Dp / k, dd if a == "x" else [(q[0] * Dp / k, q[1] * Dp / k) for q in dd]) for a, at, p, b, dd in P_]
        r = rank(d, P_, d["C"]); out.append(f"{u}:{r[0]}({r[1]:.1f})")
    print(" ", v, " ".join(out))
# noise only: levels of pure noise through the same base and widening
d = D_["G502"]; h = int(1.5 / d["DG"]); rs = []; top = []; gap = []
for n in range(40):
    Q = {}
    for s, (x, G, E) in d["R"].items():
        M = median_filter(10 * np.log10(rng.exponential(1., E.shape)), size=(15, 1), mode="nearest"); base = median_filter(M, size=(1, 2 * h + 1), mode="nearest"); Z = maximum_filter1d(M - base, 2 * int(.10 / d["DG"]) + 1, axis=1); Z[~np.isfinite(E)] = np.nan; Q[s] = (x, G, Z)
    r = rank(d, d["true"], d["C"], Q); f = np.sort(r[2])[::-1]; rs.append(r[0]); top.append(max(f[0], r[1])); gap.append(max(f[0], r[1]) - f[0 if r[1] > f[0] else 1])
print(f"\nnoise only (40 draws, G502 shapes): true plan first in {sum(x == 1 for x in rs)}/40, median rank {np.median(rs):.0f}; winner fit {np.median(top):.2f} dB (max {max(top):.2f}); gap 1st-2nd median {np.median(gap):.2f} dB, max {max(gap):.2f}")
# per wall: can the radar confirm or contradict a single wall of a plan? true walls against walls of rival plans that are 0.5 m or more from any true wall
T, F_ = [], []
for v, d in D_.items():
    def score(P_):
        acc = {}
        for s in d["R"]:
            for k, w, e in walls(d, P_, d["R"][s], (AX[s], s)): acc.setdefault((w[0], k), []).append(e)
        return [(P_and[1], np.concatenate(e).mean()) for P_and, e in (((([q for q in P_ if q[0] == a][k]), ([q for q in P_ if q[0] == a][k])), e) for (a, k), e in acc.items()) if len(np.concatenate(e)) > 20]
    T += [(v, s) for _, s in score(d["true"])]
    for _, q in d["C"][:200]:
        for (a, k), e in [((w[0], k), e) for s in d["R"] for k, w, e in walls(d, q, d["R"][s], (AX[s], s))]:
            w = [z for z in q if z[0] == a][k]
            if len(e) > 20 and all(t[0] != a or abs(t[1] - w[1]) >= .5 for t in d["true"]): F_.append((v, e.mean()))
t = np.array([s for _, s in T]); fk = np.array([s for _, s in F_]); auc = np.mean([(x > fk).mean() + .5 * (x == fk).mean() for x in t])
print(f"\nsingle wall check, 5 houses: {len(t)} true walls (side by side pooled per wall), {len(fk)} wrong walls; AUC {auc:.2f}")
for q in (95, 99): lim = np.percentile(fk, q); print(f"  limit passing {100-q}% of wrong walls ({lim:.1f} dB): {np.mean(t > lim)*100:.0f}% of true walls confirmed")
print(f"  true walls below the median wrong wall (would be 'contradicted'): {np.mean(t < np.median(fk))*100:.0f}%")
