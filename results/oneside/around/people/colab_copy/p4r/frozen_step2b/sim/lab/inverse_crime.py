"""A10 inverse-crime test: does the M1 wall imager need the exact wall thickness and permittivity?

The imager reads its wall delay model from oneside.walls_known(case). Here that function is replaced with
copies whose thickness t (m) and permittivity eps are perturbed on every wall (boundary wall and facade),
while the traces on disk stay the same. Same seeds, same noise draws, so any score change comes from the
perturbed wall model. The M1 body is copied from oneside.m1() for case A_bnd so nothing under data/oneside
or results/oneside except inverse_crime_A.json is written. All numbers are simulated.

Usage: OMP_NUM_THREADS=1 taskset -c 3 nice -n 19 .venv/bin/python sim/lab/inverse_crime.py [case ...]
"""
import os, sys, json, time
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import oneside as O

CASE = "A_bnd"
CASES = {"baseline": (0.0, 1.0), "t+3cm": (0.03, 1.0), "t-3cm": (-0.03, 1.0),
         "eps x1.2": (0.0, 1.2), "eps x0.8": (0.0, 0.8)}
_orig = O.walls_known


def perturbed(dt, ke):
    def wk(case):
        return [(w[0], w[1] + dt, w[2] * ke) + tuple(w[3:]) for w in _orig(case)]
    return wk


def run_m1(case):
    """oneside.m1() for one case, returns the final cleaned-wall scores (same steps, no file output)."""
    O.STATICS.pop(case, None)
    H, tx, rx, f = O.load(case)
    O.STATICS[case], _ = O.facade_statics(H, tx, rx, f, case)
    M, ys, xc = O.wall_map(case)                      # wall_map seeds its own rng (seed=1)
    dets = O.detect(M, ys)
    prof = M.sum(0)
    ob = (ys > -2.6) & (ys < -0.5); fac = np.abs(ys) < 0.3
    gap = float(ys[fac][np.argmax(prof[fac])] - ys[ob][np.argmax(prof[ob])]) if prof[ob].max() > 1e-3 * prof[fac].max() else None
    walls, objects, repeats = O.clean_walls(dets, xc, rev_gap=gap)
    s = O.score_segments(walls, xc)
    s["boundary_to_facade_m"] = gap
    s["n_walls_segments"] = len(walls)
    return s, M


if __name__ == "__main__":
    names = sys.argv[1:] or list(CASES)
    out = {"status": "simulated", "test": "A10 inverse crime", "case": CASE, "pass_rule": "each score within 10% relative of baseline",
           "perturbation": "t +-0.03 m and eps x1.2, x0.8 on every wall the imager reads (boundary wall, facade)", "runs": {}}
    base_M = None
    for n in names:
        dt, ke = CASES[n]
        O.walls_known = perturbed(dt, ke)
        t0 = time.time()
        s, M = run_m1(CASE)
        s["seconds"] = round(time.time() - t0)
        if n == "baseline":
            base_M = M
        elif base_M is not None:
            s["map_rel_change"] = float(np.linalg.norm(M - base_M) / np.linalg.norm(base_M))
        out["runs"][n] = s
        print(n, json.dumps({k: v for k, v in s.items() if k != "per_wall_found"}), s["per_wall_found"], flush=True)
    b = out["runs"].get("baseline")
    if b:
        for n, s in out["runs"].items():
            s["rel_change_vs_baseline"] = {k: (None if not b[k] else round(abs(s[k] - b[k]) / abs(b[k]), 3))
                                           for k in ("found_facing", "found", "ghost")}
    json.dump(out, open(os.path.join(O.RES, "inverse_crime_A.json"), "w"), indent=1)
