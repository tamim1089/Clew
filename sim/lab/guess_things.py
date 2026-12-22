"""What does a guess WITHOUT radar reach for inner doors, furniture and people? As guess_walls.py: learned on G600 to G699, scored on G700 to G799, made-up houses, knows only outline, outer openings, gaps, sides with a neighbour, and the habits of the generator.
Definitions (docs/prompt-99.md: 'Doorways: 99 % found, with open or shut right', 'Furniture: found, with the right place, size and type', 'People: 99 % found, at most 1 false person in 100 houses'), place measured as in our scores:
  door    same wall direction and floor, wall within 0.35 m, middle within 0.5 m along (open_doors.score); state: said shut for all, the commoner state
  piece   middle of the guessed box within 0.4 m of the true piece (things4.old_right); type = our 19 names of villa_real.PIECES; size = both sides within 0.3 m (OUR choice, the prompt gives no number)
  person  within 1.0 m, one mark per person (people_v4_score.py), same floor
Usage: python guess_things.py"""
import os, sys, numpy as np; os.environ.update(VILLA="G600", HARD="1"); sys.path[:0] = ["sim", "sim/lab"]; import guess_walls as W_, villa_real as VR, villa_hard as VH, villa as V, json
from sklearn.ensemble import HistGradientBoostingClassifier as HG
near, opening, SIDES, F1, W = W_.near, W_.opening, W_.SIDES, W_.F1, 15.; STEP = .25; TY = {p[0]: p for p in VR.PIECES}; rng = np.random.default_rng(0); HO = {n: W_.make(n) for n in range(600, 800)}
def points(v, fl):
    D = v["OUT"]["depth"]; x, y = np.arange(.25, W, STEP), np.arange(.25, D, STEP); A = [x, W - x, np.minimum(x, W - x)]; B = [y, D - y, np.minimum(y, D - y)]
    for s, L in (("front", A), ("back", A), ("west", B), ("east", B)): w, d = opening(v, s, fl); at = x if L is A else y; L += [*near(at, w).T, *near(at, d).T]
    X, Y = np.meshgrid(x, y, indexing="ij"); F = [np.repeat(q[:, None], len(y), 1).ravel() for q in A] + [np.repeat(q[None], len(x), 0).ravel() for q in B]; F += [np.minimum(F[2], F[len(A) + 2]), np.full(X.size, D)] + [np.full(X.size, v["OUT"]["gap"][s]) for s in SIDES]; return X.ravel(), Y.ravel(), np.stack(F, 1).astype(np.float32)
P = {(n, fl): points(HO[n], fl) for n in HO for fl in (0, 1)}
def model(lab, fl, keep=.5):
    X, Y = [], []
    for n in range(600, 700): x, y, F = P[n, fl]; k = rng.random(len(x)) < keep; X.append(F[k]); Y.append(lab(n, x[k], y[k]))
    X, Y = np.concatenate(X), np.concatenate(Y); return HG(max_iter=120, learning_rate=.05, max_leaf_nodes=10, min_samples_leaf=300, l2_regularization=20., max_features=.3, early_stopping=False, random_state=0).fit(X, Y) if Y.any() else None
def peaks(n, fl, m, sep, most):
    x, y, F = P[n, fl]; p = m.predict_proba(F)[:, 1]; R = []
    while len(R) < most and p.max() > 0: j = int(p.argmax()); R.append((float(p[j]), x[j], y[j])); p[np.hypot(x - x[j], y - y[j]) < sep] = 0
    return R
def report(name, M, N, extra=""):                      # M: (chance, right, new) per mark, N true ones
    M = sorted(M, key=lambda q: -q[0]); ok = np.array([q[1] for q in M]); new = np.array([q[2] for q in M]); k = np.arange(1, len(M) + 1); wrong = 1 - np.cumsum(ok) / k; found = np.cumsum(new) / N; o = [f"{lim:.0%} wrong: found {found[wrong <= lim].max() if (wrong <= lim).any() else 0:.4f}" for lim in (.01, .05)]; j = min(N, len(M)) - 1; print(f"{name}: {N} real | " + " | ".join(o) + f" | as many marks as real ones: found {found[j]:.3f}, wrong {wrong[j]:.3f} {extra}", flush=True); return M, j
def run_marks(marks, true, hit):                       # best first; a real one counts once
    out = []; got = set()
    for q in sorted(marks, key=lambda q: -q[0]): h = [i for i, t in enumerate(true[q[1]]) if hit(q, t)]; f = [i for i in h if (q[1], i) not in got]; got |= {(q[1], i) for i in f}; out.append((q[0], bool(h), len(f)))
    return out
TESTS = range(700, 800); print("limits for 1 % and 5 % are picked on the test houses, kindest to the guess")
# doors
T = {n: [(w["axis"], fl, w["at"], (a + b) / 2) for w in HO[n]["WALLS"][4:] for fl in [int(w["z"][0] > 0)] for a, b in w["doors"]] for n in HO}; marks = []
for fl in (0, 1):
    for ax in "xy":
        m = model(lambda n, x, y: np.any([(abs((y if ax == "x" else x) - t[2]) < .35) & (abs((x if ax == "x" else y) - t[3]) < .5) for t in T[n] if t[:2] == (ax, fl)] or [np.zeros(len(x), bool)], 0), fl)
        for n in TESTS: marks += [(p, n, ax, fl, *((y, x) if ax == "x" else (x, y))) for p, x, y in peaks(n, fl, m, .7, 60)]
hit = lambda q, t: t[:2] == q[2:4] and abs(t[2] - q[4]) < .35 and abs(t[3] - q[5]) < .5; M = run_marks(marks, T, hit); report("doors, place only", M, sum(len(T[n]) for n in TESTS))
sh = []
for n in TESTS:
    h = VH.make(dict(CUSTOM=V.CUSTOM, **W_.make(n)), n, V.HB_EPS); names = {f["name"] for f in h["FURNITURE"]}; sh += [f"door_{w['name']}_{i}" in names for w in HO[n]["WALLS"][4:] for i in range(len(w["doors"]))]
print(f"   shut share of the real doors {np.mean(sh):.3f}: always saying the commoner state is right for that share")
# furniture
marks = []; TR = {n: [(f["name"], int(f["box"][4] >= F1), f["box"]) for f in HO[n]["FURNITURE"] if f["name"] in TY] for n in HO}; inside = lambda b, x, y: np.hypot(np.maximum(np.maximum(b[0] - x, x - b[1]), 0), np.maximum(np.maximum(b[2] - y, y - b[3]), 0)) < .4
for t, p in TY.items():
    fl = p[7]; m = model(lambda n, x, y: np.any([inside(b, x, y) for nm, _, b in TR[n] if nm == t], 0), fl)
    lie = model(lambda n, x, y: np.any([inside(b, x, y) & (b[1] - b[0] > b[3] - b[2]) for nm, _, b in TR[n] if nm == t] or [np.zeros(len(x), bool)], 0), fl)
    for n in TESTS:
        x, y, F = P[n, fl]; pl = lie.predict_proba(F)[:, 1]
        for c, a, b in peaks(n, fl, m, .9, 12): along = pl[(x == a) & (y == b)][0] > c / 2; lo, sh_ = max(p[1:3]), min(p[1:3]); marks.append((c, n, t, fl, a, b, (lo, sh_) if along else (sh_, lo)))
N = sum(len(TR[n]) for n in TESTS); anyp = lambda q, t: t[1] == q[3] and bool(inside(t[2], q[4], q[5])); typ = lambda q, t: t[0] == q[2] and anyp(q, t); full = lambda q, t: typ(q, t) and abs(t[2][1] - t[2][0] - q[6][0]) <= .3 and abs(t[2][3] - t[2][2] - q[6][1]) <= .3
for nm, h in (("furniture, place only", anyp), ("furniture, place and type", typ), ("furniture, place, type and size", full)): report(nm, run_marks(marks, TR, h), N)
b = [q for q in marks]
for t in ("bed_down", "bed_up_1", "wardrobe", "kitchen_base", "sofa_long"): s = [q for q in marks if q[2] == t]; best = [max((q for q in s if q[1] == n), key=lambda q: q[0]) for n in TESTS]; print(f"   best single guess per house, {t}: right in {np.mean([any(typ(q, u) for u in TR[q[1]]) for q in best]):.2f} of houses")
# people
TP = {n: [(int(p["box"][4] >= F1), (p["box"][0] + p["box"][1]) / 2, (p["box"][2] + p["box"][3]) / 2) for p in HO[n]["PEOPLE"] if p["cls"] == "human"] for n in HO}; marks = []
for fl in (0, 1):
    m = model(lambda n, x, y: np.any([np.hypot(x - t[1], y - t[2]) < 1. for t in TP[n] if t[0] == fl] or [np.zeros(len(x), bool)], 0), fl); marks += [(c, n, fl, a, b) for n in TESTS for c, a, b in peaks(n, fl, m, 1.5, 12)]
M, j = report("people", run_marks(marks, TP, lambda q, t: t[0] == q[2] and np.hypot(t[1] - q[3], t[2] - q[4]) < 1.), sum(len(TP[n]) for n in TESTS)); bad = np.cumsum([not q[1] for q in M]); print(f"   at most 1 false person in 100 houses: found {sum(q[2] for q, w in zip(M, bad) if w <= 1) / sum(len(TP[n]) for n in TESTS):.4f}; drawing as many as there are: {bad[j]} false in 100 houses")
