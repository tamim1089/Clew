# Crane: one bare inner wall and nothing else but the ground, to see whether our ray model draws a doorway at all. G503's distance and walk. Front side only.
# Wall 4.99 m behind where the house front would be, x 1 to 13 m, 7 m tall, hollow block 10 cm. Open doorways at x 4 to 5 m, shut ones (4 cm wood leaf) at x 8 to 9 m, at 0 to 2.1 m and at 3.5 to 5.6 m.
bare = dict(doors=[], windows=[], rc_s=[], rc_z=[])
front, back = [dict(next(w for w in V.WALLS if w["name"] == n), a=0.0, b=0.0, **bare) for n in ("facade", "back")]      # zero length: the card code reads their places, nothing is built
wall = dict(name="f_x_test", axis="x", at=4.99, a=1.0, b=13.0, z=(0, 7), t=0.1, mat="hollow_block", doors=[(4.0, 5.0), (8.0, 9.0)], windows=[], grp="in", rc_s=[], rc_z=[])
V.WALLS[:] = [front, back, wall]; V.BOUNDARY.update(a=0.0, b=0.0, **bare); V.BEHIND[:] = []; V.PEOPLE[:] = []; V.SHOES[:] = []; V.COLUMNS[:] = []; V.CEILINGS[:] = []
V.FURNITURE[:] = [dict(name=f"door_f_x_test_{i}", box=(8.02, 8.98, 4.97, 5.01, z + .01, z + 2.09), mat="door_wood", cls="door") for i, z in enumerate((0.0, 3.5))]
V.SLABS[:] = [dict(name="slab_stub", z=0.001, rects=[(-24.0, -23.9, -24.0, -23.9)], hole=None)]      # the builder needs one slab and one step: 10 cm stubs in a far corner of the ground
V.STAIRS.update(x=(-23.8, -23.7), y0=-24.0, n=1, run=0.1, rise=0.05)
