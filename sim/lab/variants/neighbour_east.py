# Fox: a neighbour's house 4.15 m beyond the east face: its front face on the same street line and its near side wall
w = next(w for w in V.WALLS if w.get("grp") != "in"); u = 15.0 + 4.15
V.WALLS.append(dict(w, name="nb_front", axis="x", at=0.0, a=u, b=u + 10.0, z=(0, 7.0), t=0.2, doors=[], windows=[]))
V.WALLS.append(dict(w, name="nb_side", axis="y", at=u, a=0.0, b=10.0, z=(0, 7.0), t=0.2, doors=[], windows=[]))
