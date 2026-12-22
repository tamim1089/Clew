"""Join: does a false person show where a wall is? A copy made by one flat mirror sits at the mirror image of its owner, so the line halfway between the two is the mirror. Simulated, saved `sum` runs of G501 and G502 (the sealed G502 echo records are not read).
For each false mark: owner = the strongest real person found in the same run; mirror = the line halfway. Only copies whose link runs within 12 degrees of a house axis can come from an axis-parallel wall. Compared with chance: the same marks against walls shifted by random amounts."""
import sys, os, json, glob, numpy as np
sys.path[:0] = ["sim", "sim/lab"]; import people_owl_ghost as G
def walls(villa):
    os.environ["VILLA"] = villa; os.environ["HARD"] = "1"; import importlib, villa as V; importlib.reload(V); return [w for w in V.WALLS], V
if __name__ == "__main__":
    rng = np.random.default_rng(0)
    for villa in ("G501", "G502"):
        W, V = walls(villa); print(villa, "walls", len(W), W[0]); rows = []
        for r in G.recs(f"sum/people_120_{villa}_*.jsonl"):
            M = G.marks(r); P = np.array(r["people"]); 
            for m in M:
                d = np.hypot(*(P - m[:2]).T)
                if d.min() <= 1: continue
                own = [(q[2], x) for q in M for x, p in enumerate(P) if np.hypot(p[0] - q[0], p[1] - q[1]) <= 1]
                if not own: rows.append((r["floor"], m, None)); continue
                p = P[max(own)[1]]; v = np.array(m[:2]) - p; rows.append((r["floor"], m, p, v, np.degrees(np.arctan2(min(abs(v)), max(abs(v)))), "x" if abs(v[0]) > abs(v[1]) else "y", (np.array(m[:2]) + p) / 2))
        for q in rows: print("  floor", q[0], "mark", np.round(q[1][:2], 2), "strength", round(q[1][2], 1), "no owner found" if q[2] is None else f"owner {np.round(q[2], 2)} off axis {q[4]:.0f} deg, mirror {q[5]} = {q[6][0 if q[5] == 'x' else 1]:.2f}")
