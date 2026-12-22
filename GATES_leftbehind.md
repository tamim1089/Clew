# Gates: left-behind transmitter (written 2026-12-16 20:16, before any side-wall score was read)

Idea: one transmitter stands still at each end of the house; the officer walks on with the receivers. The echo off a side wall and the facing wall behind it then slides along the side wall, so its length and its doors can be drawn.

Each gate needs a saved output file. A gate that fails stays failed here. All values are simulated unless marked.

- L1 Physics: the traced echo follows the formula. On villa A the true side walls stand at least 6 dB (median) over places with no side wall. Fails if under 6 dB.
- L2 Control: the same villa with the inner side walls removed. The same places must drop by at least 6 dB (median). If they do not drop, the echo is not from side walls and the idea is dead.
- L3 Doors: places at a side-wall door read at least 3 dB (median) under the wall next to them.
- L4 Detection: with one fixed rule tuned on villas A and B only, side-wall length found is at least 50% and the false share at most 30% on at least 12 of the 20 villas G1 to G20.
- L5 Baseline: L4 beats today's corner method (found 0.332 to 0.574, false 0.19 to 0.21, fitted on A and B) and a side wall guessed every 5 m, on the same villas.
- L6 Hard villas: L4 repeated with beams, ducts, damp block, metal and 10 dB front-to-back.
- L7 Errors: L4 repeated with 1 cm rms position error, 0.1% drift, and 50 ps rms timing error between the two units.
- L8 No model help: the depth of the facing wall comes from the radar's own map, not from the villa file.
- L9 Prior art: the five closest papers read in full, with the difference written in one sentence each.
- L10 Hardware: one radio that can do it, its price, and how the two units share a clock, with a source.

Known weak points before starting:
1. Both units must share a phase reference. The direct path between them can serve, but a body or a car between them breaks it.
2. The path is longer (20 to 34 m), so the echo is weaker than the wall straight ahead.
3. The ray tracer treats walls as ideal flat mirrors. Real plaster and furniture against the wall lower the echo.
4. A side wall with cupboards against it may show the cupboard.

## Results log

- 20:27, villa A (simulated), two standing spots: L1 as written FAILED. Median 4.9 dB on true places against 4.4 dB elsewhere.
- 20:27, villa A (simulated), a standing spot every metre from -3 to 17. Fixed rule: evidence added over all spots, averaged over 1.25 m of wall, threshold 4.5 robust standard deviations, shortest wall 0.75 m. The threshold was set on villa A's front room.
  - Villa A: drew x 5.95 and x 9.95, each from 0.125 to 4.875 m (true 6 and 10, 0 to 5 m). Found 0.559 of all 17 m, ghost 0. The back room (x 10, 5 to 12 m) was not found.
  - Same villa without inner side walls: nothing drawn. This supports L2, but L2 as written (a 6 dB median drop) has not been scored in that form.
  - Back room without noise: the true wall stands 11 to 60 dB over its row from 9 of 10 spots, so noise hides it.
  - Not independent yet: the rule was set on villa A, and the facing-wall depths 5 and 12 m came from the villa file (L8 open).
- 20:27, inside picture, villa A (simulated, 5 rooms, 20 views, 256 x 144): right pixels 0.614 with the radar model, 0.467 for a guess with no radar. Furniture 0, people 0. Floor, ceiling and end walls are assumed in both.
- 20:30, villa B (simulated), first time this rule saw it, rule unchanged from villa A: drew x 8.00 from 0.125 to 4.125 m (true 8.0, 0 to 6.5 m) and a false piece at x 8.75, 1.0 m long. Found 0.333, ghost 0.200. The older corner method, fitted on B, had found 0.332 and false 0.212, so this is a tie on B. Back room not found. Facing-wall depths were taken from the villa file, and the script treated them as full width (two of them are half width).
- 20:30, doors, villa A (simulated), standing unit 2.6 and 2.85 m, walker 0.7 and 1.1 m, four spots: with noise the side wall reads 5 to 12 dB over its row, too weak for a door test. Without noise the wall at x 6 falls from 67 to 37 dB where the door starts (3.6 m), seen from the spot at -1 m. From the spot at 3 m the echo falls earlier, at 3.0 m, where the metal TV (1.5 to 3.0 m) ends; not explained yet. L3 not scored.
- 20:33, back-room side wall, villa A (simulated), four standing spots, 12 m back wall, front-wall delay added: the echo is 1 to 2 dB over the noise from the best spot (15 m, looking left) and 22 to 41 dB under it, at the median, from the other three. The front-room wall from the same best spot is 24 to 29 dB over the noise. All 21 spots and more power (10, 20, 30 dB) are being tested, with the house without side walls as control.
- 20:34, more transmit power, longer sum (HALF 2.0) and front-wall delay (simulated, rule otherwise unchanged):
  - Villa A found 0.559 at 1 uW per tone, 0.485 at +10 dB, 0.471 at +20 dB, 0.434 at +30 dB, ghost 0. The back room appears only from +20 dB (3.0 of 7 m) and +30 dB (4.9 m), while the front-room pieces get shorter.
  - Villa B found 0.500 at 1 uW, 0.542, 0.552 and 0.635 at +10, +20 and +30 dB, ghost 0, 0, 0.086 and 0.129. Its back-room wall is not found at any power.
  - House without inner side walls: nothing drawn at +20 and +30 dB.
  - So power alone does not fix the method. 1 uW comes from our reading of the unlicensed limit; whether police may use more needs a written TDRA answer.
- 20:34, back-room wall over the noise, villa A, all spots: at most 2 dB, and only from the spots at 2 m and 15 m.
- 20:34, hung unit (standing unit at y -1.8 m, 0.5 and 0.8 m high, inside the garden wall; walker 2.6 and 2.85 m), villa A, four spots, with noise: side walls read 15 to 28 dB over their row, against 5 to 12 dB before. The dips do not match the doors: wall x 10 drops from 23 to 10 dB at 2.0 m (door 1.5 to 2.4, a match), wall x 6 stays at 21 to 22 dB through its door (3.6 to 4.6) from both spots that see it, and dips at 2.75 m where there is no door. L3 not met.

## Frozen for the 20 unseen villas (written 20:34, before any G side-wall scan had started)

- Scan: standing spot every metre from -3 to 17 m, heights 3.0 and 3.4 m, 1 uW per tone, 5 cm steps, clean villas G1 to G20 (not the hard versions).
- Map: `duplex_map.py` soft rule, HALF 2.0, SOFT_T 4.5, minimum piece 0.75 m, front-wall delay on.
- Facing-wall depths and widths come from the villa file. So this tests the side-wall step only (L8 stays open).
- Compared with a guess that puts a side wall every 5 m (L5). Every villa counts.
- Prediction: mean found between 0.25 and 0.50, mean ghost under 0.15, back-room walls mostly missed. L4 needs found 0.50 and false under 0.30 on at least 12 of 20; I expect it to fail.
- 20:35, frozen code for G1 to G20: duplex_map.py sha256 starts d0d04cb45cb22b69; facing walls read from the villa file by auto_rows. The guess of a wall every 5 m scores found 0.706, false 0.500 on villa A and found 0, false 1.0 on villa B. The scan log of G1 was still empty.
- 20:37, hard villas A and B (simulated, all hard features, 20 dB front-to-back, standing spot every metre, heights 2.6 and 2.85 m, frozen rule, facing-wall depths from the villa file, no position or clock error):
  - Hard A: x 5.90 and x 10.05, each 0.125 to 4.875 m. Found 0.559, ghost 0, the same as the easy A. Back room missed.
  - Hard B: nothing drawn. Found 0, ghost 0.
  - Layouts A and B were both seen while the rule was made, so neither counts as a held-out test. L6 not met.
- 20:38, why hard villa B fails (simulated, HALF 2.0, five standing spots):
  - +10, +20 and +30 dB power: found 0 each time, with a false wall at x 4.05 at +10 and +20 dB.
  - Signal alone, against the noise level: B's side wall at x 8 is 19 to 47 dB under the noise from every spot that sees it. Hard A's wall at x 10 is 14 to 23 dB over it from 13 and 15 m, and its wall at x 6 is 11 to 25 dB over it from -1, 1 and 3 m.
  - In B other echoes are up to 40 dB stronger than the wall even with no noise (at 1 m: -7 against -47 dB). So the wall is under the noise and under clutter, and power cannot fix the second.
  - The map used the true garden wall height (2.835 m). Estimate, not tested: two more crossings of a 20 dB damp garden wall cost about 40 dB, which is the size of the gap. Test queued: B again from 3.0 and 3.4 m.
- 20:49, hard villa B again from 3.0 and 3.4 m, above its 2.835 m garden wall (simulated): found 0, false share 1.0 (two false walls, x 2.70 and 6.35). So clearing the garden wall does not fix villa B. The test is confounded: its 0.44 m beam starts at 3.06 m, so these rows look into 45 dB of concrete. Queued after G1 to G20: B without beams at both heights, B without the harder block walls, and B without both. Taking a feature out can also move later random objects.
- 20:49, same scan, signal alone against the noise level: B's side wall at x 8 reads -5.6 dB from the spot at 3 m (-29.5 dB from the lower antennas), -17.5 to -33.3 dB from the other four. Going above the garden wall gained 24 dB at the best spot, and the wall is still under the noise.
- 21:01, L8 rule frozen on villas A and B, before any G villa was run through it: radar_rows.py (JOIN 0.35 m, MINLEN 2.0 m, sha256 starts 39c789707ef736b4). It found 2 of 2 and 3 of 3 facing walls, no false row, worst depth error 3.9 and 9.3 cm. Next: G1 to G20 once, then the side-wall map with these depths (output suffix _r), everything else unchanged.
- 21:05, side walls on the 20 unseen simple villas, frozen rule, 21 standing spots, no position or clock error (simulated, no villa dropped):
  - Facing-wall depths from the radar's own map (radar_rows.py): found 0.557, ghost 0.098 (mean per villa); by length 0.493 of 363 m found, 0.131 of 206 m drawn is false.
  - Depths from the villa file, G1 to G19 (G20 was still running): found 0.570, ghost 0.112. So the radar's own depths cost about 0.01 to 0.02.
  - A wall every 5 m: found 0.029, false 0.961. L5 holds for this comparison; the corner method was not rerun here.
  - L4 asks for found 0.50 with false under 0.30 in 12 of 20 villas: reached in 8. L4 FAILED.
  - My prediction was found 0.25 to 0.50 and ghost under 0.15: found came out higher, ghost as predicted.
  - L8: facing walls found 42 of 52, no false one, worst depth error 8.7 cm. Rule set on A and B, run once on G1 to G20.
- 21:08, few standing spots, rule FROZEN before opening G1 to G20: spots x -1, 4, 11, 16 m; at least 2 spots light a cell; SOFT_T 5.5; everything else as the 21-spot rule (`sim/lab/few_spots.py`). Chosen from 5 spot sets and 4 thresholds on villas A (found 0.412, ghost 0) and B (0.333, ghost 0), so A and B are not held out. 21 spots give 0.559 and 0.500 there. My prediction for G1 to G20: found 0.30 to 0.45, ghost 0.10 to 0.25.
- 21:08, a reader reported a possible bug (pairs with one unit beyond the wall being accepted). Counted over 132,970 accepted pairs on three depths: none. No bug, results stand.
- 21:10, 4 standing spots, frozen rule, single run on G1 to G20 with the radar's own depths: found 0.246, ghost 0.322 (mean per villa), 2 of 20 villas pass. Below my prediction (0.30 to 0.45, 0.10 to 0.25). Four spots do not replace 21.

### Door test, 21:23 (villa A, standing unit 1.2 m behind the front wall line at y -1.8, rows 0.5/0.8 m, walker 1.6/2.0 m, simulated)

- Control: same villa with the side-wall doors bricked up. Read: change in echo along each side wall.
- Wall x 6.0 m, door at y 3.6 to 4.6 m: echo 10.1 dB lower at the door. The same wall also reads 9.2 dB lower at 7 places with no door (y 0.25 to 1.5 m and 3.5 m), each seen from 1 or 2 spots.
- Wall x 10.0 m, door at y 1.5 to 2.4 m: no spot lights the door, so nothing is read there.
- Result: FAILED. A door does lower the echo, but this test cannot say where the door is. Files: `lb` on PC 1, tags A_door2 and A_door2c.
