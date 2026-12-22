"""Audit of version 3 (simulated): run the frozen rules once and keep the drawn marks, runs and the truth, so that every later question is a cheap re-score.
Usage: VILLA=G111 HARD=1 [FOOT=0] python audit4_plan.py <street> <strict> <soft or -> <out.npz>      "-" = version 2 (house_plan3 only)"""
import os, sys, json, time
import numpy as np, lines as L, tidy as Y
H, P, A, V = L.H, L.P, L.A, L.H.V; fr, st, so, out = sys.argv[1:5]; t0 = time.time()
D = H.plan(fr, st, 0) if so == "-" else L.plan(fr, st, so, L.TH, 0); R = {a: Y.runs(D[a]) for a in "xy"}; Q = {a: Y.runs(D[a]) for a in "xy"}; Q, _ = Y.tidy(Q, A.W, A.DEPTH)
T = {a: [(at, [list(map(float, s)) for s in sp]) for _, at, sp in P.truth(a)] for a in "xy"}; low = {a: [(w["at"], [(s, e) for s, e, z0, z1 in V.wall_pieces(w) if z0 <= 1.0 <= z1]) for w in V.WALLS if w["axis"] == a and w["name"].startswith("g_")] for a in "xy"}
S = {a: H.score(D[a], a) for a in "xy"}; obj = [list(map(float, b)) for _, b in P.O.scene_objects(0.0, 3.5)]
np.savez(out, x=D["x"], y=D["y"], meta=json.dumps(dict(status="simulated", villa=os.environ["VILLA"], W=A.W, DEPTH=float(A.DEPTH), T=T, LOW=low, S=S, R=R, Q=Q, obj=obj, damp=V.HARD_INFO["damp_db"], tr=Y.score(R, T), tq=Y.score(Q, T))))
print(os.environ["VILLA"], os.path.basename(out), S, "metres", [round(q, 1) for q in Y.score(R, T)], "tidy", [round(q, 1) for q in Y.score(Q, T)], f"{time.time() - t0:.0f} s", flush=True)
