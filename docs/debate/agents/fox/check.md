# Fox checks Otter, rows marked solved or ruled out

P1.9.1 | ok | reran sim/lab/otter_yard.py, output identical
P1.9.2 | ok | reran sim/lab/otter_yard.py, output identical; formula gives 2.5 and 7.4
P1.9.3 | ok | reran sim/lab/otter_yard.py, output identical (patch 0.61 to 1.06 m); redid the geometry by hand
P1.9.4 | ok | gaps match the sim/villa.py geometry I dumped
P1.9.5 | ok | redid: path difference 1.08 m, null every 277 MHz, typical case only
P1.9.6 | ok | opened sim/villa.py header; my NIST refit gives 10.9 to 14.9 over our band
P1.9.7 | ok | reran claude_p1_noise.py, 99 % of 255; people margins from Owl not rechecked
P1.9.10 | ok | redid: 15.6 mm at 1 m/s is 16 ms
P1.9.11 | ok | reran sim/lab/otter_yard.py, output identical
P1.9.12 | ok | opened docs/debate/DECISIONS.md; reran claude_p1_window.py
P1.9.14 | ok | standard reciprocity theorem; link not reopened
P1.9.15 | ok | redid with exp(-(4 pi s/lambda)^2): matches
P1.9.19 | weaker | The script output does not list laws or habits; this is Otter's own judgement, keep it as judgement
P1.9.20 | ok | opened docs/debate/DECISIONS.md; reran claude_p1_window.py
P1.10.1 | ok | reran claude_p1_window.py, closet wall -7 and -11
P1.10.2 | ok | reran claude_p1_window.py, all six values match
P1.10.10 | ok | opened docs/debate/DECISIONS.md line 42
P1.10.19 | ok | opened done.txt P1.7.8 and P10.5.14
P1.10.20 | ok | opened ai-bridge/queue.json dead_if lines
P2.1.10 | ok | reran sim/lab/otter_yard.py, output identical (-45 dB at 16 m)
P2.2.2 | ok | redid lambda/8: 8 to 23 mm
P2.2.14 | weaker | Holds as geometry: a pipe lands within a few cm of the face. DECISIONS.md says nothing about pipes, so cite geometry
P2.2.20 | ok | opened the Khartoum paper: 11.5 dB/km at 0.083 km, 21 GHz link; 30 m both ways is 0.7 dB
P2.3.1 | weaker | -92 dB is the taper's side lobe in ideal mathematics. Real echoes behind the face are -26 to -35 dB (Otter's own P2.3.2)
P2.3.2 | ok | reran sim/lab/otter_height.py, output identical (0.42 m, -26 dB with and without yard)
P2.3.3 | wrong | The peaks 0.42 -26, 0.65 -35, 0.82 -49, 0.95 -48 m are not evenly spaced, so they are not shown to be one bounce series and 9 to 13 dB per bounce does not follow. What holds: behind the face we read -26, -35 and -48 dB at those depths
P2.3.14 | ok | sheet steel over 100 dB by slab calculation
P2.3.19 | weaker | Holds as geometry; DECISIONS.md does not mention set backs, so cite geometry
P2.3.20 | ok | redid lambda/8 at 4.8 GHz: 7.8 mm
P2.4.5 | weaker | Holds only as a threshold: the no-yard scan has a -50 dB peak at 1.23 m on row 2.0 (see P2.4.6)
P2.4.6 | weaker | Row 2.0 no-yard scan has a -50 dB peak at 1.23 m, the predicted 1.24 m, and row 2.3 does not. So say: own wall by way of ground is at or under about -50 dB, not absent
P2.4.9 | ok | reran sim/lab/otter_yard.py, output identical
P2.4.13 | wrong | Rests on the same uneven peaks as P2.3.3, so about 10 dB per round is not shown. A slab calculation or a bare wall trace is needed
P2.4.18 | ok | reran sim/lab/otter_yard.py, output identical
P2.4.20 | weaker | Second beam figures hold for 8.75 cm spacing (which spans 26 cm with 4 elements, not 35). A beam straight ahead needs spacing under 6.2 cm; 3.1 cm is needed only for any steering or two way path
P2.5.1 | ok | reran sim/lab/otter_height.py, output identical (1.0 m only); distance drops out of the mirrored path by geometry
P2.5.2 | ok | redid the geometry by hand
P2.5.3 | ok | reran sim/lab/otter_height.py, output identical (2.09 and 4.16 m on both rows; strengths do differ)
P2.5.4 | ok | redid the geometry by hand
P2.5.6 | ok | opened docs/debate/DECISIONS.md (84 dB)
P2.5.7 | ok | reran claude_p1_shield.py
P2.5.10 | weaker | A line past the corner is not an inner wall, but no score script I searched computes metres beyond the wall end; DECISIONS.md only orders it
P2.5.11 | weaker | Outline gate is a rule we could apply; claude_p2_score.py treats 0.5 m behind the face, and I found no score that drops marks deeper than the house
P2.5.18 | ok | reran claude_p1_shield.py: -27 to -47 on the back path, front paths unchanged
P2.6.1 | ok | reran claude_p1_shield.py
P2.6.2 | ok | reran sim/lab/otter_yard.py, output identical; holds only for a plate large against the beam
P2.6.5 | weaker | -20 dB is the flat metal limit (the steel gate line). The script's car row is -24 dB at 3 m
P2.6.6 | ok | opened docs/debate/DECISIONS.md line 42
P2.6.7 | ok | hex's no touching rule in DECISIONS
P2.6.8 | ok | same rule
P2.6.11 | ok | reran sim/lab/otter_yard.py, output identical; redid pattern 12(t/65)^2: 17 and 2.3 dB
P2.6.13 | ok | opened docs/debate/DECISIONS.md circular polarisation paragraph
P2.6.16 | ok | redid the geometry by hand
P2.6.17 | ok | redid the geometry by hand
P2.6.18 | ok | redid the geometry by hand
P2.6.19 | ok | reran sim/lab/otter_yard.py, output identical
P2.6.20 | weaker | True for the 2 m antenna case worked. With the antenna near the ground the path difference is under 9 cm and there are no nulls in band; ground then adds smoothly
P5.1.15 | weaker | recheck: 20 m, reran mole_far_rows.py: numbers match, but they are rows 1.2 and 1.5 m, which look through the garden wall; from the 2.3 and 2.8 m pole the hatch gives -0.4 and -0.3 dB, so it does not show. Flat model, calculated
P5.2.11 | weaker | recheck: 20 m, reran mole_far_rows.py: 15, 11 and 3, 6 match (rows 1.2, 1.5); from the pole an open half is 3.7 dB at 2.3 m and -0.8 at 2.8 m, and the row does not say so
P5.2.12 | weaker | recheck: 20 m, reran mole_far_rows.py: air 15, 11 and glass 5 louder match at rows 1.2, 1.5; at 2.3 and 2.8 m glass is only 2.3 and 0.2 louder and the air half 3.7 and -0.8 weaker
P5.2.15 | ok | recheck: 20 m, reran mole_far_rows.py: washer 0.5 m behind moves the 1.2 m dip 15.0 to 12.7 (2.3 dB), nothing else moves; pole rows unchanged
P5.3.7 | ok | recheck: 20 m, reran mole_far_rows.py: 3.7 dB at 2.3 m, -0.8 at 2.8 m for an open door. Calculated, no floor bounce, not scored on a file
P5.4.2 | ok | recheck: 20 m, reran mole_far_redo.py: open door 3.7 and shut wood 3.1 dB at 2.3 m differ by 0.6, so no pole door call. Calculated; marked test
P5.4.10 | ok | recheck: 20 m, read the sum: 11 cm focused width is for the middle of a 12 m walk (21 cm at its end), against a 10 cm wall. Calculated; marked test
P5.6.4 | ok | recheck: 20 m, reran mole_far_redo.py: steel riser face -5.6 and -5.4 dB at 2.3 and 2.8 m. The 16 dB corner figure was not re-derived here; marked test
P5.1.15 | ok | recheck: 20 m, reran mole_far_redo.py: hatch -0.4 dB at 2.3 m and -0.3 at 2.8 m, matches. Flat model, no noise, no floor bounce
P5.2.11 | ok | recheck: 20 m, reran mole_far_redo.py: open against shut wood 0.6 dB at 2.3 m (3.7, 3.1) and 1.0 dB at 2.8 m (-0.8, -1.8), matches. Flat model
P5.2.12 | ok | recheck: 20 m, reran mole_far_redo.py: air half 3.7 dB weaker and glass 2.3 louder at 2.3 m, both within 1 dB at 2.8 m, matches. Flat model
P5.2.15 | ok | recheck: 20 m, reran mole_far_rows.py: rows 2.3 and 2.8 m read 3.7 and -0.8 dB with and without chair or washer. Flat model
P5.3.6 | ok | recheck: 20 m, reran mole_far_redo.py: open door loses 3.7 dB at row 2.3 m, none at 2.8 (-0.8), shut wood 3.1. Flat model
P4.11.3 | ok | recheck: 20 m, the numbers are those of fox_far_nine_copy.py on the aimed files (-28.5 and -26.3 dB at 2.49 and 1.82 m); the second strip at twice the depth is rule C's setting, not measured here. My own scan sums, so weigh as same-author
P2.4.20 | ok | recheck: 20 m, hand sum: 8.75 cm gives a second beam at 45.6 degrees at 4.8 GHz, none at 3.2 (wavelength 9.4 cm); 4 elements span 26.25 cm; limits are one wavelength and half a wavelength at 4.8 GHz
P2.6.3 | ok | recheck: 20 m, read otter_far_rows.py and its output: -15 (car side 3 m) to -24 dB (block wall 3 m) are the printed copies plus 6 dB for the two equal paths, at 20 dB front to back. Calculated; marked test
P2.6.4 | ok | recheck: 20 m, same sum as P2.6.3: -15 to -24 dB at 3 m behind, 20 dB front to back. Calculated; marked test
P2.6.12 | ok | recheck: 20 m, redone: atan(5/27) 10.5 degrees to the 1 m target, atan(6/27) 12.5 to the floor. Floor bounce lines from the drone not summed; marked test
P5.4.8 | ok | recheck: 20 m, reran things_physics.py: fridge 9.3 to 10.3 dB over block wall at 2.0 m depth, nothing through metal. A near sum, not a 20 m one, and the text says so
P5.4.11 | ok | recheck: 20 m, reran things_physics.py and read mole_things.txt: steel door 8.2 and glass sliding door 5.3 dB louder, shut wood 2.3 to 7.2 weaker in the cited files; the doorway table reaches 8.8, so 7 is not a ceiling
P10.5.17 | ok | recheck: 20 m, reran gecko_far.py at -17 dB (-26 plus 9), 120 s: standing 0.13, sitting and lying 0.00. Noise only, rescaled from 1 m echoes
NOW 04:56, kill numbers written before the run (sim/lab/fox_now.py, aimed G502 west and front, frozen rule of crane_far_v4.py):
P1.8.12 | kill | if 0 antenna places in the two files have a straight line through both east openings, these scans cannot answer the row
P1.2.7 | kill | "short walls are found as often" dies if solid pieces under 1.5 m are shown at less than half the share of longer ones
P1.5.4 | kill | median end error of found runs over 0.5 m
ROUND 3, kill lines written 07:31 before the run (sim/lab/fox_batch.py, street files of G501, G502, G504, G505, frozen crane_far_v4 rule):
P1.2.2 kill of "walls behind others are hidden": walls with 2 or more in front are shown at over half the share of walls with none in front
P1.2.7 kill of "short walls are found as often": pieces under 1.5 m shown at under half the share of longer ones
P1.2.8 kill of "the map sees doorways": doorway places are marked at 0.8 of the solid share or more
P1.2.13 kill of "upstairs is partly seen from the street": upper wall share not over the moved-wall share by 0.1 on 3 of 4 houses
P1.7.15 kill: the true plan's rank among 100 decoys is no better than chance (median rank over houses 25 or worse)
P1.8.11 kill of "a first wall at 6 to 9 m is found": its share under 0.30
P1.8.19 kill of "the deaf side is special to G502": another house with under 0.20 of wall places shown
P1.6.15 sum: two pole rows. Coherent adding gains 10 log10(2) = 3.0 dB in signal over noise, adding strengths about 5 log10(2) = 1.5 dB; difference 1.5 dB, under the 2 dB kill line of the row.
