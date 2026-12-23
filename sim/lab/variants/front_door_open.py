# the metal front door stands open: its leaf is taken out, everything else stays
assert any(f["name"] == "door_facade_0" for f in V.FURNITURE), "written for G502"
V.FURNITURE[:] = [f for f in V.FURNITURE if f["name"] != "door_facade_0"]
