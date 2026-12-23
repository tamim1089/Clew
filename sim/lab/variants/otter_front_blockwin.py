# every front window filled with block, nothing else
for w in V.WALLS:
    if w["name"] == "facade": w["windows"] = []
