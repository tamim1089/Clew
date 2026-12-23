# Crane: a neighbour house front (7 m high, 20 cm block) 6 m behind the back wall. Named plot_ so the far scan keeps it
y = next(w["at"] for w in V.WALLS if w["name"] == "back") + 6.0
V.BEHIND.append(dict(name="plot_neighbour", axis="x", at=round(y, 3), a=-5.0, b=20.0, z=(0, 7.0), t=0.2, mat="hollow_block", doors=[], windows=[], grp="out", rc_s=[], rc_z=[]))
