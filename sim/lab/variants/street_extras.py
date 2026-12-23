# Crane: added outside the front face, each at its own x: two 30 cm concrete porch columns (x 8 and 12, 0.7 to 1.0 m out), a balcony slab 1.2 m deep with a metal rail (x 0.5 to 4.5, upper floor), two metal roof tanks
V.CUSTOM["col15"], V.CUSTOM["slab5"] = (5.24, 0.2, 0.15), (5.24, 0.2, 0.05)      # a box has two faces: 30 cm column, 10 cm slab
def put(name, x0, x1, y0, y1, z0, z1, mat):
    V.FURNITURE.append(dict(name="t_" + name, box=(x0, x1, y0, y1, z0, z1), mat=mat, cls="test"))
put("porch_a", 7.85, 8.15, -1.0, -0.7, 0.0, 3.4, "col15")
put("porch_b", 11.85, 12.15, -1.0, -0.7, 0.0, 3.4, "col15")
put("balcony", 0.5, 4.5, -1.2, -0.02, 3.40, 3.50, "slab5")
put("rail", 0.5, 4.5, -1.2, -1.17, 4.45, 4.50, "itu_metal")
put("tank_a", 2.0, 3.2, 1.5, 2.7, 7.05, 8.5, "itu_metal")
put("tank_b", 9.0, 10.2, 1.5, 2.7, 7.05, 8.5, "itu_metal")
