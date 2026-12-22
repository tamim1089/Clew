# Height tells what a mark is

Join: the lintel finding (mine), the low rows already queued, and the 'not looked' hatching.

Idea: scan each side at head height (2.3 m) and low (0.5 to 1.5 m). At each place and depth:
- echo at both heights: wall;
- echo at 2.3 m, none low: doorway, because the wall above a 2.1 m door still answers;
- echo low, none at 2.3 m: furniture;
- outer door, wall end past the walk: 'not looked'.

Each gives the other: the high row proves a gap is a door, not a wall end; the low rows show the gap. Upstairs needs the same pair on a mast. Heights are compared, not subtracted.

Have now (simulated, G502 east): the doorway sits 5 to 6 dB under its wall at 2.0 m and 0 to 3 dB over or level at 2.3 m, so the two rows differ by 5 to 9 dB, with the low row only 10 cm under the door top.

Expect with 0.5 to 1.5 m rows: difference of 10 dB or more, at least 7 of 10 open doorways found.

Kills it: difference under 6 dB, or furniture fills most doorways, or shut wooden doors (Mole: only 2 to 6 dB under block) read as wall. Shut doors will likely stay 'wall or shut door'.

Cheapest test: run sim/lab/crane_door_rows.py on the queued G502 east low-row scan, yard removed.
