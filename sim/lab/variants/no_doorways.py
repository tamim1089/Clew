# Fox: ground floor inner doorways bricked up, their wooden leaves out
for w in V.WALLS:
    if w["name"].startswith("g_"): w["doors"] = []
V.FURNITURE[:] = [f for f in V.FURNITURE if not str(f.get("name", "")).startswith("door_g_")]
