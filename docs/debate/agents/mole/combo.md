# Mole: flash map (a join of three ideas)

A flat surface only answers an antenna that faces it straight on. We treat that as a problem. It is also a measurement.

For every echo, keep where along the row it flashes, at what depth, on which rows.
- Wall: flashes from straight in front, depth steady.
- Half open door leaf (mirror optics): flashes sideways by R tan(angle). At 2.6 m: 30 degrees is 1.5 m, 45 degrees is 2.6 m (calculated). Offset gives angle.
- Stairs (diffraction grating): front view gives echoes spaced 11 to 25 cm in path (calculated, sim step size). Walls do not repeat like that.
- Shut steel or glass door: flashes straight but 5 to 8 dB over block (calculated).

Each gets what the other lacks: the doorway rule finds the gap, the flash offset says where the leaf went, so a gap plus a matching flash is a door and a gap without one is an arch or a fault.

Expect: leaf angle to about 6 degrees if the flash position is good to 0.25 m (calculated, not simulated).

Kill: the offset flash of a 45 degree leaf is under the clutter at that spot, or random places give such matches as often.

Cheapest test: one G502 front or east trace with three leaves at 30, 45, 60 degrees, against the same trace with them removed; plus the stair from the front, already in the front scan.
