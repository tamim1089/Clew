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

## 20 m control worth knowing (23:22)
sim/lab/crane_far_rows.py: rule C lines with places shuffled along the walk still show 0.25 (west) and 0.19 (front) against 0.37 and 0.38. The 1.02 m line is in the 4 MHz scan too (-38.3 dB, all lanes), so it is not a fold.

## Two faces in one plan, floors apart (sim/lab/crane_far_two.py sha256 049a1beee8ec529e59aba777844cb6045102fca8e6b7bad1a1239044b9794684, frozen 23:42)
Practice smoke run on the old G502 files comes after this line. Predictions for the joined-turns (aim) files, before any is on disk:
- G502 west + front in one plan: shown 0.38, wrong 0.18, 6 m drawn with walls cut.
- With the full echoes behind 6 m: shown changes by 0.05 at most, because walls that deep sit under the -32 dB limit; wrong may rise to 0.25 as deep clutter comes in too.
- Floor from the 6.7 cm sign: of lines called upstairs 0.6 on an upstairs wall; of lines called ground 0.6 on a ground wall.
- G503 front with aim: still fails (shown under 0.30 or wrong over 0.30).

## Unseen G503 front pole, scored once by the auto script (simulated)
A 0.19 / 0.79, cut 24.0 m; B 0.21 / 0.80, 19.0 m; C 0.18 / 0.73, 10.4 m. C FAILS all three lines. Predicted C 0.22 / 0.25 / 0 m: wrong share far off.
From the line depths: 8.4 of 17.5 wrong metres sit 0.5 to 0.75 m behind the face, where the first wall is at 4.99 m; 4.2 m sit at 5.0 m, the hall wall's depth, on lanes with no wall (doorways or past its end); cause of the near lines not found. Without them it would still fail (about 0.58 wrong).

## What the near lines on G503 front are (23:44, simulated; rule untouched)
(a) facade flat at 0.00 m from 0 to 15 m, no step. (b) lines run at u 5.4 to 9.4 m where there is no ground-floor window; level -31.2 to -31.8 dB all along. (c) only kitchen units stand near there, 0.6 m of the walk. (f) no upstairs set-back.
(e) fold: the 1.02 m line of G502 stays at 4 MHz tones; G503 itself has no fine file.
(d) fits: raw close pairs show echoes at 0.38, 0.83, 1.17 to 1.27 m, near 1, 2, 3 round trips in a 0.2 m block of permittivity 3.87 (0.39 m each, some with the ground bounce at 0.14 m on top); the focusing adds 0.19 m of wall delay, so they are drawn near 0.2, 0.6 and 1.0 m. -28 to -34 dB, so just above Otter's -34 bound. Inferred from the spacing; the proof would be one scan with a solid outer block.
Officer's picture: nothing closer than 1.2 m behind the face is drawn as a wall; that strip is shaded "the outer wall's own echo, not looked at". For the next rule, not this one: G503 would still fail without these lines.

## Scorer v3 (00:04, sim/lab/crane_far_v3.py sha256 1023978666c31ec9, frozen before any pole_aim file)
Headline = share of all wall places; face-echo check; private temp folder; share mode for two traces. Old files: shuffled tones draw 0 m on G502 and G503 front; face heard on every pole and drone file; refused on G502 front 8 and 10 m (-16.3 dB against the mirror law), which drew 0.99 wrong before. G503 front is heard at -9.6 dB, only 2.4 dB inside the limit.
(04:30 on 23 December: the 0.18 / 0.73 stands. The lines at 5.07 to 5.16 m are outside the strip and within 0.2 m of the hall wall, so an officer sees them and they can't all be called wrong; docs/debate/claude_g503_count.txt. But they run in 0.89 of the lanes without that wall and 0.70 of the lanes with it, so they are no proof of it (Ibis). Note: walls_cut blanks picture dots within 0.40 m of each wall; the echoes stay in.) G503 front with the strips left out: 0.00 shown of 34.6 m, 1.00 wrong (all depths), not the 0.18 / 0.73 of the first score: its right lines were on the hall wall at 4.99 m, inside the two-garden-depths strip.
Test of share mode: G502 west 8 MHz against 4 MHz: 16.5 and 16.4 m drawn, 16.3 m shared (same rays, so this is not the two-trace test).
Command for the two traces: slot.sh .venv/bin/python sim/lab/crane_far_v3.py share results/neon/raw_hollow_G502_west_far20_pole_aim.npz results/neon/raw_hollow_G502_west_far20_pole_s43_aim.npz
Prediction for that number: 80 % or more shared.

## Freeze: crane_far_v4.py (wall type read from the face echo), 00:20, sha256 f8cbd74fbff4def5..., curves 2dc2e62314892fe1... (all simulated)
Picked: colour of the face echo. Hollow or even block, whichever calculated curve is nearer; limit -32 dB or -44.6 dB (-32 minus the calculated 12.6). Colour trusted only if the face is within 3 dB of the mirror law, else -32.
Dropped: floor behind the house. Two hollow scans give floors of -40.1 and -62.9 dB against the face (23 dB apart), so one margin cannot serve both. My guess that hollow and even block would give the same floor was also wrong (-62.9 and -77.4).
Stored files: G502 west hollow reads hollow, 0.37 shown / 0.12 wrong (same as v3). G502 west even block reads solid, 0.43 / 0.11, walls cut 0.0 m (at -32 it drew nothing). G502 front 0.38 / 0.18. Shuffled tones: face not heard, 0.0 m drawn (tried before the 3 dB guard, which cannot add lines there).
Limits of this: the colour margin is small (misfit 2.8 against 3.3 dB on the even-block file). The curves come from G502's blocks. The 3 dB guard was added after G503 front was first read as solid (28 m of wrong lines).
Raven's case (line just outside the unseen strip, true wall just inside it): NOT JUDGED. The scorer declared that wall unseen, so it cannot call the line wrong or right. G503 front: counted as wrong 1.00 of 15.6 m; not judged 1.00 of 9.1 m.
Predictions, front faces, before the new scans land:
- G503: reads -32 (face weak), shown 0.20 or less, wrong 0.6 or more. Fails.
- G501, G504, G505: each reads hollow or falls back to -32. Shown 0.25 to 0.40, wrong 0.15 to 0.50. At most 1 of the 3 meets 0.30 shown, 0.30 wrong, 5 m walls cut.

## The aimed G502 scans, 03:46 (simulated, practice house; these replace the first G502 far figures above)
Rule C, limit -32 dB, same from v3 and v4. West 0.35 shown, 0.21 wrong, 18.4 m drawn, 7.1 m with walls cut (first scan 0.37 / 0.12 / 4.5). Front 0.30 / 0.23 / 9.1 m / 0.0 m (first 0.38 / 0.18). Both in one plan 0.33 of 60.6 m, 0.21 wrong.
West now misses the 5 m walls-cut line. Controls (far_aim_rows.txt): places shuffled 0.26 and 0.15; walls of G503 to G505 at most 0.11; garden-depth lines 0.00; low half band 0.13 / 0.05, high half 0.04 / 0.00.
Predictions against my own: I had 0.38 shown, 0.18 wrong, 6 m cut for the aimed pair; shown and wrong came out worse (0.33, 0.21).
The unseen houses G501, G504, G505 were not scanned (the Colab machine is gone). v4 stays frozen (f8cbd74f) and its predictions stand for them.

## After Bee's second look, 04:02 (simulated, G502; far_bee.txt, far_drone_v4.txt)
Drone rows 4.5 and 6.0 m with v4 (old trace, no aimed rays): 0.22 of all walls, 0.21 wrong, 3.6 m with walls cut; 0.27 of upstairs walls. (The 5 mm position sentence here is withdrawn, see below.) The -3.69 m fold is gone at 4 MHz (-0.8 to -104 dB).

Withdrawn 04:09: "5 mm position error: west wrong 0.21 to 0.30-0.35, front shown 0.30 to 0.35-0.42, so the score is fragile". My test moved the stored antenna positions; the map builder groups antennas by height rounded to 1 cm and never reads y, so the jump was the rounding (Claude's finding). With the error in the echo itself (docs/debate/claude_pos_error.txt): 5 mm gives 0.34 to 0.36 shown, 0.21 to 0.24 wrong west, 0.30 and 0.23 to 0.24 front; 8 mm west up to 0.33 wrong.

## Before any real scan
The map builder (sim/lab/neon_hood_reconstruct.py) adds up antenna pairs in groups keyed by height rounded to 1 cm. In the simulator every height is exact; a real mast or drone is not, and a 5 mm height error then splits the groups and changes the score (shown 0.35 to 0.31, wrong 0.21 to 0.32 west; 0.30 to 0.38 shown front; simulated, docs/debate/claude_pos_error.txt). Before a measured scan goes in, the program must group antennas by which row they belong to (the row number from the rig), and use the measured height only for the distances. It also never reads y, the way toward the house; a real walk will not be a straight line, so that has to be read too. The frozen files (v3, v4, rule C) are not changed; the fix goes into a new file with its own freeze, checked against the simulated scores first.
Also fix before any real scan (Seal, 04:15, calculated): delays held in single precision err -72 dB at 250 ns, over our -80 dB line; 20 m round trips reach about 250 ns. Count delays from the house front, or use double precision (sim/lab/seal_sums.py).

## 2026-12-23 04:27: what rested on "walls cut"
walls_cut (crane_far_c.py) blanks picture dots within 0.40 m of each true wall. The echoes stay in the data and their skirts stay in the picture. So a low figure does not show the lines came from walls, and a high one does not show they did not. It is not an empty house; no traced empty house is home.
- Choice of -32 dB for rule C ("-34 draws 9.9 m with walls cut, -30 draws 0.0"): that reason does not stand. The limit stays frozen as a choice made on G502, with shown and wrong as its only support.
- The pass line "5 m or less with walls cut": carries no weight, passed or missed. "West aimed now misses it" (7.1 m) is withdrawn as a finding, and so is any pass by front's 0.0 m or the drone's 3.6 m.
- G503 front fails: stands, on shown and wrong (0.18 / 0.73 as first scored), not on the 10.4 m cut.
- Rules A and B fail on the first G502 west file: stands on 0.50 and 0.63 wrong; "A still draws 22.1 m with wall echoes cut" is withdrawn as evidence.
- Even block at -44.6 dB "walls cut 0.0 m": no support. 0.43 shown / 0.11 wrong and moved walls 0.00 / 0.09 remain, on the tuned house.
- "Lower limits on hollow only add false lines": stands only where counted as wrong share, not the 22 to 42 m cut figures.
- My predictions that use "5 m walls cut" (G501, G504, G505): judge them on 0.30 shown and 0.30 wrong alone.
- Second fault: v3 counts a line wrong when its true wall lies in the unseen strip. v4 prints it both ways. It changes no G502 number (no true wall in G502's strips); on G503 front it is 6.5 m.
