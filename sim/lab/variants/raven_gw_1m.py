# Raven: street garden wall and its gates 1 m farther from the house (front side only)
V.BOUNDARY["at"] -= 1.0
for f in V.FURNITURE:
    if f["cls"] == "gate": x0, x1, y0, y1, z0, z1 = f["box"]; f["box"] = (x0, x1, y0 - 1.0, y1 - 1.0, z0, z1)
for w in V.BEHIND:
    if w["name"] in ("plot_w", "plot_e"): w["a"] -= 1.0
