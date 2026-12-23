# the first inner wall behind the front (g_x_cross1) becomes one sheet of 6 mm glass, floor to ceiling
w = next(w for w in V.WALLS if w["name"] == "g_x_cross1"); w["windows"] = [(w["a"], w["b"], w["z"][0], w["z"][1], "itu_glass")]
