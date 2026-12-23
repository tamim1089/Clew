# Fox: the long inner wall 1.63 m inside the east face (g_y_street0) out, with its door leaf
V.WALLS[:] = [w for w in V.WALLS if w["name"] != "g_y_street0"]
V.FURNITURE[:] = [f for f in V.FURNITURE if not str(f.get("name", "")).startswith("door_g_y_street0")]
