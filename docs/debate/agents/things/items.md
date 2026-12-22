# Beaver: P5 and P7 items. Simulated = Sionna/model, calculated = my formulas, source = opened page. Nothing is measured on a real house.

## P5.1 Doorways as objects
P5.1.1 | test | Calculated: an open doorway is 8 to 21 dB weaker than the block wall beside it from the east, 3 to 10 dB from the west. The frozen test scored open doors 0.71 (0.5 is a coin toss, simulated). | docs/debate/agents/things/physics_out.txt ; results/neon/signal_doors_log.md
P5.1.2 | open | Calculated: a gypsum partition echoes -5.6 dB, as loud as the block wall (-6.9 dB), so a doorway in it should step down about as much. Studs are not modelled. | docs/debate/agents/things/layers_out.txt
P5.1.3 | test | West low rows, simulated: the 0.70 m shut door scored 10.7 dB under its wall and beat all 7 solid places; noise only beat 5 of 7. Ras Al Khaimah rules make room doors 0.90 to 1.00 m or wider (source). | docs/debate/agents/things/score_G502_low_east_west.json ; https://mun.rak.ae/wp-content/uploads/Final-Updated-Architectural-Regulation-English-22.05.2026.pdf
P5.1.4 | open | not looked at (G502 has no inner double door; a wider gap should be easier than 0.7 m) | -
P5.1.5 | open | Calculated: 6 mm glass echoes -3.9 dB and double glazing -6.2 dB, louder than or like the wall, so a shut sliding glass door reads as wall by loudness. | docs/debate/agents/things/layers_out.txt
P5.1.6 | open | not looked at | -
P5.1.7 | open | not looked at | -
P5.1.8 | open | not looked at (an arch is an opening; the lintel is curved and nothing models it) | -
P5.1.9 | open | Calculated: a glass door echoes -3.9 to -6.2 dB, so by strength alone it cannot be told from a block wall (-6.9 dB). Another mark is needed. | docs/debate/agents/things/layers_out.txt
P5.1.10 | open | Calculated: a shut steel door echoes about 7 dB louder than the block wall and passes nothing; it reads as a loud piece, not a gap. | docs/debate/agents/things/layers_out.txt
P5.1.11 | open | not looked at (a bathroom door is often 0.7 to 0.8 m; width is not from a source here) | -
P5.1.12 | open | The outer wall is seen from outside, so the front door's place comes from the officer's eyes; the radar was not tested on it. | sim/lab/things_score.py
P5.1.13 | open | not looked at | -
P5.1.14 | open | not looked at | -
P5.1.15 | open | not looked at (no kitchen hatch in any test villa that I opened) | -
P5.1.16 | open | Calculated only in words: thin cloth passes nearly all the signal, so a curtain should read like an open doorway. No number from a source. | -
P5.1.17 | open | not looked at (the second door adds its own echo behind the first; untested) | -
P5.1.18 | open | not looked at (G502 g_x_cross2 has two doors but only front and back scans see it) | -
P5.1.19 | open | not looked at | -
P5.1.20 | open | not looked at | -

## P5.2 Door states
P5.2.1 | test | Pre-registered: an open leaf at 90 degrees leaves a gap. Calculated gap 8 to 21 dB (east). The five-version batch flips every door (v3_doors_open), not yet landed. | docs/debate/agents/things/predictions.md
P5.2.2 | open | not looked at (the leaf lies flat on the side wall and adds its own echo there) | -
P5.2.3 | open | not looked at | -
P5.2.4 | open | not looked at | -
P5.2.5 | test | Calculated: a shut wooden leaf is only 2 to 8 dB weaker than wall. Frozen tests (simulated): shut doors beat solid wall 0.72 of the time on stored runs, and 0.78 on tonight's G502 low rows (4 looks; noise-only 0.27). | docs/debate/agents/things/physics_out.txt ; results/neon/signal_doors_log.md ; docs/debate/agents/things/score_G502_low_east_west.json
P5.2.6 | open | A lock is a few cm of metal at one height; nothing in the sum or the simulator contains it. | sim/lab/things_physics.py
P5.2.7 | open | Calculated: a chipboard face stands level with the wall (wardrobe within 1 dB), so a leaf in front of a wardrobe would read as wall. | docs/debate/agents/things/physics_out.txt
P5.2.8 | open | not looked at | -
P5.2.9 | open | A moving leaf would show on the people radio as motion; the wall radar takes one scan and cannot see it. Not tested. | -
P5.2.10 | open | A door moving during the scan smears its own place only, so the two halves of one scan disagree there. Not tested. | -
P5.2.11 | open | not looked at (the gap is half as wide, 0.7 m or less) | -
P5.2.12 | open | not looked at | -
P5.2.13 | open | not looked at (lift doors are steel: loud, see P5.1.10) | -
P5.2.14 | open | not looked at | -
P5.2.15 | open | not looked at | -
P5.2.16 | open | not looked at; finding a person behind the door is the people radio's job, not this one | -
P5.2.17 | open | not looked at | -
P5.2.18 | open | not looked at (a missing leaf is an open doorway) | -
P5.2.19 | open | not looked at (an outer shutter is metal: nothing gets past it at that window) | -
P5.2.20 | open | My scorer gives a share between 0 and 1, no forced open or shut; the picture should show unknown between the two. No threshold is chosen yet. | sim/lab/things_score.py

## P5.3 Marks of a doorway in the echo
P5.3.6 | solved | Rows above the 2.1 m door head hear the wall over the door, so a doorway shows only from rows well under 2.1 m above the INDOOR floor. UAE floors are often raised (at least 0.9 m in Ras Al Khaimah), and every scan so far has floor level with the yard (test Q7). | results/neon/signal_doors_log.md ; docs/debate/agents/crane/items.md ; sim/walk_hollow.py ; sim/lab/things_plinth.py ; https://mun.rak.ae/wp-content/uploads/Final-Updated-Architectural-Regulation-English-22.05.2026.pdf
P5.3.7 | test | Disputed. Simulated, one house: taking off the 2.3 m row lifts shut doorways 1.63 and 13.4 m deep from 54 and 59 to 100 of 100 solid places (2.0 m row, under the door head: 38 and 59). One deep wall got noisier. Mole (4 houses, near-same rule): no gain. Settle on G503. | docs/debate/agents/things/join_G502_east.json ; sim/lab/things_join_ctrl.py ; docs/debate/agents/mole/items.md
P5.3.1 | test | Calculated gap 3 to 21 dB. Simulated low rows, shut doors: under the wall by 7.5 and 7.1 dB from the east (1.63 and 3.66 m deep), 1.9 and 10.7 dB from the west; noise only gave -3.1 to -0.6 dB. | docs/debate/agents/things/score_G502_low_east_west.json
P5.3.2 | open | not looked at (two free ends bend the wave weakly; no edge-only test was run) | -
P5.3.3 | open | not looked at (a metal frame 5 cm wide is below the simulator's detail) | -
P5.3.4 | open | not looked at | -
P5.3.5 | open | not looked at | -
P5.3.8 | open | Calculated: a solid 40 mm wood leaf echoes -13.0 dB, the simulator's leaf -9.6 dB, 3.4 dB louder; real shut doors may look more open than simulated. | docs/debate/agents/things/layers_out.txt ; docs/debate/agents/things/physics_out.txt
P5.3.9 | open | not looked at | -
P5.3.10 | open | A handle is too small (a few cm) against the 4.7 cm range cell; not modelled. | sim/lab/things_physics.py
P5.3.11 | open | not looked at | -
P5.3.12 | open | The two faces 4 cm apart are under the 4.7 cm range cell, so they merge into one echo whose strength changes with tone. Calculated in the leaf model. | sim/lab/things_physics.py
P5.3.13 | open | Calculated: hollow and solid wooden leaves echo almost the same (-13.4 and -13.0 dB) and differ by 1.2 dB in shadow, too little to tell apart. | docs/debate/agents/things/layers_out.txt
P5.3.14 | open | An open doorway shows the next wall louder and without one leaf's loss (3.8 dB simulator leaf, two ways). Not used by any reader yet. | docs/debate/agents/things/physics_out.txt
P5.3.15 | open | not looked at | -
P5.3.16 | open | Calculated: a shut wooden leaf costs the wall behind 0.8 to 2 dB (real wood), 7.7 dB in the simulator; open against shut may not show in the shadow. | docs/debate/agents/things/layers_out.txt ; docs/debate/agents/things/physics_out.txt
P5.3.17 | open | not looked at (a threshold strip is a few mm high) | -
P5.3.18 | open | not looked at (one polarisation only is simulated) | -
P5.3.19 | open | not looked at | -
P5.3.20 | open | not looked at | -

## P5.4 What imitates or hides a doorway
P5.4.11 | test | Calculated: a shut leaf is only 2 to 8 dB under its wall; the frozen test still let at most 1 door mark in 3 be real (18 of 54, simulated). | results/neon/signal_doors_log.md ; docs/debate/agents/things/physics_out.txt
P5.4.2 | test | Simulated (two versions subtracted, west): the wall behind the side sofa and shoe cabinet (one patch, stretches overlap) lost 8 to 9 dB, as deep as a shut wooden door (0 to 9 dB), so furniture can fake a doorway. My calculation had said 3 dB for foam. Check: a real sofa on a block wall. | docs/debate/agents/things/score_G502_low_east_west.json
P5.4.1 | open | A weak spot in the wall (hollow block, pipe) looks like a gap; the join test is meant to remove spots that every row shares. Not tested on real walls. | sim/lab/things_join.py
P5.4.3 | open | Calculated: a mirror on the wall is metal, about 7 dB louder than the block wall; it reads as a loud patch, not a gap. | docs/debate/agents/things/physics_out.txt
P5.4.4 | open | The outer windows are seen from outside; my scorer leaves out the places behind them. Their effect inside was not tested. | sim/lab/things_score.py
P5.4.5 | open | not looked at (a niche moves the echo back a few cm) | -
P5.4.6 | open | not looked at | -
P5.4.7 | open | Calculated: a wardrobe door echoes within 1 dB of a block wall at the same depth, so it reads as wall and can hide a doorway behind it. | docs/debate/agents/things/physics_out.txt
P5.4.8 | open | Calculated: a fridge echoes about 10 dB louder than the wall at the same depth, so a doorway behind it is hidden and a wall line may be drawn there. | docs/debate/agents/things/physics_out.txt
P5.4.9 | open | not looked at | -
P5.4.10 | open | not looked at (a crossing wall adds echoes at its own depth) | -
P5.4.12 | open | not looked at (ghost walls are Otter's and Raven's work) | -
P5.4.13 | open | not looked at (at the end of an antenna row the picture is thinner; a doorway there is seen by fewer places) | -
P5.4.14 | open | not looked at | -
P5.4.15 | open | not looked at | -
P5.4.16 | open | not looked at | -
P5.4.17 | open | not looked at (two officers on opposite sides give two views of one door) | -
P5.4.18 | open | A wall seen only at a flat angle gives no gap; each side scan sees only walls parallel to it, so inner walls across need front and back. | sim/lab/things_score.py
P5.4.19 | open | Calculated: the simulator's leaf is 3.4 dB louder than a real 40 mm wood leaf seen straight on. The side view was not checked. | docs/debate/agents/things/layers_out.txt
P5.4.20 | open | not looked at | -

## P5.7 Furniture types (calculated: front face at 2 m against a whole wall at the same depth, best of rows 0.5 to 1.5 m)
P5.7.17 | open | Fridge: +10.3 dB over the wall, the loudest large piece after mirrors and washer (calculated). Found places are still chance level. | docs/debate/agents/things/physics_out.txt
P5.7.11 | open | Wardrobe: within 1 dB of the wall (-0.5 to +0.8 dB), so by loudness it cannot be told from a wall (calculated). | docs/debate/agents/things/physics_out.txt
P5.7.1 | open | Sofa: 7 to 16 dB under the wall (calculated); in the simulator its echo alone is 33 dB over noise but only two versions can isolate it. | docs/debate/agents/things/physics_out.txt ; docs/debate/agents/things/score_G502_low_east_west.json
P5.7.7 | open | Bed: 7 to 10 dB under the wall (calculated); two-version echo 30 dB over noise (simulated, west). Not yet found from one scan. | docs/debate/agents/things/physics_out.txt ; docs/debate/agents/things/score_G502_low_east_west.json
P5.7.5 | open | Dining table: its edge is 24 to 32 dB under the wall (calculated); the simulated table echo was 31 dB over noise in a two-version difference. | docs/debate/agents/things/physics_out.txt ; docs/debate/agents/things/score_G502_low_east_west.json
P5.7.4 | open | Coffee table: edge 21 to 29 dB under the wall (calculated), 13 dB over noise in the two-version difference. The weakest piece. | docs/debate/agents/things/physics_out.txt
P5.7.6 | open | Dining chair: a metal chair is 2 to 10 dB over the wall (calculated, lowest row loudest); a wooden one is not calculated. | docs/debate/agents/things/physics_out.txt
P5.7.13 | open | Desk: not calculated (top edge like a table, legs not modelled) | -
P5.7.15 | open | Bookcase: 7 to 11 dB under the wall (calculated, wood shelves empty). Books would change it. | docs/debate/agents/things/physics_out.txt
P5.7.20 | open | Kitchen cabinets: 1.3 dB over to 7 dB under the wall (calculated), so they read as a second wall 0.6 m in front. | docs/debate/agents/things/physics_out.txt
P5.7.19 | open | Washing machine: 4 to 12 dB over the wall (calculated, metal front), loudest at the 0.5 m row. | docs/debate/agents/things/physics_out.txt
P5.7.27 | open | Mirror: 8 to 12 dB over the wall straight on (calculated); it echoes like a mirror, so from a slant it may vanish. | docs/debate/agents/things/physics_out.txt
P5.7.16 | open | TV and stand: stand 31 dB over noise in the two-version difference (simulated); no calculated loudness. | docs/debate/agents/things/score_G502_low_east_west.json
P5.7.18 | open | Oven and cooker: the loudest piece in the simulated difference, 50 dB over noise (west, 0.5 m from the outer wall). | docs/debate/agents/things/score_G502_low_east_west.json
P5.7.2 | open | not looked at (armchair: like a short sofa end, not calculated) | -
P5.7.3 | open | not looked at (floor seating is under 0.4 m high, below the lowest row) | -
P5.7.8 | open | not looked at | -
P5.7.9 | open | not looked at | -
P5.7.10 | open | not looked at | -
P5.7.12 | open | not looked at | -
P5.7.14 | open | not looked at | -
P5.7.21 | open | not looked at | -
P5.7.22 | open | not looked at | -
P5.7.23 | open | not looked at (ceramic and water; no test villa piece) | -
P5.7.24 | open | not looked at | -
P5.7.25 | open | not looked at | -
P5.7.26 | open | not looked at (a metal or water tank would be loud) | -
P5.7.28 | open | not looked at (lies on the floor, no face) | -
P5.7.29 | open | not looked at | -
P5.7.30 | open | not looked at | -

## P5.9 Echo of objects
P5.9.17 | open | Calculated two-way shadow: chipboard 6.3 dB, wood 3.2, sofa foam 3.1, metal all. Simulated west (two versions): side sofa and shoe cabinet patch 8 to 9 dB, mirror 6.2 dB; stretches overlap, so the numbers are not per piece. | docs/debate/agents/things/physics_out.txt ; docs/debate/agents/things/score_G502_low_east_west.json
P5.9.7 | solved | Calculated: sofa foam reflects -16 dB and passes all but 1.5 dB per face, so a foam sofa is nearly clear to the radar. | docs/debate/agents/things/physics_out.txt
P5.9.16 | open | not looked at (the floor corner is in my sums, the wall corner is not) | -
P5.9.1 | open | Calculated: a metal frame chair stands up to 10 dB over the wall; frames inside soft furniture are not in the simulator. | docs/debate/agents/things/physics_out.txt
P5.9.2 | open | not looked at (springs are wire; the mattress material here has none) | -
P5.9.3 | open | Screws and hinges are a few cm; not in the sums or the simulator. | sim/lab/things_physics.py
P5.9.4 | open | Calculated reflection of a wood board: -13 dB solid wood, -9 dB chipboard. Whole pieces in P5.7. | docs/debate/agents/things/physics_out.txt
P5.9.5 | open | Calculated: a 6 mm glass top reflects -3.9 dB but lies flat, so a low antenna sees only its edge. | docs/debate/agents/things/layers_out.txt
P5.9.6 | open | Calculated: marble reflects -5.1 dB; a flat marble top shows its edge only from 1 m out. | docs/debate/agents/things/physics_out.txt
P5.9.8 | open | not looked at | -
P5.9.9 | open | Water reflects strongly (calculated about -2 dB, permittivity near 77); a tank or aquarium would read as metal. Not in any villa. | -
P5.9.10 | open | A flat face sends the wave back like a mirror, loud only when seen straight on (calculated, and the simulator's mesh faces do the same). | sim/lab/things_physics.py
P5.9.11 | open | not looked at | -
P5.9.12 | open | not looked at (legs are thin rods; not modelled) | -
P5.9.13 | open | not looked at | -
P5.9.14 | open | not looked at | -
P5.9.15 | open | The floor below a face adds a corner echo that my sums include; it is why low rows hear beds and sofas better. | sim/lab/things_physics.py
P5.9.18 | solved | Calculated: behind a foam sofa the wall looks about 5 cm deeper, behind a mattress about 23 cm, because the wave slows inside them. | docs/debate/agents/things/physics_out.txt
P5.9.19 | open | not looked at | -
P5.9.20 | open | not looked at | -

## P5.10 Ways to recognise an object
P5.10.5 | open | Calculated: a sofa is 8 dB louder at the 0.5 m row than at 0.8 to 1.5 m, a fridge is the same on every row; row-to-row change hints at height. Not tested. | docs/debate/agents/things/physics_out.txt
P5.10.19 | test | The single low scan found 2 of 18 pieces within 0.4 m, the same as chance (2.2), so objects against walls and in the open are both still missed. | docs/debate/agents/things/score_G502_low_west_only.json
P5.10.20 | open | Pieces in the middle of the room (chair, table) are among the few found by the face rule, at chance level (5 of 18, chance 3.8). | docs/debate/agents/things/score_G502_low_west_only.json
P5.10.18 | open | not looked at | -
P5.10.1 | open | not looked at (needs a size from the echo first) | -
P5.10.2 | open | not looked at | -
P5.10.3 | open | Each side scan sees one face of each piece; no four-side run yet. | -
P5.10.4 | open | Calculated shadows 3 to 6 dB for chipboard and foam; simulated 1.6 to 8.7 dB with pieces overlapping, so one shadow does not give one outline. | docs/debate/agents/things/score_G502_low_east_west.json
P5.10.6 | open | not looked at | -
P5.10.7 | open | not looked at (leg resonance not modelled) | -
P5.10.8 | open | not looked at | -
P5.10.9 | open | Room habits may only rank two readings of one echo, not draw a piece the radar did not hear (brief rule; not coded). | docs/debate/agents/BRIEF.md
P5.10.10 | open | not looked at | -
P5.10.11 | open | not looked at | -
P5.10.12 | open | not looked at | -
P5.10.13 | open | not looked at | -
P5.10.14 | open | not looked at | -
P5.10.15 | open | not looked at | -
P5.10.16 | open | not looked at | -
P5.10.17 | open | not looked at | -

## P5.11 Scoring and proof
P5.11.20 | open | Sealed houses G401 to G440 were not opened. | docs/debate/agents/BRIEF.md
P5.11.5 | open | My door scores use the true wall lines and say so; no door score with found walls has been made. | sim/lab/things_score.py
P5.11.14 | solved | Confirmed by the frozen test: only two test villas have open doors. | results/neon/signal_doors_log.md
P5.11.15 | test | v3 flips every door, so each door is scored both open and shut once; not landed yet. | docs/debate/agents/things/predictions.md
P5.11.16 | solved | The scorer writes chance beside each score: the same marks with pieces moved 1.5 m, doors moved 1.5 m, and a noise-only run. | sim/lab/things_score.py
P5.11.1 | open | The scorer counts furniture within 0.4 m but scores doorways by share of solid places, not found or missed at 0.4 m. | sim/lab/things_score.py
P5.11.2 | test | Open against shut needs the same door both ways: the v3 flipped batch is pre-registered for exactly that. | docs/debate/agents/things/predictions.md
P5.11.3 | open | Not decided how an unknown is counted; my scorer forces no verdict. | sim/lab/things_score.py
P5.11.4 | open | not looked at | -
P5.11.6 | hex | Should a piece count when its box is within 0.4 m, its front face is on it, or 50 % overlaps? Both sides pooled, the face rule finds 4 of 18 (luck 3.2), the box rule 2 (luck 1.8). | docs/debate/agents/things/score_G502_low_east_west.json
P5.11.7 | open | No type is output yet, so nothing can be scored for type. | sim/lab/things_score.py
P5.11.8 | open | No size is output yet. | sim/lab/things_score.py
P5.11.9 | hex | Should small pieces (under 0.3 m) be left out of the score? Today all 18 count. | docs/debate/agents/things/score_G502_low_east_west.json
P5.11.10 | hex | Should the score weigh pieces by danger (places to hide)? Today each counts the same. | sim/lab/things_score.py
P5.11.11 | hex | Should pieces hidden behind others be left out? Today they count. | sim/lab/things_score.py
P5.11.12 | solved | G502 ground floor has 18 furniture pieces in the scorer (the mirror included). | docs/debate/agents/things/score_G502_low_east_west.json
P5.11.13 | solved | Only two of G502 to G505 have open doors, so open-door scores rest on two villas. | results/neon/signal_doors_log.md
P5.11.17 | open | Calculated only: the simulator leaf is 3.4 dB louder than a 40 mm wood leaf straight on; no yard test yet. | docs/debate/agents/things/layers_out.txt
P5.11.18 | open | No real door has been measured from outside. | -
P5.11.19 | open | No real sofa has been measured through a block wall. | -

## P5.6 Stairs and links between floors
P5.6.1 | test | Real stairs seen from their front have a riser at antenna height that sits 0.28/riser deeper per metre of height: 1.1 m for the sim's 0.25 m steps, 1.6 m for 0.175 m code steps (calculated). The sim's steps are full boxes with riser faces, so the queued front scans can test it (Mole's comb). | docs/debate/agents/things/paper.md ; sim/e3_scene.py box_quads
P5.6.6 | test | The step comb has corners 0.37 m apart for 0.28 m treads and 0.25 m risers, and 4.7 cm range cells can split them (calculated). Test: Mole's comb on the front low rows with and without stairs; kill if the true stair is not in the best 10 %. | sim/lab/mole_stair_find.py ; docs/debate/agents/things/predictions_front.md
P5.6.4 | open | not looked at (steel stairs would be louder and ring) | -
P5.6.5 | open | not looked at | -
P5.6.7 | open | The simulator has no slab under its steps, so a slanted slab has no number. | sim/villa.py
P5.6.2 | open | not looked at | -
P5.6.3 | open | not looked at | -
P5.6.8 | open | not looked at | -
P5.6.9 | open | not looked at | -
P5.6.10 | open | not looked at | -
P5.6.11 | open | not looked at (the wall beside the stairs is heard from the side; not separated from the step echo) | -
P5.6.12 | open | Where the lowest step is heard is the stair's start; needs the front or back scan. | sim/villa.py
P5.6.13 | open | not looked at | -
P5.6.14 | open | not looked at | -
P5.6.15 | open | not looked at | -
P5.6.16 | open | not looked at | -
P5.6.17 | open | not looked at | -
P5.6.18 | open | not looked at | -
P5.6.19 | open | not looked at | -
P5.6.20 | open | not looked at | -

## P5.8 Properties to report
P5.8.1 | test | Place of furniture from one low scan is at chance (2 of 18 within 0.4 m, chance 2.2). | docs/debate/agents/things/score_G502_low_west_only.json
P5.8.17 | open | A door mark is real about 1 time in 3 (18 of 54, simulated), so any chance shown to an officer must be near that today. | results/neon/signal_doors_log.md
P5.8.2 | open | not looked at | -
P5.8.3 | open | not looked at | -
P5.8.4 | open | not looked at | -
P5.8.5 | open | not looked at | -
P5.8.6 | open | No type output exists; no type score exists. | sim/lab/things_score.py
P5.8.7 | open | not looked at (metal stands out by loudness, P5.7) | -
P5.8.8 | open | not looked at | -
P5.8.9 | open | not looked at | -
P5.8.10 | open | not looked at | -
P5.8.11 | open | not looked at | -
P5.8.12 | open | not looked at | -
P5.8.13 | open | not looked at | -
P5.8.14 | open | not looked at | -
P5.8.15 | open | not looked at | -
P5.8.16 | open | not looked at | -
P5.8.18 | open | not looked at | -
P5.8.19 | open | Which side scan heard a mark is recorded in the score file. | docs/debate/agents/things/score_G502_low_east_west.json
P5.8.20 | open | not looked at | -

## P5.5 Finding doors without radar echoes
P5.5.16 | open | I did not search well enough to say whether any study gives when UAE families keep bedroom doors shut; a habit could only rank an open against a shut reading. | docs/debate/agents/BRIEF.md
P5.5.8 | open | Every room needs a door is a building rule; it may rank two readings of one echo; it draws no door. | docs/debate/agents/BRIEF.md
P5.5.9 | solved | Ras Al Khaimah rules set minimum door widths: front door 1.10 m, bedroom, office and kitchen 1.00 m, bathroom 0.90 m; height 2.20 m or more (source, one emirate; clear or frame width not said). | https://mun.rak.ae/wp-content/uploads/Final-Updated-Architectural-Regulation-English-22.05.2026.pdf , section 29.2 table 49, p. 111
P5.5.1 | open | Two WiFi boxes on both sides of a doorway detect a person crossing 96 times in 100, with 5 false alarms in 100 (source, 816 trials). They must be inside; from outside it is untested. | https://arxiv.org/abs/2503.20331 (read)
P5.5.2 | test | Walking paths find doors with no door echo: F above 0.9 from a teammate's tracked path (source, abstract); 48 % of real doors from phone paths, 62 % of marks right (source). From outside by radar untested. Check: track a walker through a doorway behind one wall. | https://api.openalex.org/works/doi:10.1109%2FIROS.2015.7354127 ; https://arxiv.org/abs/2103.00262
P5.5.3 | open | not looked at | -
P5.5.4 | open | not looked at | -
P5.5.5 | open | not looked at | -
P5.5.6 | open | not looked at | -
P5.5.7 | open | not looked at | -
P5.5.10 | open | not looked at | -
P5.5.11 | open | not looked at | -
P5.5.12 | open | not looked at | -
P5.5.13 | open | not looked at | -
P5.5.14 | open | not looked at | -
P5.5.15 | open | not looked at (which way a door swings says where its open leaf stands) | -
P5.5.17 | open | not looked at | -
P5.5.18 | open | not looked at | -
P5.5.19 | open | not looked at (a camera is Heron's and the officer's side of the work) | -
P5.5.20 | hex | The known plan may be used only if hex says so; no doorway score uses a plan of the house. | docs/debate/PROBLEMS.md

## P7 What we already know about houses

P7.1.5 | solved | Ras Al Khaimah 2026 rules ask at least 20 cm for external walls in urban development projects (source; whether it binds a single villa is not said). The simulated G502 also has 20 cm. | https://mun.rak.ae/wp-content/uploads/Final-Updated-Architectural-Regulation-English-22.05.2026.pdf , article 38 clause 7
P7.1.6 | solved | The same clause asks at least 20 cm for partitions between rooms and corridors (source, urban development projects only). The simulator uses 10 cm inner walls, so real inner walls may block more. | https://mun.rak.ae/wp-content/uploads/Final-Updated-Architectural-Regulation-English-22.05.2026.pdf , article 38 clause 7 ; sim/villa.py
P7.1.10 | open | Calculated: G502 has 14 steps of 28 cm, so the stair is 3.9 m long for a 3.5 m floor; real floor heights vary from 2.7 to 4.5 m. | sim/villa.py line 82 ; https://mun.rak.ae/wp-content/uploads/Final-Updated-Architectural-Regulation-English-22.05.2026.pdf , table 2
P7.1.11 | solved | Ras Al Khaimah rules: at least 2.30 m clear height under a staircase. | https://mun.rak.ae/wp-content/uploads/Final-Updated-Architectural-Regulation-English-22.05.2026.pdf , table 2
P7.1.12 | open | Every room has a door may only rank two readings of one echo; it draws no door. | docs/debate/agents/BRIEF.md
P7.1.13 | solved | Ras Al Khaimah rules: every living room or bedroom needs a window to open air or a courtyard, so it may not face outside. | https://mun.rak.ae/wp-content/uploads/Final-Updated-Architectural-Regulation-English-22.05.2026.pdf , clause 6.7.1
P7.1.14 | solved | Ras Al Khaimah rules: inner corridors at least 1.10 m clear. | https://mun.rak.ae/wp-content/uploads/Final-Updated-Architectural-Regulation-English-22.05.2026.pdf , clause 6.11
P7.1.15 | solved | Ras Al Khaimah minimum door widths: front 1.10 m, bedroom and kitchen 1.00 m, bathroom 0.90 m, height 2.20 m (source). G502 has 0.70 and 0.85 m doors, narrower than the rule. | https://mun.rak.ae/wp-content/uploads/Final-Updated-Architectural-Regulation-English-22.05.2026.pdf , section 29.2 table 49
P7.1.18 | solved | Ras Al Khaimah rules: clear height of a home floor 2.70 to 4.50 m; ground floor at least 0.90 m above the yard. | https://mun.rak.ae/wp-content/uploads/Final-Updated-Architectural-Regulation-English-22.05.2026.pdf , clause 6.3.1 and table 2
P7.1.19 | open | The Ras Al Khaimah text asks a second exit for basements (clause 6.5.3); a search of the text for 'exit' showed no other villa exit rule. | https://mun.rak.ae/wp-content/uploads/Final-Updated-Architectural-Regulation-English-22.05.2026.pdf
P7.1.20 | solved | Ras Al Khaimah rules: a residential villa stands at least 1.50 m from the plot limit, so an officer 1 m from the wall has 0.5 m behind him. | https://mun.rak.ae/wp-content/uploads/Final-Updated-Architectural-Regulation-English-22.05.2026.pdf , table 1
P7.2.1 | open | Ras Al Khaimah rules let the majlis be a separate block on the front boundary wall. | https://mun.rak.ae/wp-content/uploads/Final-Updated-Architectural-Regulation-English-22.05.2026.pdf , clauses 6.3.1 and 6.4
P7.2.2 | open | The majlis entrance may open onto the side lane (sikka). | https://mun.rak.ae/wp-content/uploads/Final-Updated-Architectural-Regulation-English-22.05.2026.pdf , clause 6.8.5
P7.2.4 | open | The rules list a maid's bedroom block beside the villa. | https://mun.rak.ae/wp-content/uploads/Final-Updated-Architectural-Regulation-English-22.05.2026.pdf , clause 6.4.3
P7.2.5 | open | The rules list a guard or driver room block. | https://mun.rak.ae/wp-content/uploads/Final-Updated-Architectural-Regulation-English-22.05.2026.pdf , clause 6.4.4
P7.2.10 | open | A roof floor is allowed. | https://mun.rak.ae/wp-content/uploads/Final-Updated-Architectural-Regulation-English-22.05.2026.pdf , clause 6.3.4
P7.2.11 | open | The rules put laundry with the kitchen service block; roof laundry not looked at. | https://mun.rak.ae/wp-content/uploads/Final-Updated-Architectural-Regulation-English-22.05.2026.pdf , clause 6.4.2
P7.2.12 | open | A separate kitchen block is allowed beside the villa. | https://mun.rak.ae/wp-content/uploads/Final-Updated-Architectural-Regulation-English-22.05.2026.pdf , clause 6.4.2
P7.2.13 | open | A garage or gatehouse block is allowed. | https://mun.rak.ae/wp-content/uploads/Final-Updated-Architectural-Regulation-English-22.05.2026.pdf , clause 6.4.5
P7.2.14 | open | Internal courtyards are allowed and can light rooms. | https://mun.rak.ae/wp-content/uploads/Final-Updated-Architectural-Regulation-English-22.05.2026.pdf , clause 6.7.2
P7.2.20 | solved | Ras Al Khaimah rules forbid splitting a villa into flats; whether people do it anyway is not known. | https://mun.rak.ae/wp-content/uploads/Final-Updated-Architectural-Regulation-English-22.05.2026.pdf , clause 6.16.1
P7.3.1 | open | My door and furniture scores assume the outline and wall lines are known. | sim/lab/things_score.py
P7.3.3 | open | The scorer leaves outer windows out of the solid-wall comparisons, as they can be seen. | sim/lab/things_score.py
P7.3.12 | open | Idea, not tested: the front door threshold shows the indoor floor height from outside, which sets the row heights. | docs/debate/agents/things/paper.md section 4
P7.5.4 | open | A door-state check of a plan is not possible yet: door marks are right 18 times of 54 (simulated). | results/neon/signal_doors_log.md lines 64-79
P7.5.10 | open | A gypsum partition echoes -5.6 dB, about as loud as a block wall (-6.9 dB), so a plan check would hear it (calculated). | docs/debate/agents/things/layers_out.txt
P7.5.19 | open | The walking-path check rejects a made-up wall in about half of cases and cannot see a removed wall (geometry only). | Bee in /home/hex/ai-bridge/helpers.md 20:36:33 (not rechecked by me)
P7.6.1 | open | Echo matching of 202 candidate plans put the true plan 1st, 20th, 21st, 98th and 128th on five villas (simulated; Bee quotes 19th for the 20th). | docs/debate/problems/p07.txt line 3
P7.6.15 | open | 202 candidate plans were tried; the true one came first on 1 villa of 5 (simulated). | docs/debate/problems/p07.txt line 3
P7.7.1 | open | A plan generator voting with radar weights drew 19.5 of 50 m right; with another generator 10 (simulated). | Ant in /home/hex/ai-bridge/helpers.md 20:35:13 (not rechecked by me)
P7.7.11 | open | The same vote without radar drew 10 m of 50 right, so much of it is habit. | Ant in /home/hex/ai-bridge/helpers.md 20:35:13 (not rechecked by me)
P7.7.12 | open | With plans from another generator the right metres fall from 19.5 to 10 of 50 (simulated). | Ant in /home/hex/ai-bridge/helpers.md 20:35:13 (not rechecked by me)
P7.8.1 | open | Idea from Hawk: the ceiling corner gives the wall line, then a low level look reads the door on it. | docs/debate/blueprints/Hawk.md
P7.8.3 | open | A walking path that crosses a wall line marks a doorway. Published for phone and robot paths: Walk2Map found 48 % of doors on real paths. Not shown for radar paths through walls. | arXiv 2103.00262 sec. 6 ; docs/debate/agents/things/paper.md section 6
P7.9.2 | solved | A rule or habit may rank two readings of one echo; it draws no wall or door the radar did not hear. | docs/debate/agents/BRIEF.md
P7.9.3 | ruled out | Do not draw walls from plans: with the true plan in a list of 202, the radar picked it in 1 of 5 villas; other picks had most drawn wall wrong (Ant, simulated; output read, not rerun). | sim/lab/ant_plan.py ; docs/debate/agents/ant/plan_tests_output.txt
P7.9.13 | open | Radar weighting raised the right metres of a plan vote from 10 to 19.5 of 50 (simulated). | Ant in /home/hex/ai-bridge/helpers.md 20:35:13 (not rechecked by me)
P7.9.16 | hex | Whether plans may be used at all, and from where, is hex's decision. | docs/debate/agents/BRIEF.md
P7.9.20 | hex | Whether a known plan of the house may be used is still not decided. | docs/debate/problems/p07.txt line 3
P7.10.1 | open | Plan vote without radar: 10 of 50 drawn metres right (simulated). | Ant in /home/hex/ai-bridge/helpers.md 20:35:13 (not rechecked by me)
P7.10.8 | open | With another generator's plans the vote drew 4.5 of 50 m right without radar and 10 with it (simulated). | Ant in /home/hex/ai-bridge/helpers.md 20:35:13 (not rechecked by me)
P7.10.12 | open | G501 to G505 were run: echo matching ranks 21, 1, 128, 19, 98; walking paths 1, 1, 3, 2, 1. | Bee in /home/hex/ai-bridge/helpers.md 20:36:33 (not rechecked by me)
P7.10.14 | open | Sealed houses G401 to G440 were not opened. | docs/debate/agents/BRIEF.md
P7.10.15 | open | Rank of the true plan: 1 to 3 by walking paths, 1 to 128 by wall echoes (simulated). | Bee in /home/hex/ai-bridge/helpers.md 20:36:33 (not rechecked by me)
P7.1.1 | open | not looked at (walls carry slabs) | -
P7.1.2 | open | not looked at (column grid) | -
P7.1.3 | open | not looked at (spans of 4 to 6 m) | -
P7.1.4 | open | not looked at (beams under upper walls) | -
P7.1.7 | open | not looked at (bathrooms share pipes) | -
P7.1.8 | open | not looked at (kitchen near the service door) | -
P7.1.9 | open | not looked at (shafts run through both floors) | -
P7.1.16 | test | Window sills must be at least 1.00 m high unless a balcony or a railing is outside (source), so rows at 0.5 and 0.8 m meet block below the sill. Window sizes are not ruled. Test: count which rows cross windows in G501 to G505. | https://mun.rak.ae/wp-content/uploads/Final-Updated-Architectural-Regulation-English-22.05.2026.pdf , openings in buildings, p. 112
P7.1.17 | open | not looked at (slab thickness) | -
P7.2.3 | open | not looked at (family living room) | -
P7.2.6 | open | not looked at (prayer room) | -
P7.2.7 | open | not looked at (guest toilet) | -
P7.2.8 | open | not looked at (master bedroom with bath and dressing room) | -
P7.2.9 | open | not looked at (bedrooms with own bath) | -
P7.2.15 | open | not looked at (double height hall) | -
P7.2.16 | open | not looked at (store under the stairs) | -
P7.2.17 | open | not looked at (lift in newer villas) | -
P7.2.18 | open | not looked at (compound villas in repeated types) | -
P7.2.19 | open | not looked at (older villas with additions) | -
P7.3.2 | open | not looked at (number of floors) | -
P7.3.4 | open | not looked at (frosted window means a bathroom) | -
P7.3.5 | open | not looked at (balcony doors) | -
P7.3.6 | open | not looked at (air conditioner units and which room they serve) | -
P7.3.7 | open | not looked at (drain pipes show wet rooms) | -
P7.3.8 | open | not looked at (kitchen exhaust) | -
P7.3.9 | open | not looked at (water heater vent) | -
P7.3.10 | open | not looked at (satellite cable) | -
P7.3.11 | open | not looked at (electric meter) | -
P7.3.13 | open | not looked at (curtains and light at night) | -
P7.3.14 | open | not looked at (roof tanks) | -
P7.3.15 | open | not looked at (stair window at half height) | -
P7.3.16 | open | not looked at (cracks or lines that show the slab) | -
P7.3.17 | open | not looked at (wall temperature) | -
P7.3.18 | open | not looked at (sound from rooms) | -
P7.3.19 | open | not looked at (cars and shoes at the door) | -
P7.3.20 | open | not looked at (neighbour villa of the same type) | -
P7.4.1 | open | not looked at (municipality archive) | -
P7.4.2 | open | not looked at (developer brochure) | -
P7.4.3 | open | not looked at (real estate listing) | -
P7.4.4 | open | not looked at (photos in a listing) | -
P7.4.5 | open | not looked at (virtual tour) | -
P7.4.6 | open | not looked at (building permit) | -
P7.4.7 | open | not looked at (fire department file) | -
P7.4.8 | open | not looked at (utility company file) | -
P7.4.9 | open | not looked at (security company file) | -
P7.4.10 | open | not looked at (owner or relative who draws it) | -
P7.4.11 | open | not looked at (cleaner or guard who describes it) | -
P7.4.12 | open | not looked at (neighbour with the same villa) | -
P7.4.13 | open | not looked at (earlier police visit) | -
P7.4.14 | open | not looked at (satellite photo for the outline) | -
P7.4.15 | open | not looked at (aerial photo during construction) | -
P7.4.16 | open | not looked at (street photo) | -
P7.4.17 | open | not looked at (3d city model) | -
P7.4.18 | open | not looked at (insurance file) | -
P7.4.19 | open | not looked at (renovation permit) | -
P7.4.20 | open | not looked at (no source at all) | -
P7.5.1 | open | not looked at (room added) | -
P7.5.2 | open | not looked at (wall removed) | -
P7.5.3 | open | not looked at (wall moved) | -
P7.5.5 | open | not looked at (door added) | -
P7.5.6 | open | not looked at (mirrored plan) | -
P7.5.7 | open | not looked at (turned plan) | -
P7.5.8 | open | not looked at (other type of the same compound) | -
P7.5.9 | open | not looked at (upper floor changed only) | -
P7.5.11 | open | not looked at (room divided for workers) | -
P7.5.12 | open | not looked at (old plan before renovation) | -
P7.5.13 | open | not looked at (scale error) | -
P7.5.14 | open | not looked at (drawing without furniture) | -
P7.5.15 | open | not looked at (drawing without door state) | -
P7.5.16 | open | not looked at (plan of the neighbour) | -
P7.5.17 | open | not looked at (plan handed in, house not built) | -
P7.5.18 | open | not looked at (plan with a secret room missing) | -
P7.5.20 | open | not looked at (how many metres may differ before we reject it) | -
P7.6.2 | open | not looked at (predict only strong echoes) | -
P7.6.3 | open | not looked at (compare strengths) | -
P7.6.4 | open | not looked at (compare phases) | -
P7.6.5 | open | not looked at (compare empty places too) | -
P7.6.6 | open | not looked at (fit wall material per plan) | -
P7.6.7 | open | not looked at (fit outline shift per plan) | -
P7.6.8 | open | not looked at (fit one side at a time) | -
P7.6.9 | open | not looked at (fit all sides) | -
P7.6.10 | open | not looked at (penalty for complex plans) | -
P7.6.11 | open | not looked at (chance that no plan fits) | -
P7.6.12 | open | not looked at (margin between first and second plan) | -
P7.6.13 | open | not looked at (rivals that differ by one wall) | -
P7.6.14 | open | not looked at (rivals from the same compound) | -
P7.6.16 | open | not looked at (fast screen, slow check) | -
P7.6.17 | open | not looked at (which place splits the last two plans) | -
P7.6.18 | open | not looked at (local edits of the best plan) | -
P7.6.19 | open | not looked at (mirror and turn of each plan) | -
P7.6.20 | open | not looked at (false echoes that favour one plan) | -
P7.7.2 | open | not looked at (random villa generator) | -
P7.7.3 | open | not looked at (learned plan generator) | -
P7.7.4 | open | not looked at (diffusion model on plans) | -
P7.7.5 | open | not looked at (real plan data sets from other countries) | -
P7.7.6 | open | not looked at (uae plan data that we lack) | -
P7.7.7 | open | not looked at (sampling plans that fit the echoes) | -
P7.7.8 | open | not looked at (sampling plans that fit the facade) | -
P7.7.9 | open | not looked at (keeping several answers) | -
P7.7.10 | open | not looked at (chance for each wall over all samples) | -
P7.7.13 | open | not looked at (radar evidence against habit) | -
P7.7.14 | open | not looked at (weight between both) | -
P7.7.15 | open | not looked at (mark of guessed walls) | -
P7.7.16 | open | not looked at (speed of the sampling) | -
P7.7.17 | open | not looked at (mixed moves: add, remove, slide a wall) | -
P7.7.18 | open | not looked at (start from the best measured walls) | -
P7.7.19 | open | not looked at (stop rule) | -
P7.7.20 | open | not looked at (proof that the generator didn't make it up) | -
P7.8.2 | open | not looked at (walls and furniture) | -
P7.8.4 | open | not looked at (people and furniture) | -
P7.8.5 | open | not looked at (both floors) | -
P7.8.6 | open | not looked at (wall material and position) | -
P7.8.7 | open | not looked at (outside and inside) | -
P7.8.8 | open | not looked at (radar position and walls) | -
P7.8.9 | open | not looked at (noise level) | -
P7.8.10 | open | not looked at (scene as a graph) | -
P7.8.11 | open | not looked at (scene as a mesh) | -
P7.8.12 | open | not looked at (scene as a field) | -
P7.8.13 | open | not looked at (scene as a program) | -
P7.8.14 | open | not looked at (gradient through the ray tracer) | -
P7.8.15 | open | not looked at (search with random moves) | -
P7.8.16 | open | not looked at (constraint solver) | -
P7.8.17 | open | not looked at (message passing between parts) | -
P7.8.18 | open | not looked at (coarse to fine) | -
P7.8.19 | open | not looked at (parts that can be frozen) | -
P7.8.20 | open | not looked at (errors that spread from one part to the next) | -
P7.9.1 | open | not looked at (measured wall) | -
P7.9.4 | open | not looked at (wall from a plan, confirmed by radar) | -
P7.9.5 | open | not looked at (wall from a plan, contradicted by radar) | -
P7.9.6 | open | not looked at (unchecked wall) | -
P7.9.7 | open | not looked at (colour for each) | -
P7.9.8 | open | not looked at (officer must not take a guess as measured) | -
P7.9.9 | open | not looked at (score without any prior) | -
P7.9.10 | open | not looked at (score with rules only) | -
P7.9.11 | open | not looked at (score with a plan) | -
P7.9.12 | open | not looked at (score of the plan alone without radar) | -
P7.9.14 | open | not looked at (house type not in training) | -
P7.9.15 | open | not looked at (house with a hidden room) | -
P7.9.17 | open | not looked at (time to get a plan at night) | -
P7.9.18 | open | not looked at (privacy of the plan) | -
P7.9.19 | open | not looked at (storage of the plan on the unit) | -
P7.10.2 | open | not looked at (best plan by the facade only) | -
P7.10.3 | open | not looked at (true plan in the list) | -
P7.10.4 | open | not looked at (true plan missing from the list) | -
P7.10.5 | open | not looked at (true plan with one wall moved) | -
P7.10.6 | open | not looked at (true plan with one door closed) | -
P7.10.7 | open | not looked at (100 rivals from the same generator) | -
P7.10.9 | open | not looked at (real plan as the rival) | -
P7.10.10 | open | not looked at (radar data of another house) | -
P7.10.11 | open | not looked at (noise only) | -
P7.10.13 | open | not looked at (g506 to g540 when traced) | -
P7.10.16 | open | not looked at (margin in db) | -
P7.10.17 | open | not looked at (metres right after the match) | -
P7.10.18 | open | not looked at (metres wrong after the match) | -
P7.10.19 | open | not looked at (time per house) | -
P7.10.20 | open | not looked at (failure shown as a failure) | -
