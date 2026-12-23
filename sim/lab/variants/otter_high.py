# high things on the front, one per lane: balcony rail, ledge, dish, roof tank behind a short parapet
for name, mat, box in (("rail_0.5out_4.5up", "itu_metal", (1.0, 4.0, -0.52, -0.48, 4.45, 4.50)),
                       ("balcony_floor", "itu_concrete", (1.0, 4.0, -0.50, -0.02, 3.45, 3.55)),
                       ("ledge_0.15out_3up", "itu_concrete", (5.0, 8.0, -0.17, -0.02, 3.0, 3.1)),
                       ("dish_0.3out_4up", "itu_metal", (9.4, 10.2, -0.32, -0.30, 4.0, 4.8)),
                       ("parapet", "itu_concrete", (11.0, 13.5, 0.0, 0.2, 7.0, 7.5)),
                       ("roof_tank_5behind", "itu_metal", (11.5, 13.0, 5.0, 6.2, 7.1, 8.3))):
    V.FURNITURE.append(dict(name="high_" + name, cls="high", mat=mat, box=box))
