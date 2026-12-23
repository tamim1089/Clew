# Crane: the one bare wall (crane_one_wall) plus the house front as it is: its blocks, concrete, windows and door leaf.
front0 = dict(next(w for w in V.WALLS if w["name"] == "facade")); leaf = [f for f in V.FURNITURE if f["cls"] == "door" and f["name"].startswith("door_facade")]
exec(open("sim/lab/variants/crane_one_wall.py").read())
V.WALLS[0] = front0; V.FURNITURE.extend(leaf)
