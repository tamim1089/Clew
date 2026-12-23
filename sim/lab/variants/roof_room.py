# added: roof exit room 3 x 3 x 2.4 m above the upper floor, concrete walls
def put(name, box): V.FURNITURE.append(dict(name="t_" + name, box=box, mat="itu_concrete", cls="test"))
put("r_front", (5.0, 8.0, 1.0, 1.2, 7.0, 9.4)); put("r_back", (5.0, 8.0, 3.8, 4.0, 7.0, 9.4))
put("r_left", (5.0, 5.2, 1.2, 3.8, 7.0, 9.4)); put("r_right", (7.8, 8.0, 1.2, 3.8, 7.0, 9.4))
