# every inner block wall becomes a 10 cm gypsum stud wall (two 12.5 mm skins), same place, same doorways
V.CUSTOM["gyp"] = (2.73, 0.025, 0.0125)          # plasterboard eps 2.73, about 0.025 S/m at 3.2 GHz (ITU-R P.2040)
def pieces(w):                                    # the wall's rectangles with its doorways cut out
    for s0, s1, z0, z1 in V.wall_pieces(w):
        yield s0, s1, z0, z1
n = 0
for w in [w for w in V.WALLS if w.get("grp") == "in"]:
    for s0, s1, z0, z1 in pieces(w):
        box = (s0, s1, w["at"] - .044, w["at"] + .044, z0, z1) if w["axis"] == "x" else (w["at"] - .044, w["at"] + .044, s0, s1, z0, z1)
        V.FURNITURE.append(dict(name=f"gyp{n}", box=box, mat="gyp", cls="partition", wall="")); n += 1
V.WALLS[:] = [w for w in V.WALLS if w.get("grp") != "in"]
