"""Bat: saved simulated people runs, share found against how many inner walls stand between the body and the NEAREST standing place (2D straight line). Usage: python sim/lab/bat_walls.py <dir with villa jsons>"""
import sys; sys.path.insert(0, "sim/lab")
import numpy as np, people_owl_budget as O
B, FL = O.load(); T = {}
for b in B:
    pl = O.places(b["v"]); p = b["pos"]
    n = min(sum(O.walls_between(b["v"], b["fl"], p, a)) for a, _, _ in pl)
    n1 = sum(O.walls_between(b["v"], b["fl"], p, min(pl, key=lambda q: np.hypot(q[0][0] - p[0], q[0][1] - p[1]))[0]))
    T.setdefault((b["post"], min(n1, 3)), []).append(b["found"])
for k in sorted(T): print(k[0], "inner walls to nearest place:", k[1], f"found {sum(T[k])}/{len(T[k])}")
