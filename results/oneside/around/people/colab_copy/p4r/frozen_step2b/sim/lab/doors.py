"""Doorways from the radar alone, on walls the frozen plan found. Simulated. FROZEN 2026-12-22 04:44 for G101 to G120.
A door-wide stretch (0.7 to 1.7 m) of wall whose echo at 0.35 to 0.65 m height is under T times the wall right beside it (0.5 m each side). No echo = open doorway, weaker echo = shut leaf.
A gap with something hard standing between the walked side and the wall is that thing's shadow and is dropped (tuning: all 9 wrong marks had furniture in front).
Truth is used only for the score. Usage: VILLA=G41 HARD=1 python doors.py <street maps> <side maps>     one JSON line. env T, GMIN, GMAX (m), NEAR (deepest wall used, m),
SEEN (share of the wall seen at foot height), SN, SS (dots and strength of a blob that counts as standing in front), CLEAR=0 (no shadow check), TS=0.3,0.6 (several T, tuning)"""
import os, sys, json
import numpy as np, house_plan as H
P, A, V = H.P, H.A, H.V; G = 0.1; FL = 5; CLEAR = int(os.environ.get("CLEAR", 1))
GMIN, GMAX, SUP, NEAR, T, SEEN = (float(os.environ.get(k, d)) for k, d in (("GMIN", 0.7), ("GMAX", 1.7), ("SUP", 0.5), ("NEAR", 9.0), ("T", 0.88), ("SEEN", 0.4)))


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
                cand = []                                                                      # every door-wide stretch against the wall right beside it
                for n in range(int(round(GMIN / G)), int(round(GMAX / G)) + 1):
                    for i in range(FL, len(g) - FL - n + 1):
                        fl = np.r_[c[i - FL:i], c[i + n:i + n + FL]]; a, b = (c[i - FL:i] > 0).mean(), (c[i + n:i + n + FL] > 0).mean()
                        if min(a, b) < 0.6 or wall[i - FL:i + n + FL].mean() < 0.9: continue
                        ref = np.median(fl[fl > 0]); r = c[i:i + n] / ref
                        if (r < T).mean() >= 0.8 and r[0] < T and r[-1] < T: cand.append((round(float(np.median(r)), 2) - 0.02 * n, i, n))
                used = np.zeros(len(g), bool)
                for k, i, n in sorted(cand):                                                   # deepest and widest first, one mark per place
                    if used[max(0, i - 2):i + n + 2].any(): continue
                    used[i:i + n] = True; got.append([ax, round(at, 2), round(float(g[i]) - G / 2, 2), round(float(g[i + n - 1]) + G / 2, 2), "open" if (c[i:i + n] > 0).mean() < 0.25 else "shut", s, depth])
            for q_ in sorted(got, key=lambda r: r[6]):                                        # the nearer side wins where both mark the same place
                if not any(r[0] == ax and abs(r[1] - q_[1]) < 0.05 and r[2] < q_[3] and q_[2] < r[3] for r in out): out.append(q_[:6])
    return out


def clear(D, front, sides):
    """Drop gaps with something hard standing between the walked side and the wall: that is its shadow, a doorway needs a free view."""
    import furniture as FU
    B = [b["box"] for b in FU.blobs(front, sides, int(os.environ.get("SN", 25)), float(os.environ.get("SS", 0.1)))]; out = []
    for d in D:
        ax, at, a, b, _, s = d; hid = False
        for x0, x1, y0, y1 in B:
            (l0, l1), (c0, c1) = ((x0, x1), (y0, y1)) if ax == "x" else ((y0, y1), (x0, x1)); over = min(b, l1) - max(a, l0)
            hid |= over > 0.1 and (c1 < at - 0.15 if s in ("front", "west") else c0 > at + 0.15)
        if not hid: out.append(d)
    return out


def score(D):
    """Doors found: centre within 0.5 m along the wall and 0.2 m across. Truth: inner ground-floor doorways."""
    T = [(w["axis"], w["at"], (a + b) / 2, any(f["name"] == f"door_{w['name']}_{i}" for f in V.FURNITURE)) for w in V.WALLS if w["name"].startswith("g_") for i, (a, b) in enumerate(w["doors"])]
    hit = lambda t, d: d[0] == t[0] and abs(d[1] - t[1]) < 0.2 and abs((d[2] + d[3]) / 2 - t[2]) < 0.5
    return dict(doors=len(T), found=sum(any(hit(t, d) for d in D) for t in T), shut=sum(t[3] for t in T), shut_found=sum(t[3] and any(hit(t, d) for d in D) for t in T), open_found=sum(not t[3] and any(hit(t, d) for d in D) for t in T), marks=len(D), wrong=sum(not any(hit(t, d) for t in T) for d in D), open_marks=sum(d[4] == "open" for d in D), open_wrong=sum(d[4] == "open" and not any(hit(t, d) for t in T) for d in D))


if __name__ == "__main__":
    F = H.plan(sys.argv[1], sys.argv[2], 0)
    for t in [float(q) for q in os.environ.get("TS", str(T)).split(",")]:                     # TS=0.3,0.6 tries several T in one go (tuning)
        T = t; D = gaps(F, sys.argv[2]); D = clear(D, *sys.argv[1:3]) if CLEAR else D; print(json.dumps(dict(status="simulated", villa=os.environ["VILLA"], T=t, SUP=SUP, **score(D), gaps=D)))
