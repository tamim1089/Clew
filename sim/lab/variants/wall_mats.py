# Crane: the first cross wall behind the front face (g_x_cross1, 5.55 m in) becomes three thirds of the same place: 20 cm concrete, plasterboard partition (two 12.5 mm sheets 75 mm apart), block with 2 cm tile
w = next(w for w in V.WALLS if w["name"] == "g_x_cross1"); a, b, y = w["a"], w["b"], w["at"]; p, q = a + (b - a) / 3, a + 2 * (b - a) / 3
V.CUSTOM["gyp"], V.CUSTOM["tile"] = (2.73, 0.025, 0.0125), (7.07, 0.016, 0.01)
V.WALLS[:] = [v for v in V.WALLS if v is not w]
V.WALLS.append(dict(w, name="g_x_cross1_conc", a=a, b=p, rc_s=[(a, p)]))      # rc_s is the only way to get concrete: walk_hollow ignores w["mat"] under HARD
V.WALLS.append(dict(w, name="g_x_cross1_tiled", a=q, b=b))
V.FURNITURE.append(dict(name="t_gyp", box=(p, q, y - 0.0375, y + 0.0375, 0.0, 3.4), mat="gyp", cls="test"))
V.FURNITURE.append(dict(name="t_tile", box=(q, b, y - 0.07, y - 0.05, 0.0, 3.4), mat="tile", cls="test"))
