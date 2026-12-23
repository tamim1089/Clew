# Bat: two more metal fridges 2 m behind the front wall (behind solid block, not window), one chipboard box of the same size as control. G502 front.
for name, x, mat, cls in (("bat_fridge_a", 4.2, "itu_metal", "metal"), ("bat_fridge_b", 8.6, "itu_metal", "metal"), ("bat_chip_box", 0.5, "itu_chipboard", "wardrobe")):
    V.FURNITURE.append(dict(name=name, box=(x, x + 0.8, 2.0, 2.7, 0.0, 1.8), mat=mat, cls=cls))
