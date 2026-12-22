# Far wall scoring, frozen 23:01 before any far20 file was opened (simulated)
sim/lab/crane_far_score.py sha256 2ba92d181a17e726491d736898e76d3c7c532cd3262e890d6c1f53f7b734356f
Rules A (Claude's wall rule unchanged) and B (far rule) are written in the script's first lines.
Made-up scan with walls placed by me (delay 0, 0.1, 0.2 m): B shown 1.00, wrong 0.04, 0.0 m with walls cut; A shown 0.39 to 0.41, wrong 0.68 to 0.69 (it draws the ping-pong copy). This only shows the code reads what I put in.

## Predictions, ground floor, one side each, shown / wrong
| file (G502) | A | B |
|---|---|---|
| west pole | 0.25 / 0.50 | 0.30 / 0.40 |
| east pole | 0.35 / 0.45 | 0.45 / 0.30 |
| west low | 0.20 / 0.55 | 0.25 / 0.45 |
| east low | 0.30 / 0.50 | 0.35 / 0.40 |
| west drone | 0.10 / 0.70 | 0.10 / 0.60 |
| east drone | 0.10 / 0.70 | 0.15 / 0.60 |
Drone: a flat upright wall mirrors straight back only at its own height, so 4.5 and 6.0 m should see upstairs walls, not the ground floor. Any ground-floor hit there may be an upstairs wall on the same line.

## Against "inner walls get easier from far"
The 14 dB is spreading, and the map already takes spreading out: an inner wall reads the same against the outer wall at 1 m and at 22 m. What is left is less signal over noise, and garden-wall ping-pong copies at 1 and 2 garden depths, which gain the same 14 dB as the walls. A real gain may remain against small clutter, which falls faster than a flat wall (not measured).

## First far file, G502 west pole (23:04, frozen script unchanged, scored once at 23:03; output in far_west_pole.txt)
Checks (sim/lab/crane_far_face.py): face echo falls 26.2 dB from 1.0 m to 22.49 m, mirror law says 27.0 (difference +0.9 dB); face sits at depth 0.00 m; east outer wall (15 m in) shows at -3.69 m (folded, expected -3.74); garden wall echoes at -2.33 to -2.48 m (gap 2.49 m).
Score: A 0.68 shown / 0.50 wrong; B 0.77 / 0.63. Walls moved 1.0 and 2.5 m: 0.00. Wall echoes cut: A still draws 22.1 m, B 16.3 m. Neither passes.
My predictions (A 0.25/0.50, B 0.30/0.40) were far too low on shown.
Fault in B: it took the folded east wall (-2.7 dB against the face) for the garden wall (-9.5 dB), so its ping-pong mask sat at 3.73 m instead of 2.49 m. Frozen, not patched.

## New predictions, written before these files existed, shown / wrong, ground floor
| file (G502) | A | B |
|---|---|---|
| front pole | 0.45 / 0.60 | 0.50 / 0.70 |
| front at 8 m | 0.05 / 0.90 | 0.10 / 0.90 |
| front at 10 m | 0.05 / 0.90 | 0.05 / 0.90 |
At 8 and 10 m a level line passes over the 7 m roof, so no upright wall mirrors back (calculated).

## G502 front pole, scored once (23:08, frozen; far_front_pole.txt)
A 0.51 / 0.43, walls cut 19.9 m. B 0.54 / 0.30, walls cut 1.0 m. Walls moved: 0.00 to 0.01. Predicted A 0.45/0.60, B 0.50/0.70. B's garden-wall estimate 3.07 m is not checked against the gap.

## Upstairs walls (23:11, sim/lab/crane_far_up.py, west pole)
Of A's 7.6 m wrong, 4.2 m are f_y_back0 and f_y_street0; B: 7.5 of 14.9 m. Moved 1.0 or 2.5 m those walls explain 0.0 m; of 22 moves of 0.5 to 3 m none does as well. All upstairs walls: A 4.6 m, B 7.9 m. They are upstairs walls, not luck.

## Rule C, frozen before G501, G503 to G505 far front files (sim/lab/crane_far_c.py sha256 09fa4ab3cf182ec5470267ff77d5fbddbd7a2dbdd3c77804bfaae02b4331bd5d)
Limit -32 dB chosen on G502 west and front pole (tune mode: -34 gives more shown but 9.9 m with walls cut, -30 gives 0.0 m cut but 0.25 to 0.28 shown). Its G502 numbers are practice, not evidence (far_c_practice.txt).
Floor labels not yet run: no low or drone file exists.

## Predictions for the next files, written 23:12 before any of them was on disk (shown / wrong / m drawn with walls cut, both floors)
| file | A | B | C |
|---|---|---|---|
| G502 west fine | 0.32 / 0.20 / 24 | 0.42 / 0.28 / 14 | 0.37 / 0.12 / 4.5 |
| G501 front pole | 0.35 / 0.25 / 20 | 0.40 / 0.30 / 5 | 0.33 / 0.20 / 1 |
| G503 front pole | 0.25 / 0.30 / 20 | 0.28 / 0.35 / 4 | 0.22 / 0.25 / 0 |
| G504 front pole | 0.30 / 0.30 / 20 | 0.35 / 0.35 / 6 | 0.28 / 0.25 / 2 |
| G505 front pole | 0.28 / 0.30 / 20 | 0.30 / 0.30 / 3 | 0.25 / 0.25 / 0 |
By these C passes on G501 only, so I expect it to fail the 3 of 4 line, on the shown share.
