# Raven: the house itself gone (walls, slabs, ceilings, columns, furniture indoors, people); garden wall, gates, plot walls, ground stay
V.WALLS[:] = []; V.SLABS[:] = [dict(name="dot", z=0.001, rects=[(7.0, 7.01, 5.0, 5.01)], hole=None)]; V.CEILINGS[:] = []; V.COLUMNS[:] = []; V.PEOPLE[:] = []; V.SHOES[:] = []
V.FURNITURE[:] = [f for f in V.FURNITURE if f["cls"] in ("gate", "car")]
