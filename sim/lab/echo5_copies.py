"""After the mask: drop drawn pieces that a nearer drawn wall explains as its own later copy (simulated).
Way of a copy: wall at q (from the scanned side) comes back at 2q, 2q - C, q + g, q + n, q + n + C (g garden wall, n neighbour). Nearest walls are settled first, a dropped line explains nothing.
KEEP=1 (default): a piece stays when the opposite side also shows a line there and that line is not a copy from its own side.
Usage: VILLA=G102 HARD=1 python echo5_copies.py <plan.npz> <soft or strict maps, masked> [garden m, neighbour m for old villas]"""
import os, sys, json, numpy as np, villa as V, house_plan as H
z = np.load(sys.argv[1]); m = json.loads(str(z["meta"])); old = [float(q) for q in sys.argv[3:5]]; W, DEP = float(m["W"]), float(m["DEPTH"]); C = .20 * (3.5 ** .5 - 1); TOL = float(os.environ.get("TOL", .12)); KEEP = os.environ.get("KEEP", "1") == "1"
g = {s: old[0] if old else V.GAPS[s] for s in ("west", "east", "back", "front")}; nb = {s: 0 if s == "front" else (old[1] if old else V.OUT["neighbours"].get(s, {}).get("d", 0)) for s in g}
own = lambda s, t: t if s in ("front", "west") else (DEP if s == "back" else W) - t


def marks(s):
    f = f"{sys.argv[2]}/spray_{os.environ['VILLA']}_h_{s}_cf0.3_rep.bin"; return np.fromfile(f, np.float32).reshape(-1, 5) if os.path.exists(f) else None


def copies(P, s):
    """True for each mark that a nearer line seen from side s explains"""
    y = own(s, P[:, 1]); u = P[:, 0]; hide = np.zeros(len(P), bool); lev = np.round(y / .05).astype(int)
    for k in np.unique(lev):                                             # near to far
        me = np.flatnonzero(lev == k); q0 = y[me].mean()
        if q0 < .6: continue
        for i in me:
            src = ~hide & (y > .6) & (y < q0 - .3) & (abs(u - u[i]) < .25); q = y[src]
            if len(q): t = np.r_[2 * q, 2 * q - C, q + g[s], *([q + nb[s], q + nb[s] + C] if nb[s] else [])]; hide[i] = np.abs(t - y[i]).min() < TOL
    return hide


def metres(D):
    S = [H.score(D[a], a) if len(D[a]) else [0, 0, 0, 0] for a in "xy"]; wrong = drawn = 0
    for a in "xy":
        P = D[a]
        if not len(P): continue
        bad = np.array([not any(abs(t - at) <= .3 and any(c - .1 <= u <= d + .1 for c, d in sp) for at, sp in m["T"][a]) for u, t in P[:, :2]], bool); cell = lambda Q: len(np.unique(np.round(Q[:, :2] / [.05, .3]), axis=0)) * .05; wrong += cell(P[bad]) if bad.any() else 0; drawn += cell(P)
    return f"shown {sum(q[0] for q in S):.1f}, wrong {wrong:.1f} of {drawn:.1f} m"


D = {a: z[a] for a in "xy"}; N = {}
for a, pair in dict(x=("front", "back"), y=("west", "east")).items():
    P = D[a]
    if not len(P): N[a] = P; continue
    M = {s: marks(s) for s in pair}; seen = {}
    H_ = {s: copies(P, s) if M[s] is not None else np.zeros(len(P), bool) for s in pair}; drop = np.zeros(len(P), bool)
    for s in pair: seen[s] = np.zeros(len(P), bool) if M[s] is None else np.array([(np.abs(M[s][:, 0] - u) + 99 * (np.abs(M[s][:, 1] - own(s, t)) > .1)).min() < .15 for u, t in P[:, :2]], bool)
    for s, o in (pair, pair[::-1]): drop |= H_[s] & ~(KEEP & seen[o] & ~H_[o])
    N[a] = P[~drop]
if len(sys.argv) > 5 or os.environ.get("OUT"): np.savez(os.environ["OUT"], **N, meta=str(z["meta"]))
print(os.environ["VILLA"], "before:", metres(D), "| copies dropped:", metres(N))
