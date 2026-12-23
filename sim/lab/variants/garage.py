# Crane: a shut 2.8 m metal garage door in the front face (x 10.2 to 13) with a car (metal box) behind it, and a 0.8 m metal electric board 3 m inside (x 7.5 to 8.3)
w = next(w for w in V.WALLS if w["name"] == "facade"); w["doors"] = list(w["doors"]) + [(10.2, 13.0)]
for name, box in (("garage_door", (10.22, 12.98, -0.02, 0.02, 0.01, 2.09)), ("garage_car", (10.7, 12.5, 0.6, 5.1, 0.3, 1.5)), ("board", (7.5, 8.3, 3.0, 3.03, 1.8, 2.6))):
    V.FURNITURE.append(dict(name="t_" + name, box=box, mat="itu_metal", cls="test"))       # not cls car: the far scan removes cars
