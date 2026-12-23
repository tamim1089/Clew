# Fox: outer shell only. Inner walls (both floors) out; furniture out except gates, the car and the two steel outer doors
V.WALLS[:] = [w for w in V.WALLS if w.get("grp") != "in"]
V.FURNITURE[:] = [f for f in V.FURNITURE if f["cls"] in ("gate", "car") or (f["cls"] == "door" and f["mat"] == "itu_metal")]
