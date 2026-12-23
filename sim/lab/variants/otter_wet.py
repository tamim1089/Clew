# front garden floor: wet soil on the left, pool water on the right, dry ground kept in the middle as the control
V.CUSTOM["wet_soil"] = (25.0, 0.5, 0.03)
V.CUSTOM["pool_water"] = (77.0, 1.5, 0.05)
V.FURNITURE.append(dict(name="ground_wet", cls="ground", mat="wet_soil", box=(0.0, 5.0, -1.75, -0.65, 0.005, 0.03)))
V.FURNITURE.append(dict(name="ground_pool", cls="ground", mat="pool_water", box=(10.0, 15.0, -1.75, -0.65, 0.005, 0.03)))
