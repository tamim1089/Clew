# one garden thing per lane in front of the facade (front side); box = (x0, x1, y0, y1, z0, z1), y negative is out in the garden
for name, mat, box in (("plate_1m2_0.5out", "itu_metal", (0.5, 1.5, -0.52, -0.50, 0.5, 1.5)),
                       ("gas_bottle_0.3out", "itu_metal", (1.9, 2.2, -0.60, -0.30, 0.0, 0.9)),
                       ("column_0.6out", "itu_concrete", (4.3, 4.6, -0.90, -0.60, 0.0, 2.8)),
                       ("sail_post_1out", "itu_metal", (7.4, 7.48, -1.08, -1.00, 0.0, 2.6)),
                       ("steel_front_0.6out", "itu_metal", (8.4, 9.9, -0.62, -0.60, 0.0, 1.0)),
                       ("cat_1.5out", "human", (10.8, 11.25, -1.65, -1.50, 0.0, 0.25)),
                       ("toy_0.3out", "itu_metal", (12.3, 12.6, -0.60, -0.30, 0.0, 0.3))):
    V.FURNITURE.append(dict(name="yard_" + name, cls="yard", mat=mat, box=box))
