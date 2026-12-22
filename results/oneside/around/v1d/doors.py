"""Doorways from the radar alone: a wall that the plan found (scans above the doors, 2.0 to 2.8 m) but that is missing over 0.7 to 1.8 m in the scan at 0.35 to 0.65 m. Simulated.
An open doorway gives no echo there; a shut wooden leaf gives a weaker one than block. No part of the villa's truth is used to find a gap; truth is only for the score.
Usage: VILLA=G41 HARD=1 python doors.py <street maps> <side maps>     one JSON line. env GMIN, GMAX (gap width, m), SUP (m of wall needed on each side), NEAR (deepest wall used, m), T (echo against the wall's own, below = door), SEEN (share of the wall seen at foot height)"""
import os, sys, json
import numpy as np, house_plan as H
P, A, V = H.P, H.A, H.V; G = 0.1
GMIN, GMAX, SUP, NEAR, T, SEEN = (float(os.environ.get(k, d)) for k, d in (("GMIN", 0.6), ("GMAX", 1.9), ("SUP", 0.5), ("NEAR", 9.0), ("T", 0.35), ("SEEN", 0.4)))


def low(folder, side):
    p = f"{folder}/spray_{os.environ['VILLA']}_h_{side}foot_cf0.3_rep.bin"
    return np.fromfile(p, np.float32).reshape(-1, 5) if os.path.exists(p) else None


def lines(d):
    """Found walls as (across, sorted along cells)."""
    out = []; y = np.sort(d[:, 1]) if len(d) else []
    for g in (np.split(y, np.flatnonzero(np.diff(y) > 0.15) + 1) if len(y) else []):
        q = d[(d[:, 1] >= g[0]) & (d[:, 1] <= g[-1])]; out.append((float(np.median(q[:, 1])), q))
    return out


def gaps(found, folder):
    """[axis, across, from, to, kind, side]. kind "open" = no echo at foot height, "shut" = the echo there is weaker than the wall's by the factor T."""
    out = []
    for ax, sides in dict(x=("back", "front"), y=("west", "east")).items():
        L = {s: low(folder, s) for s in sides}; end = A.W if ax == "x" else A.DEPTH; far = A.DEPTH if ax == "x" else A.W; g = np.arange(G / 2, end, G)
        for at, q in lines(found[ax]):
            wall = np.abs(g[:, None] - q[None, :, 0]).min(1) < 0.3; got = []
            for s in sides:
                if L[s] is None: continue
                depth = at if s in ("front", "west") else far - at
                if depth > NEAR: continue
                d = L[s]; d = d[np.abs(d[:, 1] - depth) < 0.12]
                c = np.array([d[np.abs(d[:, 0] - x) < 0.1][:, 3].max(initial=0) for x in g]); seen = c > 0
                if not wall.any() or seen[wall].mean() < SEEN: continue                       # this side hardly sees the wall at foot height
                ref = np.median(c[wall & seen]); m = np.array([np.median(c[max(0, i - 1):i + 2]) for i in range(len(g))]) / ref; weak = (m < T) & wall; i = 0; n = int(round(SUP / G))
                while i < len(g):
                    if not weak[i]: i += 1; continue
                    j = i
                    while j < len(g) and weak[j]: j += 1
                    w = (j - i) * G; side = lambda a: len(a) >= n and (a >= T).mean() >= 0.7
                    if GMIN <= w <= GMAX and side(m[max(0, i - n):i]) and side(m[j:j + n]): got.append([ax, round(at, 2), round(float(g[i]) - G / 2, 2), round(float(g[j - 1]) + G / 2, 2), "open" if seen[i:j].mean() < 0.25 else "shut", s, depth])
                    i = j
            for q_ in sorted(got, key=lambda r: r[6]):                                        # the nearer side wins where both mark the same place
                if not any(r[0] == ax and abs(r[1] - q_[1]) < 0.05 and r[2] < q_[3] and q_[2] < r[3] for r in out): out.append(q_[:6])
    return out


def score(D):
    """Doors found: centre within 0.5 m along the wall and 0.2 m across. Truth: inner ground-floor doorways."""
    T = [(w["axis"], w["at"], (a + b) / 2, any(f["name"] == f"door_{w['name']}_{i}" for f in V.FURNITURE)) for w in V.WALLS if w["name"].startswith("g_") for i, (a, b) in enumerate(w["doors"])]
    hit = lambda t, d: d[0] == t[0] and abs(d[1] - t[1]) < 0.2 and abs((d[2] + d[3]) / 2 - t[2]) < 0.5
    return dict(doors=len(T), found=sum(any(hit(t, d) for d in D) for t in T), shut=sum(t[3] for t in T), shut_found=sum(t[3] and any(hit(t, d) for d in D) for t in T), open_found=sum(not t[3] and any(hit(t, d) for d in D) for t in T), marks=len(D), wrong=sum(not any(hit(t, d) for t in T) for d in D), open_marks=sum(d[4] == "open" for d in D), open_wrong=sum(d[4] == "open" and not any(hit(t, d) for t in T) for d in D))


if __name__ == "__main__":
    F = H.plan(sys.argv[1], sys.argv[2], 0)
    for t in [float(q) for q in os.environ.get("TS", str(T)).split(",")]:                     # TS=0.3,0.6 tries several T in one go (tuning)
        T = t; D = gaps(F, sys.argv[2]); print(json.dumps(dict(status="simulated", villa=os.environ["VILLA"], T=t, SUP=SUP, **score(D), gaps=D)))
