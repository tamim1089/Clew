# Fox: the first front cross wall (g_x_cross1, 5.55 m in) moved 10 cm deeper
w = next(w for w in V.WALLS if w["name"] == "g_x_cross1"); w["at"] = w["at"] + 0.10
