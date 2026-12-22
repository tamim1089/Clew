"""A10 autofocus: estimate the outer wall t and eps from the image alone, then score M1 with the picked walls.

Grid: t in 0.14..0.26 m (step 0.02), eps in 2.5..4.5 (step 0.25), the same (t, eps) on the boundary wall and
the facade (both are 0.20 m, 3.5 in the model). Rule fixed before scoring: pick the case with the highest
sharpness S = sum(I^2) / sum(I)^2 over image voxels with y > 0.3 m (Fienup and Miller 2003), I = the M1
wall-map intensity. Entropy of I/sum(I) is recorded as a second metric. Truth is never used in the pick.
All numbers are simulated. Writes only results/oneside/wall_autofocus_A.json.

Usage: OMP_NUM_THREADS=1 taskset -c 3 nice -n 19 .venv/bin/python sim/lab/wall_autofocus.py
"""
import os, sys, json, time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import inverse_crime as IC
O = IC.O

TS = np.round(np.arange(0.14, 0.261, 0.02), 2)
EPS = np.round(np.arange(2.5, 4.501, 0.25), 2)


def walls_at(t, eps):
    def wk(case):
        return [(w[0], t, eps) + tuple(w[3:]) for w in IC._orig(case)]
    return wk


def focus(M, ys):
    I = M[:, ys > 0.3]
    s = I.sum()
    p = I[I > 0] / s
    return float((I ** 2).sum() / s ** 2), float(-(p * np.log(p)).sum())


if __name__ == "__main__":
    runs = []
    for t in TS:
        for e in EPS:
            O.walls_known = walls_at(float(t), float(e))
            t0 = time.time()
            sc, M = IC.run_m1(IC.CASE)
            ys = np.arange(-2.6, 12.6, 0.02)
            S, H = focus(M, ys)
            sc.pop("per_wall_found", None) if False else None
            runs.append({"t": float(t), "eps": float(e), "delay_m": round(float(t * (np.sqrt(e) - 1)), 4),
                         "S": S, "entropy": H, "scores": sc, "seconds": round(time.time() - t0)})
            print(t, e, f"S={S:.4e} H={H:.3f}", sc["found"], sc["ghost"], flush=True)
    best = max(runs, key=lambda r: r["S"])
    top5 = sorted(runs, key=lambda r: -r["S"])[:5]
    bent = min(runs, key=lambda r: r["entropy"])
    base = next(r for r in runs if r["t"] == 0.20 and r["eps"] == 3.5)
    out = {"status": "simulated", "rule": "pick max S over y>0.3 m, image only", "truth": {"t": 0.20, "eps": 3.5, "delay_m": 0.20 * (3.5 ** .5 - 1)},
           "picked": best, "min_entropy_case": {k: bent[k] for k in ("t", "eps", "delay_m", "entropy")},
           "top5_S": [{k: r[k] for k in ("t", "eps", "delay_m", "S")} | {"found": r["scores"]["found"], "ghost": r["scores"]["ghost"]} for r in top5],
           "baseline_grid_truth": base, "runs": runs}
    json.dump(out, open(os.path.join(O.RES, "wall_autofocus_A.json"), "w"), indent=1)
