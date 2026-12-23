# cross wall 8 m in: two 0.7 m doorways 0.4 m apart, one doorway in line with the (now open) front door, a pocket leaf, a second wall 0.5 m behind, a 1 cm steel threshold; one leaf flat on a west-facing wall
W = {w["name"]: w for w in V.WALLS}; c = W["g_x_cross2"]
c["doors"] = list(c["doors"]) + [(0.6, 1.3), (1.7, 2.4), (2.65, 3.65), (5.0, 6.0), (11.9, 12.7)]
c["windows"] = list(c.get("windows", [])) + [(6.0, 6.95, 0.0, 2.1, "door_wood")]
V.FURNITURE[:] = [f for f in V.FURNITURE if f["name"] != "door_facade_0"]
V.WALLS.append(dict(c, name="t_behind", at=c["at"] + 0.5, a=11.0, b=13.6, doors=[(12.3, 13.1)], windows=[]))
def put(name, box, mat): V.FURNITURE.append(dict(name="t_" + name, box=box, mat=mat, cls="test"))
put("threshold", (5.0, 6.0, c["at"] - 0.02, c["at"] + 0.02, 0.0, 0.013), "itu_metal")
put("flat_leaf", (13.26, 13.30, 6.0, 7.0, 0.01, 2.09), "door_wood")
