# Raven: one extra ground floor inner wall at 1.82 m inside the front, the depth of the garden wall's copy, x 3 to 9 m, no door
like = next(w for w in V.WALLS if w.get("grp") == "in" and w["z"][0] < 1)
V.WALLS.append(dict(like, name="g_x_copy", axis="x", at=1.82, a=3.0, b=9.0, doors=[], windows=[]))
