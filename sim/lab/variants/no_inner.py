# control: all inner walls out, outer walls stay
V.WALLS[:] = [w for w in V.WALLS if w.get("grp") != "in"]
