# Crane: two things behind the first cross wall line, apart along x. Left: a second block wall 1.2 m behind g_x_cross1 (x 0.8 to 3.4), a maid-room pair. Right: a wet-room front on both floors (x 4.4 to 6.4; the bookshelf is taken out): 2 cm tile, two steel pipes, a mirror
w = next(w for w in V.WALLS if w["name"] == "g_x_cross1"); y = w["at"]; assert w["a"] <= 0.8 and w["b"] >= 6.4; V.FURNITURE[:] = [f for f in V.FURNITURE if f["name"] != "bookshelf"]
V.WALLS.append(dict(w, name="g_x_pair", at=y + 1.2, a=0.8, b=3.4, doors=[], rc_s=[], rc_z=[]))
V.CUSTOM["tile"] = (7.07, 0.016, 0.01)
def put(name, x0, x1, y0, y1, z0, z1, mat):
    V.FURNITURE.append(dict(name="t_" + name, box=(x0, x1, y0, y1, z0, z1), mat=mat, cls="test"))
for fl, z, at in (("g", 0.0, y), ("u", 3.5, next(v for v in V.WALLS if v["name"] == "f_x_cross")["at"])):
    put(f"tile_{fl}", 4.4, 6.4, at - 0.08, at - 0.06, z, z + 2.1, "tile")
    for i, x in enumerate((4.6, 6.1)):
        put(f"pipe_{fl}{i}", x, x + 0.1, at - 0.20, at - 0.10, z, z + 3.3, "itu_metal")
    put(f"mirror_{fl}", 4.9, 5.7, at - 0.11, at - 0.09, z + 1.0, z + 2.0, "itu_metal")
