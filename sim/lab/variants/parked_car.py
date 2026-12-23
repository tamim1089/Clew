# the parked car stays in the street: mode far drops cls "car", so give it another class (box and material unchanged)
assert any(f["cls"] == "car" for f in V.FURNITURE)
V.FURNITURE[:] = [dict(f, cls="parked_car") if f["cls"] == "car" else f for f in V.FURNITURE]
