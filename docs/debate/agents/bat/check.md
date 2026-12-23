# Bat checking Wolf
Wolf's list was there at 20:29. Rows marked solved or ruled out, checked against TEAM.md's meaning of solved.
P6.5.1 | weaker | paper.md gives the 12 dB; the row gives the size of the lack but not what we do about it
P6.5.2 | weaker | paper.md gives 16.5 and 27.5 dB; no remedy stated, so size known only
P6.5.4 | weaker | cosine and Kiriazi figures stand; no answer to what we do (other sides)
P6.5.8 | ok | paper.md line 13
P6.5.10 | ok | budget.out
P6.5.11 | ok | budget.out
P6.5.12 | ok | paper.md line 11
P6.5.14 | weaker | opened V4.0: 25 mW at 2400-2483.5 MHz is there; that band is 83 MHz wide, so depth cell becomes about 1.8 m, not said
P6.5.15 | weaker | fan.out has the numbers; one block formula, resolution loss and net result not said
P6.6.18 | weaker | people.md 3.6 has the 2 mm limit; I did not find 5 to 54 mm in that file
P6.7.12 | ok | people.md lines 46, 130
P6.7.13 | ok | people.md 130, code header
P6.7.14 | ok | code header, same physics
P6.7.16 | ok | code header, physics
P6.8.3 | wrong | old verdict of mine (said "opened": median 19, 9-37, 57 cats); the abstract gives median near 21 and 59 cats, no range. See the newer line below.
P6.8.6 | ok | opened PMC10832729: 132, SD 19, 16 cats
P6.9.6 | weaker | people.md lines 188-191 hold; path unnamed and no fix finished
P6.9.7 | ok | people.md line 161
P6.9.8 | ok | people_v4_sum.py line 15
P6.9.9 | ok | budget.out 15 and 37
P6.9.18 | weaker | score.out 0 of 69, but only matched marks were looked at; false marks are the danger
P6.9.19 | weaker | budget.out 11 to 8 holds; the row itself says the cost is unmeasured
P6.10.3 | weaker | ruled out holds on shake; the aircraft rule is ETSI EN 302 066 scope (wall-probing class, Owl items), not shown by people.md
P6.10.13 | weaker | hard20 line 14: 30 dB is an estimate and no slab was checked; no remedy
P6.10.19 | ok | TEAM.md ban, people.md
P6.11.3 | ok | opened 1810.10109 p.10: 69.29 % at 1 packet/s
P6.11.7 | ok | opened V4.0 p.10; V5 in Lynx sources
P6.11.8 | ok | TEAM.md ban on touching
P6.11.9 | ok | TEAM.md
P6.11.11 | ok | done.txt line 42
P6.11.18 | ok | TEAM.md
P6.11.19 | ok | TEAM.md
P6.11.20 | ok | TEAM.md
P6.12.1 | ok | score.out
P6.12.2 | ok | score.out
P6.12.10 | ok | people.md line 34
P6.12.11 | ok | budget.out
P6.12.12 | ok | score.out
P6.12.15 | wrong | people_v4_run.py line 145: motion is slow random noise scaled to 48 people's rms values, no recording is replayed; default MOVE is made up
P6.12.16 | ok | people.md line 127
Rows checked: 40. ok 28, weaker 11, wrong 1.

## Mole's list (full check, 20:34)
P4.11.1 | ok | DECISIONS.md lines 35, 36
P4.11.2 | wrong | DECISIONS.md line 37: the other third is hidden from every side; the row says other sides cover it
P4.11.3 | ok | DECISIONS.md lines 9, 24
P4.11.4 | wrong | simulator_and_realism.md 14:31: 0.03 and 0.01 are the predictions; the result was 0.0003
P4.11.8 | ok | walls.md 13:13 step 1
P4.11.15 | weaker | outbox 19:50 table: 0.76 is at 20 % wrong with the yard fully removed and true wall places used to score; rate not stated
P5.1.16 | ok | recalculated: -23 dB
P5.2.6 | ok | rerun mole_stairs_doors.py
P5.2.16 | ok | things_physics.py run
P5.2.19 | ok | metal passes nothing
P5.3.1 | ok | mole_things table, doors log
P5.3.5 | ok | textbook metals
P5.3.7 | ok | 3_doors.md table
P5.3.8 | ok | mole_things.txt
P5.3.9 | weaker | handover 3.13 figure is for a flat table board edge; a tall door edge was not calculated
P5.3.10 | ok | rerun matches
P5.3.12 | ok | rerun matches
P5.3.16 | ok | things_physics.py run
P5.3.17 | ok | mole_things.txt; code 3.6.3 opened
P5.4.1 | weaker | doors6_wall.py: weight zero is per row group in JOINT mode; 'cannot tell' is per wall no low row shows
P5.4.3 | weaker | mole_things.txt: mirror is -4 dB at its worst row, so 'never a gap' is not shown
P5.4.4 | wrong | things_score.py line 342 drops marks in outer openings themselves, not wall places behind them
P5.4.8 | ok | things_physics.py run
P5.4.11 | ok | mole_things.txt
P5.4.12 | ok | DECISIONS.md line 9
P5.4.19 | weaker | numbers hold (handover trap 2, log pooled table) but the simulator fault is only worked around
P5.5.4 | ok | TEAM.md ban on touching
P5.5.6 | ok | FLIR page, opened earlier by me
P5.5.8 | ok | realism table result column
P5.5.9 | ok | code 3.5.1 opened; villa_real.py widths
P5.5.14 | ok | code Table 3.2 opened
P5.6.4 | weaker | rerun matches; 'about 5 dB over wall' holds at the 1.2 and 1.5 m rows only, at 0.5 m it is under the wall
P5.6.5 | weaker | rerun matches; the thin tile is treated as solid marble
P5.6.7 | ok | geometry, atan of rise over run
P5.7.4 | ok | low table edge -20.6 to -28.9 (things_physics run)
P5.7.28 | ok | geometry
Rows checked: 36. ok 26, weaker 7, wrong 3, unchecked 0.

## Second keys for Heron and Raven (21:20)
P11.4.17 | weaker | breathing overlap holds (PMC11383104, cats 9 to 37 a minute). "no cat rule has a valid score" is too wide: Wolf's low.out has the height cut at 8 of 11 cats low, 2 of 101 people low (simulated, saved marks). Say "no cat rule is validated".
P11.6.3 | ok | room.out: 0 of 14 plus 1 of 17 = 1 of 31 across a drawn wall, 0 of 31 across a true wall. The two run sets may share houses, so 31 is not 31 independent marks.
P11.6.7 | wrong | 1 of 48 and 0 of 48 are in people.md line 163, but "inside the 1 in 10 this row allows" is not: the row text allows nothing, and people.md line 18 sets at most 1 in 100 houses, which 1 of 48 floors (24 houses) fails.
P11.6.11 | ok | door_classes.txt: open beats shut 0.50 (0.27 to 0.74), 9 open, 20 shut. Holds for the dip-depth test only.
P2.8.4 | weaker | results.txt lines 110, 111: the fall 0.94 to 0.53 is at the 20 % wrong level only; at 10 % and 1 % nothing changes (0.42, 0.43 and 0.39, 0.40). Limit picked with the true plan, one villa.

## Second keys for Lynx's repaired rows (21:25, marked recheck 22:47; lynx/items.md unchanged since 21:16). Opened lynx/results_tests.txt, results_hand.txt and the outline code; nothing rerun.
P3.5.6 | ok | recheck: 2.4 GHz gap filled 0.759 as whole; left empty 0.000 at the old limit, 0.688 with a new one; limits from the true plan, said.
P3.5.7 | weaker | recheck: 10 % missing 0.586 and 0.664 filled are right, but the same file has 20 % missing at 0.762, no loss at all. "Holes are not free" holds for one of two settings and the 2.4 GHz gap costs nothing once filled. Put 20 % in the row and say the trend is not monotonic.
P3.5.18 | ok | recheck: -127 dB from the code length rule, says no pair simulated; under -90 dB also with the leak (-103).
P3.6.9 | ok | recheck: results_hand.txt: 0.76 at 5 cm strength only, 0.11 jitter and 0.71 drift at 3 cm with phase; swept over 0 to 10 cm.
P3.6.19 | ok | recheck: 0.759, wrong 1.2 to 2.3 m, 3 draws, limit from true plan, said.
P3.7.4 | ok | recheck: 0.46/0.79 against 0.46/0.78; an expected share from simulated echoes, "at best" said.
P3.7.18 | ok | recheck: 0.61 of 85 true, 0 of 12 false; limit said.
P3.8.7 | ok | recheck: 0.738 at 0.3 deg, 0.717 at 5 deg, floor -65.6 to -51.7 dB; now says the limit is picked with the true plan.
P3.10.18 | ok | recheck: 0.42/0.66 against 6 new places 0.38/0.70. "No clear gain" is against new places; both beat 0.19/0.44 at 8 places.
P4.2.8 | ok | recheck: 0.75 to 0.76, and 0.00 at +20 cm; -20 cm keeps 0.76, so the one-sided drop sits on G502 already reading 12 cm deep.
P4.2.10 | ok | recheck: 72 places, 24 and 32.7 cm, search window said.
P4.2.12 | ok | recheck: 15 and 18 cm, window said.
P4.2.13 | ok | recheck: 103 places, 3 and 24 cm, window said.

## Desk job, 04:30: rows in repair.txt, text as it stood at this time
P6.5.14 | ok | recheck: 20 m, pdftotext of V4.0: 25 mW e.i.r.p. radiodetermination 2400 to 2483.5 MHz, EN 300 440. V5.0 not opened by me.
P6.6.18 | ok | recheck: 20 m, people.md 3.6 gives 5 to 50 mm and the 2 mm limit; my three-ruler drone runs are made-up data, 16 runs a cell, rulers are wall, corner and roof edge of the house.
P6.8.3 | ok | recheck: 20 m, text as changed by Wolf (now test): median near 21, 59 cats, matches the abstract I fetched; model 12 to 20 matches the code.
P6.9.5 | ok | recheck: 20 m, two_verdict.out all runs: rhythm 9 false = 1.06 a house, same as no rule; 17 floors, pairs 2.
P6.10.3 | ok | recheck: 20 m, the aircraft claim is gone; people.md lines 127 and 128 match; same limit on the shake runs as P6.6.18.
P6.11.7 | ok | recheck: 20 m, V4.0 art. 3.2.1 and 3.2.2 read: class authorisation, non-interference. Equipment approval said as not checked.
P6.12.15 | ok | recheck: 20 m, people_v4_run.py lines 116 to 125: MOVE default is old (made up), measured uses 48 standing rms and 0.7/0.6 mm sitting.
P7.9.14 | weaker | recheck: 20 m, figures hold (22.4 to 44.1 m), but the row says "the order is live measurement only, no house plans": house plans are not decided, so drop "moot" and the order claim.
P8.2.12 | wrong | recheck: 20 m, the same doc, line 277: jumps of 0.16 to 0.40 stay within about 1 m of where pane, concrete and block meet, so "0.013 or less" is not true everywhere.
P8.2.15 | weaker | recheck: 20 m, the rule holds but up_subtract.py removes neighbour copies; the one-batch code is people_around.py line 51.
P8.8.17 | ok | recheck: 20 m, text as changed by Seal: matches my rerun of block_nist.py (3 of 5 within 1 dB, all within 2.6).
P9.3.3 | ok | recheck: 20 m, text as changed by Seal: 0.08 (3.7) and 15 (44) % match the paper table I read with pdftotext.
P9.9.16 | weaker | recheck: 20 m, senses.md says router listening dies and our radios still work, but neither it nor docs/hardware.md names a battery for our two units. Say they need their own batteries, not yet chosen.
P8.9.14 | ok | recheck: 20 m, reran seal_rank_aim.py: 128 lines, 11 to 31 places, 3 (1 to 11) at 99 %, 15 (7 to 29) at 99.99 %, as the row says. Note: this west scan is the one before the gate fix (garden gate end too strong).
P5.9.1 | kill line, written before the run (04:55) | run: face-on echo against a whole block wall at 24 m (22 m to the outer wall, 2 m behind it), focused in width, pole rows 2.3 and 2.8 m, calculated | dead for 20 m if fridge, washer or chair is under +6 dB in either pole row | control: chipboard wardrobe and sofa at the same places must stay under the wall
P6.3.11 | kill line, written before the run | run: the wider search (0.12 to 0.90 Hz) on cat rates 0.33 to 0.6 Hz, echo strength set so a calm person is found 9 times in 10, cat weaker by its size | the wider search is dead as a people-only mark if it fires on more than 10 % of cats | control: noise alone, and the frozen 0.20 to 0.33 Hz search
P5.9.1 | result | killed for the pole rows: fridge 2.5/2.1, washer 4.5/4.1, chair 4.8/4.0 dB, all under +6. Control held: wardrobe and sofa under the wall (docs/debate/agents/bat/now_out.txt)
P6.3.11 | result | line passed: 1 % of cats 8 dB weaker fire (under 10 %), but 80 % at person strength; noise 0.1 %, frozen search panting 8 % against 80 % wide. Row stays test (no scan)
P5.9.1 | correction | 2 to 5 dB over the wall is still louder than the wall: my kill line (6 dB) rules out a large margin only, not marking metal. Row set back to test.
BOX TEST | kill line, written 07:17 before any of the 07:30 scans | sim/lab/bat_box_test.py: loudest map point within 0.4 m of a piece, with the piece against without (paired); limit = 95th of 100 of the same difference at 200 empty places of the same size | the box idea is dead from 20 m at a height pair if fewer than half of the ground pieces pass that limit; a piece class (metal, bed, table) is dead if fewer than half of its pieces pass; one house, nothing tuned
P5.9.1 | kill line, written 11:36 before the run | sim/lab/bat_unpaired.py on the five stored 20 m front scans (_over): a fridge, washer or metal chair counts as seen when the loudest map point within 0.4 m beats the 95th percentile of the same at empty places at the same depth | dead for this map if under half of the pieces are seen
P5.9.1 | result | 1 of 14 metal pieces seen over five houses, under half: dead for this map (unpaired_out.txt)
