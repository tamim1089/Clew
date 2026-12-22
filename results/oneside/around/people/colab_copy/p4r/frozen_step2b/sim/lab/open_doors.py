"""Open doorways in the found walls. Simulated. An open doorway shows no wall echo at 0.35 to 1.65 m while the wall above it (antennas at 2.55 to 2.80 m) goes on; the wall beside it echoes at all heights.
A shut wooden door echoes within a few dB of the wall beside it, so it is NOT looked for: a wall without a mark can still have a shut door.
Each low row votes at every 0.1 m step: gone (no mark, or DROP dB under the wall beside it). A doorway is a stretch 0.6 to 1.7 m wide where at least ROWS of the low rows are gone, with wall
seen low on both sides the wall above seen over at least TOPS of it, and nothing hard close in front (that would be a wardrobe's shadow).
Usage: VILLA=G41 HARD=1 python open_doors.py <street> <strict> <soft>    one JSON line per setting (ROWSS, DROPS, TOPSS)"""
import os, sys, json
import numpy as np, lines as L, tidy as Y, doors_fit as DF
P, A = L.P, L.A; LOW = (0.35, 0.50, 0.65, 1.50, 1.65); TOP = (2.55, 2.67, 2.80); ROWS, DROP, TOPS, SIDE = (float(os.environ.get(k, d)) for k, d in (("ROWS", 0.8), ("DROP", 6), ("TOPS", 0.4), ("SIDE", 0.5)))


def load(soft, strict_plan):
    v = os.environ["VILLA"]; out = {}
    for s in ("west", "east", "back"):
        f = {k: f"{soft}/spray_{v}_h_{s}{k}_cf0.3_rep.bin" for k in ("foot", "low", "")}
        if not all(os.path.exists(q) for q in f.values()): continue
        d = np.concatenate([L.undo(np.fromfile(q, np.float32).reshape(-1, 5), s, strict_plan) for q in f.values()]); out[s] = {z: d[np.abs(d[:, 2] - z) < .03] for z in LOW + TOP}
    return out


def shadow(m, o, i, j, n):
    """Something hard 0.3 to 1.2 m in front of the gap and NOT along the rest of the wall (marks at one depth along the whole house are bounces): then the gap is its shadow."""
    votes = 0
    for z in LOW:
        d = m[z]; G = np.zeros((n, 9), bool); k = (d[:, 1] > max(o - 1.2, .4)) & (d[:, 1] < o - .3); G[(d[k, 0] / .1).astype(int).clip(0, n - 1), ((o - .3 - d[k, 1]) / .1).astype(int).clip(0, 8)] = True
        inside = G[i + 1:max(j - 1, i + 2)].mean(0); rest = np.delete(G, np.s_[max(i - 5, 0):j + 5], 0); votes += bool(((inside >= .6) & ((rest.mean(0) if len(rest) else 0) <= .3)).any())
    return votes >= 2


def doorways(R, M, rows=None, drop=None, tops=None):
    """R: tidy runs {axis: [at, from, to, marks]}; M: load(). Returns [axis, at, from, to, side]."""
    rows, drop, tops = rows or ROWS, drop or DROP, tops or TOPS; out = []
    for ax, sides in dict(x=("back",), y=("west", "east")).items():
        end = A.W if ax == "x" else A.DEPTH; far = A.DEPTH if ax == "x" else A.W; n = int(np.ceil(end / .1))
        ats = []
        for r in sorted(R[ax], key=lambda r: r[1] - r[2]):
            if all(abs(r[0] - a) > .3 for a in ats): ats.append(r[0])
        for at in ats:
            hits = []
            for s in sides:
                if s not in M: continue
                o = at if s == "west" else far - at; low = np.array([np.maximum(DF.profile(M[s][z], o, n), 0) for z in LOW]); top = np.array([np.maximum(DF.profile(M[s][z], o, n), 0) for z in TOP]); seen = np.median(low, 0) > 0
                if seen.mean() < .08: continue
                ref = np.array([[np.median(q[(q > 0) & (np.abs(np.arange(n) - i) <= 20)]) if ((q > 0) & (np.abs(np.arange(n) - i) <= 20)).any() else 0 for i in range(n)] for q in low]); gone = ((low == 0) | (low < ref - drop)) & (ref > 0); g = gone.mean(0) >= rows; i = 0
                while i < n:
                    if not g[i]: i += 1; continue
                    j = i
                    while j < n and g[j]: j += 1
                    w = (j - i) * .1
                    if .5 <= w <= 1.7:
                        lf, rt = (~gone[:, max(0, i - 8):max(i - 1, 0)]).mean() if i > 2 else 0, (~gone[:, j + 1:j + 9]).mean() if j < n - 2 else 0
                        front = shadow(M[s], o, i, j, n)
                        if lf >= SIDE and rt >= SIDE and (top[:, i:j] > 0).any(0).mean() >= tops and not front: hits.append([ax, round(float(at), 2), round(i * .1, 2), round(j * .1, 2), s, o])
                    i = j
            for h in sorted(hits, key=lambda h: h[5]):
                if not any(q[0] == ax and abs(q[1] - h[1]) < .3 and min(q[3], h[3]) - max(q[2], h[2]) > 0 for q in out): out.append(h[:5])
    return out


def score(D):
    """Right: middle within 0.5 m of a real doorway's middle in that wall. open_found counts open doorways only."""
    V = L.H.V; T = [(w["axis"], w["at"], (a + b) / 2, any(f["name"] == f"door_{w['name']}_{i}" for f in V.FURNITURE)) for w in V.WALLS if w["name"].startswith("g_") for i, (a, b) in enumerate(w["doors"])]
    hit = lambda t, d: d[0] == t[0] and abs(d[1] - t[1]) < .35 and abs((d[2] + d[3]) / 2 - t[2]) < .5; o = [t for t in T if not t[3]]
    return dict(open=len(o), open_found=sum(any(hit(t, d) for d in D) for t in o), shut=len(T) - len(o), marks=len(D), right=sum(any(hit(t, d) for t in T) for d in D), right_open=sum(any(hit(t, d) for t in o) for d in D))


if __name__ == "__main__":
    D0 = dict(L.H.plan(sys.argv[1], sys.argv[2], 0)); D = L.plan(*sys.argv[1:4], L.TH, 0); R, _ = Y.tidy({a: Y.runs(D[a]) for a in "xy"}, A.W, A.DEPTH); M = load(sys.argv[3], D0); g = lambda k, d: [float(q) for q in os.environ.get(k, d).split(",")]
    for r in g("ROWSS", str(ROWS)):
        for d in g("DROPS", str(DROP)):
            for t in g("TOPSS", str(TOPS)): B = doorways(R, M, r, d, t); print(json.dumps(dict(status="simulated", villa=os.environ["VILLA"], rows=r, drop=d, tops=t, **score(B), D=B)))
