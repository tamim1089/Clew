# a crouched person under the stair flight (0.6 x 0.6 x 1.0 m, 2 m up the flight)
x0, y0 = V.STAIRS["x"][0], V.STAIRS["y0"]
V.PEOPLE.append(dict(name="P_under_stair", box=(x0 + 0.2, x0 + 0.8, y0 + 2.0, y0 + 2.6, 0.0, 1.0), cls="human", move=(0, 0.005, 0)))
