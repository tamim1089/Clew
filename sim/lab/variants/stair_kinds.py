# added: a narrow second stair in steel (x 11.5 to 12.5) and an L-shaped concrete stair (x 2 to 4.6), both rising from the front
def put(name, box, mat): V.FURNITURE.append(dict(name="t_" + name, box=box, mat=mat, cls="test"))
for i in range(14):
    put(f"steel_{i}", (11.5, 12.5, 0.6 + 0.25 * i, 0.85 + 0.25 * i, 0.0, 0.25 * (i + 1)), "itu_metal")
for i in range(7):
    put(f"l_a{i}", (2.0, 3.0, 0.6 + 0.28 * i, 0.88 + 0.28 * i, 0.0, 0.25 * (i + 1)), "itu_concrete")
    put(f"l_b{i}", (3.0 + 0.28 * i, 3.28 + 0.28 * i, 2.56, 3.56, 0.0, 1.75 + 0.25 * (i + 1)), "itu_concrete")
put("l_landing", (2.0, 3.0, 2.56, 3.56, 1.65, 1.75), "itu_concrete")
