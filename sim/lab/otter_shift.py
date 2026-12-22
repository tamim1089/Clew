"""Rerun with every map read 10.5 cm deeper (the calculated whole-chain delay, first inner wall). Nothing fitted. Crane's files unchanged. Simulated.
Run: ... otter_shift.py"""
import sys, hashlib; sys.path[:0] = ["sim", "sim/lab"]
assert hashlib.sha256(open("sim/lab/crane_factory.py", "rb").read()).hexdigest()[:16] == "96e000a9690e75ec"
import numpy as np, otter_farwall as O, crane_factory as F
C, u, v, WL = O.C, O.u, O.v, O.WL; R = "results/neon/raw_hollow_G502_%s_d100_%s_fb40.npz"
def shifted(f, s, mean, c):
    """as otter_farwall.maps, but a wall at depth D is read at D + c"""
    old = O.v
    O.v = 15. - (15. - old + c) if s == "east" else old + c
    try: wm = O.maps(f, s, mean)
    finally: O.v = old
    return wm
for c in (0., .105):
    print(f"== shift {c*100:.1f} cm per side")
    M = {s: shifted(R % (s, "none"), s, True, c) for s in ("west", "east")}
    A = {s: np.nan_to_num(M[s][0], nan=-999.) for s in M}
    for name, shift in (("", 0.), (", walls moved 1.0 m", 1.0), (", walls moved 2.5 m", 2.5)):
        W2 = [dict(w, at=w["at"] + shift) for w in WL]; b = C.best(np.fmin(A["west"], A["east"]), W2)
        print(f"same-spot agreement, real yard, limit picked with truth{name}: shown {b[0]:.2f} at 0.20 wrong")
    O.report("far-wall limit, real yard, east AND west", np.fmin(*(O.excess(*M[s])[0] for s in ("west", "east"))), (0., 1.0, 2.5))
    # Crane's frozen limit, his own case (yard removed, stronger side)
    A2 = []
    V_u, V_v, _, walls = F.load("G502", [R % (s, "noext") for s in ("west", "east")])
    for s in ("west", "east"):
        _, x, d, Mx, _ = F.ns["focus_side_fullband"](R % (s, "noext"), "G502", s); col = lambda p, g: np.interp(g, d, Mx[np.argmin(np.abs(x - p))], left=np.nan, right=np.nan)
        wall = np.array([col(p, np.arange(-.15, .25, .03)).max() for p in V_u]); A2.append(np.array([col(p, (15. - V_v if s == "east" else V_v) + c) for p in V_u]) - wall[:, None])
    X = np.nan_to_num(np.fmax(*A2), nan=-999.); med = np.median(V_u)
    for name, m, shift in (("whole", V_u > -1, 0.), ("first half", V_u < med, 0.), ("second half", V_u >= med, 0.), ("walls moved 1.0 m", V_u > -1, 1.0), ("walls moved 2.5 m", V_u > -1, 2.5)):
        sh, w, dr = F.score(V_u, V_v, X, [dict(q, at=q["at"] + shift) for q in walls], F.LIMIT, m); print(f"Crane frozen limit, {name}: shown {sh:.2f} wrong {w:.2f}, {dr:.1f} m")
