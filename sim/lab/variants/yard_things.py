# Fox: a parked car behind the front gate and two metal outdoor units on the front face. cls "test" so the far mode's car filter keeps the car
like = next(f for f in V.FURNITURE if f["mat"] == "itu_metal" and f["cls"] == "metal")
for name, box in (("yard_car", (6.0, 10.5, -1.75, -0.15, 0.3, 1.5)), ("unit_a", (0.5, 1.4, -0.35, -0.03, 2.4, 3.0)), ("unit_b", (11.0, 11.9, -0.35, -0.03, 2.4, 3.0))):
    V.FURNITURE.append(dict(like, name=name, cls="test", box=box))
