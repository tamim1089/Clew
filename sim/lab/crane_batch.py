"""Round 3: one pass over the stored 20 m scans (G501, G502, G504, G505) answering checklist rows, each against the kill line written in the row. Simulated; truth only scores.
These houses have been seen (their scores are read), so nothing here is an unseen test. The learned rules are new, fitted leave-one-house-out; no 20 m learned rule was frozen before.
  python sim/lab/crane_batch.py"""
import os, sys, io, contextlib, warnings; os.environ["OMP_NUM_THREADS"] = "1"; sys.path[:0] = ["sim", "sim/lab"]; warnings.filterwarnings("ignore")
import numpy as np, crane_far_v4 as F, crane_controls as C
from scipy.ndimage import maximum_filter1d
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import HistGradientBoostingClassifier
V, R = F.V, F.R; N = "results/neon/raw_hollow_"; TMP = V.OWN; BOTH = ("ground", "up")
quiet = lambda: contextlib.redirect_stdout(io.StringIO())
def load(f, lim=True):
    with quiet():
        q = R.load(f) if lim else F._load(f); q["heard"] = V.heard(f)[0]; q.setdefault("lim", -32.)
    return q
def seen(q, M): return [(k, p) for k, p in M if not V.unseen_depth(q, V.from_face(q, p))]
def lines(q, lim=None): return seen(q, R.lines(q, "C", lim)) if q["heard"] else []
def sc(q, M):
    a = V.score(q, M, BOTH); return a[0] / max(a[1], 1), a[2] / max(a[3], 1), a[0], a[2] * .1, (a[3] - a[2]) * .1
def out(rows, kill, dead, text): print(f"{rows} | {kill} | {'KILLED' if dead else 'PASSED'} | {text}", flush=True)
def walls(q, k): return [w for w in q["W"] if w["a"] < q["u"][k] < w["b"]]
def online(q, p): return [w for w in q["W"] if abs(w["at"] - p) <= .3]
def isright(q, k, p): return any(abs(w["at"] - p) <= .3 and not any(a <= q["u"][k] <= b for a, b in w["doors"]) for w in walls(q, k))

f10 = {h: f"{N}{h}_front_far20_pole_back10.npz" for h in ("G501", "G502", "G504", "G505")}
Q = {h: load(f) for h, f in f10.items()}; M = {h: lines(q) for h, q in Q.items()}; S = {h: sc(Q[h], M[h]) for h in Q}
aim = {s: load(f"{N}G502_{s}_far20_pole_aim.npz") for s in ("west", "front")}; MA = {s: lines(q) for s, q in aim.items()}
unseen = ("G501", "G505"); txt = lambda hs: ", ".join(f"{h} {S[h][0]:.2f} shown {S[h][1]:.2f} wrong" for h in hs)
base = f"G501 {S['G501'][0]:.2f}/{S['G501'][1]:.2f}, G504 {S['G504'][0]:.2f} (face not heard), G505 {S['G505'][0]:.2f}/{S['G505'][1]:.2f} shown/wrong"
out("P4.4.1 P4.5.18 P4.8.1 P4.9.1 P4.9.16", "0.30 shown with 0.30 wrong or less on unseen street faces", True, base)
out("P4.10.18", "frozen limit: over 0.2 wrong on another house", max(S[h][1] for h in unseen) > .2, base)

C.__dict__.setdefault("_on", C.on_at)
import inspect; code = inspect.getsource(C.on_at); assert code.count(">= 8") == 1
def run_len(n): exec(code.replace(">= 8", f">= {n}"), C.__dict__)
run_len(12); L = {h: sc(Q[h], lines(Q[h])) for h in unseen}; run_len(8)
lost = sum(S[h][4] - L[h][4] for h in unseen); cut = sum(S[h][3] - L[h][3] for h in unseen)
out("P4.4.2", "longer run dies if it drops more right than wrong metres", lost > cut, f"run 0.8 to 1.2 m on G501+G505: {lost:.1f} m right and {cut:.1f} m wrong lines go")

past = {}
for h in ("G501", "G502", "G505"):
    q = Q[h]; bad = sorted((round(p, 1), k) for k, p in M[h] if not isright(q, k, p) and online(q, p)); best = n = 0; last = None
    for p, k in bad:
        n = n + 1 if last and last[0] == p and k - last[1] <= 2 else 1; last = (p, k); best = max(best, n * .1)
    past[h] = best
out("P4.3.1", "over 1 m still runs past a true wall end or doorway", max(past.values()) > 1.0, "longest run on a wall's own line where there is no wall: " + ", ".join(f"{h} {v:.1f} m" for h, v in past.items()))
free = {h: sum(not online(Q[h], p) for k, p in M[h]) * .1 for h in ("G501", "G502", "G505")}
out("P4.3.11", "a line away from every wall line on another house", max(free[h] for h in unseen) > 0, "lines off every wall line: " + ", ".join(f"{h} {v:.1f} m" for h, v in free.items()))

add = np.zeros(2)
for h in ("G501", "G502", "G505"):
    q = Q[h]; have = set((k, round(p, 1)) for k, p in M[h])
    for k, p in M[h]:
        for g in (2, 3):
            if any(j == k + g and abs(r - p) <= .3 for j, r in M[h]) and not any(j == k + 1 and abs(r - p) <= .3 for j, r in M[h]):
                for j in range(k + 1, k + g): add[0 if isright(q, j, p) else 1] += .1
                break
out("P4.3.8", "joining pieces within 0.3 m adds wrong metres", add[1] > 0, f"G501+G502+G505 street: joining adds {add[0]:.1f} m right, {add[1]:.1f} m wrong")

add = np.zeros(2); q, w = aim["front"], aim["west"]
segs = {}
for k, p in MA["front"]: segs.setdefault(round(p, 1), []).append(k)
cross = {}
for k, p in MA["west"]: cross.setdefault(round(p, 1), []).append(float(w["u"][k]))
for d, ks in segs.items():
    ks = sorted(ks)
    for end, step in ((ks[0], -1), (ks[-1], 1)):
        x = float(q["u"][end]); near = [X for X, ys in cross.items() if min(ys) - .3 <= d <= max(ys) + .3 and 0 < (X - x) * step <= .5]
        if near:
            for j in range(end + step, end + step * (int(round(abs(near[0] - x) / .1)) + 1), step):
                if 0 <= j < len(q["u"]): add[0 if isright(q, j, d) else 1] += .1
out("P4.3.16", "snapping ends to a crossing line adds more wrong than right metres", add[1] >= add[0], f"G502 aimed west+front: snapping within 0.5 m adds {add[0]:.1f} m right, {add[1]:.1f} m wrong")

off = int(round(.19 / (aim['front']['v'][1] - aim['front']['v'][0]))); two = np.zeros(2); one = np.zeros(2)
for h in ("G501", "G502", "G505"):
    q = Q[h]
    for k, p in M[h]:
        j = int(np.argmin(np.abs(q["v"] - (p + .15)))); w2 = q["Az"][k, j + off - 2: j + off + 3]; r = 0 if isright(q, k, p) else 1; one[r] += .1
        if len(w2) and w2.max() >= q["lim"] - 6: two[r] += .1
out("P4.4.3", "wrong metres do not fall in share when a second face 0.19 m behind is demanded", two[1] / max(two.sum(), 1e-9) >= one[1] / one.sum() - .03, f"wrong share {one[1] / one.sum():.2f} becomes {two[1] / max(two.sum(), 1e-9):.2f}; right lines {one[0]:.1f} to {two[0]:.1f} m")

def variant(src, name, fn):
    d = dict(np.load(src)); fn(d); p = f"{TMP}/{name}/{os.path.basename(src)}"; os.makedirs(os.path.dirname(p), exist_ok=True); np.savez(p, **d); return p
def half_walk(q):
    q["heard"] = True; u = q["u"]; res = []
    for lim in range(-44, -21, 2):
        Mx = lines(q, float(lim)); part = []
        for mask in (u < 7.5, u >= 7.5):
            hit = tot = wr = n = 0; P = R.places(q)
            got = {}
            for k, p in Mx: got.setdefault(k, []).append(p)
            for k in np.flatnonzero(mask):
                tot += len(P[k]); hit += sum(any(abs(z - p) <= .2 for p in got.get(k, [])) for z in P[k]); n += len(got.get(k, [])); wr += sum(not any(abs(z - p) <= .3 for z in P[k]) for p in got.get(k, []))
            part.append((hit / max(tot, 1), wr / max(n, 1)))
        res.append(part)
    ok = [r for r in res if r[0][1] <= .2]; return max(ok, key=lambda r: r[0][0])[1] if ok else (0., 0.)
def band(lo, hi):
    def fn(d): d["H_hollow"] = d["H_hollow"][:, lo:hi]; d["freqs"] = d["freqs"][lo:hi]
    return fn
src = f"{N}G502_west_far20_pole_aim.npz"; full = half_walk(aim["west"])
lo, hi = (half_walk(load(variant(src, n, band(*b)), lim=False)) for n, b in (("lo", (0, 201)), ("hi", (200, 401))))
out("P4.4.12", "with a limit of its own, neither half band reaches the full band", max(lo[0], hi[0]) < full[0], f"G502 west, limit set on one half of the walk, scored on the other: full {full[0]:.2f}/{full[1]:.2f}, low half {lo[0]:.2f}/{lo[1]:.2f}, high half {hi[0]:.2f}/{hi[1]:.2f} shown/wrong")

steps = []
for h in ("G501", "G502", "G505"):
    q = Q[h]; u, v, A = q["u"], q["v"], q["Az"]
    for w in q["W"]:
        for end, s in ((w["a"], -1), (w["b"], 1)):
            for z in q["W"]:
                if z["at"] - w["at"] < .8 or not (z["a"] < end - 1 and z["b"] > end + 1): continue
                j = (v >= z["at"] - .05) & (v <= z["at"] + .35); side = lambda a, b: [A[k, j].max() for k in np.flatnonzero((u > a) & (u < b))]
                out_, in_ = side(*sorted((end + .2 * s, end + s))), side(*sorted((end - .2 * s, end - s)))
                if out_ and in_ and j.any(): steps.append(np.median(out_) - np.median(in_))
out("P4.4.16", "step under 3 dB in the deeper line's level across a near wall end", np.median(steps) < 3, f"median step {np.median(steps):+.1f} dB over {len(steps)} ends, G501+G502+G505; over 3 dB at {np.mean(np.array(steps) > 3):.2f} of them")

st = []
for h in ("G501", "G502", "G505"):
    q = Q[h]; load(f10[h]); import villa as H; s = H.STAIRS; u, v, A = q["u"], q["v"], q["Az"]; pk = A == maximum_filter1d(A, 5, axis=1)
    def frac(lanes, shift):
        hit = [np.mean([(pk[k] & (A[k] > q["lim"] - 10) & (np.abs(v - .15 - (s["y0"] + i * s["run"] + shift)) <= .06)).any() for i in range(s["n"])]) for k in lanes]; return float(np.mean(hit)) if len(hit) else 0.
    over = np.flatnonzero((u > s["x"][0]) & (u < s["x"][1])); away = np.flatnonzero((u < s["x"][0] - 1) | (u > s["x"][1] + 1))
    st.append((h, frac(over, 0.), frac(over, .14), frac(away, 0.)))
out("P4.6.7 P4.8.19", "no rising or regular step pattern: riser depths hit no more often over the stair than beside it", not all(a > max(b, c) + .15 for h, a, b, c in st), "share of the 14 riser depths with a peak (over stair, half a step off, beside): " + ", ".join(f"{h} {a:.2f}/{b:.2f}/{c:.2f}" for h, a, b, c in st))

def drift(D):
    def fn(d):
        x = (d["tx"][:, 0] + d["rx"][:, 0]) / 2; e = D * (x - x.min()) / np.ptp(x)
        d["H_hollow"] = (d["H_hollow"] * np.exp(-4j * np.pi * np.outer(e, d["freqs"].astype(float)) / 299792458.)).astype(d["H_hollow"].dtype)
    return fn
dr = []
for mm in (5, 20, 50):
    q = load(variant(f10["G502"], f"d{mm}", drift(mm / 1000))); dr.append((mm, *sc(q, lines(q))[:2]))
out("P4.9.13", "slow drift along the walk loses a third of the shown walls", min(a for _, a, b in dr) < S["G502"][0] * 2 / 3, f"G502 street {S['G502'][0]:.2f}/{S['G502'][1]:.2f} shown/wrong; drift " + ", ".join(f"{m} mm {a:.2f}/{b:.2f}" for m, a, b in dr))

floor = lambda q: float(np.median(q["Az"][q["Az"] > -900])); k0 = -32. - floor(aim["front"])
nf = {h: sc(Q[h], lines(Q[h], floor(Q[h]) + k0 + Q[h]["lim"] + 32.)) for h in ("G501", "G502", "G505")}
out("P4.9.17", "with the limit tied to each scan's noise floor, wrong stays over 0.2", max(nf[h][1] for h in unseen) > .2, f"limit = map median + {k0:.1f} dB: " + ", ".join(f"{h} {a[0]:.2f}/{a[1]:.2f}" for h, a in nf.items()) + " shown/wrong")

pick = {}
print("wall type read per file:", {h: q["type"] for h, q in Q.items()}, {h: round(q["lim"], 1) for h, q in Q.items()})
for name, cap in (("sure", .10), ("likely", .25)):
    ok = []
    for lim in range(-40, -21, 2):
        r = [sc(aim[s], lines(aim[s], aim[s]["lim"] + lim + 32.)) for s in aim]
        if max(x[1] for x in r) <= cap: ok.append((sum(x[0] for x in r), lim))
    pick[name] = max(ok)[1] if ok else -22
sl = {n: {h: sc(Q[h], lines(Q[h], Q[h]["lim"] + l + 32.)) for h in unseen} for n, l in pick.items()}
out("P4.8.14", "'sure' lines set on G502 are over 0.15 wrong on another house", max(a[1] for a in sl["sure"].values()) > .15, "; ".join(f"{n} {pick[n]} dB: " + ", ".join(f"{h} {a[0]:.2f}/{a[1]:.2f}" for h, a in d.items()) for n, d in sl.items()))

def candidates(h):
    q = Q[h]; u, v, A, A0 = q["u"], q["v"], q["Az"], q["A0"]; pk = (A == maximum_filter1d(A, 17, axis=1)) & (A > -48); band_ = maximum_filter1d(pk.astype(np.uint8), 5, axis=1); X = []; pos = []
    for k, j in zip(*np.nonzero(pk)):
        p = v[j] - .15
        if V.unseen_depth(q, p) or p < 1.2: continue
        a = k
        while a > 0 and band_[a - 1, j]: a -= 1
        b = k
        while b < len(u) - 1 and band_[b + 1, j]: b += 1
        d = np.abs(v - v[j]); side = A[k, (d >= .3) & (d <= .6) & (A[k] > -900)]
        X.append([A[k, j], A0[k, j], p, A[k, j] - (side.max() if len(side) else -60), (b - a + 1) * .1, floor(q)]); pos.append((k, p))
    return np.array(X), pos
Cd = {h: candidates(h) for h in Q}; Y = {h: np.array([isright(Q[h], k, p) for k, p in Cd[h][1]]) for h in Q}
short = {h: np.array([3. if any(abs(w["at"] - p) <= .3 and w["b"] - w["a"] < 2.5 for w in walls(Q[h], k)) else 1. for k, p in Cd[h][1]]) for h in Q}
DRAWN = []
def learned(make, weights=False):
    res = {}; cal = []
    for held in Q:
        tr = [h for h in Q if h != held]; X = np.vstack([Cd[h][0] for h in tr]); y = np.concatenate([Y[h] for h in tr]); m = make().fit(X, y, sample_weight=np.concatenate([short[h] for h in tr]) if weights else None)
        pr = {h: m.predict_proba(Cd[h][0])[:, 1] for h in Q}; draw = lambda h, t: [x for x, z in zip(Cd[h][1], pr[h]) if z > t]; best = (0, .5)
        for t in np.arange(.3, .96, .05):
            r = [sc(Q[h], draw(h, t)) for h in tr]; wr = sum(a[3] for a in r) / max(sum(a[3] + a[4] for a in r), 1e-9)
            if wr <= .25: best = max(best, (sum(a[2] for a in r), t))
        DRAWN.append(draw(held, best[1])); res[held] = sc(Q[held], DRAWN[-1]); cal += list(Y[held][pr[held] >= .9])
    return res, cal
fmt = lambda r: ", ".join(f"{h} {a[0]:.2f}/{a[1]:.2f}" for h, a in r.items()) + " shown/wrong"
lg, cal = learned(lambda: LogisticRegression(C=1., max_iter=2000)); tr_, cal2 = learned(lambda: HistGradientBoostingClassifier(max_depth=3, max_iter=60, random_state=0)); sw, _ = learned(lambda: HistGradientBoostingClassifier(max_depth=3, max_iter=60, random_state=0), True)
bad = lambda r: max(a[1] for a in r.values()) > .30
out("P4.9.2", "new six-input logistic rule, house left out: wrong over 0.30", bad(lg), fmt(lg))
out("P4.9.3", "boosted trees on the same six inputs, house left out: wrong over 0.30", bad(tr_), fmt(tr_))
out("P4.8.13", "pieces called 90 percent sure are right under 8 in 10", not cal2 or np.mean(cal2) < .8, f"boosted trees, house left out: {np.mean(cal2) if cal2 else 0:.2f} of {len(cal2)} 90-percent peaks are on a wall")
def short_score(n):          # DRAWN holds, in order, logistic, trees, trees weighted: four houses each
    hit = tot = 0
    for h, Mx in zip(Q, DRAWN[n * 4: n * 4 + 4]):
        q = Q[h]; P_ = R.places(q)
        for k, m in enumerate(P_):
            for z in m:
                if any(abs(w["at"] - z) <= .2 and w["b"] - w["a"] < 2.5 for w in walls(q, k)): tot += 1; hit += any(j == k and abs(p - z) <= .2 for j, p in Mx)
    return hit / max(tot, 1), tot * .1
print(f"P4.9.11 short walls under 2.5 m: shown {short_score(1)[0]:.3f} plain, {short_score(2)[0]:.3f} weighted, of {short_score(1)[1]:.1f} m")
w0, w1 = sum(a[3] for a in tr_.values()), sum(a[3] for a in sw.values())
out("P4.9.11", "weighting short walls up adds wrong metres", w1 > w0, f"wrong metres {w0:.1f} to {w1:.1f}, shown places {sum(a[2] for a in tr_.values()):.0f} to {sum(a[2] for a in sw.values()):.0f} (boosted trees, house left out)")

rng = np.random.default_rng(1); sh = {}
for h in ("G501", "G502", "G505"):
    q = Q[h]; vals = []
    for _ in range(30):
        ks = rng.integers(0, len(q["u"]), len(M[h])); ps = rng.permutation([p for _, p in M[h]]) + rng.uniform(-.5, .5, len(M[h])); vals.append(sc(q, list(zip(ks, ps)))[0])
    sh[h] = float(np.mean(vals))
out("P4.10.4", "shuffled place and depth reach half the shown share", max(sh[h] / S[h][0] for h in sh) >= .5, "shuffled 30 times: " + ", ".join(f"{h} {sh[h]:.2f} against {S[h][0]:.2f}" for h in sh))

P = {}
for h in ("G501", "G502", "G503", "G504", "G505"):
    with quiet(): W = R.S.walls_of(h, "front") + R.S.walls_of(h, "front", True)
    P[h] = R.places(dict(u=Q["G501"]["u"], W=W))
av = {}
for h in ("G501", "G502", "G505"):
    Mx = []
    for k in range(len(Q[h]["u"])):
        zs = sorted(z for o in P if o != h for z in P[o][k]); taken = []
        for z in zs:
            if sum(any(abs(z - y) <= .2 for y in P[o][k]) for o in P if o != h) >= 2 and all(abs(z - t) > .4 for t in taken): taken.append(z)
        Mx += [(k, z) for z in taken]
    av[h] = sc(Q[h], seen(Q[h], Mx))[:2]
out("P4.10.5", "a plan drawn without radar reaches the radar's shown share with 0.2 wrong or less", any(av[h][0] >= S[h][0] and av[h][1] <= .2 for h in av), "average of the other four houses' plans: " + ", ".join(f"{h} {a:.2f}/{b:.2f} (radar {S[h][0]:.2f}/{S[h][1]:.2f})" for h, (a, b) in av.items()))

dp = {}
for h in ("G501", "G502", "G505"):
    q = Q[h]; got = {}
    for k, p in M[h]: got.setdefault(k, []).append(p)
    for k, m in enumerate(R.places(q)):
        for z in m:
            if V.unseen_depth(q, z): continue
            b = 0 if z < 4 else 1 if z < 8 else 2; a = dp.setdefault(b, [0, 0]); a[1] += 1; a[0] += any(abs(z - p) <= .2 for p in got.get(k, []))
out("P4.10.13", "walls 8 m and deeper behind the face are shown under 0.3 on other houses", dp[2][0] / dp[2][1] < .3, "G501+G502+G505 street, by depth: " + ", ".join(f"{n} {dp[b][0] / dp[b][1]:.2f}" for b, n in enumerate(("under 4 m", "4 to 8 m", "8 m and more"))))
tot = {h: (sum(not isright(Q[h], k, p) for k, p in M[h]) * .1, len(M[h]) * .1) for h in unseen}
out("P4.10.7", "wrong lines remain outside the blanked strips on other houses", any(a > 0 for a, b in tot.values()), ", ".join(f"{h} {a:.1f} of {b:.1f} m on no wall" for h, (a, b) in tot.items()))

with quiet(): walls_ = [w for s in aim for w in aim[s]["W"] if w["z"][0] < 1]
half = []
for s, q in aim.items():
    for w in q["W"]:
        if w["z"][0] > 1: continue
        ks = [k for k, x in enumerate(q["u"]) if w["a"] < x < w["b"] and not any(a <= x <= b for a, b in w["doors"])]
        if ks: half.append(np.mean([any(j == k and abs(p - w["at"]) <= .2 for j, p in MA[s]) for k in ks]) >= .5)
out("P4.8.2", "fewer than half of the rooms close", np.mean(half) < .5, f"G502 aimed west+front: only {sum(half)} of {len(half)} ground walls are drawn over half their length, and a room needs all its sides")
