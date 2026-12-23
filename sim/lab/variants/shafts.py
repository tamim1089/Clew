# added: lift shaft with steel car, pipe shaft, two concrete columns, shut cupboard face under the stair, steel stair rail
def put(name, x0, x1, y0, y1, z0, z1, mat):
    V.FURNITURE.append(dict(name="t_" + name, box=(x0, x1, y0, y1, z0, z1), mat=mat, cls="test"))
for n, (x0, x1, y0, y1) in enumerate(((2.0, 3.8, 2.0, 2.1), (2.0, 3.8, 3.7, 3.8), (2.0, 2.1, 2.1, 3.7), (3.7, 3.8, 2.1, 3.7))):
    put(f"lift_{n}", x0, x1, y0, y1, 0.0, 7.0, "itu_concrete")
put("lift_door", 2.45, 3.35, 1.97, 1.99, 0.0, 2.1, "itu_metal")
put("lift_car", 2.2, 3.6, 2.3, 3.5, 0.1, 2.3, "itu_metal")
for n, x in enumerate((10.8, 11.05, 11.3)):
    put(f"pipe_{n}", x, x + 0.11, 2.5, 2.61, 0.0, 7.0, "itu_metal")
put("column_a", 4.8, 5.1, 2.5, 2.8, 0.0, 7.0, "itu_concrete")
put("column_b", 12.8, 13.1, 2.5, 2.8, 0.0, 7.0, "itu_concrete")
put("cupboard", 6.98, 8.58, 0.55, 0.57, 0.0, 1.6, "itu_chipboard")
put("rail", 8.55, 8.59, 0.6, 4.5, 2.6, 2.65, "itu_metal")
