# Damp walls: ten ideas from five fields (2026-12-22 09:29)
**Status 2026-12-22: tried, does not carry over to another kind of damp.** The reader is not used to correct wall strengths (tables of 11:46 and 11:47 below, calculated).
Open, only after the garden wall rule, in this order:
1. On the first damp practice villa: what a note "cannot tell behind this wall" costs in metres shown and saves in wrong metres. Limit chosen on G501 and G502 only.
2. How many inner wall metres can only be reached through a damp wall? 80 % downstairs are first in line from some side (lead, plans of G501 to G510). If the answer is under 1 %, damp needs no reader.
Question: can the radar read from its own outer wall echo how damp a house is, and say "cannot tell" where the walls behind are too weak?
Why it matters: every dB lost one way in the outer wall costs 2 dB on every echo from inside. The villas draw 0 to 8 dB of damp loss, an estimate without a measured source.
"From memory" = known in that field, no source read for this note.

| No | Field | What they do there | For Clew | Number it could change | What proves it wrong |
|---|---|---|---|---|---|
| 1 | Medical ultrasound (from memory) | read tissue loss from how the echo changes over frequency | read the outer wall's loss from its own echo over 1.6 to 4.8 GHz | error of the loss, from 4 to 7 dB (guess) to about 1 to 3 dB | not a third better than guessing. TESTED below |
| 2 | Astronomy (from memory) | dust makes stars redder; the colour gives the dimming | inner walls must show the tilt of two passes; read the loss from the tilt of the first inner wall | same error, without a model of the outer wall's face | tilt and loss not tied together across drawn hollow blocks |
| 3 | Glaciology (from memory) | loss in ice from echoes of the same bed at several depths | the same inner wall seen from two opposite sides: both echoes together fix the two outer walls' losses | loss per side to about 2 dB, if echoes repeat that well | repeat scatter of wall echoes over 4 dB |
| 4 | Glaciology (from memory) | no bed echo is reported as "no answer", not "no bed" | floor of detection per side: loss read, times two, against the clutter level at each depth; below it "cannot tell" | wrong "no wall" answers in damp houses | walls inside "cannot tell" found as often as outside |
| 5 | Grain trade (from memory) | moisture from the ratio of loss and delay, which hardly depends on density | a damp wall delays more as well as swallowing more; use delay of the back face with the loss | splits "damp" from "thick or dense" | delay moves less than the spread between dry blocks |
| 6 | Grain trade (from memory) | a reference sample is kept dry | the neighbour's garden wall or a sheltered side as dry reference on site | cancels the unknown block, error down to under 1 dB | sides of one house differ more than damp changes them |
| 7 | Soil sensing from satellites (from memory) | low frequencies pass wet soil better | a second look at 0.6 to 1.6 GHz: calculated 3.3 dB less one way than at 3.2 GHz (log, 07:48) | 6.6 dB more echo, against three times coarser depth | gain eaten by the coarser depth on close walls |
| 8 | Soil sensing (from memory) | compare the same spot over days, the change is water | scan twice, or use a stored scan of the same street in dry weather | damp part alone to about 1 dB | small shifts of the walk change the echo as much |
| 9 | Building physics (from memory) | ground damp fades with height, rain damp sits on the weather side | read the loss per antenna height and side; trust rows and sides with the lowest loss more | share of metres shown in damp houses | loss does not differ by height or side in real houses. Our villas draw one value per house, so they cannot test it |
| 10 | Building physics (from memory) | walls dry from the outside in, the wet zone sits inside | treat "only the outer shell wet" as its own case | error for rain-wet walls | a reader without that case does as well. TESTED below: it does not |

Picked: 1 (cheapest, tested), 4 (turns 1 into "cannot tell"), 3 (needs only scans that we make anyway).

## Test of idea 1
**On G501: not possible.** The normal scans take the wall's reflection at 3.2 GHz only, so the outer wall echo holds no back face and no damp. The hollow block option (HOLLOW=1, sim/hollow.py) does hold it. No conclusion on damp may be drawn from the plain outer wall echo of our scans.

**Newer numbers, 11:46, heavier blocks** (webs from the share of concrete, sim/hollow.py since today; 100 walls per case, calculated). The two tables below are for the older, lighter blocks and 200 or 160 walls: do not quote them.
| Damp | guess the mean, middle miss | read from echo strength, middle miss / one in ten | weakest 30 % of walls found |
|---|---|---|---|
| water only adds loss | 5.1 dB | 1.6 / 3.6 dB | 0.93 |
| water also raises the permittivity | 8.1 dB | 2.2 / 5.2 dB | 0.93 |
Echo error 30 dB down. About twice the miss of the older table; half as many walls to learn from explains an unknown part of it. A wall plus ground echo at -25 dB (0.35 to 2.3 m antenna height, first case) does not hurt: 1.4 to 1.7 dB middle miss with it, 1.6 without (sim/lab/damp_hollow_ground.py).

**Newer numbers for another kind of damp than learned, 11:47, heavier blocks** (sim/lab/damp_hollow_cross.py, 160 walls per kind, half to learn, calculated):
| Learned on | read on | middle miss / one in ten | guess |
|---|---|---|---|
| loss only | raised permittivity | 3.9 / 12.4 dB | 6.0 |
| loss only | outer shell wet | 3.6 / 9.6 dB | 3.5 |
| raised permittivity | loss only | 4.3 / 11.3 dB | 7.1 |
| raised permittivity | outer shell wet | 7.2 / 14.0 dB | 6.6 |
| outer shell wet | loss only | 3.6 / 13.0 dB | 3.6 |
| outer shell wet | raised permittivity | 3.7 / 13.6 dB | 3.8 |
| all three | loss only, raised, outer shell | 2.4 / 7.3, 2.5 / 7.3, 5.0 / 8.4 dB | 5.5, 6.4, 3.7 |
Limit at 13 dB, learned on all three: heavy walls called heavy 0.93 to 0.97, light walls called heavy 0.20 to 0.44.
Reading: with an unknown kind of damp the reader is no better than guessing in four of six cases. The warning still finds the heavy walls, but calls 20 to 44 % of the light ones heavy as well. The 13 dB limit was set for the lighter blocks; dry walls of the new ones stand at 10 to 11 dB, close under it.

**On hollow blocks, calculated** (sim/lab/damp_hollow.py: 200 walls per case, sizes drawn as in sim/hollow.py, solved in full, straight on; the reader never sees sizes and is tested on walls it did not learn):
| Damp | guess the mean, middle miss | read from echo strength, middle miss / one in ten | weakest 30 % of walls found |
|---|---|---|---|
| water only adds loss | 4.0 dB | 0.6 / 2.2 dB | 0.95 |
| water also raises the permittivity | 6.6 dB | 1.0 / 2.7 dB | 0.95 |
Echo error 30 dB down. With 20 dB down: 1.0 / 2.6 and 1.3 / 3.4 dB. The strength does not have to be calibrated: from shape alone 0.7 / 2.0 and 1.1 / 3.0 dB.

**Harder: another kind of damp than learned** (sim/lab/damp_hollow_cross.py, 160 walls per kind, half to learn, simpler learner):
| Learned on | read on | middle miss / one in ten | guess |
|---|---|---|---|
| loss only | raised permittivity | 1.5 / 9.0 dB | 4.3 |
| raised permittivity | loss only | 3.6 / 9.5 dB | 5.9 |
| raised permittivity | outer shell wet | 4.8 / 9.0 dB | 4.8 |
| outer shell wet | loss only | 3.2 / 11.8 dB | 3.2 |
| all three | loss only, raised, outer shell | 1.8 / 5.9, 1.5 / 5.1, 2.8 / 5.6 dB | 4.2, 4.8, 3.6 |
Limit at 13 dB, learned on all three: heavy walls called heavy 0.97 to 1.00, light walls called heavy 0.07 to 0.35.

Reading: yes on paper, if the kind of damp is known; with an unknown kind the error triples. As a warning light ("this wall swallows a lot") it misses few heavy walls and gives false alarms on 7 to 35 % of light ones. It is not good enough to correct strengths.
Not checked: real walls, plaster of uneven thickness, waves at an angle, brick or concrete walls, wall ties and pipes, antenna errors that look like a wall's ripple.
Not built: idea 4, the "cannot tell" zones. It needs scans with HOLLOW=1 on damp and dry villas.

## Papers opened for this note
- arXiv 2602.11463 (read in full): network reads permittivity and conductivity of a wall from its echo, 1.4 to 3.4 GHz. Error of conductivity 0.10 to 0.15 against 0.04 to 0.05 for permittivity (normalised square error, simulated). Real test on two brick walls and a door, but the true values of those walls were not known. Conductivity only 0.0001 to 0.01 S/m, ten times below ours (0.117 S/m in G501).
- Frontiers in Materials 2022, 952631 (read through a page extract): brick to air echo -0.35, brick to water-filled soil 0.49, metal = 1, 2 GHz. Water behind the brick, not in it.
- NISTIR 6055 (searched for wet walls): only wood and plywood were soaked, no wet block or brick.
- Blocked, not bypassed: PMC10224462 and PMC7696806 (browser check), core.ac.uk 386141505 (403; a search extract speaks of wetted aerated block at 2.4 GHz, reflection -15.0 dB dry to -5.0 dB wet), Tampere concrete moisture (bot check). The user could fetch these.
