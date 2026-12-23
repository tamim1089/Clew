# every door leaf gone (all doorways open); gates stay
V.FURNITURE[:] = [f for f in V.FURNITURE if f["cls"] != "door"]
