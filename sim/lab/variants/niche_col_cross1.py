# in g_x_cross1: a 30 cm concrete column inside the block at x 1.4 to 1.7 m, and a niche 1 m wide, 30 cm further back, at x 4.5 to 5.5 m
w = next(w for w in V.WALLS if w["name"] == "g_x_cross1"); i = V.WALLS.index(w); a, b = w["a"], w["b"]
assert not w["doors"] and not w["windows"]
part = lambda name, **k: dict(w, name=name, rc_s=[], **k)
side = lambda name, x: part(name, axis="y", at=x, a=w["at"], b=w["at"] + .3)
V.WALLS[i:i + 1] = [dict(w, b=4.5, rc_s=[(1.4, 1.7)]), part("g_x_niche_back", at=w["at"] + .3, a=4.5, b=5.5), part("g_x_cross1b", a=5.5, b=b), side("g_y_niche_l", 4.5), side("g_y_niche_r", 5.5)]
