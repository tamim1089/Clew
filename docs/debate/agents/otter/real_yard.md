# Crane's far-wall limit on my map, real yard (G502, simulated)

## Prediction, written 2026-12-22 20:46:33 before any run

Rule: crane_farwall.py (sha256 72f2144ff0d1a774), its arithmetic unchanged. My changes to the input only: side average removed, yard present, and a place counts only where east AND west are both above their own limit (the smaller excess).

- Run A (the one that counts): the far-wall value is read from the same filtered map. Prediction: FAILS, more than 0.20 wrong on both halves. The far outer wall looks the same all along the facade, so removing the side average removes most of it and the limit comes out too low.
- Run B (declared now as a second version): far-wall value read from the unfiltered map, walls from the filtered map. Prediction: the limit is high for filtered walls, so little is drawn, under 0.30 shown.
- Guess: neither passes (0.60 shown at 0.20 wrong or less, on each half).
- Low rows west: the low scan file was traced with the yard and neighbours removed (sim/lab/neon_p5p6_lowrows.py clears V.BEHIND). Prediction: doorway-only mistakes get fewer, total wrong stays above 0.20 on the second half.

## Result: it fails. Nothing is drawn.

All numbers simulated, one villa (G502), 1.0 m. No tuning after the first look. Script sim/lab/otter_farwall.py, output otter_farwall_out.txt. Check first: the script gives Crane's own 0.76 shown, 0.19 wrong on his input.

| run, east AND west | whole walk | first half | second half | walls moved 1.0 and 2.5 m |
|---|---|---|---|---|
| A: far wall from the filtered map | 0.00 shown, 0 m drawn | 0 m | 0 m | 0 m |
| B: far wall from the unfiltered map | 0.00 shown, 0 m drawn | 0 m | 0 m | 0 m |

Shown and wrong are both 0 because nothing is drawn, so the moved-wall control tells nothing. My prediction for A was wrong: I expected many wrong marks.

Same filtered map, one side alone (run A): west 0.52 shown, 0.56 wrong (halves 0.95/0.34 and 0.28/0.73); east 0.17 shown, 0.69 wrong. So on the real yard the far-wall limit does not hold the wrong marks down even before the agreement step.

## Why "both sides" draws nothing

- Each side marks its own face of the wall. West marks sit 0.09 to 0.13 m deeper than the drawn wall centre, east marks 0.11 to 0.12 m on the other side. The two are 0.21 to 0.24 m apart, about one wall thickness. Crane's limit keeps only the tips of the peaks, and the tips do not overlap.
- Even if a wall thickness were allowed, both sides have a mark above the limit in the same column on only 1.9 of 11.2 m on my map (street wall 1.0 m, back wall 0.9 m), and 2.7 m on Crane's no-filter, no-yard input. That is under 0.25 shown. So an allowance alone would not reach 0.60. It was not tried as a score.
- With my old kind of limit (picked knowing the true plan) the agreement shows 0.40 here (0.49 in the older scorer). That number is not one a device could reach.

## Walls the agreement loses for good

Measured on Crane's input, each side's own limit picked knowing the truth (the best a side can do).

| wall | long | from west / from east | both | west only | east only | neither |
|---|---|---|---|---|---|---|
| g_y_step (middle) | 2.5 m | 8.75 / 6.25 m | 0.0 | 2.2 | 0.0 | 0.3 |
| g_y_street0 (long) | 6.2 m | 13.37 / 1.63 m | 3.9 | 0.0 | 0.0 | 2.3 |
| g_y_back0 (back) | 2.5 m | 11.34 / 3.66 m | 2.4 | 0.0 | 0.0 | 0.1 |

Only the middle wall is lost because of the rule: 2.2 m of 11.2. The 2.3 m of the long wall are heard by neither side. "Agree" must therefore not delete one-sided marks. Draw them as one-sided.

## West low rows (scan traced with yard and neighbours removed, so compare with no-yard rows only)

| west alone, far-wall limit, no yard | shown / wrong | wrong with doorways forgiven |
|---|---|---|
| 2.0 + 2.3 m rows, no filter | 0.78 / 0.19 | 0.15 |
| low rows 0.5 to 1.5 m, no filter | 0.67 / 0.21 | 0.21 |
| 2.0 + 2.3 m rows, side average removed | 0.89 / 0.19 | 0.16 |
| low rows, side average removed | 0.65 / 0.69 | 0.69 |

The doorway mistakes do go away (forgiving doorways changes nothing on the low rows). The other wrong marks grow, the second half fails (0.53 shown, 0.34 wrong without the filter), and side-average removal ruins the low rows. West low AND east 2.3 m draws nothing.

## What east low has to bring

1. Hear the middle wall. Today the east side hears 0.0 m of it, at 6.25 m depth.
2. Show at least 0.60 on each half on its own at the far-wall limit. Today 0.33 and 0.19 (0.24 overall, with no wrong mark, on Crane's input). Agreement can never show more than the weaker side.
3. Be traced with the yard, or it says nothing about the real yard.

Next test, not run: agreement allowing one wall thickness (0.2 m, a known building fact), written down and frozen first, tried only after east alone clears item 2.

## Face pairs: a mark counts only as two faces one wall thickness apart

### Declared 2026-12-22 20:51:05, before the run

Real yard, side average removed, G502 east and west, 1.0 m. Each side's marks as before (peak above one limit T, run of 8 columns). Right order, as the coordinator set it: the west mark first, the east mark 0.10 to 0.30 m deeper (west depth). The pair is drawn at its middle. T is picked with the true plan (3 to 60 dB, highest shown at 0.20 wrong or less): a best case.
Controls, at the same T and at their own best T: wrong order (east first), thickness 0.5 to 0.7 m, walls moved 1.0 m.
Kill: right order under 0.49 shown at 0.20 wrong, or wrong order more than a third of right order.

Prediction: the right order DIES. I have already seen (run above) that the west mark sits 0.09 to 0.13 m deeper than the wall centre and the east mark 0.11 to 0.12 m shallower, so the east mark comes first. That is the order named "wrong". Guess: right order under 0.10 shown; the east-first order near 0.4. Because I saw those offsets first, an east-first number is not a clean test on this villa.

### Result: the order as set is DEAD

| picked with the true plan (best case) | shown at 0.20 wrong | drawn |
|---|---|---|
| right order, west first, 0.10 to 0.30 m | 0.00 (no limit works) | 0 m |
| wrong order, east first, 0.10 to 0.30 m | 0.39 (0.15 wrong, limit 26.0 dB) | 5.2 m |
| 0.5 to 0.7 m, either order | 0.00 | 0 m |
| either order, walls moved 1.0 m | 0.00 | none drawn that counts |
| for comparison, same-spot agreement, older scorer | 0.49 | |

Both kill lines are met. The prediction held: the west mark is deeper than the wall centre and the east mark shallower, so east comes first. Read with the order turned round, the pair rule shows 0.39 (first half 0.88 shown, 0.10 wrong; second half 0.12, 0.31), under 0.49, and it was chosen after seeing the offsets on this villa. Its controls are clean: thickness 0.5 to 0.7 m and walls moved 1.0 m give 0.00. The middle wall stays at 0.0 m, because east does not hear it.
Why the order is reversed is not known. It may be that the echo comes from the far side of the hollow block, or that a delay inside is not corrected. Not tested.

## The same with Crane's frozen practice-house limit

### Declared 2026-12-22 20:51:47, before the run

crane_factory.py (sha256 96e000a9690e75ec), -32.5 dB against the outer wall at the same spot, pairs as above, both orders reported. A (the one that counts): walls and outer-wall level both from the filtered map. B: outer-wall level from the unfiltered map.
Prediction: west first draws close to nothing in A and B. East first in A: the filter removes most of the outer wall, the limit ends up far too low, more than 0.20 wrong. East first in B: little drawn, under 0.20 shown. Nothing here passes 0.60.

### Result: DEAD

Check: the script gives Crane's own 0.75 shown, 0.19 wrong on his input. A and B give nearly the same numbers.

| frozen -32.5 dB, real yard, filtered (run A) | shown | wrong | drawn |
|---|---|---|---|
| west first (as set) | 0.00 | 0.78 | 12.5 m |
| east first | 0.47 (halves 0.97 / 0.19) | 0.69 (0.67 / 0.71) | 19.0 m |
| 0.5 to 0.7 m, either order | 0.00 | 1.00 | 4.7 and 11.9 m |
| east first, walls moved +1.0 / -1.0 m | 0.12 / 0.00 | 0.93 / 1.00 | 19.0 m |

The limit set on a yard-free practice house lets through far too much on the filtered real-yard map. My prediction held for both orders in A. For B it was wrong: I expected little to be drawn, and 18.9 m was.
Code: sim/lab/otter_pairs.py, otter_pairs_factory.py, otter_pairs_core.py; output otter_pairs_out.txt.

## Why both sides see the wall too deep

### Written 2026-12-22 20:54:18, before the calculation

The guess (coordinator): our own outer wall's delay is not taken out. Reading the code first: neon_hood_reconstruct.py, focus_side_fullband, already adds 2 x 0.20 m x (sqrt(eps) - cos) to every path, so it is taken out, using a solid-block eps. The simulator draws each wall as a sheet at its centre line and lays the hollow block's reflection and passage on that sheet.
Prediction: the left-over outer delay (true hollow block minus what the code removes) is under 4 cm, so the guess is dead. The rest of the 10 to 12 cm comes from the hollow block's own echo, which returns from inside the block. I already know the measured offsets; the calculation has no free number.

### Result: the guess is DEAD, by 2 cm over the line

All simulated. sim/lab/otter_delay.py, output otter_delay_out.txt. Straight-on, from the simulator's own G502 blocks. No fitted number.

| per side, first inner wall | depth |
|---|---|
| outer block is longer than air by | 21.4 cm |
| the code already removes | 15.3 cm |
| left over from the outer wall | +6.1 cm |
| inner block's own echo, behind its sheet | +0.7 cm |
| calculated total | +6.8 cm |
| measured, middle of six wall-side medians | +12.0 cm |
| each inner wall in front adds (calculated) | +12.3 cm |

6.1 (or 6.8) against 12.0 is more than 4 cm apart. So no correction was run, and neither the agreement nor Crane's limit was rerun.

What holds: the outer wall is only partly taken out, because the code assumes a solid block with eps 3.12 and the drawn block delays 6 cm more. The middle wall seen from the east has the long wall in front of it and lands at +20 cm, against about +12 cm for the first walls, so a crossed wall does push the next one deeper (calculated 12.3 cm, seen about 8).
What is not explained: about 5 cm per side. Angle of incidence and the way the simulator adds delay to a sheet were not checked. The method itself is off by about 3 cm on the outer wall's own echo (measured -3 cm, calculated +0.2 cm).
For a device: the block delay cannot be looked up from a wall type closer than this today. A wall's depth is good to about 0.1 to 0.2 m, deeper for each wall in front.

## The delay again, with the seven thinking steps (order of TEAM.md)

**Weakest claims (step-back), worst first.** 1. "Guess dead": I added two separate peak positions (outer passage, inner echo), and peaks of a smeared pulse do not add. 2. "Agreement loses 2.2 m of the middle wall": one villa, limits picked knowing the truth. 3. "Each inner wall adds 12.3 cm": seen on one wall, about 8 cm.
**The question (question-formulation).** Can the extra depth be known from things an officer knows, to better than 0.1 m? Yes changes the drawing (shift the walls); no changes it too (draw each wall as a 0.2 m band).
**A case of (climb-and-branch).** Delay in an unknown layer biases range. A solved relative, from memory and not re-read: satellite positioning models the air's delay and fits the rest from several views. Here the far outer wall, at a known depth, could play that part.

### By hand, written 2026-12-22 20:56:06, before the next run (the 12.0 cm measurement is already known to me)

Outer block, straight through, thickness x (n - 1): plaster 3.6 cm x 1.16 = 4.2; solid faces 7.9 cm x 1.51 = 11.9; core 12.1 cm with 35 % web, field along the webs, eps 2.85, x 0.69 = 8.4. Total 24.5 cm, code removes 15.3, left 9.2 cm. Plus a few cm for where inside the inner block the echo comes from: **about 11 cm per side**. My earlier 6.1 for the left-over came from the full wave model and is 3 cm under this ray sum.
Prediction for the full chain (outer passage twice times inner echo, one pulse, no adding of peaks): 8 to 12 cm.

### Result of the correction (10.5 cm, output otter_shift_out.txt), one villa, simulated

| | before | after | walls moved 1.0 m |
|---|---|---|---|
| far-wall limit, real yard, both sides | 0 m drawn | 0.21 shown, 0.00 wrong, 2.4 m | 0.00 |
| best-case agreement, limit picked with truth | 0.40 | 0.46 | 0.00 |
| Crane frozen limit, yard removed | 0.75 / 0.19 wrong | 0.75 / 0.15 wrong | 0.00 |

The shift does what it should and no more. It does not rescue the agreement: 0.21 is far under 0.60, because the east side hears too little. My prediction said 0.17 and 0.55; the second was too high. Crane's files are unchanged. I tried to tell Crane directly and could not reach it.

### Strongest case against (adversarial-truth-debate), and the check
The full chain was chosen after the measurement was seen, on one villa, with the same simulator on both ends. The check is a house not yet looked at. No G503 or G504 scan files are in results/neon at 20:57:18. **Frozen now:** first inner walls will read deeper than the plan by about 25 cm on G503 and 6 cm on G504 (G502: 10.5), per side; one inner wall in front, 50 and 18 cm. Kill: measured middle differs by more than 4 cm.
This also says Crane's frozen limit is at risk on G503 for a reason that is not the limit: a mark 0.25 m deep misses his 0.2 m hit window.

### What this changes (distill-frameworks), three rules
1. A wall is read deeper than it is, by 6 to 25 cm depending on the house's blocks (calculated; 10.5 against 12.0 seen on one). An officer cannot know that from the wall type, so draw each wall as a band about 0.25 m wide, or measure the delay in the scan.
2. A two-sided "same spot" test must allow twice that offset. At the far-wall limit it went from 0 to 2.4 m drawn with a 10.5 cm shift.
3. Add delays through the whole chain as one pulse. Adding peak positions gave 6.8 cm where the chain gives 10.5.

## Fair test on G503 and G504, declared 2026-12-22 20:58:17, before their scans exist

sim/lab/otter_factory_delay.py, made read-only, sha256 5015fd6b492f380c4a01472d2372f92b71ac9fcb9c326f556799638060d5291c. Crane's rule imported untouched (96e000a9...). Delay per side, calculated: G503 25.0 cm, G504 5.7 cm. No fitting, nothing from the scan. On G502 the script gives 0.75/0.19 plain, 0.75/0.15 corrected, measured offset 12.0 cm against 10.5.
What an officer would have to know: the make of the outer wall and of the inner block, or a way to measure the delay from outside.
Measured offset: defined in the script (walls with nothing in front, peak from 0.35 m short to 0.65 m past the plan wall).

| prediction | plain shown / wrong | corrected shown / wrong | measured offset west / east |
|---|---|---|---|
| G503 | 0.30 / 0.45 | 0.50 / 0.35 | 26 / 26 cm |
| G504 | 0.55 / 0.30 | 0.56 / 0.29 | 7 / 7 cm |

Kill: measured middle more than 5 cm from the calculated delay on either house.

## G503 scored once with the frozen script, 21:12 (simulated; output otter_G503_out.txt)

| G503 | plain | corrected 25.0 cm | walls moved 1.0 / 2.5 m (corrected) |
|---|---|---|---|
| shown / wrong | 0.00 / 0.11 | 0.49 / 0.11 (halves 0.52 / 0.22 and 0.47 / 0.00) | 0.00 / 1.00 |

Measured offset, walls with nothing in front: west 26.5 cm, east 25 cm, middle of 7 wall-sides 26.0 cm. Calculated 25.0 cm (mine): 1.0 cm apart, holds the 5 cm line. Ant's 9.4 cm is 16.6 cm away.
My predictions: offsets 26 / 26 cm (measured 26.5 / 25). Plain shown 0.30 and wrong 0.45: both wrong (0.00 and 0.11). Corrected 0.50 and 0.35: shown right (0.49), wrong too high (0.11).
Not good enough: 0.49 shown is under Crane's 0.50 line, even corrected. 16.6 m is drawn and only about half of the walls are found.

## Reading the delay from the outer wall's back face

### By hand, 21:16:13, before looking (G502 and G503 are practice)
Front face to back face, in air metres: thickness 0.20 m plus the extra delay. G502 about 0.41 m, G503 about 0.54 m (from the block model). In the map, after the code's own removal, the back face should show near 0.23 m (G502) and 0.32 m (G503) behind the front. A hollow block also echoes from its inner faces, so the strongest peak may be an inner one. And this method sees only the outer wall: the measured offsets (12.0 and 26.0 cm) are larger than the outer left-over (6.1 and 14.8 cm), so I expect it to read short.

### Frozen 21:17:33 (file time of the script), before any G504 scan existed (G504 west landed 21:19:06)
sim/lab/otter_backface.py, read-only, sha256 70d7854d6b7d5f4064a77816e8590e9a93d8e951eb174091ea7dde528a83a2e3.
Rule: median echo profile over all lanes, west and east; the back face is the strongest peak from 0.20 to 0.90 m behind the front peak. Offset A = that distance minus 0.20 m. No constant. On practice A reads +4.0 cm on G502 (measured 12.0) and +19.0 cm on G503 (measured 26.0): short by 8 and 7 cm, so A is already over the 5 cm line on practice.
Offset B = A + 7.5 cm, one number set on those two houses. It is a fit and is labelled so.
Prediction for G504: its drawn outer block gives a small offset (my block-recipe number is 5.7 cm). A within 5 cm: unsure. B reads high and dies.

## G504 scored with both frozen delay rules (22:46, simulated)

The first run of the factory script was stopped with an empty output file, so no number had been seen; it was run again unchanged.

| G504 | result | against the 5 cm line |
|---|---|---|
| calculated delay (mine, 5.7 cm) | measured offset 7.0 cm, 8 wall-sides | 1.3 cm apart, holds |
| Crane's frozen limit, plain and corrected | 0.00 shown, 0.00 wrong, 0 m drawn | the limit draws nothing, delay or not |
| back face A (+13.0 cm) | | 6.0 cm apart, DEAD |
| back face B (+20.5 cm, fitted on practice) | | 13.5 cm apart, DEAD |

The delay calculated from the block recipe held on both houses (25.0 against 26.0, 5.7 against 7.0). Ant's outer-wall-only number was closer on G504 (6.9) and far off on G503 (9.4). Reading the delay from the outer wall's back face is dead. An officer still has no way to get the delay from my work.

## Hidden walls: what the clutter is, and what would separate it

### By hand first (22:50)
Candidates: receiver noise, focusing side lobes, furniture, floor and ceiling, double bounces. A hidden wall minus a double bounce off a found wall is (two-way passage of the wall in front) minus (one more inner echo and one outer echo): |T_in|^2 / (|R_in| |R_out|). The outer passage cancels. Expected: hidden wall about -25 - 19 = -44 dB, double bounce about -25 - 16 = -41 dB, so the bounce is as loud or louder.

### Measured on stored scans (simulated): what the clutter is not
| source | test | effect behind one wall |
|---|---|---|
| receiver noise | noise on/off (otter_clutter_out.txt) | at wall 0.5 dB, beside about 3 dB or less. Not it. Behind two walls noise does fill the wall spot (10 dB), still 23 dB under its surroundings |
| furniture | G502 west low rows with/without (otter_subband_out.txt) | clutter rises 4 dB without furniture, so not the source. Furniture shades the hidden wall by 7 dB (one villa) |
| focusing side lobes in depth | window design, -92 dB | not it |
| floor, ceiling, wall ringing, double bounces | not separated by any stored scan | what is left |

So the clutter is real echoes. By the block models a double bounce is as loud as a hidden wall or louder at 1.6 to 4.8 GHz: hidden minus bounce is -4.0 (G502), -1.1 (G503), -5.4 dB (G504).

### Which new measurement
Ruled out before: straight shots through the house (METHOD 6: the first arrival goes round through doors and windows, levels for 1, 2, 3 walls overlap at 0.8 to 1.5 spreads, 2 needed; four_sides: 3 to 11 % of delays within 3 cm). More power: the clutter is not noise. Front and back: they see other walls, not the same hidden one. More of the same band: same bounces.
**Candidate: a lower band, 1.0 to 2.0 GHz.** A wall in front costs 11.5 / 8.5 / 12.1 dB two ways instead of 18.6 / 17.8 / 20.5 (G502 / G503 / G504, calculated), and hidden minus bounce becomes +2.9 / +6.8 / +2.3 dB (otter_margin_out.txt). Price: depth cells 15 cm instead of 5.

Check on stored G503 scans, low slice against high slice of the band (a test of the calculation, not a new filter). Wall spot against the same spot with the walls moved 1.0 m either way, median level, both sides:
| | full band | 1.6 to 2.6 GHz | 2.6 to 4.8 GHz |
|---|---|---|---|
| one wall in front | +5.5 dB | +15.0 dB | +9.5 dB |
| two or more in front | -1.2 dB | +2.0 dB | +1.3 dB |

Low beats high by 5.5 dB, calculated 5.9. Honest note: my first measure (wall against 0.5 to 1.2 m beside it) gave only +2.4 dB and would have failed; I changed to the moved-wall control after seeing it, because the beside window is not clean. One house. Behind two walls nothing works.

**Smallest scan:** G503 west and east, 1.0 to 2.0 GHz, rows 2.0 and 2.3 m, 1.0 m, garden removed, 401 tones. About 3 to 4 minutes each (G503 traces took 151 to 178 s at the full band).
**Kill line, set now:** one wall in front, wall spot against walls moved 1.0 m, under 12 dB (full band 5.5). Behind two walls no claim.
**Before it can run:** sim/walk_hollow.py and sim/walk.py fix F0 and F1 in the code; they need an environment override. The hollow-block table cache (data/oneside/hollow_<house>_hollow.npz) does not record the band in its key (only a loss slope), so delete or rename it first, or it may silently reuse the 1.6 to 4.8 GHz table. The simulator's antenna pattern does not change with frequency; a real 1 GHz antenna is about twice as big.
Queue line (after the override):
g503_w_lb | 20 | /content/clew | F0=1.0e9 F1=2.0e9 python3 -u sim/lab/neon_hood_test.py G503 west 1.0 40 d100_noext_lb no_ext_bound
g503_e_lb | 20 | /content/clew | F0=1.0e9 F1=2.0e9 python3 -u sim/lab/neon_hood_test.py G503 east 1.0 40 d100_noext_lb no_ext_bound

### What to keep (distill-frameworks)
1. Behind one wall the hidden wall is about as loud as its surroundings (-55 against -50 dB); behind two it is not there (-1 dB over wrong places).
2. The surroundings are real echoes: noise and furniture tests did not remove them.
3. A wall's cost in front falls with frequency (18.6 to 11.5 dB two ways, calculated), so go lower, not louder.

## Hidden walls from the low slice (1.6 to 2.6 GHz): DEAD on practice (22:52, simulated)

Code sim/lab/otter_hidden_lib.py, otter_hidden_set.py; output otter_hidden_set_out.txt. Marks were added only behind walls the frozen rule had drawn. Two limit families (against the house's loud echoes, or against the wall in front), six depths, three gaps: **0 of 36 settings pass**. No setting raises shown by 0.08 on practice while wrong stays under 0.30. The best honest one (house, 16 dB) adds 0.00 / 0.00 / 0.03 shown on G502 / G503 / G504 and pushes joined wrong to 0.64 / 0.39 / 0.30. Most added metres stand where no wall is (G502: all of them).
Nothing was frozen. **G501 and G505 were not opened**, so they stay unseen.
What this says about the +15 dB: it is a middle level at known wall spots against the same spots moved. Picking the walls out without knowing the spots does not work with this slice.

## The real 1.0 to 2.0 GHz scan: the change (22:53)
Diff: docs/debate/agents/otter/lowband.diff (applies with `git apply -p1`; I changed nothing in sim/). F0, F1 and FC from the environment, FC defaulting to the band centre; the block table gets the band in its file name only when the band is not 1.6 to 4.8 GHz.
Check (lowband_check.txt): with nothing set, F0, F1, FC, the tones and the block slope are identical to today, and the stored G503 table is still accepted. With F0=1e9 F1=2e9 the centre is 1.5 GHz.
If FC stayed at 3.2 GHz (read from the code, not run):
- path strengths carry the 3.2 GHz wavelength: all 6.6 dB too weak at 1.5 GHz, so noise would look worse than it is;
- edges are solved at FC: about 3.3 dB too weak against flat faces, with the wrong transition near a shadow line (hollow_rims.py, edge_mix.py);
- sheets and block walls in H_hollow are re-solved at every tone against their FC value, so they stay right;
- V.HB_SIG (block loss set at 3.2 GHz) only enters the solid-wall answer H and is divided out of H_hollow. H itself would be wrong for a low band; use H_hollow only.
Unchanged on purpose: hollow.draw matches the damp loss over 1.6 to 4.8 GHz, so the drawn block is the same physical block in both bands. The antenna pattern has no frequency dependence.
Queue, after applying the diff:
g503_w_lb | 20 | /content/clew | F0=1.0e9 F1=2.0e9 python3 -u sim/lab/neon_hood_test.py G503 west 1.0 40 d100_noext_lb no_ext_bound
g503_e_lb | 20 | /content/clew | F0=1.0e9 F1=2.0e9 python3 -u sim/lab/neon_hood_test.py G503 east 1.0 40 d100_noext_lb no_ext_bound
