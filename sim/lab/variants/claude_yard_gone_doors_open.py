# Claude: raven_yard_gone.py and doors_open.py together: nothing outside the house, and every door leaf gone, so all inner doorways are open. Diagnosis of the door height question only.
V.BOUNDARY["z"] = (0, 0.02); V.BEHIND[:] = []; V.FURNITURE[:] = [f for f in V.FURNITURE if f["cls"] not in ("gate", "car", "door")]
