# Crane: the one bare wall plus the furniture that stands between the front line and the wall (no door leaves of the removed walls, no stairs, no front).
between = [f for f in V.FURNITURE if f["cls"] not in ("door", "gate", "car") and f["box"][2] >= 0 and f["box"][3] <= 4.94]
exec(open("sim/lab/variants/crane_one_wall.py").read())
V.FURNITURE.extend(between); print("furniture between front and wall:", [(f["name"], round(f["box"][0], 1), round(f["box"][1], 1), f["box"][4], f["box"][5]) for f in between], flush=True)
