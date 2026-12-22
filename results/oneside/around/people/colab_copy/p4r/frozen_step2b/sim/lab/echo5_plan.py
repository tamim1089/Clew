"""Floor plan by evidence along lines (lines.py, same numbers) from the soft maps alone, with the outside distances of each side. For judging echo removal, not a final wall rule. Simulated data.
raw     marks as they are, nothing known about garden wall or neighbour
mask    depths where an outside echo of the outer wall is due give no evidence from that side; copies of found lines one trip later are dropped
clean   for maps made after echo5.py: no depth is closed, no copy rule for outside echoes
Usage: VILLA=G501 HARD=1 python echo5_plan.py <soft maps> <raw|mask|clean> [garden wall m, neighbour m for old villas]     one JSON line: shown, true, wrong metres, per direction"""
import os, sys, json
import numpy as np, lines as L, tidy as Y
P, A, H, V = L.P, L.A, L.H, L.H.V; DY, DX = L.DY, L.DX; C = P.C; mode = sys.argv[2]; old = [float(q) for q in sys.argv[3:5]]
g = {s: old[0] if old else V.GAPS[s] for s in ("west", "east", "back", "front")}; nb = {s: (old[1] if old else V.OUT["neighbours"].get(s, {}).get("d", 0)) for s in ("west", "east", "back")}; nb["front"] = 0
T = {k: L.TAB[k].copy() for k in L.TAB.files}                                             # learned background; its peaks at 2.0, 4.0 and 5.9 m belong to a garden wall 2.0 m away, so they go
class Tab(dict): files = property(lambda s: list(s))
for k, q in T.items():
    y = (np.arange(len(q)) + .5) * .05
    for a, b in ((1.55, 2.5), (3.6, 4.35), (5.6, 6.0)): q[(y > a) & (y < b)] = 0
L.TAB = Tab(T); L.TRIPS = []; TH = float(os.environ.get("TH", 300)); HALF = float(os.environ.get("HALF", .12))


def due(s):
    """Depths of the outer wall's outside echoes, up to three trips."""
    w = [g[s]] + ([nb[s]] if nb[s] else []); S = {0.0}; out = set()
    for _ in range(3): S = {a + d for a in S for d in w}; out |= {a + k * C for a in S for k in (-1, 0, 1)}          # k = 1: also back face of the outer wall, seen in plain villas at g + 0.17 m
    return sorted(q for q in out if q < 14)


def side(s, ax):
    e = L.evidence(sys.argv[1], s, 0, None)
    if e is None: return None, None
    ny = e.shape[1]; own = np.abs(P.along(s, np.c_[np.zeros(ny), (np.arange(ny) + .5) * DY])[:, 1])
    if mode == "mask": e[:, np.any([np.abs(own - q) < HALF for q in due(s)], 0)] = 0
    return e, own


def real(e, own, s):
    S = sorted(L.stretches(e, 15.0), key=lambda q: own[q[1]]); keep = []
    for v, j, a, b in S:
        y = own[j]; hide = np.zeros(b - a, bool)
        for w, k, p, q in S:
            o = own[k]; t = [2 * o - C, 2 * o] + ([o + g[s]] + ([o + nb[s], o + nb[s] + C] if nb[s] else []) if mode == "mask" else [])
            if .6 <= o < y - .3 and w >= L.WEAK * v * min(1, (min(b, q) - max(a, p)) / (b - a)) and min(abs(y - x) for x in t) <= L.BTOL: hide[max(p - a, 0):max(q - a, 0)] = True
        if y >= .6 and hide.mean() < .5: keep.append((v, j, a, b))
    return keep


D = {}
for ax, pair in dict(x=("front", "back"), y=("west", "east")).items():
    E = {s: side(s, ax) for s in pair}; E = {s: q for s, q in E.items() if q[0] is not None}; out = []; w, dep = (A.W, A.DEPTH) if ax == "x" else (A.DEPTH, A.W)
    for s, (e, own) in E.items():
        o = [q[0] for t, q in E.items() if t != s]
        for v, j, a, b in real(e, own, s):
            f = max(o[0][a:b, (j + k) % e.shape[1]].sum() for k in (-2, -1, 0, 1, 2)) if o else 0.0; t = v + (f if f > 0 else L.VETO * f)
            if t >= TH: out.append((t, j, a, b))
    m = L.marks(out); D[ax] = m[(m[:, 1] > .35) & (m[:, 1] < dep - .35)] if len(m) else m
R = {a: Y.runs(D[a]) if len(D[a]) else [] for a in "xy"}; Tr = {a: [(t, sp) for _, t, sp in P.truth(a)] for a in "xy"}; S = {a: H.score(D[a], a) if len(D[a]) else [0, sum(d - c for _, sp in Tr[a] for c, d in sp), 0, 0, 0] for a in "xy"}; far = []; wrong = drawn = 0
for a in "xy":
    for r in R[a]:
        at, p, q = r[:3]; good = sum(max(0, min(q, d) - max(p, c)) for t, sp in Tr[a] if abs(t - at) <= .3 for c, d in sp); drawn += q - p; wrong += max(0, q - p - good)
        if q - p - good > 1: far.append((a, round(float(at), 2), round(float((A.DEPTH if a == "x" else A.W) - at), 2), round(float(q - p - good), 1)))
print(json.dumps(dict(status="simulated", villa=os.environ["VILLA"], mode=mode, shown=round(S["x"][0] + S["y"][0], 1), true=round(S["x"][1] + S["y"][1], 1), wrong=round(float(wrong), 1), drawn=round(float(drawn), 1), wrong_lines=far)))
