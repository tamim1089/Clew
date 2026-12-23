# Crane: as crane_wall_front, but one real ground-floor window slid so that it stands before the open doorway. In G503 as built, no ground window lies on the way to x 4 to 5 m.
exec(open("sim/lab/variants/crane_wall_front.py").read())
V.WALLS[0] = dict(V.WALLS[0], windows=[(3.7, 5.28, z0, z1, m) if z0 < 3 and a < 11 else (a, b, z0, z1, m) for a, b, z0, z1, m in V.WALLS[0]["windows"]])
