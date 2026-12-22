"""Score a hard villa scanned with other antenna heights. Heights come from env ROWS ("1.2,1.6;2.0,2.3"), truth is read at the mean height.
Usage: VILLA=G7 HARD=1 ROWS=... python sim/lab/gap_score.py <dots.bin> <out.json>"""
import sys, json, os
import numpy as np, villas20_score as S
P = [tuple(float(q) for q in p.split(",")) for p in os.environ["ROWS"].split(";")]; D = np.fromfile(sys.argv[1], np.float32).reshape(-1, 5); GR = (0.0, 3.5)
import glob; W = [np.load(f)["tx"][:, 1] for f in glob.glob(os.environ["WALK_FILE"])]          # the scan must have been made where this run says it was
assert W and all(np.allclose(w, float(os.environ["WALK_Y"]), atol=1e-3) for w in W) and abs(S.V.WALK_Y - float(os.environ["WALK_Y"])) < 1e-6, ("antennas not at WALK_Y", [float(w[0]) for w in W], os.environ["WALK_Y"])
M = {f"{a:g}_{b:g}": ((a - 0.05, b + 0.05), round((a + b) / 2, 2), GR) for a, b in P}
if len(P) > 1: M["all"] = ((P[0][0] - 0.05, P[-1][1] + 0.05), round((P[0][0] + P[-1][1]) / 2, 2), GR)
r = {k: S.score(D, {"ground": v}) for k, v in M.items()}; r.update(villa=os.environ["VILLA"], info=S.V.HARD_INFO, rows=os.environ["ROWS"], walk_y=float(S.V.WALK_Y), status="simulated"); json.dump(r, open(sys.argv[2], "w"), indent=1)
print(os.environ["VILLA"], " | ".join(f"{k} in {v['inner_shown']} gh {v['ghost']}" for k, v in r.items() if isinstance(v, dict) and "inner_shown" in v))
