"""CHANGE OF QUESTION. Not "draw the walls from echoes" but "which of N house plans fits this scan". Many UAE villas are built in repeated types with published plans; the police may also get the approved drawings.
Simulated scans, hollow blocks, ground floor, rows 2.0/2.3 and 2.9/3.2 m. Candidates: the true plan and 200 plans of the same generator (G600 to G799, never scanned), stretched to the same outline. Fit = mean evidence at the depths where the plan's inner walls must appear, over all places and sides, doorways left out. No threshold, nothing fitted.
raw: evidence = level minus the middle level within 1.5 m of depth. shell: evidence = level over the visible shell's (0 to 25 dB), G502 only, sides that are home.
PREDICTION, 16:06, before the first run: raw puts the true plan first of 201 in 1 of 5 villas; with the shell it comes first in G502. GO ON if the shell version puts it first and the best wrong plan is clearly behind; closed if it is not among the first 5.
Usage: VILLA=G502 python sim/lab/plan_library.py"""
import os, sys; os.environ["HARD"] = "1"; os.environ.setdefault("SIDE", "back"); sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, bare_house_score as B; from bare_house_score import *; import villa_gen as VG
def plan(W, D): return [(w["axis"], w["at"] * (Dp / D if w["axis"] == "x" else 1), w["a"] * (1 if w["axis"] == "x" else Dp / D), w["b"] * (1 if w["axis"] == "x" else Dp / D), [(u[0] * (1 if w["axis"] == "x" else Dp / D), u[1] * (1 if w["axis"] == "x" else Dp / D)) for u in w.get("doors", [])]) for w in W if w["z"][0] < .1 and w["axis"] in "xy"]
def fit(P_, LV):
    t = []; m = 0
    for s, (x, G, E) in LV.items():
        ax = "x" if s in ("back", "front") else "y"; W = [q for q in P_ if q[0] == ax]
        if not W: continue
        at = np.array([place[s](q[1]) for q in W]); has = np.array([(x > q[2]) & (x < q[3]) & ~near(x, q[4], 0) for q in W]); order = np.array([(has & (at[:, None] < p - .02)).sum(0) for p in at]); dep = at[:, None] + dO + dI * order; k, i = np.nonzero(has); j = np.rint((dep[k, i] - G[0]) / DG).astype(int); ok = (j >= 0) & (j < len(G)); e = E[i[ok], j[ok]]; t.append(e[np.isfinite(e)])
    t = np.concatenate(t) if t else np.array([np.nan]); return t.mean() if len(t) > 50 else -99.
wide = lambda A: maximum_filter1d(np.nan_to_num(A, nan=-999.), 2 * int(.10 / DG) + 1, axis=1)
true = plan([w for w in V.WALLS if w.get("grp") == "in"], Dp); C = []
for n in range(600, 800): g = VG.make(n); C.append((n, plan(g["WALLS"][4:], g["OUT"]["depth"])))
C.append(("mirror", [(a, 15. - at if a == "y" else at, 15. - b if a == "x" else p, 15. - p if a == "x" else b, [(15. - u[1], 15. - u[0]) if a == "x" else u for u in d]) for a, at, p, b, d in true]))
assert min(len(q[1]) for q in C) >= 3, "a plan without inner walls"      # first run 16:06 had 200 empty plans, its places do not count
def show(name, LV):
    f0 = fit(true, LV); f = sorted(((fit(P_, LV), n) for n, P_ in C), key=lambda q: -q[0]); r = 1 + sum(q[0] > f0 for q in f); a = np.array([q[0] for q in f if q[0] > -90]); print(f"{v} {name:28s} true plan place {r} of {len(f) + 1} | fit {f0:.1f} dB, best wrong plan {f[0][0]:.1f} ({f[0][1]}), all wrong ones {a.mean():.1f} +- {a.std():.1f} | true stands {(f0 - a.mean()) / a.std():.1f} spreads over the middle", flush=True)
R = {}
for s in ("west", "east", "back", "front"):
    fn = f"results/oneside/around/profile_hollow/{v}_{dict(front='boom').get(s, s)}.npz"; L = [level2(fn, s, r, None) for r in ROWS]; x, G = L[0][:2]; M = np.mean([q[2] for q in L], 0); h = int(1.5 / DG); base = np.array([[np.nanmedian(m[max(0, j - h):j + h + 1]) if np.isfinite(m).any() else np.nan for j in range(len(G))] for m in M]); E = wide(M - base); E[E < -900] = np.nan; R[s] = (x, G, E)
show("raw, four sides", R)
for kind, sd in (("fair_slab", ("west", "east", "back", "front")), ("errors_slab", ("west", "east", "back", "front"))):
    Q = {}
    for s in sd:
        f1, f2 = f"{P}REAL_hollow_{v}_{s}.npz", f"{P}SHELL_{kind}_{v}_{s}.npz"
        if not (os.path.exists(f1) and os.path.exists(f2)): continue
        e = []
        for r in ROWS: x, G, M = level2(f1, s, r, None); S = level2(f2, s, r, None)[2]; e.append(np.where(np.isfinite(M), np.clip(np.maximum(M, FLOOR) - np.maximum(wide(S), FLOOR), 0, 25), np.nan))
        E = wide(np.mean(e, 0)); E[E < -900] = np.nan; Q[s] = (x, G, E)
    if Q: show(f"{kind} {'+'.join(Q)}", Q); [show(f"  {kind} {s} alone", {s: Q[s]}) for s in Q if len(Q) > 1]
