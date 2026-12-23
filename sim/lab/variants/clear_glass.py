# Ant: every window clear single glass instead of metal-coated (house and neighbours)
for w in V.WALLS + V.BEHIND:
    w["windows"] = [(a, b, z0, z1, "itu_glass") for a, b, z0, z1, _ in w.get("windows", [])]
