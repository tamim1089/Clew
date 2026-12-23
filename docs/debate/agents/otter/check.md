# Otter checks Raven (version of 20:31). Every solved or ruled out row.

P2.7.3 | ok | DECISIONS says the copy keeps its depth from any distance; my own profile on the 1.0 m scan shows the yard peaks at the same 2.09 and 4.16 m as at 1.83 m (sim/lab/otter_height.py).
P2.7.4 | weaker | Depth holds, strength does not: the garden copy is 12 dB weaker 34 cm above the wall than 4 cm above (sim/lab/otter_height.py). Say: two heights do not move it in depth, but going over the garden wall may weaken it.
P2.7.18 | ok | Checked the geometry: the copies arrive 2.08 m and more behind the wall echo, so cancelling the wall echo does not remove them.
P2.7.19 | ok | Opened DECISIONS and the angular differential imaging paper (arXiv astro-ph/0512335): 20 to 50 times attenuation over an hour, as written.
P2.7.20 | ok | Redid the algebra: an added yard term does not factor into one number per antenna.
P2.8.2 | ok | Redone: 4 pi over 93.7 mm is 7.7 degrees per mm; 0.1 rad gives 0.75 mm, 0.01 rad 0.075 mm.
P2.8.3 | weaker | 76 % is east and west only. DECISIONS gives 18 % for four sides with the exact outside removed (at the old distance) and lists the cause of those false marks as not settled. Say: on G502 east and west what is left comes from inside.
P2.8.5 | ok | Opened four_sides note line 59: the repeat filter removes the real 3.57 m wall in G106.
P2.8.7 | weaker | Not only the screen echo moves with our distance: anything hitting from behind does too (depth is object distance minus ours). Say: the screen echo and back hits move, the mirrored yard does not.
P2.8.8 | ok | Opened upper floor note section 3.5: coated neighbour window, 8 dB stronger, first guessed as furniture or a column.
P2.8.9 | ok | DECISIONS says the same: places on one side share the yard; opposite sides count.
P2.8.10 | ok | walls_ground_floor lines 44 and 197 give 2.0 m and 1.8 m for all early villas.
P2.8.11 | weaker | The source does not say chance. DECISIONS names the cause: yard copies drawn near inner walls. Say: the 77 % came from the garden wall foot and a longer yard path, not from the inside.
P2.8.12 | ok | walls_ground_floor lines 44 and 78: 0.831 on 37 villas, 3.7 of 55.4 m on G501.
P2.8.13 | ok | history note lines 143 to 151: 0.53 against 0.03, ten villas each.
P2.8.14 | ok | walls_ground_floor line 131: -48.6 and -41.5 dB, middle mark missed, wall loses 3.6 dB.
P2.8.17 | ok | Upper floor note line 114: about 12 garden variants tried on G501.
P2.8.18 | ok | DECISIONS P1: east walls as loud as west walls, the yard covers them.
P2.8.19 | ok | Redone: 25.21 minus 18.74 is 6.47 m; upper floor note line 177 says the same.
P2.9.1 | ok | Table in results.txt: 11 dB gives 18 %, 12 dB 46 %, so 30 % lies between.
P2.9.2 | ok | Table: 12 dB 46 %, 13 dB 51 %, 14 dB 66 % at 20 % wrong.
P2.9.3 | weaker | Reran off:noext and mean:noext: 0.76 and 0.82, same. But that is one scorer, two sides, one villa; other rows or sides are untried. Say: removal alone has not reached 90 % with this scorer.
P2.9.4 | weaker | 16.5 dB is from the old standing distance (TEAM.md). At 1 m about 5 dB of it comes back (done.txt P6.5.8). Say: about 11 dB still missing at 1 m.
P2.9.6 | ok | DECISIONS: shielding 20 to 40 dB leaves the copies at -25 and -17 dB.
P2.9.11 | weaker | Numbers match, and I reran mean:15 (0.79). Add that at 10 dB yard weakening 6 mm error gives 0 % (results.txt), and the errors tried were random per place, not drift.
P2.9.13 | ok | claude_P2.md gives 4.03 kg per square metre from the maker data; 1.2 by 1.2 m is 5.8 kg.
P2.10.3 | ok | Reran off:noext: 0.76 at 20 % wrong. It is east and west only; keep that in the sentence.
P2.10.17 | ok | Every rerun I made printed walls moved 2.5 m 0.00.
P3.1.3 | weaker | 76 % is east and west only. The within 1 m rule for the 1 microwatt class is not in the V4.0 text I opened and V5 is unread by both of us. Mark the rule as not checked.
P3.1.4 | ok | DECISIONS: 0.84 at contact, hex ruled it out.
P3.1.16 | weaker | The source shows a coated neighbour window behind us, not metal beside us. My calculation supports metal behind (car about -24 dB, bare plate -17 dB, sim/lab/otter_yard.py). Drop beside.
P3.2.3 | ok | Crane message in helpers.md: 5 to 6 dB at 2.0 m, none at 2.3 m, simulated, G502 east.
P3.2.6 | ok | Geometry redone; mirror echo only. Wall and ceiling corners are not covered by it.
P3.2.10 | ok | Redone: 2 x 1.2 x 0.5 / 4 is 0.3 m and 2 x 4 x 0.5 / 4 is 1.0 m; my own count gives about 12 nulls across the band, so no height nulls it.
P3.2.13 | weaker | Numbers rerun and match. Near the front is true for 1 m out (3.4 m); at 3 m out it reaches 10.1 m of an 11.4 m house. Say it depends on how far out the antenna is.
P3.2.17 | wrong | 7.7 degrees per mm holds along the line of sight. A height error changes the path only by the sine of the look angle times the error: near zero for a wall straight ahead, about 0.9 for ground paths 63 degrees down. The 1 mm is for depth, not height.
P3.3.3 | ok | E_people note line 7: breathing once in 3 to 6 s, stop about 10 s.
P3.3.14 | ok | DECISIONS: the copy keeps its depth from any distance.
P3.3.17 | ok | people.md 3.6: up to 1 mm correctable at a third of the power, not from 2 mm (made-up house, simulated).
P3.4.5 | ok | Opened arXiv 2303.11220: mean absolute error under 20 cm, spread under 25 cm. 20 cm is over fifty times 3.6 mm, so thirty times holds.
P3.4.18 | ok | four_sides table: 0.705, 0.678, 0.611, 0.524 for 0 to 3 cm (inner wall shown), as the row says.
P3.4.19 | ok | Redone: 0.48 rad times wavelength over 4 pi gives 2.4 mm at 4.8 GHz and 4.7 mm at 2.44 GHz.
P3.4.20 | ok | Numbers match raven_calc.py rerun and mean:15 rerun. The reason given (averaging) is a reading, not tested.

# Fox rows left unchecked by Heron, and the furniture claim

P1.6.5 | ok | claude_p1_window.py splits the same way: cross walls (x) are scored from front and back, the others from east and west, so about two looks per wall (geometry, G502).
P1.8.5 | ok | Dumped sim/villa.py G502: kitchen units lie along the back wall (depth 10.7 to 11.3 m); wardrobe, fridge and washer stand by the east wall.
P1.8.12 | ok | Dumped walls: doorway in the first east wall 4.31 to 5.72 m, east outer door 6.34 to 7.25 m, no overlap.
P1.4.13 | weaker | -46 to -73 dB is not the focused picture: mean power of single antenna pairs after range compression, west side only, four low rows. Focused (sim/lab/otter_furn.py, west), the change at three wall depths is 2 to 12 dB under what the scan shows there, within 6 dB in 38 to 80 % of places. So "smaller than inner walls" is not shown.
P1.7.7 | weaker | Same figures and same limit as P1.4.13.

# Note
Ant's rows were not checked by me (Bee did them).

## Seal's 20 m rows, checked for Bat (23:21; outputs seal_far20_rerun.txt, seal_senses_rerun.txt, seal_recheck_out.txt)

P8.7.1 | weaker | recheck: 20 m, reran seal_far20.py: sway leftovers -37/-40 and -17/-20 dB hold; the person at -88 dB is a number typed into the script, not computed there
P8.7.8 | wrong | recheck: 20 m, my far sums: with 8 MHz tones a walker 3.3 to 18.3 m behind (east side) lands inside the house, so range sorting does not separate him; needs 4 MHz tones or finer (otter_far_rows.py, FOLD)
P8.7.9 | ok | recheck: 20 m, question or test with no new sum; nothing in it contradicts the 20 m setup
P8.7.11 | ok | recheck: 20 m, question or test with no new sum; nothing in it contradicts the 20 m setup
P8.7.13 | ok | recheck: 20 m, reran seal_far20.py: -37 to -40 dB at 0.1 mm
P8.7.17 | weaker | recheck: 20 m, FAR.md: the 20 m is outside the garden wall (street side), not 'the 20 m garden'; the garden is 1.8 to 3.5 m. The car test stands for the street and the garden
P8.7.18 | weaker | recheck: 20 m, reran seal_senses.py part 6: 2.3 dB one way holds. But there is no '20 m garden' (the 20 m is the street), and the street ground bounce has to cross the garden wall, about 22 dB (otter_far_rows.py)
P8.9.1 | ok | recheck: 20 m, opened the npz: 2232 places, 401 tones; reran: 238 s, 8 million rays
P8.9.2 | ok | recheck: 20 m, reran seal_far20.py: 40.2 % against 1.6 % of rays; 8 million x 1.6/40 = 320 thousand
P8.9.3 | ok | recheck: 20 m, reran seal_far20.py: -14 dB; 3 and 15 patterns, 128 lines
P8.9.14 | ok | recheck: 20 m, reran seal_far20.py: -14 dB; 3 and 15 patterns, 128 lines
P9.1.1 | ok | recheck: 20 m, reran seal_far20.py: 1 m to 22 m is 16 dB (source 3 m in), 12 dB (6 m in); the garden wall is not counted, so this is the least loss
P9.1.2 | ok | recheck: 20 m, reran seal_far20.py: 1 m to 22 m is 16 dB (source 3 m in), 12 dB (6 m in); the garden wall is not counted, so this is the least loss; I did not check the 80.6 % source
P9.1.3 | ok | recheck: 20 m, reran seal_far20.py: 1 m to 22 m is 16 dB (source 3 m in), 12 dB (6 m in); the garden wall is not counted, so this is the least loss
P9.1.4 | ok | recheck: 20 m, reran seal_far20.py: 1 m to 22 m is 16 dB (source 3 m in), 12 dB (6 m in); the garden wall is not counted, so this is the least loss
P9.1.5 | weaker | recheck: 20 m, opened arXiv 1810.10109 table III: idle phone is at least 0.5 packets a second, a floor and not 'about'; the 69 % at 1 a second is one camera heard within 2 m of the building. 'Under 1 a second' for phones is not shown; make it test
P9.1.6 | ok | recheck: 20 m, reran seal_far20.py: 1 m to 22 m is 16 dB (source 3 m in), 12 dB (6 m in); the garden wall is not counted, so this is the least loss
P9.1.7 | ok | recheck: 20 m, reran seal_far20.py: 1 m to 22 m is 16 dB (source 3 m in), 12 dB (6 m in); the garden wall is not counted, so this is the least loss
P9.1.8 | ok | recheck: 20 m, reran seal_far20.py: 1 m to 22 m is 16 dB (source 3 m in), 12 dB (6 m in); the garden wall is not counted, so this is the least loss
P9.1.9 | ok | recheck: 20 m, reran seal_far20.py: 1 m to 22 m is 16 dB (source 3 m in), 12 dB (6 m in); the garden wall is not counted, so this is the least loss
P9.1.10 | ok | recheck: 20 m, reran seal_far20.py: 1 m to 22 m is 16 dB (source 3 m in), 12 dB (6 m in); the garden wall is not counted, so this is the least loss
P9.1.11 | ok | recheck: 20 m, reran seal_far20.py: 1 m to 22 m is 16 dB (source 3 m in), 12 dB (6 m in); the garden wall is not counted, so this is the least loss
P9.1.12 | ok | recheck: 20 m, reran seal_far20.py: 1 m to 22 m is 16 dB (source 3 m in), 12 dB (6 m in); the garden wall is not counted, so this is the least loss
P9.1.13 | ok | recheck: 20 m, reran seal_far20.py: 1 m to 22 m is 16 dB (source 3 m in), 12 dB (6 m in); the garden wall is not counted, so this is the least loss
P9.1.14 | ok | recheck: 20 m, reran seal_far20.py: 1 m to 22 m is 16 dB (source 3 m in), 12 dB (6 m in); the garden wall is not counted, so this is the least loss
P9.1.15 | ok | recheck: 20 m, reran seal_far20.py: 1 m to 22 m is 16 dB (source 3 m in), 12 dB (6 m in); the garden wall is not counted, so this is the least loss
P9.1.16 | ok | recheck: 20 m, reran seal_far20.py: 1 m to 22 m is 16 dB (source 3 m in), 12 dB (6 m in); the garden wall is not counted, so this is the least loss
P9.1.17 | ok | recheck: 20 m, reran seal_far20.py: 1 m to 22 m is 16 dB (source 3 m in), 12 dB (6 m in); the garden wall is not counted, so this is the least loss
P9.1.18 | ok | recheck: 20 m, reran seal_far20.py: 1 m to 22 m is 16 dB (source 3 m in), 12 dB (6 m in); the garden wall is not counted, so this is the least loss
P9.1.19 | ok | recheck: 20 m, question or test with no new sum; nothing in it contradicts the 20 m setup
P9.1.20 | ok | recheck: 20 m, reran seal_far20.py: at least 16 dB
P9.2.1 | ok | recheck: 20 m, reran seal_sums.py: cells 7, 19 and 98 m
P9.2.2 | ok | recheck: 20 m, reran seal_sums.py: cells 7, 19 and 98 m
P9.2.3 | ok | recheck: 20 m, reran seal_sums.py: cells 7, 19 and 98 m
P9.2.6 | ok | recheck: 20 m, by hand: one look every 4 to 12 s cannot follow breathing with a 3 to 5 s period; the script cited has no line for it
P9.2.7 | ok | recheck: 20 m, reran seal_senses.py part 10: 25 kHz gives 6 km
P9.2.8 | ok | recheck: 20 m, reran seal_far20.py: 1 m to 22 m is 16 dB (source 3 m in), 12 dB (6 m in); the garden wall is not counted, so this is the least loss
P9.2.13 | wrong | recheck: 20 m, same fold: with 8 MHz tones a vehicle 3.3 to 18.3 m from the radar (east side) lands inside the house, range sorting cannot drop it; true only with 4 MHz tones (otter_far_rows.py, FOLD)
P9.2.17 | ok | recheck: 20 m, read: stays a test; the row has no computed number of its own, so it cannot be counted as solved
P9.2.18 | ok | recheck: 20 m, read: stays a test; the row has no computed number of its own, so it cannot be counted as solved
P9.2.19 | ok | recheck: 20 m, read: stays a test; the row has no computed number of its own, so it cannot be counted as solved
P9.2.20 | ok | recheck: 20 m, question or test with no new sum; nothing in it contradicts the 20 m setup
P9.3.4 | ok | recheck: 20 m, reran seal_far20.py: hidden below 1.8 to 2.0 m for eyes 1.7 to 3.66 m; matches my own sight line sum
P9.3.6 | ok | recheck: 20 m, question or test with no new sum; nothing in it contradicts the 20 m setup
P9.3.7 | ok | recheck: 20 m, reran seal_sums.py and seal_far20.py: 17 dB at 125 Hz, 21 dB less at 22 m, 86 dB; breathing level is seal_senses part 5, levels assumed
P9.3.11 | ok | recheck: 20 m, reran seal_far20.py: hidden below 1.8 to 2.0 m for eyes 1.7 to 3.66 m; matches my own sight line sum
P9.3.12 | ok | recheck: 20 m, question or test with no new sum; nothing in it contradicts the 20 m setup
P9.3.13 | ok | recheck: 20 m, reran seal_sums.py and seal_far20.py: 17 dB at 125 Hz, 21 dB less at 22 m, 86 dB; breathing level is seal_senses part 5, levels assumed
P9.3.17 | ok | recheck: 20 m, sight line rerun (about 1.9 m on the face); laser paper not opened
P9.3.19 | ok | recheck: 20 m, reran seal_sums.py and seal_far20.py: 17 dB at 125 Hz, 21 dB less at 22 m, 86 dB; breathing level is seal_senses part 5, levels assumed
P9.3.20 | ok | recheck: 20 m, reran seal_sums.py and seal_far20.py: 17 dB at 125 Hz, 21 dB less at 22 m, 86 dB; breathing level is seal_senses part 5, levels assumed
P9.4.1 | ok | recheck: 20 m, reran seal_far20.py: 13.7, 6.9 and 1.5 cm a pixel at 22.1 m
P9.4.2 | ok | recheck: 20 m, reran seal_senses.py: stripe 0.06 to 1.46 K over parts 9 and 12 (0.001 to 0.005 K in part 3, another model); 2 to 5 pixels at 6.9 cm
P9.4.3 | ok | recheck: 20 m, reran seal_far20.py: 13.7, 6.9 and 1.5 cm a pixel at 22.1 m
P9.4.4 | ok | recheck: 20 m, reran seal_far20.py: 13.7, 6.9 and 1.5 cm a pixel at 22.1 m
P9.4.5 | ok | recheck: 20 m, reran seal_senses.py part 9: 1.36 K step between rooms
P9.4.7 | ok | recheck: 20 m, sight line rerun (about 1.9 m on the face); laser paper not opened
P9.4.8 | ok | recheck: 20 m, reran seal_far20.py: 13.7, 6.9 and 1.5 cm a pixel at 22.1 m
P9.4.12 | ok | recheck: 20 m, sight line rerun (about 1.9 m on the face); laser paper not opened
P9.4.13 | ok | recheck: 20 m, sight line rerun (about 1.9 m on the face); laser paper not opened
P9.4.14 | ok | recheck: 20 m, sight line rerun (about 1.9 m on the face); laser paper not opened
P9.4.15 | weaker | recheck: 20 m, opened ijg article 5078: 4.6 cm needs nadir, oblique and hand taken facade pictures on a two storey building; the abstract gives no shooting distance, so 'our 20 m does not change it' is not shown
P9.4.16 | ok | recheck: 20 m, read: a shut house shows no lit inner surface; paper not reopened
P9.4.17 | ok | recheck: 20 m, sight line rerun (about 1.9 m on the face); laser paper not opened
P9.4.18 | ok | recheck: 20 m, reran seal_senses.py part 10: 82 and 356 dB
P9.4.19 | ok | recheck: 20 m, sight line rerun (about 1.9 m on the face); laser paper not opened
P9.4.20 | ok | recheck: 20 m, question or test with no new sum; nothing in it contradicts the 20 m setup
P9.5.4 | ok | recheck: 20 m, reran seal_far20.py: (22/3)^2 = 54, 3.2 h becomes 172 h

## Bee's rows redone for 20 m, second look (Otter, 04:02)
P7.5.1 | ok | recheck: 20 m, west 2 % of 200 matches the saved run; my front rerun gives 4 %.
P7.5.2 | ok | recheck: 20 m, reran bee_farplan2.py (west and front): 2 of 6 removed walls beat the truth.
P7.5.3 | ok | recheck: 20 m, reran bee_farplan.py on the front, west matches bee_rerun.txt: west cost 2.8 to 6.5 dB; on the front 17 % (1 of 6) still wins.
P7.5.5 | ok | recheck: 20 m, reran bee_farplan2.py (west and front): 4 closed doorways, +0.10 to +0.42 dB.
P7.5.6 | ok | recheck: 20 m, reran bee_farplan.py on the front, west matches bee_rerun.txt: ranks 9 and 121 front, 38 and 42 west.
P7.5.8 | ok | recheck: 20 m, matches the walls-cut control in farplan_test.md; not rerun.
P7.5.12 | ok | recheck: 20 m, reran bee_farplan2.py (west and front): 2 of 6 matches; ruling rests on the no-plans order.
P7.5.13 | ok | recheck: 20 m, reran bee_farplan.py on the front, west matches bee_rerun.txt: -14.5 dB at 5 % small, +0.06 at 5 % large; "outline is measured" has no 20 m number.
P7.5.16 | ok | recheck: 20 m, 1.9 of 12.0 m matches farplan_test.md; not rerun.
P7.5.19 | ok | recheck: 20 m, farplan_test.md says a winner remains with walls cut; the 3.47 dB gap is not in a saved file, not rerun.
P7.5.20 | ok | recheck: 20 m, reran bee_farplan.py on the front, west matches bee_rerun.txt: 0.1 m moves 0.04 dB west, 0.14 front.
P7.6.1 | ok | recheck: 20 m, 1.8 of 16.1 m matches farplan_test.md; not rerun.
P7.6.8 | ok | recheck: 20 m, matches farplan_test.md; note the 200-plan front winner had 9.7 of 16.1 m right.
P7.6.9 | ok | recheck: 20 m, reran bee_farplan2.py (west and front): true plan 1st of 201.
P7.6.13 | ok | recheck: 20 m, reran bee_farplan2.py (west and front): 0.86 dB against 2.59 dB.
P7.6.16 | ok | recheck: 20 m, rank 3 of 201 to 8 of 1001 matches farplan_test.md; not rerun.
P7.6.18 | ok | recheck: 20 m, reran bee_farplan.py on the front, west matches bee_rerun.txt: 4 % of 200 on the front.
P7.7.12 | ok | recheck: 20 m, 0.6 of 12.0 m matches farplan_test.md; not rerun.
P7.7.17 | ok | recheck: 20 m, reran bee_farplan.py on the front, west matches bee_rerun.txt: added wall wins 2 % west, 4 % front.
P7.8.3 | weaker | recheck: 20 m, the only number is from 1.0 m; the ruling rests on the no-plans order alone, the row says so.
P7.8.7 | weaker | recheck: 20 m, Raven table: the gain is only at the unfrozen -40 dB, at -32 there was nothing to remove on G502 front, and G503 front got worse at -40 (false 25.0 to 29.9 m). State test is right.

## Crow's five rows redone for 20 m (Otter, 04:05)
P9.8.2 | ok | recheck: 20 m, 1.1 m of garden-depth wall with the blank off matches Ibis's rerun; state test is right.
P9.8.20 | ok | recheck: 20 m, -47 dB from 2.3 m and -40 from 2.8 m match far_copy_out.txt (medians of all lanes; blank lanes alone read lower).
P9.10.6 | ok | recheck: 20 m, -8 to +4 dB matches my P1.9.7 row; that figure assumes our drawn block, outer loss not settled.
P9.10.29 | weaker | recheck: 20 m, 0.20 is in bat/items.md and bat/far_people_12dbi.txt, not in people P6.2.6 (that row says 0.14); it needs 12 dBi (0.11 at 8 dBi) and Owl used all four sides. State test is right.
P10.4.16 | weaker | recheck: 20 m, the question was spread between houses for people; the new number is walls on one unseen house against the tuned one, so no 20 m spread figure exists. State test is right.

## Seal's 24 second-key rows (Otter, 04:14)
P8.7.4 | ok | recheck: 20 m, reran seal_sums.py; 0.0041 dB over 10 m times 3.7 is under 0.016.
P8.7.7 | ok | recheck: 20 m, position receiver is in hardware.md; night walk honestly not tried.
P8.7.10 | ok | recheck: 20 m, 0.35 to 0.27 and 0.30 to 0.26 match holes.md (filled, setting .02, aimed scans).
P8.7.19 | ok | recheck: 20 m, test is right; battery run not measured.
P8.8.2 | ok | recheck: 20 m, test is right; numbers as checked before.
P8.8.12 | ok | recheck: 20 m, test is right; numbers as checked before.
P8.8.14 | ok | recheck: 20 m, test is right; numbers as checked before.
P8.8.16 | ok | recheck: 20 m, test is right; numbers as checked before.
P8.9.5 | weaker | recheck: 20 m, 0.21/0.76 is 16 MHz steps with no filling, west only (front 0.66/0.66), not the interpolation the question asks about; the 1 m interpolation run was 0.47/0.84 and the possible 15 % time saving was objected before. Say that, or test.
P8.9.15 | ok | recheck: 20 m, reran: -72 dB at 250 ns; 37 m there and back is 247 ns.
P8.9.18 | ok | recheck: 20 m, test is right.
P8.10.14 | ok | recheck: 20 m, one_day.md is the 1 m analyser plan, so test is right.
P8.10.19 | ok | recheck: 20 m, sums redone from hardware.md (1,645; 916; AED 805); opened Nuand 540, DigiKey divider 126.74 none in stock, SparkFun 259.95; other prices not opened. Add the second unit (about USD 816 and one pole) to the row.
P8.10.20 | ok | recheck: 20 m, stop column of hardware.md rows 2 to 6.
P9.1.5 | ok | recheck: 20 m, floor wording and the 2 m camera now stated; test is right.
P9.2.4 | ok | recheck: 20 m, reran: 147 m and -4 dB; level from memory, test is right.
P9.2.5 | wrong | recheck: 20 m, 84 dB under the direct signal does not rule it out: the script echo -165 dBm is about 27 dB over thermal noise in a 1/120 s bin (about -192 dBm); no noise sum, and it is at 4 m, not 20 m. Scaled to 27 m it is about 10 dB over noise, about 5 under through a garden wall (my sum, 15 dB wall assumed). Make it test.
P9.2.11 | ok | recheck: 20 m, reran: 15, 4, 0.3.
P9.2.15 | weaker | recheck: 20 m, 86 to 122 dB reran; the "window path about 50 dB" is in no cited script. Drop it or show the sum.
P9.2.16 | weaker | recheck: 20 m, 70 to 122 dB reran, but block only; no window path summed, so "no usable echo" holds for through wall only. Say so or test.
P9.4.10 | ok | recheck: 20 m, reran: 1.36 and 0.28 K; test is right.
P9.4.15 | ok | recheck: 20 m, test is right; 4.6 cm as checked before, distance not given.
P9.5.8 | ok | recheck: 20 m, test is right; electric field not summed.
P9.5.18 | ok | recheck: 20 m, reran: -255 dB at 20 m.
P8.9.5 | ok | recheck: 20 m, after the fix: test, 1 m run named as such.
P9.2.5 | ok | recheck: 20 m, after the fix: test, waits for a link sum.
P9.2.15 | ok | recheck: 20 m, after the fix: claim limited to block walls.
P9.2.16 | ok | recheck: 20 m, after the fix: claim limited to block walls.
P8.10.19 | ok | recheck: 20 m, after the fix: second unit listed.

## Fox's 7 repaired rows (Otter, 04:28)
P1.1.14 | ok | recheck: 20 m, er 2.5 to 5 sums redone (11.6 to 24.7 cm and 5.8 to 12.4 cm); 25 and 22 to 34 cm are in the table; the 50 cm line is gone.
P1.2.17 | ok | recheck: 20 m, 4 cells matches; the merge distance is now stated as not computed; test is right.
P1.3.8 | ok | recheck: 20 m, 23.6, 26.3 and worst about 50 dB match hard_numbers.json; the paper itself not opened.
P1.4.13 | ok | recheck: 20 m, numbers match my focused run; says 1 m, west; test is right.
P1.5.1 | ok | recheck: 20 m, no touching the house, laser not tried; test is right.
P1.6.9 | ok | recheck: 20 m, reran fox_highsums.py: 29, 12, 40, 20 dB at 10 m V and 44 dB for 25 mW match.
P1.7.7 | ok | recheck: 20 m, same figures as P1.4.13; test is right.

Note 04:31 (Otter): P9.8.20 (Crow), which I marked ok, quotes my -47 and -40 dB from the first, unaimed scan; on the aimed west scan the copy median is -28.7 dB. The geometry it rests on stands; the two levels should be changed or dropped.

## Fox's 13 geometry rows (Otter, 04:36)
P1.1.16 | weaker | recheck: 20 m, my sum: -8.1 dB a bounce is one thick face; a 10 cm lossless slab averages 2R/(1+R) = -5.7 dB over the band, so the repeat is about 13 dB down, not 17.5 (spread 1.2 dB, depth shift right). Say which wall, or give 13 to 18.
P1.1.19 | ok | recheck: 20 m, two antennas at the same street line put the mirror point at that line, -22.1 m, outside the house; true for mirror echoes only.
P1.1.20 | ok | recheck: 20 m, same geometry, -22.1 m.
P1.2.1 | ok | recheck: 20 m, my sum: 0.1 m x 6 m taper length over (1.13 m)^2 gives -6.6 dB against -7.8; the end face exists only where the side wall stops free, not where it butts into the outer wall.
P1.4.1 | ok | recheck: 20 m, 37.47 - 37.1 = 0.37 m behind the far wall; first copy 3.4 m in front of the face.
P1.4.2 | ok | recheck: 20 m, lambda/(8 pi R): -48.5 and -75.4 dB.
P1.4.8 | weaker | recheck: 20 m, 41 to 56 m folds to 0.2 to 15.2 m depth, but a street wall can be behind us: 3.3 to 18.5 m from the radar in any direction also folds onto the rooms by the back lobe, with no house to pass.
P1.6.2 | ok | recheck: 20 m, 4 x 15 x sin 20 / 0.094 = 219.
P1.6.3 | ok | recheck: 20 m, 0.094 x 27 / (2 x 2) = 63 cm; over 5.5 m, 23 cm.
P1.6.7 | ok | recheck: 20 m, 1312 x half the sector in radians: 465 at 40.6 degrees, 1292 at 113.
P1.6.8 | ok | recheck: 20 m, 4 x 465 = 1860, 0.45 of 4120.
P1.6.11 | weaker | recheck: 20 m, 160000 x log2(7) x 0.484 = 217,000 bits, but the question asks bits per second and no time is given, and the 8 dB a number is not shown from 20 m; make it test.
P1.6.19 | ok | recheck: 20 m, lambda R / (2 x 20 m): 6.3 and 4.2 cm.
P1.1.16 | ok | recheck: 20 m, 10 cm: 2 x 5.8 + 1.2 = 12.8 dB; thick 17.5; both now stated.
P1.4.8 | ok | recheck: 20 m, 22.1 - 18.74 = 3.4 and 37.1 - 18.74 = 18.4 m; behind-the-radar fold now stated.
P1.6.11 | ok | recheck: 20 m, test is right; 217,000 bits a side only if 8 dB holds.

## Fox's audit rows (Otter, 04:38)
P1.4.10 | ok | recheck: 20 m, bar strip focused -13.5 dB holds with a 10 times finer step; 24 to 25 dB at one place as printed (focused figure is for 27 m).
P1.8.16 | ok | recheck: 20 m, -24 to -47 dB matches my aimed medians; block figures as rerun by Gecko and Mole; test is right.
P1.1.9 | weaker | recheck: 20 m, the -24 dB focused comes from 5 mm points across a 1.9 cm strip; at 0.5 mm it is -22 dB (my rerun). Say about -22.
P1.2.4 | ok | recheck: 20 m, 0.7 x 28 / 27 = 0.73 m.
P1.2.15 | weaker | recheck: 20 m, the -32 and -39 dB are from my edge loss model, which the trace did not bear out (aimed garden copies are -28 to -27 dB west and front); 2.08 m and 0.45 m are right. Drop the two levels; test stays.
P1.8.2 | ok | recheck: 20 m, villa file gaps 2.49 west, 2.08 east.
P1.8.7 | ok | recheck: 20 m, a neighbour at 4.15 to 5.65 m is inside the 20 m; test is right.
P1.2.11 | ok | recheck: 20 m, reran fox_materials.py: gypsum pair 2.1 dB once, echo -5.8 dB; "a 10 cm wall differs less" carries no number.

## Fox's three step error rows (Otter, 04:40)
P1.1.8 | ok | recheck: 20 m, 2.2 cm strip against my 10 cm figure: -7.8 + 20 log10(2.17/10) = -21.1 dB.
P1.1.9 | ok | recheck: 20 m, 1.9 cm strip: -22.0 dB by the same scaling, -21.8 at 0.5 mm steps.
P1.2.15 | ok | recheck: 20 m, 2.08 - 1.63 = 0.45 m and no level quoted; 2.08 m is for pole heights, from 6 m the same sum gives 2.41 m.

## Run now, 04:55 (G502 aimed pole scans west and front, 20 m, simulated; script sim/lab/otter_now.py)
Kill numbers, written before the run:
- P2.1.2 split by row: the finding "pole height does not fade the garden copy" dies if the 2.3 m and 2.8 m medians differ by more than 6 dB, or either row has the copy over -32 dB in under 50 % of wall-free lanes. Control: a wrong depth, 1.35 m, in lanes with no wall there.
- P2.5.5 high band (4.0 to 4.8 GHz) minus low (1.6 to 2.4): the idea dies for this stand if walls against garden copy separate under 0.80 (0.5 is a coin) on either side, or within 0.10 of walls moved 1.0 m.
- P2.5.19 width in depth 6 dB under the peak: dies the same way, under 0.80 or within 0.10 of the moved walls.
Result: no kill number triggered against the garden copy (0.94/0.98 band, 1.00 width; 2.3 to 2.8 m differs 5.7 and 4.1 dB). Moved-wall control empty (0 loud places), so all three stay test. Other-false-peak comparison was added after the first look.

## 07:23, written before the runs (stored scans only; script sim/lab/otter_more.py)
- P2.4.5 fold: the 4 MHz west file against itself with every other tone (8 MHz), same trace. Folding "adds nothing from the ground" dies if the frozen rule's drawn lines differ by more than 0.5 m in total.
- P2.3.18 corners: wrong lines in the lanes within 1.5 m of either house corner (west and front aimed). The corner row is not a problem if their wrong share is no higher than in the middle lanes.
- P2.5.5 and P2.5.19 on G501 front (316 places, unseen by these two features, already scored once by the frozen rule): same feature code, same kill lines as the 04:54 run (under 0.80 dies).

## 11:36, P2.5.12, written before the run (sim/lab/otter_win.py; G502 west and front aimed, G501 front over)
The mark "the garden copy changes at a window and a wall does not" dies unless, on all three files, the copy's level behind ground floor windows minus beside them is at least 3 dB above the same figure for every true wall depth with 0.3 m or more of lanes on each side.
