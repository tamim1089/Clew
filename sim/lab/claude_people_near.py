"""People, heard from nearer. Same tracer as people_v4_paths.py (frozen, untouched), but all 32 places stand NEAR metres from the house wall in place of 0.25 m in front of the garden wall. Simulated.
Usage: NEAR=1.0 VILLA=G502 FLOOR=0 OUTDIR=... python claude_people_near.py        CHECK=1 only prints the places"""
import os, people_v4_paths as P, numpy as np
near = float(os.environ["NEAR"]); old = dict(P.V.DISTS); P.V.DISTS = {s: near for s in old}
for s, q in (P.STOPS[0], P.STOPS[9], P.STOPS[18], P.STOPS[25]): print(f"{s}: was {old[s]} m, now {near} m, first antenna {np.round(P.ants(s, q, 1.)[0], 2).tolist()}", flush=True)
assert P.PA.V is P.V and '"front": %s' % near in P.switches(), "the new distance is not in the file mark"
if not os.environ.get("CHECK"): P.main()
