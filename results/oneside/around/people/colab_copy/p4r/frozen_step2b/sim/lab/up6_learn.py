"""Upper floor walls judged by a learned score (simulated): lines4_learn.py one floor up. Heights are counted from the upper floor (3.5 m), so the scans at 3.85/4.15 m take the place of the foot scans and those at 5.5 to 6.3 m that of the scans at 2.0 to 2.8 m.
Extra to the ground floor: the street side is the scan at 1.8 m from the house at 5.5 to 6.3 m (not the pole), echoes of the ground outside (3.5 m below) are a possible ghost, and every piece knows how often the other sides hear something at the same own depth.
Every number is for villas left out of the fit, in groups of 5.
Usage: python up6_learn.py truth <cache folder> (with VILLA, HARD=1)      python up6_learn.py run <cache folder> <out folder> [villa ...]"""
import os, sys, json
import numpy as np
ROWS = os.environ.get("ROWS", "all"); STREET = int(os.environ.get("STREET", 1))


def truth(cache):
    import lines as L
    P, A, V = L.P, L.A, L.H.V; v = os.environ["VILLA"]; Z = np.load(f"{cache}/{v}.npz")
    T = {a: [[float(w["at"]), [[float(p), float(q)] for p, q, z0, z1 in V.wall_pieces(w) if z0 <= 6.2 <= z1]] for w in V.WALLS if w["name"].startswith("f_") and w["axis"] == a] for a in "xy"}
    json.dump(dict(villa=v, W=float(A.W), DEPTH=float(A.DEPTH), DIST=float(A.DIST), WALL_DY=float(L.WALL_DY), C=float(P.C), GAP=float(P.GAP), GAPS={k: float(q) for k, q in V.GAPS.items()}, T=T, damp=float(V.HARD_INFO["damp_db"])), open(f"{cache}/{v}.json", "w")); print(v, {a: len(T[a]) for a in T})


if __name__ == "__main__" and sys.argv[1] == "truth": truth(sys.argv[2]); sys.exit()
import types, lines4 as Q
_p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "lines4_learn.py"); _s = open(_p).read(); assert _s.count("V.GAP ") + _s.count("V.GAP,") >= 2
M = types.ModuleType("lines4_learn"); M.__file__ = _p; sys.modules["lines4_learn"] = M; exec(compile(_s.replace("V.GAP", "V.GAPS[s]").replace("gap=.9", f"gap={float(os.environ.get('SPACE', .5))}"), _p, "exec"), M.__dict__)       # garden wall distance of each side; walls may stand SPACE m apart
from concurrent.futures import ProcessPoolExecutor
M.O = dict(M.O, frontmax=99.); Q.HTS = (-3.5,) + tuple(h for h in Q.HTS if h < 4.1); first0 = M.first


class Villa(Q.Villa):
    def __init__(s, v, cache):
        z = np.load(f"{cache}/{v}.npz"); s.m = json.load(open(f"{cache}/{v}.json")); s.v = v; s.W, s.DEPTH, s.DIST, s.C, s.GAP = (s.m[k] for k in ("W", "DEPTH", "DIST", "C", "GAP")); s.T = s.m["T"]; s.GAPS = s.m["GAPS"]; s.D0 = dict(x=z["new|plan|x"], y=z["new|plan|y"]); s.D3 = s.D0; s.G = {}
        for k in z.files:
            t, side, a = (k.split("|") + ["", ""])[:3]
            if t not in ("new", "foot") or side not in ("west", "east", "back", "front") or k.endswith("|n") or (t == "foot" and ROWS != "all") or (side == "front" and not STREET): continue
            h = round(float(a) - (3.5 if t == "new" else 0), 2); n = z[k + "|n"]; s.G.setdefault(side, {})[h] = np.unpackbits(z[k])[:np.prod(n)].reshape(n).astype(bool)


def first(V, tab):
    """lines4_learn.first, and per side: the share of the walk with a mark at this own depth on the other sides (the least of two, and the middle)."""
    out = first0(V, tab); sh = {s: np.max([np.roll(np.pad(np.mean([q.mean(0) for a, q in g.items() if a > 1] or [np.zeros(300)], 0)[:300], (0, 300))[:300], k) for k in (-1, 0, 1)], 0) for s, g in V.G.items()}
    for ax, pq in M.SIDES.items():
        X, Y = out[ax]; n, ny = X.shape[:2]; F = []; at = (np.arange(ny) + .5) * M.DY
        for s in pq:
            o = np.array([sh[t] for t in ("west", "east", "back") if t != s and t in sh]); j = (V.across(s, at) / M.DY).astype(int).clip(0, 299); F += [np.repeat(q[j][None], n, 0) for q in ((o.min(0), np.median(o, 0), sh[s]) if len(o) and s in sh else [np.full(300, np.nan)] * 3)]
        out[ax] = (np.concatenate([X, np.stack(F, -1).astype(np.float32)], -1), Y)
    return out


M.Villa, M.first = Villa, first
if __name__ == "__main__":
    src = open(M.__file__).read().split('if __name__ == "__main__":')[1]; sys.argv = sys.argv[1:]; src = "\n".join(l[4:] for l in src.strip("\n").split("\n")); src = src.replace('f[0] == "G"', 'f[0] == "G" and f.endswith(".npz")')
    exec(compile(src, "up6_learn_main", "exec"), M.__dict__)
