# cross wall 8 m in gets four more shut wood doors: barricaded, person touching behind, hand-wide gap, wardrobe 0.6 m in front
W = {w["name"]: w for w in V.WALLS}; c = W["g_x_cross2"]; y = c["at"]
c["doors"] = list(c["doors"]) + [(1.0, 2.0), (3.0, 4.0), (5.0, 6.0), (7.0, 8.0)]
def put(name, box, mat, cls="test"): V.FURNITURE.append(dict(name=name, box=box, mat=mat, cls=cls))
for n, (a, b) in enumerate(((1.0, 2.0), (3.0, 4.0), (5.0, 5.9), (7.0, 8.0))):
    put(f"door_t_{n}", (a, b, y - 0.02, y + 0.02, 0.01, 2.09), "door_wood", "door")
put("t_mattress", (1.0, 2.0, y + 0.05, y + 0.25, 0.0, 1.9), "mattress")
put("t_cabinet", (1.2, 1.8, y + 0.3, y + 0.8, 0.0, 1.8), "itu_metal")
put("t_person", (3.3, 3.7, y + 0.03, y + 0.28, 0.0, 1.75), "human")
put("t_wardrobe", (7.0, 8.0, y - 1.2, y - 0.6, 0.0, 2.2), "itu_wood")
