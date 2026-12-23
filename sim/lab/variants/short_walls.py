# Fox: the first front cross wall (g_x_cross1) cut into four 0.8 m pieces with free ends
w = next(w for w in V.WALLS if w["name"] == "g_x_cross1"); V.WALLS.remove(w)
for i, s in enumerate((0.5, 2.5, 4.5, 6.5)): V.WALLS.append(dict(w, name=f"g_x_short{i}", a=s, b=s + 0.8, doors=[], windows=[]))
