# Raven: nothing outside the house: street garden wall 2 cm high, plot walls, gates and car out. Ground stays.
V.BOUNDARY["z"] = (0, 0.02); V.BEHIND[:] = []; V.FURNITURE[:] = [f for f in V.FURNITURE if f["cls"] not in ("gate", "car")]
