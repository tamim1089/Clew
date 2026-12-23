# Crane: the one bare wall plus the house front with no window and no door in it (its concrete columns and beams stay).
front0 = dict(next(w for w in V.WALLS if w["name"] == "facade"), doors=[], windows=[])
exec(open("sim/lab/variants/crane_one_wall.py").read())
V.WALLS[0] = front0
