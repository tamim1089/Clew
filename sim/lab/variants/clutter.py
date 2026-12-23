# Crow: 30 loose things on the ground floor (boxes, bins, pots, a few of metal), fixed seed; furniture 49 -> 79
g = np.random.default_rng(1017); D = next(w["at"] for w in V.WALLS if w["name"] == "back")
for i in range(30):
    a, b, h = g.uniform(0.2, 0.6), g.uniform(0.2, 0.6), g.uniform(0.2, 0.9); x, y = g.uniform(0.4, 14.0), g.uniform(0.4, D - 1.0)
    V.FURNITURE.append(dict(name=f"clutter_{i}", box=(float(x), float(x + a), float(y), float(y + b), 0.01, float(h)), mat="itu_metal" if i % 5 == 0 else "itu_chipboard", cls="test"))
