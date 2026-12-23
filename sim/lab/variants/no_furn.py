# all furniture out, doors and gates stay
V.FURNITURE[:] = [f for f in V.FURNITURE if f["cls"] in ("door", "gate", "car")]
