# The 1039 rows marked "test", grouped into 27 experiments

Hawk, 2026-12-22 23:50. Rows per minute is rows over card minutes plus one helper's laptop minutes. All minutes are estimates
(one far side is 4 min of card at 8 million rays). Writing each row's own tick is not counted.
"Settles" means the experiment gives the number that the row's own test asks for; a few rows will stay open after it.
Row ids are in test_groups.json. Made and checked by sim/lab/upstairs_groups.py (every test row in exactly one group).
Card total is 618 min. MOVERS and the people part of SENSORPLAN need the PEOPLE files first. Card order by rows per card minute (PEOPLE counts the MOVERS rows it unlocks):
FURNITURE 16 min, PEOPLE 64 min, DOORS 24 min, OUTJUNK 16 min, FEATURES 32 min, SPEED 12 min, MATERIALS 28 min, OUTSWITCH 40 min, SOLVER 90 min, CHANGE 24 min, VILLAS 112 min, LEARN 160 min.
Disk: 1311 MB free here and a far scan file is 8.4 MB (7 measured), so the whole card list (154 files, 1.3 GB) cannot be kept above the 1.2 GB floor without freeing space.

## 1. MOVERS: Moving things added to the people files
83 rows, 1.38 a minute. Wolf. laptop 60 min. Mostly P6.6 (15), P6.7 (14), P6.9 (12).
- Do: Add fan, curtain, lamp, washer, car, walker, tree, cat, dog, toy, turning chair and a walking person as moving points to the PEOPLE files and count false and found marks.
- Tick: the thing is not called a person while sitting people are still found.
- Rule out: its echo stays under the detection line.

## 2. FURNITURE: Furniture sheet
78 rows, 1.28 a minute. Beaver. card 16 min + laptop 45 min. Mostly P5.7 (28), P5.8 (14), P5.10 (8).
- Do: Trace G502 west and front with and without one of each furniture and fitting kind at known spots, and read each piece's level and box.
- Tick: the piece stands above the clutter and is boxed within 0.4 m.
- Rule out: under the clutter on every pole and drone row.

## 3. SENSORPLAN: Where and how to stand, replayed on traced echoes
70 rows, 1.17 a minute. Owl. laptop 60 min. Mostly P3.1 (14), P3.10 (13), P3.2 (9).
- Do: Replay the traced people and wall echoes from 20 m under each way of scanning: places, walk, height, stop time, one or two units, drone, next-place chooser, adding with phase.
- Tick: it beats the even route on found people or walls at equal minutes on a house not used to choose it.
- Rule out: the gain is within the spread between two seeds.

## 4. DOORS: Door sheet
55 rows, 1.02 a minute. Mole. card 24 min + laptop 30 min. Mostly P5.1 (15), P5.2 (10), P5.3 (9).
- Do: Trace G502 three times with its doorways set to different states and kinds (0, 45, 90 degrees, hand gap, sliding, pocket, double, steel, glass, corner, side by side) and score each door once.
- Tick: open or shut is told right for more than 73 % of doors, which is what guessing shut scores.
- Rule out: open minus shut is under 3 dB at the doorway.

## 5. PEOPLE: One people trace at 32 million rays
79 rows, 0.84 a minute. Bat. card 64 min + laptop 30 min. Mostly P6.2 (16), P6.4 (14), P6.10 (13).
- Do: Trace one set of bodies (standing, sitting, lying, floor, bed, kneeling, curled, against walls, upstairs, stairs, balcony, child, large, pairs 0.3 to 2 m) on two houses and run the frozen detector.
- Tick: a found share per pose and place with its range.
- Rule out: the summed echo stays under the detection line from every place.

## 6. PLANMATCH: True plan against 200 rivals
35 rows, 0.78 a minute. Bee. laptop 45 min. Mostly P7.5 (14), P7.6 (12), P1.7 (2).
- Do: Needs hex's yes first: 25 of its rows say the exact-plan track is not allowed yet. Rank the true plan against edited rivals on far echoes of unseen practice houses (known-plan track, marked as such; uses the VILLAS files).
- Tick: the true plan is in the top 5.
- Rule out: it is not in the top 20.

## 7. PRIORS: House habits scored as guesses
34 rows, 0.76 a minute. Gecko. laptop 45 min. Mostly P7.8 (12), P7.7 (6), P4.8 (3).
- Do: Apply each habit (room grammar, walls lining up across floors, every room has a door, gap filling) to the stored wall maps and mark every guessed wall.
- Tick: it adds true metres without raising the wrong share.
- Rule out: it adds false walls, or the habit fails on the plans.

## 8. WALLRULES: Wall-drawing rules on stored far files
44 rows, 0.73 a minute. Crane. laptop 60 min. Mostly P4.3 (11), P4.4 (11), P4.5 (5).
- Do: Score each change to how walls are drawn (run length, summing over places, weighting sides, snapping, end filling, limit set on half the walk) on the far files at home, each frozen first.
- Tick: 0.05 more of the walls shown at no more wrong, on two houses.
- Rule out: no gain, or the wrong share rises.

## 9. OUTJUNK: A yard full of objects, each at its own spot
28 rows, 0.68 a minute. Otter. card 16 min + laptop 25 min. Mostly P2.2 (8), P2.3 (6), P2.1 (5).
- Do: Trace G502 front and west from the 2.3 and 2.8 m poles with one of each street and facade object at its own place along the walk, plus a bare twin, and read each copy at its spot.
- Tick: its copy stays under -34 dB at every inner depth, so it cannot draw a wall.
- Rule out: under -46 dB everywhere: no concern at all.

## 10. FEATURES: Houses with one building feature each spot
48 rows, 0.67 a minute. Mole. card 32 min + laptop 40 min. Mostly P5.6 (14), P4.6 (7), P4.1 (5).
- Do: Trace four G502 copies holding stair kinds, lift, shaft, balcony, porch, garage with car, courtyard, roof room, open plan, niche, beam, column, gypsum wall, pipes and sockets at separate spots.
- Tick: the feature is drawn where it is or shown as not seen, and walls near it score within 0.05.
- Rule out: nothing changes by 3 dB at its spot.

## 11. BAND: Parts of the band and other antennas
20 rows, 0.67 a minute. Lynx. laptop 30 min. Mostly P3.5 (8), P3.6 (4), P1.10 (2).
- Do: Rescore the stored scans with only parts of the 401 tones, other tone orders, and other antenna patterns and tapers.
- Tick: a subset shows more walls or finds more people at equal wrong.
- Rule out: equal or worse.

## 12. SHAKE: Errors and faults injected into stored scans
30 rows, 0.67 a minute. Bat. laptop 45 min. Mostly P3.3 (5), P3.4 (5), P3.8 (5).
- Do: Add pole sway, tilt, drift, position error, phase noise, jitter, gain steps and cable phase to the stored scans and rescore walls and people.
- Tick: the error size the score survives is written down.
- Rule out: no change at twice the expected size.

## 13. OUTREMOVE: Removing the outside from stored far files
37 rows, 0.62 a minute. Raven. laptop 60 min. Mostly P2.7 (13), P2.9 (9), P2.8 (4).
- Do: Run every removal method on the far files (two heights, end-of-walk template, low rank, bright points, seismic multiple removal, rear antenna, sharpness and mirror pairs) and count true and false wall metres.
- Tick: false metres halve at the same true metres on two houses.
- Rule out: under 1 dB less copy, or true metres go as fast as false ones.

## 14. SCORER: Controls and scoring battery
37 rows, 0.62 a minute. Crow. laptop 60 min. Mostly P10.1 (7), P10.3 (7), P4.10 (6).
- Do: Run one set of controls that must fail on the stored results: another house's walls, empty house, shuffled tones and places, average plan, swapped door states and furniture, a second scorer, per-house ranges.
- Tick: the real score beats every control and carries its range.
- Rule out: a control scores as well, so the claim is dropped.

## 15. RADIO: One calculated radio and kit sheet at 22 m
22 rows, 0.55 a minute. Lynx. laptop 40 min. Mostly P3.7 (5), P3.8 (3), P3.5 (2).
- Do: Work out noise, interference, other senders, two units colliding, exposure, smoke loss and the parts budget on one sheet.
- Tick: the margin is positive, or a clear fail with its number.
- Rule out: 10 dB or more under the noise, or not part of the mission.

## 16. READING: One reading session with people
33 rows, 0.55 a minute. Heron prepares, hex runs. readers 30 min + laptop 60 min. Mostly P11.5 (10), P11.6 (8), P11.7 (5).
- Do: Three to five people (hex or an officer) read the screen on a phone for 30 minutes and answer one fixed sheet.
- Tick: every reader answers right.
- Rule out: one wrong reading, so that mark or word is changed.

## 17. AUDIT: One pass over the repo and the way of working
22 rows, 0.55 a minute. Gecko. laptop 40 min. Mostly P10.6 (6), P10.10 (6), P10.7 (4).
- Do: One script and checklist: units in tables, table of every try, GPU queue rules, notes between the two AIs, dead-idea list, steps written down.
- Tick: the check passes by script or by a line in the log.
- Rule out: the item is not needed and the row is struck.

## 18. MATERIALS: Materials and water swapped
24 rows, 0.50 a minute. Fox. card 28 min + laptop 20 min. Mostly P4.1 (3), P8.7 (3), P1.5 (2).
- Do: Trace the G502 west side with inner walls of gypsum, concrete, glass, 20 cm block and tile, then damp walls, wet ground and a water film.
- Tick: the frozen rule still passes (0.50 shown, 0.30 wrong) or the drop is known per material.
- Rule out: under 1 dB change.

## 19. OUTSWITCH: Outside switched off one part at a time
27 rows, 0.45 a minute. Raven. card 40 min + laptop 20 min. Mostly P2.10 (10), P1.4 (3), P2.1 (3).
- Do: Trace the G502 west pole once per change: neighbour out, garden wall moved 1 m or raised to 4 m, side walls out, ground absorbing, wet or bumpy, house out, row higher or farther back, 4 MHz steps.
- Tick: a false line moves or drops as that part predicts, so its cause is named.
- Rule out: the line changes under 3 dB: that part is not the cause.

## 20. DESK: Count on published plans and photos
25 rows, 0.42 a minute. Bee. laptop 60 min. Mostly P7.2 (6), P5.5 (4), P7.3 (4).
- Do: Count the listed features on 30 published UAE villa plans and 30 street or satellite views, and read the two papers and price pages named.
- Tick: the share is found and written with its source.
- Rule out: the habit holds in under half of the plans.

## 21. SENSES: One table for the other sensors
15 rows, 0.38 a minute. Crow. laptop 40 min. Mostly P9.9 (10), P9.10 (4), P9.8 (1).
- Do: Give every other sensor idea one row: what it answers, its noise and clutter at 22 m, weight, smallest test and the number that kills it.
- Tick: it answers one hidden thing with a positive margin.
- Rule out: it has no target, or sits under the noise at 22 m.

## 22. SOLVER: Rays against full wave on simple shapes
40 rows, 0.33 a minute. Ant. card 90 min + laptop 30 min. Mostly P8.8 (10), P8.1 (9), P5.10 (3).
- Do: Run plate, corner, sphere, cylinder, two-face slab, hollow block, hollow wall, wire, bars, mattress grid, window reveal and one room through both the ray tracer and the full-wave solver.
- Tick: the two agree within 3 dB, so that part of our scans can be trusted.
- Rule out: full wave puts the effect under -45 dB: leave it out.

## 23. SPEED: Speed tricks timed
14 rows, 0.33 a minute. Seal. card 12 min + laptop 30 min. Mostly P8.9 (13), P10.7 (1).
- Do: Time fewer rays, every second place, dropping weak paths, reusing paths and batching houses on one stored window.
- Tick: the same score within 0.02 in half the time.
- Rule out: the score moves more than two seeds differ.

## 24. VILLAS: Four unseen houses from every free side
30 rows, 0.21 a minute. Crane (Claude runs the card). card 112 min + laptop 30 min. Mostly P4.7 (7), P4.5 (6), P1.10 (3).
- Do: Trace G501, G503, G504 and G505 from each free side at pole and drone heights with their yards, run the frozen rules once, then one house again with a second ray seed.
- Tick: the number holds across four houses, with its range.
- Rule out: the effect seen on G502 is gone on the others.

## 25. PAGE: Officer screen rebuilt from far results
17 rows, 0.19 a minute. Heron. laptop 90 min. Mostly P11.7 (5), P11.3 (3), P11.4 (3).
- Do: Rebuild the screen from the far results, replay one mission along the walk, and check it by screenshot at 390, 1024 and 1440 px (contrast, print, tap, lost link, old marks).
- Tick: the screenshot or replay meets the row's pass line.
- Rule out: the element cannot be backed by a result and comes off the screen.

## 26. CHANGE: One change at a time: is it in the data
7 rows, 0.16 a minute. Fox. card 24 min + laptop 20 min. Mostly P1.7 (5), P1.1 (1), P2.4 (1).
- Do: Trace G502 with one wall gone, one wall moved 10 cm, a bare room, two rooms and a door, and antennas inside, and subtract the raw data.
- Tick: the change stands above the difference between two seeds.
- Rule out: it does not, so that information is not there.

## 27. LEARN: Learned rules on 20 new houses
17 rows, 0.08 a minute. Hawk. card 160 min + laptop 60 min. Mostly P4.9 (11), P7.7 (3), P1.7 (1).
- Do: Trace 20 new practice houses from two sides, train the learned wall and furniture rules, and test on houses left out.
- Tick: it beats the frozen fixed rule on houses left out.
- Rule out: no better than the fixed rule.

## REAL: Only a real wall can tell (60 rows)
Needs a real device at a real house: recording router and other signals from the street, thermal camera, window laser, magnetometer, position sensors, antenna calibration. Mostly P9.1 (17), P9.4 (13), P3.4 (8), P9.2 (7).

## HEX: Only hex can tell (8 rows)
A decision, a purchase, a permit, a drill with officers, or opening the sealed houses. Mostly P11.3 (2), P3.7 (1), P4.9 (1), P5.11 (1).
