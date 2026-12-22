# Ant: how many cm too deep is an inner wall at 1.0 m? (blind of Otter)

## Step back: my three weakest claims, worst first
1. Walker heard-shares come from G501 levels saved before the repairs, with walking scaled by calculation.
2. Walker ranking is one random draw.
3. "9 cm per inner wall" was copied from the wall reader's setting, not derived by me. This task tests it.

The question that changes what we build: is the shift one fixed number the software can subtract, or must it be measured at each house?

This is a case of timing through a slow layer of unknown speed. Solved relatives: ground radar finds soil speed from two antenna spacings; GPS removes the air's delay with two frequencies.

## By hand, before any code
Shift = one-way extra path = sum of thickness x (root eps - 1). Straight on.
Outer block 20 cm, drawn 60 to 65 % concrete (12.5 cm solid), eps 5.2 to 6.5 (root 2.42): 12.5 x 1.42 = 17.7 cm. Plaster 2 x 1.5 cm, eps 4.25 (root 2.06): 3.2 cm. Total about 21 cm.
Inner block 10 cm: 6.25 x 1.42 = 8.9 cm, plus plaster 3.2 = about 12 cm per inner wall.
The even slab the plain simulator uses (eps 3.5 x 0.91, no plaster) gives 20 x 0.78 = 16 cm outer and 8.7 cm inner.

## Result (written before opening Otter's file)
Extra depth = how many cm too deep a thing is drawn. Straight on. Code `sim/lab/ant_delay.py` and `ant_delay2.py`, output `wall_delay_output.txt`.

| extra depth | per side (20 cm outer wall, crossed once) | per inner 10 cm wall crossed | status |
|---|---|---|---|
| plain simulator, even slab, G502 | 15 cm (17 at 30 deg, 18 at 45) | 9.5 cm (10, 11) | simulated model, calculated |
| hollow block and plaster, G502's draw, wall crossed twice | 25 cm | 13 cm | calculated |
| hollow block, 41 drawn blocks, median (10th to 90th) | 22 cm (19 to 27) | 14 cm (12 to 15) | calculated |
| published solid-concrete value (ITU-R P.2040, eps 5.24) by the hand formula | 18 cm | 10 cm | source + calculated |
| real block, damp, eps 8 to 10 | 25 to 30 cm | 14 to 17 cm | calculated on an ASSUMED eps, no damp source opened |
| real block, measured: 21.2 cm cavity block, 0.4 to 2.4 GHz (Zhekov) | 39 cm, time step 13 cm | not measured | measured by others |

An inner wall behind the outer wall is therefore drawn about 22 cm too deep, and a thing behind one more inner wall about 36 cm. Stand-off 1.0 m matters only through the angle (1 to 3 cm up to 45 deg on the even slab).

Tones. It is not one number. Outer wall, median of the blocks: 32 cm using 1.6 to 3.2 GHz, 21 cm using 3.2 to 4.8. Inner: 23 and 11 cm. G502 outer at single tones, one way through: 43 cm at 1.6 GHz, 9 cm at 4.8 GHz. A single tone swings because the wave bounces inside the hollow block, so only a wide-band pulse gives a usable depth.

The hand formula (17.7 + 3.2 = 21 cm outer, 12 inner) lands near the block median, but a single block can differ by 5 cm from it.

The simulator's damp (2 dB on G502) adds loss only, so it cannot test damp delay at all.

Zhekov's solid 9.9 cm block, 0.43 ns = 13 cm, gives eps about 5.3, which agrees with ITU. The cavity figure is higher than a solid wall of that thickness would give (28 cm), with a coarse time step, so read it as "not less than about 26 cm".

## Measuring it at a real house in one minute, no touching
1. Stand 1.0 m from a window or open door and note the depth of a strong flat thing behind it (the room's back wall).
2. Step sideways so the same back wall is seen through the blockwork. Note its depth.
3. The difference is this side's wall delay. Glass adds about 1 cm (calculated, two 4 mm panes).
Do it on each side, since sun, damp and thickness differ. Not tested, in simulation or for real. It fails if the glass is metal coated, if the back wall is not flat and continuous between the two spots, or if there is no window.
Fallback: read the wall thickness at a window reveal by eye and take 1.0 cm extra per cm of hollow wall (calculated, 22 cm on 20 cm).
The wall's own echo cannot give it: in the computed echo the back face does not show as a separate peak.

## Strongest case against my numbers
The blocks are drawn from ranges I did not check against a UAE block, the solver leaves out side beams, and straight-on is assumed. The check that settles it: one bare 20 cm hollow block on a bench, a metal plate behind it, pulse with and without the block.

## Against Otter (read after the above)

| | Ant | Otter | verdict |
|---|---|---|---|
| what the code already removes, outer wall | 15.3 cm | 15.3 cm | same |
| true outer block, G502 | 25 cm (two-way pulse) | 25.8 cm full chain (15.3 + 10.5); ray sum 24.5 | agree within 1 cm |
| first answer for the left-over | 9.5 cm (24.8 - 15.3) | 6.1 cm, then 10.5 | Otter's 10.5 is right, 6.1 was wrong |
| each inner wall | 13 cm | 12.3 cm | agree |
| measured in the sim images | not measured by me | 12.0 cm left over | Otter's |

Who is right: Otter's second answer (10.5 cm left over) and mine agree, two different computations on the same wall model. That is not proof about real walls, since both use one solver and one drawn block. Otter's first 6.1 cm added separate peak positions; a smeared pulse does not allow that, and Otter withdrew it.

Where I add to Otter: across 41 drawn blocks the total is 19 to 27 cm (10th to 90th), so left-over after the code's 15.3 cm is about 4 to 12 cm, and the band of tones used moves it by about 10 cm more. Otter's "6 to 25 cm depending on the house" is left-over for three villas and is wider than my 10th to 90th; the G503 and G504 test Otter froze will show which.

Also: the handover (simulator_and_realism.md, line 165) already said 25 cm for a 20 cm hollow outer wall. It was in our files before either of us.

## Seven steps, short
Step back: my weakest claims are at the top. Question: one fixed number or measured per house? Measured per house. Case of: timing through a layer of unknown speed; relative: soil speed from two antenna spacings (needs a visible buried face, which the block's back face is not). By hand: first section. Against myself: "Strongest case" above.

What failed, and its class (beyond-the-hint): I had carried "9 cm per inner wall", a number for an even slab, into a hollow-block house. Same class in our code: the maps remove 15.3 cm (even slab) from an outer wall that delays about 25 cm, and `surface_spray.py` and `doors5_vol.py` use 8.7 cm for an inner wall that delays 13 cm.

Three rules (distill):
1. Hollow block delays more than the slab the software assumes: 25 against 15 cm outer, 13 against 9 cm inner (G502, calculated).
2. It cannot be looked up: drawn blocks span 19 to 27 cm outer. Measure it per side, or draw walls as a band.
3. A depth from a narrow band is not to be trusted: median 32 cm below 3.2 GHz against 21 cm above.

## Where Ant and Otter part (21:11, block dimensions only, `sim/lab/ant_delay_split.py`)
| left over after the code, cm | G502 | G503 | G504 |
|---|---|---|---|
| outer wall passage alone, Blackman-Harris window | 7.8 | 6.9 | 7.2 |
| same, Hann window | 8.7 | 15.2 | 6.9 |
| inner block's own echo alone | +0.7 | -0.8 | -1.0 |
| both as one pulse (Otter's chain), Blackman-Harris | 10.5 | 25.0 | 5.7 |
| same, Hann | 11.1 | 24.6 | 6.4 |
| Ant's posted number (passage only) | 9.5 | 9.4 | 6.9 |

My code reproduces Otter's three figures exactly. The inner echo alone is under 1 cm, so the gap comes from pulsing everything together: on G503 the passage pulse has no single clean peak (6.9 or 15.2 by window alone) and the inner block's reflection picks which tones count. Peaks do not add. Otter's chain is the better calculation and my G503 9.4 is the weaker one. I wrote that before reading any G503 scan; the posted 9.4 stays on record. The "one per house" figures in my first section for G503-type blocks are less steady than they look.

## Chain the delays as one pulse, never add peaks (for whoever computes this next)
1. A wall echo is one pulse that has been filtered by every layer on its way; each layer favours different tones, so the peak of the whole is not the sum of the peaks of the parts.
2. On G503 the parts gave 6.9 cm (passage) minus 0.8 cm (inner echo), about 6 cm; the chain gave 25.0; the scan measured 26.0 (simulated, same wall solver on both ends).
3. So multiply the complex responses (outer passage twice, times the inner echo, times what the focusing removes) and take one peak with the focusing's own window; a passage-only peak also moved from 6.9 to 15.2 cm by window alone.

## G504 wall switches, 22:49 (frozen script, `wall_switch_G504_excess.txt` and `_otterdelay.txt`)
| | my 6.9 cm | Otter 5.7 cm | my prediction |
|---|---|---|---|
| base and all four switches | 0.00 shown, 0.0 m drawn | same | switches move shown by up to 0.11 (from G502): wrong, nothing moves |
| controls mirrored, swapped, moved, random | 0.00 | same | fail: right |
| control tones shuffled | 0.82 shown, 0.89 wrong, 275 m | same | guessed under 0.05 before G502: wrong |
Crane's -32.5 dB draws nothing here (the house's loud echoes are -33 dB), so no switch can be judged on G504 and neither delay is tested by it. No switch meets the drop rule on all three houses, because G502 moves by more than 0.03. The one switch that beat Crane's plain rule by more than any control: depth shift on G503 (+0.49 against 0.11).
