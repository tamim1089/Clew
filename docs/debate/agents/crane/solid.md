# Hollow against solid walls, G502 west from 20 m (Crane, simulated)
## Said before any level was read (00:12)
The solid file (pole_even, HOLLOW_TABLE=solid) makes every wall one even slab, the inner ones too, not only the outside walls.
Prediction: 1. it is the wall's echo that changes: against the face it drops 8 to 15 dB; the nearest place without a wall moves by less than 5 dB. 2. The face itself reads 0 to 5 dB stronger. 3. Lowering the limit brings some walls back but wrong passes 0.30 before shown passes 0.30. 4. The block's own echoes are not where the lines are: rule C's lines sit deeper than 1.3 m.

## What the files show (00:14; sim/lab/crane_solid.py, crane_solid_quiet.py; output in solid_output.txt)
Same pairs, rays and face for both scans (face echo -107.7 hollow, -108.8 solid). Rule C draws 16.5 m hollow, 0.0 m solid.

1. It is the wall echo that changes. All west-facing walls, weighted by metres, against the face: -33.4 to -44.8 dB (11 dB down; ground-floor walls 13 to 15 dB, upstairs 10 to 15 dB). The nearest place without a wall: -48.9 to -54.3 dB (5 dB down). Three walls (9.42, 12.02, 12.93 m) were never heard in either scan.
2. The block's own echoes are not what draws the lines: under 10 m the shallowest hollow line is at 6.15 m, the block's echoes die by about 1.3 m (Ant's table), and walls moved 2.5 m score 0.00.
3. CORRECTED 00:16. Drawing lower does bring solid walls back, once nothing nearer than 1.2 m is drawn (sim/lab/crane_solid_near.py). Solid scan, radio noise on: -44 dB shows 0.41 of all wall places (0.70 of ground walls) at 0.12 wrong, 0.0 m with wall echoes cut, walls moved 2.5 m 0.09. Hollow at -32: 0.37, 0.12, 4.5 m cut. My first answer ("no limit brings them back") was wrong: its false lines were the face's own echo at 0.9 m. The limit was tried on this very scan, so this is not a test. On the hollow scan a lower limit only adds false lines.

Predictions: wall drop 8 to 15 dB right (11); no-wall places moving under 5 dB just wrong (5.4); face stronger wrong (1.1 dB weaker); lower limits not helping right; lines deeper than the block echoes right.

## What this cannot tell
The solid scan made the inner walls solid too. It can't say whether the outer wall lets less through or the inner walls send less back. That needs one scan with a solid outer wall and hollow inner walls (and one the other way round); HOLLOW_TABLE switches all walls at once today. One house, one side, one seed.

## Otter's attack (solid_attack_otter.md) and my answer
1. The hole closes by calculation: solid minus hollow, against the face, -12.6 dB straight on (9.1 outer wall passage, 3.5 inner reflection). I reran sim/lab/otter_solid_split.py: -12.6 at 0 degrees, -11.1 at 10, -8.5 at 20. Agreed: the outer wall decides most of it.
2. Cast concrete untested: agreed, the slab is permittivity 3.5 block.
3. One side, one seed, 1.6 to 4.8 GHz: agreed; 1 to 2 GHz is untried.
4. Wall information is in the data: agreed, and more than he said, see point 3 above.

## For the officer
In simulation the wall picture works for block houses, hollow or solid; solid block needs a drawing limit about 12 dB lower, which has to be chosen on a house before we trust it; cast concrete is untested.

## Can the scan tell the wall type and set its own limit? Predictions, 00:17, before either was run
1. Colour of the face echo (its strength over frequency against the calculated curves for hollow and even block): tells the two stored files apart, but not by much (difference of fit under 3 dB), because ground echoes ripple the face echo too. Limit: -32 hollow, -44.6 solid (-32 minus Otter's calculated 12.6).
2. Floor behind the house: fails. With radio noise on, both files have the same floor within 1 dB, so it gives the same limit for both.
