"""Doorways, open and shut, in the found walls. A doorway breaks the wall echo at both of its edges, at every antenna height below 2.1 m, while the wall above it goes on. Simulated.
Every place and width (0.8 to 1.7 m) on every found wall gets clues, both sides added; a logistic score, checked on left-out practice villas, says doorway or not; the share of low rows that go dark says open or shut.
Usage: python doors4_find.py fit <store> [out.json]      python doors4_find.py find <store> <model.json> <villa>   -> [axis, at, from, to, kind, score]"""
import sys, pickle, glob, json, os
import numpy as np, warnings
from doors4_why import prof
from things_fit import fit
warnings.filterwarnings("ignore"); LOW = (.35, .5, .65, 1.5, 1.65); HIGH = (2.3, 2.55, 2.67, 2.8); WID = tuple(range(8, 18)); CL = 15.0
NAMES = ("weaker edge dip", "mean edge dip", "leaf under wall", "low rows dark inside", "low rows dark outside", "top under wall", "edges beyond leaf", "rows with both dips", "weaker side's edge dip", "two sides", "from wall end", "crossing wall near", "face in front", "width off 1.25 m", "top edge dip", "leaf squared", "edges behind a found thing")


def lines(C):
    """Found walls: [axis, at, [runs], sides]; one line per depth, longest first."""
    for ax in "xy":
        ats = []
        for r in sorted(C["R"][ax], key=lambda r: r[1] - r[2]):
            if all(abs(r[0] - a) > .3 for a in ats): ats.append(r[0]); yield ax, float(r[0]), [q[1:3] for q in C["R"][ax] if abs(q[0] - r[0]) <= .3]


def common(H, w=15):
    """Dips that the rows above every door top share (columns in the outer wall, a pipe, an air conditioner in the way): dB under the local median, never above 0."""
    m = np.where(H > 0, H, np.nan); m = np.nanmedian(m, 0); r = np.array([np.nanmedian(m[max(0, i - w):i + w + 1]) for i in range(len(m))]); return np.clip(np.nan_to_num(m - r, nan=0.), -CL, 0)


def things(C, T):
    """Hard things found by things4.py as boxes, for the shadows they throw on the walls behind them."""
    import things4 as T4
    return [b for b, g in T4.join(C, T4.faces(C, T)) if max(f["x"][18] for f in g) > 8]


def cands(C, T=None):
    out = []; B = things(C, T) if T is not None else []
    for ax, at, runs in lines(C):
        end, far = (C["W"], C["DEPTH"]) if ax == "x" else (C["DEPTH"], C["W"]); n = int(np.ceil(end / .1)); cover = np.zeros(n, bool); x = (np.arange(n) + .5) * .1
        for a, b in runs: cover[(x > a - .1) & (x < b + .1)] = True
        for i in range(n):                                                             # holes up to 1.8 m wide in a found wall stay candidates
            if not cover[i] and cover[max(0, i - 18):i].any() and cover[i:i + 18].any(): cover[i] = cover[i] or True
        other = [q[0] for q in C["R"]["y" if ax == "x" else "x"] if q[1] - .4 < at < q[2] + .4]; S = {}
        for s in (("back",) if ax == "x" else ("west", "east")):
            if s not in C["M0"]: continue
            o0 = at if s == "west" else far - at; o = o0 + max((-.1, -.05, 0, .05, .1), key=lambda e: prof(np.concatenate([C["M0"][s][z] for z in LOW + HIGH]), o0 + e, n).sum() - abs(e)); f = lambda zs: np.array([prof(C["M0"][s][z], o, n) for z in zs]); L, H = f(LOW), f(HIGH)
            if (np.median(L, 0) > 0).mean() < .08: continue
            S[s] = (np.where(L > 0, L - common(H), 0), H, o)
        fr = {s: [(q["box"][0:2] if s == "back" else q["box"][2:4]) for q in C["F"] if q["side"] == s and .3 < S[s][2] - q["x"][2] < 1.6 and q["ev"] > 25] for s in S}
        def shade(s, o, u):
            u0, u1 = u - .25, u + .25; k = 0
            for b in B: a0, a1, near = (b[0], b[1], C["DEPTH"] - b[3]) if s == "back" else (b[2], b[3], b[0] if s == "west" else C["W"] - b[1]); k |= near < o - .3 and min(a1, u1) - max(a0, u0) > 0
            return k
        for w in WID:
            for i in range(4, n - w - 4):
                if cover[i - 3:i + w + 3].mean() < .85: continue
                j = i + w; V = []
                for s, (L, H, o) in S.items():
                    def part(P):
                        q = np.c_[P[:, max(0, i - 9):i - 2], P[:, j + 2:j + 9]]; r = np.array([np.median(z[z > 0]) if (z > 0).sum() >= 4 else np.nan for z in q]); ok = np.isfinite(r)
                        return ok, np.where(P[ok] > 0, P[ok] - r[ok, None], -CL).clip(-CL, 6), P[ok] > 0
                    ok, Q, on = part(L)
                    if ok.sum() < 3: continue
                    kt, T, _ = part(H); e0, e1 = Q[:, i - 1:i + 2].min(1), Q[:, j - 1:j + 2].min(1); mid = np.median(Q[:, i + 2:j - 2], 1); t0 = -(T[:, i - 1:i + 2].min(1).mean() + T[:, j - 1:j + 2].min(1).mean()) / 2 if kt.any() else 0
                    V.append([-np.maximum(e0, e1).mean(), -(e0 + e1).mean() / 2, -mid.mean(), 1 - on[:, i + 1:j - 1].mean(), 1 - np.c_[on[:, max(0, i - 9):i - 2], on[:, j + 2:j + 9]].mean(), -np.median(T[:, i + 1:j - 1], 1).mean() if kt.any() else 0, min(-e0.mean(), -e1.mean()) + mid.mean(), float(((e0 < -2.5) & (e1 < -2.5)).mean()), float(any(min(b, j * .1) - max(a, i * .1) > .4 for a, b in fr[s])), t0, float(shade(s, o, i * .1) + shade(s, o, j * .1))])
                if not V: continue
                V = np.array(V); b = V[np.argmax(V[:, 0])]; m = V.mean(0); a0, b0 = i * .1, j * .1
                cr = [0.] + sorted(q for q in other if .6 < q < end - .6) + [end]; mid = i * .1 + w * .05
                out.append(dict(piece={k for k in range(len(cr) - 1) if cr[k] <= mid < cr[k + 1]}, gap=[ax, round(at, 2), round(a0, 2), round(b0, 2)], dark=float(m[3] if len(V) > 1 else b[3]), dark_max=float(V[:, 3].min()), x=[float(q) for q in (m[0], m[1], m[2], m[3], m[4], m[5], m[6], m[7], V[:, 0].min(), len(V) - 1, min(2, min(a0, end - b0)), any(min(abs(q - a0), abs(q - b0)) < .25 or a0 < q < b0 for q in other), m[8], abs(w / 10 - 1.25), m[9], (m[2] / 10) ** 2, m[10])]))
    return out


def label(C, cs, tol=.2):
    """Right: same wall within 0.35 m and both edges within tol of a true doorway's (loose hit for scoring: middle within 0.5 m)."""
    T = C["truth"]["doors"]
    for c in cs:
        ax, at, a, b = c["gap"]; near = [i for i, t in enumerate(T) if t["axis"] == ax and abs(t["at"] - at) < .35]; c["y"] = int(any(max(abs(T[i]["a"] - a), abs(T[i]["b"] - b)) <= tol for i in near)); c["hit"] = next((i for i in near if abs((T[i]["a"] + T[i]["b"] - a - b) / 2) < .5), -1); c["part"] = any(min(b, T[i]["b"]) - max(a, T[i]["a"]) > .1 for i in near)
    return cs


KIND = (2, 3, 6)          # leaf under wall, low rows dark inside, edges beyond leaf


def kind_fit(cs, T):
    """Open or shut, from candidates that sit on a true doorway; T: {villa: doors}."""
    k = [c for c in cs if c["y"]]; X = np.array([[c["x"][i] for i in KIND] for c in k]); y = np.array([0. if T[c["v"]][c["hit"]]["shut"] else 1. for c in k]); mu, sd = X.mean(0), X.std(0) + 1e-9; return dict(mu=mu.tolist(), sd=sd.tolist(), w=fit(np.c_[np.ones(len(X)), (X - mu) / sd], y, lam=3.0).tolist())


def is_open(K, c): return float(score(np.array([[c["x"][i] for i in KIND]]), K)[0])


ONE = int(os.environ.get("ONE4", 1)); SEC = float(os.environ.get("SEC4", 0.5))


def pick(cs, p, th):
    """Strongest first, no two closer than 0.4 m, and with ONE a second doorway in one piece of wall between two crossing walls needs a score over SEC (one room side has one door in most homes)."""
    keep = []
    for i in np.argsort(-p):
        if p[i] < th: break
        g = cs[i]["gap"]
        if all(k["gap"][:2] != g[:2] or k["gap"][2] >= g[3] + .4 or g[2] >= k["gap"][3] + .4 for k in keep) and not (ONE and p[i] < SEC and any(k["gap"][:2] == g[:2] and k["piece"] & cs[i]["piece"] for k in keep)): keep.append(dict(cs[i], p=float(p[i])))
    return keep


def score(X, K): return 1 / (1 + np.exp(-(np.c_[np.ones(len(X)), (X - K["mu"]) / K["sd"]] @ np.array(K["w"]))))


def luck(k, T, end):
    """The same mark with its wall turned end for end, and moved 2 and 4 m along it."""
    ax, at, a, b = k["gap"]; m = (a + b) / 2; W = [t for t in T if t["axis"] == ax and abs(t["at"] - at) < .35]; return np.mean([any(abs((t["a"] + t["b"]) / 2 - q) < .5 for t in W) for q in (end - m, (m + 2) % end, (m + 4) % end)])


def table(res, ths):
    """res: {villa: (cands, p, truth doors)}"""
    for th in ths:
        n = r = 0; lk = []; f = {0: set(), 1: set()}; tot = {0: 0, 1: 0}; kind = []; er = []
        for v, (cs, p, T) in res.items():
            for t in T: tot[int(t["shut"])] += 1
            for k in pick(cs, p, th):
                n += 1; lk.append(luck(k, T, 15. if k['gap'][0] == 'x' else 11.4))
                if k["hit"] >= 0: t = T[k["hit"]]; r += 1; f[int(t["shut"])].add((v, k["hit"])); kind.append((k["po"] < .5) == t["shut"]); er.append(abs((k["gap"][3] - k["gap"][2]) - (t["b"] - t["a"])))
        print(f"score over {th:.2f}: {n:3d} marks, {r / max(n, 1):.2f} right (luck {np.mean(lk) if lk else 0:.2f}); open {len(f[0])} of {tot[0]}, shut {len(f[1])} of {tot[1]}; open or shut told right {np.mean(kind) if kind else 0:.2f}; width error {np.median(er) if er else 0:.2f} m")


DARK = 0.5
if __name__ == "__main__":
    if sys.argv[1] == "find":
        C = pickle.load(open(f"{sys.argv[2]}/{sys.argv[4]}.pkl", "rb")); K = json.load(open(sys.argv[3])); cs = cands(C); print(json.dumps([k["gap"] + ["open" if is_open(K["kind"], k) >= .5 else "shut", round(k["p"], 2)] for k in pick(cs, score(np.array([c["x"] for c in cs]), K), K["th"])])); sys.exit()
    ALL = {}; import things4 as T4; TT = T4.table(T4.load(sys.argv[2]).values())
    for p in sorted(glob.glob(sys.argv[2] + "/G*.pkl")):
        C = pickle.load(open(p, "rb")); q = f"{sys.argv[2]}/cand_{C['villa']}.json"
        if 1.65 not in C["M0"]["west"] or not len(C["M0"]["west"][1.65]): continue                           # no door-height scan
        ALL[C["villa"]] = (label(C, cands(C, TT)), C["truth"]["doors"])
    vs = list(ALL); train = {v: [c for c in ALL[v][0] if c["y"] or not c["part"]] for v in vs}; print({v: (len(ALL[v][0]), sum(c["y"] for c in ALL[v][0])) for v in vs})
    def learn(us):
        X = np.array([c["x"] for v in us for c in train[v]]); y = np.array([c["y"] for v in us for c in train[v]]); mu, sd = X.mean(0), X.std(0) + 1e-9; w = fit(np.c_[np.ones(len(X)), (X - mu) / sd], y, lam=5.0); return dict(mu=mu.tolist(), sd=sd.tolist(), w=w.tolist())
    [c.__setitem__('v', v) for v in vs for c in ALL[v][0]]; TD = {v: ALL[v][1] for v in vs}
    for v in vs:
        Q = kind_fit([c for u in vs if u != v for c in ALL[u][0]], TD); [c.__setitem__('po', is_open(Q, c)) for c in ALL[v][0]]
    res = {v: (ALL[v][0], score(np.array([c["x"] for c in ALL[v][0]]), learn([u for u in vs if u != v])), ALL[v][1]) for v in vs}; print("left-out practice villas"); table(res, (.05, .1, .15, .2, .3, .4, .5, .6)); K = learn(vs); print({n: round(w, 2) for n, w in zip(NAMES, K["w"][1:])})
    if len(sys.argv) > 3: K.update(kind=kind_fit([c for v in vs for c in ALL[v][0]], TD), names=NAMES, th=float(os.environ.get("TH4", .3))); json.dump(K, open(sys.argv[3], "w"))
