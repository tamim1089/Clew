# Fox: the one ground floor wall in front of the closet wall out (g_x_cross2, 8.03 m in), with its two wooden doors
V.WALLS[:] = [w for w in V.WALLS if w["name"] != "g_x_cross2"]
V.FURNITURE[:] = [f for f in V.FURNITURE if not str(f.get("name", "")).startswith("door_g_x_cross2")]
