"""Wolf P6.12: the saved marks of the `sum` runs (G501 tuning, G502 not tuned on; simulated, old distances) scored three ways: within 1 m, within 0.5 m, and within 1 m with no inner wall between mark and person."""
import sys, os, json, glob, importlib, numpy as np
sys.path[:0] = ["sim", "sim/lab"]; import people_owl_ghost as G
for villa in ("G501", "G502"):
    os.environ["VILLA"] = villa; os.environ["HARD"] = "1"; import villa as V; importlib.reload(V)
    W = [w for w in V.WALLS]; print(villa, "wall record keys:", list(W[0])[:8] if isinstance(W[0], dict) else type(W[0]))
    n = a = b = c = 0; errs = []
    for r in G.recs(f"sum/people_120_{villa}_*.jsonl"):
        M = G.marks(r); P = r["people"]; fl = r["floor"]; used = set(); pu = set()
        for q, x, y in sorted((np.hypot(p[0] - m[0], p[1] - m[1]), x, y) for x, p in enumerate(P) for y, m in enumerate(M)):
            if q <= 1 and x not in pu and y not in used:
                pu.add(x); used.add(y); errs.append(q); a += 1; b += q <= .5
        n += len(P)
    print(villa, f"people {n}, found within 1 m {a}, within 0.5 m {b}; median error of the found {np.median(errs):.2f} m, 9 in 10 under {np.quantile(errs,.9):.2f} m")
# room: does the straight line from a found mark to its person cross an inner wall (solid or door) of that floor?
def crosses(p, q, fl):
    for w in W:
        pass
        if not (w["z"][0] <= fl * 3.5 + 1.2 <= w["z"][1]): continue
        i = 1 if w["axis"] == "x" else 0; j = 1 - i; a, b = p[i] - w["at"], q[i] - w["at"]
        if a * b < 0 and w["a"] <= p[j] + (q[j] - p[j]) * a / (a - b) <= w["b"]: return True
    return False
for villa in ("G501", "G502"):
    os.environ["VILLA"] = villa; importlib.reload(V); W = list(V.WALLS); n = x = 0
    for r in G.recs(f"sum/people_120_{villa}_*.jsonl"):
        M = G.marks(r); used = set(); pu = set()
        for q, a, b in sorted((np.hypot(p[0] - m[0], p[1] - m[1]), a, b) for a, p in enumerate(r["people"]) for b, m in enumerate(M)):
            if q <= 1 and a not in pu and b not in used: pu.add(a); used.add(b); n += 1; x += crosses(r["people"][a], M[b][:2], r["floor"])
    print(villa, f"found {n}, of them drawn across a wall from the person: {x}; axis values", sorted({w['axis'] for w in W}))
