# things behind the man (front side): street house face 8 m behind the antennas, parked car 5 m behind, both side neighbours kept
B = [w for w in V.BEHIND if w["name"].startswith("plot_")]
for w in V.BEHIND:
    if w["name"] in ("next_w", "next_e"): B.append(dict(w, name="plot_" + w["name"]))
    if w["name"] == "behind_house": B.append(dict(w, name="plot_street_house", at=round(-(V.DIST + 8.0), 3)))
V.BEHIND[:] = B
# class "parked" because the far scan drops class "car"
V.FURNITURE.append(dict(name="street_car", cls="parked", mat="itu_metal", box=(5.0, 9.5, -(V.DIST + 6.8), -(V.DIST + 5.0), 0.3, 1.5)))
