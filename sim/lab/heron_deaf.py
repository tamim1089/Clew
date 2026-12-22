"""Heron: where could the radar have heard a person? Simulated inputs, calculated map.
Two curves: A on G501 echo records (today's body and movement, three postures; used for the map), B on G501 `sum` runs (older upright bodies; tested on G502).
Echo model (one line per place: spreading R^-4, antenna pattern both ways, a fixed loss per inner wall and per door leaf crossed) is fitted on G501 `own` echo records
(pair fields deleted, never read). The chance of being heard is a logistic curve on the predicted summed echo.
G502 `sum` runs are not used in any fit: they are the test. No G502 echo record is read.
Usage (from the repo root): slot.sh .venv/bin/python sim/lab/heron_deaf.py"""
import os, sys, io, json, importlib, contextlib, numpy as np
sys.path[:0] = ["sim", "sim/lab"]; os.environ["HARD"] = "1"
with contextlib.redirect_stdout(io.StringIO()): import people_owl_ghost as G          # that file prints its own report on import
def element_db(dx, dy, dz, nrm):
    """same antenna pattern as sim/lab/people_owl_budget.py (TR 38.901, max 8 dB)"""
    bx, by = nrm; fwd = dx * bx + dy * by; side = dx * by - dy * bx; phi = np.degrees(np.arctan2(side, fwd)); th = np.degrees(np.arccos(dz / np.sqrt(dx * dx + dy * dy + dz * dz)))
    return 8 - min(min(12 * (phi / 65) ** 2, 30) + min(12 * ((th - 90) / 65) ** 2, 30), 30)
R = "results/oneside/around/people/v4/s3"; F1 = 3.5; OUT = "docs/debate/agents/heron"; POST = ("standing", "sitting", "lying"); SIDES = ("front", "back", "west", "east")
VIL = {}
for v in ("G501", "G502"):
    os.environ["VILLA"] = v; import villa as V; importlib.reload(V)
    D = float(V.OUT["depth"]); inner = [dict(w) for w in V.WALLS if w.get("grp") == "in"]; pl = {}
    for fl in (0, 1):
        z = np.load(f"{R}/cover_{v}_{fl}.npz"); d = json.loads(str(z["switches"]))["dist"]; out = []
        for side, q in z["stops"]:
            s = SIDES[int(side)]
            out.append({"front": ((q, -d[s]), (0, 1)), "back": ((q, D + d[s]), (0, -1)), "west": ((-d[s], q), (1, 0)), "east": ((15 + d[s], q), (-1, 0))}[s])
        pl[fl] = out
    VIL[v] = dict(D=D, W=inner, places=pl)

def radar_walls(v, fl):
    """walls the radar itself has drawn. Only G501 ground floor has a saved drawing (echo5/plans/v2); elsewhere the radar has drawn none."""
    f = f"results/oneside/around/echo5/plans/v2_{v}.npz"
    if fl or not os.path.exists(f): return []
    z = np.load(f); out = []
    for k, ax in (("x", "x"), ("y", "y")):          # rows are [place along the wall, wall position]; 'x' walls run along x
        P = z[k]; t = np.round(P[:, 1] / .3) * .3
        for at in np.unique(t):
            u = np.unique(np.round(P[t == at, 0], 2))
            for run in np.split(u, np.flatnonzero(np.diff(u) > .3) + 1):
                if len(run) and run[-1] - run[0] >= .8:
                    out.append(dict(axis=ax, at=float(np.median(P[t == at, 1])), a=float(run[0]), b=float(run[-1]), doors=[], z=[0, 3.5]))
    return out

def true_walls(v, fl): return [w for w in VIL[v]["W"] if w["z"][0] <= fl * F1 + 1.2 <= w["z"][1]]

def crossed(walls, p, a):
    n = nd = 0
    for w in walls:
        i = 0 if w["axis"] == "y" else 1; j = 1 - i; da, db = p[i] - w["at"], a[i] - w["at"]
        if da * db >= 0: continue
        x = p[j] + (a[j] - p[j]) * da / (da - db)
        if not (w["a"] <= x <= w["b"]): continue
        if any(d0 <= x <= d1 for d0, d1 in w["doors"]): nd += 1
        else: n += 1
    return n, nd

def geom(v, fl, pos, post, walls):
    """per place: [geometry dB, solid walls crossed, door leaves crossed]"""
    dz = (0.2 if post == "lying" else 1.2) - 1.3; out = []
    for a, nrm in VIL[v]["places"][fl]:
        dx, dy = pos[0] - a[0], pos[1] - a[1]
        out.append([-40 * np.log10(np.sqrt(dx * dx + dy * dy + dz * dz)) + 2 * element_db(dx, dy, dz, nrm), *crossed(walls, pos, a)])
    return np.array(out)

# 1 echo model, fitted on G501 echo records
X, y, seen, GEO = [], [], [], []
for r in G.recs("echo/own_G501_*.jsonl"):
    for k, post in enumerate(r["post"]):
        g = geom("G501", r["floor"], r["people"][k], post, true_walls("G501", r["floor"])); own = np.array(r["own"][k])
        for gg, o, a in zip(g, own, VIL["G501"]["places"][r["floor"]]):
            X.append([post == "standing", post == "sitting", post == "lying", -gg[1], -gg[2]]); y.append(10 * np.log10(o) - gg[0] if o > 0 else 10 * np.log10(.05) - gg[0]); seen.append(o > 0); GEO.append((gg[0], gg[1], np.hypot(*(np.array(r["people"][k]) - a[0])), o > 0))
X, y, seen = np.array(X, float), np.array(y), np.array(seen)
# censored fit: the stored echo is rounded to 0.1, so 0 means "under 0.05" and only bounds the value from above
from scipy.optimize import minimize
from scipy.stats import norm
def censored(X, y, seen):
    def nll(p):
        sd = np.exp(p[-1]); z = (y - X @ p[:-1]) / sd
        return -(norm.logpdf(z[seen]).sum() - seen.sum() * p[-1] + norm.logcdf(z[~seen]).sum())
    p0 = np.r_[np.linalg.lstsq(X, y, rcond=None)[0], np.log(15.)]
    r = minimize(nll, p0, method="BFGS"); return r.x[:-1], float(np.exp(r.x[-1]))
coef, SD = censored(X, y, seen)
def echo(v, fl, pos, post, walls):
    g = geom(v, fl, pos, post, walls)
    return float((10 ** ((coef[POST.index(post)] + g[:, 0] - coef[3] * g[:, 1] - coef[4] * g[:, 2]) / 10)).sum())

# 2 chance of being heard: two curves, because only the G501 echo records carry a posture
def bodies(v, pat):
    out = []
    for r in G.recs(pat.format(v=v)):
        M = G.marks(r); used, pu = set(), set()
        for q, a, b in sorted((np.hypot(p[0] - m[0], p[1] - m[1]), a, b) for a, p in enumerate(r["people"]) for b, m in enumerate(M)):
            if q <= 1 and a not in pu and b not in used: pu.add(a); used.add(b)
        post = r.get("post") or ["standing"] * 3          # the `sum` runs have upright bodies only and name no posture
        out += [dict(fl=r["floor"], draw=r["draw"], post=post[k], pos=r["people"][k], found=k in pu, own=float(np.sum(r["own"][k]))) for k in range(len(r["people"]))]
    return out
ECHO, SUM = "echo/own_{v}_*.jsonl", "sum/people_120_{v}_*.jsonl"
def lx(v, b, walls): return np.log10(echo(v, b["fl"], b["pos"], b["post"], walls) + 1e-3)
def fit(B):
    x = np.array([lx("G501", b, true_walls("G501", b["fl"])) for b in B]); h = np.array([b["found"] for b in B], float)
    w = np.zeros(2); A = np.c_[np.ones_like(x), x]
    for _ in range(60):
        p = 1 / (1 + np.exp(-A @ w)); w += np.linalg.solve((A * (p * (1 - p))[:, None]).T @ A + 1e-3 * np.eye(2), A.T @ (h - p) - 1e-3 * w)
    return w
W_NOW, W_OLD = fit(bodies("G501", ECHO)), fit(bodies("G501", SUM))
def chance(v, fl, pos, post, walls, w=None):
    w = W_NOW if w is None else w
    return 1 / (1 + np.exp(-(w[0] + w[1] * np.log10(echo(v, fl, pos, post, walls) + 1e-3))))

WALLS = {"true plan": true_walls, "radar's own walls": radar_walls, "no inner walls": lambda v, fl: []}
print(f"echo model (dB): standing {coef[0]:.1f} sitting {coef[1]:.1f} lying {coef[2]:.1f}; loss per solid wall {coef[3]:.1f}, per door leaf {coef[4]:.1f}; spread of one place around the model (censored fit) {SD:.1f} dB")
print("radar-drawn wall segments, G501 ground:", len(radar_walls("G501", 0)), "| true inner walls there:", len(true_walls("G501", 0)))
BINS = [(0, .1), (.1, .5), (.5, .9), (.9, 1.01)]
def table(label, v, B, w):
    for name, wf in WALLS.items():
        P = np.array([chance(v, b["fl"], b["pos"], b["post"], wf(v, b["fl"]), w) for b in B]); f = np.array([b["found"] for b in B]); line = []
        for lo, hi in BINS:
            s = (P >= lo) & (P < hi); spots = len({(b["fl"], tuple(b["pos"])) for b, k in zip(B, s) if k})
            line.append(f"{lo:.1f}-{min(hi,1):.1f}: {int(f[s].sum())}/{int(s.sum())} ({spots} spots)" if s.sum() else f"{lo:.1f}-{min(hi,1):.1f}: none")
        by = {q: f"{sum(b['found'] for b, p in zip(B, P) if b['post']==q and p>=.9)}/{sum(b['post']==q and p>=.9 for b, p in zip(B, P))}" for q in POST}
        print(f"{label} | {name:17s} | heard per predicted bin: " + " ; ".join(line) + f" | 0.9+ by posture {by} | mean predicted {P.mean():.2f}, counted {f.mean():.2f}")
table("A G501 echo, postures (fitted on)", "G501", bodies("G501", ECHO), W_NOW)
table("B G501 sum, upright (fitted on)  ", "G501", bodies("G501", SUM), W_OLD)
table("C G502 sum, upright (TEST)       ", "G502", bodies("G502", SUM), W_OLD)
table("D G502 sum with curve A (map's)  ", "G502", bodies("G502", SUM), W_NOW)
for v in VIL:          # the echo model itself against saved echoes, nothing fitted on G502
    for name, wf in WALLS.items():
        d = np.array([10 * np.log10((echo(v, b["fl"], b["pos"], "standing", wf(v, b["fl"])) + 1e-3) / (b["own"] + 1e-3)) for b in bodies(v, SUM)])
        print(f"echo model against `sum` echoes {v} | {name:17s} | predicted minus saved, dB: median {np.median(d):+.1f}, middle 80 % {np.quantile(d,.1):+.1f} to {np.quantile(d,.9):+.1f}")

# share of places that hear anything, and the curve the other way round (fit G502, test G501)
g_, nw, dist, sn = np.array(GEO, float).T
for lo, hi in ((2, 5), (5, 8), (8, 12), (12, 18)):
    m = (dist >= lo) & (dist < hi)
    print(f"share of places hearing anything, {lo} to {hi} m, by solid walls 0..3:", [round(float(sn[m & (nw == k)].mean()), 2) if (m & (nw == k)).sum() > 20 else None for k in range(4)])
# same censored fit with the distance slope left free, to see how much of the wall loss depends on it
Xf = np.c_[X, 10 * np.log10(dist)]; cf, sdf = censored(Xf, y, seen)
print(f"free distance slope: extra {cf[5]:+.1f} x 10log10(r); loss per solid wall {cf[3]:.1f} dB, per door leaf {cf[4]:.1f} dB")
def fit_sum(v):
    B = bodies(v, SUM); x = np.array([lx(v, b, true_walls(v, b["fl"])) for b in B]); h = np.array([b["found"] for b in B], float); w = np.zeros(2); A = np.c_[np.ones_like(x), x]
    for _ in range(60):
        p = 1 / (1 + np.exp(-A @ w)); w += np.linalg.solve((A * (p * (1 - p))[:, None]).T @ A + 1e-3 * np.eye(2), A.T @ (h - p) - 1e-3 * w)
    return w
table("E G501 sum, curve fitted on G502 sum (reverse)", "G501", bodies("G501", SUM), fit_sum("G502"))
for v in VIL:
    for fl in (0, 1):
        q = np.array([chance(v, fl, (cx, cy), "standing", radar_walls(v, fl)) for cx in np.arange(.25, 15, .5) for cy in np.arange(.25, VIL[v]["D"], .5)])
        print(f"standing, {v} floor {fl}: highest chance on any spot {q.max():.2f}, share of floor at 0.5 or more {(q >= .5).mean():.2f}")

# 3 map and picture
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle, Patch
from matplotlib.lines import Line2D
plt.rcParams.update({"font.family": "serif", "font.serif": ["Times New Roman", "Liberation Serif", "DejaVu Serif"], "hatch.linewidth": .7})
for v in VIL:
    D = VIL[v]["D"]; xs, ys = np.arange(.25, 15, .5), np.arange(.25, D, .5)
    fig, ax = plt.subplots(2, 2, figsize=(13, 12.4), facecolor="white", layout="constrained")
    recs = {}
    for r in G.recs((ECHO if v == "G501" else SUM).format(v=v)): recs.setdefault(r["floor"], r)
    for fl in (0, 1):
        r = recs[fl]; M = G.marks(r)
        for c, name in enumerate(("true plan", "radar's own walls")):
            a = ax[fl][c]; walls = WALLS[name](v, fl); share = {q: 0 for q in POST}
            for cx in xs:
                for cy in ys:
                    pr = {q: chance(v, fl, (cx, cy), q, walls) for q in POST}
                    for q in POST: share[q] += pr[q] >= .9
                    heard = any(np.hypot(cx - m[0], cy - m[1]) <= 1 for m in M); box = (cx - .25, cy - .25)
                    if heard: a.add_patch(Rectangle(box, .5, .5, fc="#c8102e", ec="#c8102e", lw=0))
                    elif pr["standing"] >= .9: a.add_patch(Rectangle(box, .5, .5, fc="white", ec="#1d4ed8", hatch="....", lw=0))
                    else: a.add_patch(Rectangle(box, .5, .5, fc="#d9d9d9", ec="black", hatch="xx", lw=0))
            n = len(xs) * len(ys)
            for q in POST: print(f"  old upright-body curve B, {v} floor {fl} {name}: {np.mean([chance(v, fl, (cx, cy), q, walls, W_OLD) >= .9 for cx in xs for cy in ys]):.2f}") if q == "standing" else None
            for q in POST: print(f"  map {v} floor {fl} {name}: share of floor with chance 0.9 or more, {q}: {share[q]/n:.2f}")
            for wl in walls:
                p = ([wl["a"], wl["b"]], [wl["at"], wl["at"]]) if wl["axis"] == "x" else ([wl["at"], wl["at"]], [wl["a"], wl["b"]])
                a.plot(*p, color="black", lw=4, solid_capstyle="butt")
                for d0, d1 in wl["doors"]:
                    p = ([d0, d1], [wl["at"]] * 2) if wl["axis"] == "x" else ([wl["at"]] * 2, [d0, d1])
                    a.plot(*p, color="white", lw=4.5, solid_capstyle="butt")
            a.add_patch(Rectangle((0, 0), 15, D, fc="none", ec="black", lw=4))
            for k, pos in enumerate(r["people"]):
                found = any(np.hypot(pos[0] - m[0], pos[1] - m[1]) <= 1 for m in M)
                a.text(pos[0], pos[1], (r["post"][k] if "post" in r else "person") + (", heard" if found else ", missed"), ha="center", va="center", fontsize=10.5, color="black", bbox=dict(fc="white", ec="black", boxstyle="round,pad=0.2"), zorder=5)
            a.set_xlim(-.2, 15.2); a.set_ylim(-.2, D + .2); a.set_aspect("equal"); a.tick_params(labelsize=9)
            sub = "walls: true plan (not available on a job)" if c == 0 else (f"walls: the radar's own ({len(walls)} pieces)" if walls else "walls: radar has drawn none, outline only")
            a.set_title(f"{'Ground' if fl == 0 else 'Upper'} floor. {sub}", fontsize=13)
    leg = [Patch(fc="#c8102e", label="heard someone (within 1 m of a mark)"), Patch(fc="white", ec="#1d4ed8", hatch="....", label="would have heard a standing person, heard none (no spot reaches it)"), Patch(fc="#d9d9d9", ec="black", hatch="xx", label="can't tell"), Line2D([], [], marker="s", ls="", mfc="white", mec="black", label="where people really were (check only)")]
    fig.legend(handles=leg, loc="outside lower center", ncol=2, fontsize=13, frameon=False)
    fig.suptitle(f"Villa {v}, one 120 s listen from 32 places per floor (simulated; chance 0.9 or more counts as 'would have heard')", fontsize=14)
    fig.savefig(f"{OUT}/deaf_map_{v}.png", dpi=100)

# how far the radar's own walls move the chance, on the one floor where it drew any
q = {n: np.array([chance("G501", 0, (cx, cy), "standing", WALLS[n]("G501", 0)) for cx in np.arange(.25, 15, .5) for cy in np.arange(.25, VIL["G501"]["D"], .5)]) for n in ("true plan", "radar's own walls")}
d = q["radar's own walls"] - q["true plan"]
print(f"G501 ground, standing, own walls minus true: median size {np.median(abs(d)):.2f}, spots off by more than 0.2: {(abs(d) > .2).mean():.2f}, spots at 0.5+ with own walls but under 0.2 with true: {((q['radar' + chr(39) + 's own walls'] >= .5) & (q['true plan'] < .2)).mean():.3f}")
