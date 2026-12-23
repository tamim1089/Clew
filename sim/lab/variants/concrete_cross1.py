# the first inner wall behind the front (g_x_cross1) becomes 20 cm concrete over its whole length and height; same place
w = next(w for w in V.WALLS if w["name"] == "g_x_cross1"); w["rc_s"] = [(w["a"], w["b"])]
