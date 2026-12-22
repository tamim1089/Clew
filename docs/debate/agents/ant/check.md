# Ant checks Seal (rows marked solved or ruled out, 40 in all)

H = docs/handover/parts/simulator_and_realism.md. No row is wrong. Weaker rows carry the wording I propose.

P8.7.7 | weaker | walk.py says nothing about darkness. Say: physics of a radar that sends its own waves; night position tracking undecided.
P8.7.19 | weaker | Paper (opened) confirms devices inside are needed. The battery half is a plan, so only the passive Wi-Fi half is solved.
P8.8.1 | ok | H line 137: wall 0.1, wall and ground 0.3 to 0.8 dB.
P8.8.2 | ok | H line 116: 0.45 m within about 3 dB, 0.2 m square 8 dB too strong.
P8.8.6 | ok | H line 134: 0.110 and 0.126 to 0.039 and 0.004.
P8.8.12 | ok | H line 119 and line 273: 3.0 dB at 8 million; 10 to 11 dB from 4 m deep.
P8.8.13 | ok | H line 123: -45 and -67 dB.
P8.8.14 | ok | H line 136: 4 of 2,304, one unrepaired case.
P8.8.16 | ok | H line 137: 4.7, 10 and 1.0 dB.
P8.8.17 | weaker | Reran sim/lab/block_nist.py. With the gate the mean difference is -0.9 (5, 0.08) and 0.5 (6, 0.05) but 1.9 (5, 0.03) and -2.6 (6, 0.1). Say: within 1 dB for two of the five pairs tried, within 2.6 dB for all five.
P8.9.1 | ok | START_HERE line 89 and ARCHIVES line 13: 55 minutes; 40 x 55 = 37 h.
P8.9.2 | ok | H line 119: 4.9, 2.3, 0.5 dB.
P8.9.4 | ok | sim/walk.py lines 390 and 452: traced at the carrier, tones summed after.
P8.9.14 | ok | Reran seal_senses.py part 8: 1 of 117 for 99 %, 6 or 7 for 99.99 %. "All of it the outer wall" is not shown by the script.
P8.9.17 | ok | H line 102.
P8.9.18 | ok | results/cpu_logs/lead_comp.log (4.3 of 35.3 s) and lead_prof.log (129.9 s, then 62.8 s for two). The logs do not say which run used even slabs.
P8.10.19 | ok | G_buy_list.md lines 45, 46 and 89.
P9.1.2 | ok | arXiv 1810.10109, tables IV and VI, pages 9 to 11: 86.8/2.9 and 80.6/3.6.
P9.2.7 | ok | Reran part 10: 6.0 km. ETSI file not opened.
P9.2.11 | ok | PDG review opened (70 per m2 per s per sr); reran part 10: 653, 13, 20.
P9.2.12 | ok | Reran part 2: 2.3 h, outer face rise 0.05 K.
P9.3.1 | ok | Reran part 5: 15 dB outside; TEAM.md rules out touching.
P9.3.2 | ok | TEAM.md, contact ruled out.
P9.3.3 | weaker | Paper text opened. The window figure 0.08 % (3.7 %) holds, but with the laser through the glass onto a styrofoam object inside it got 15 % average, 44 % best with a loud loudspeaker. Say so.
P9.3.8 | ok | TEAM.md.
P9.3.9 | ok | TEAM.md.
P9.3.10 | ok | Reran part 5 levels; 90 dB rests on the assumed 45 dB each way, as the row says.
P9.3.14 | ok | arXiv 1507.01479 p.1: still persons at 6 and 8 ft behind a 4.3 cm door, marginal signal, transducers on the barrier.
P9.3.16 | ok | TEAM.md.
P9.3.20 | ok | Reran part 5: about -30 dB, levels assumed.
P9.4.6 | ok | FLIR page: glass mirrors the heat.
P9.4.9 | ok | Same FLIR page; the 8 to 14 micrometre figure is not on it as far as my reader showed.
P9.4.15 | ok | Journal abstract: 0.046 m 3D RMSE, 0.012 m length, 0.029 m vertical.
P9.4.16 | weaker | The survey (opened) also describes keyhole imaging through one small hole, and an uncovered window shows inner surfaces. Say: ruled out when windows are covered; not opened for bare windows.
P9.4.18 | ok | Reran part 10: 82 and 356 dB.
P9.5.4 | ok | Reran part 10: 3.2 hours.
P9.5.5 | ok | CG-6 brochure text: 0.1 microGal reading, 5 microGal repeatability; reran 5.2e-10.
P9.5.7 | ok | Contact ruled out in TEAM.md; the "few centimetres" reach has no source.
P9.5.15 | ok | TEAM.md.
P9.5.19 | ok | TEAM.md; reach claim unsourced.

## Fox and Mole rows, 21:07
Asked for: solved or ruled out rows of Fox and Mole with no check yet. Found none: all 141 already have an ok, weaker, wrong or source open line in some check.md (searched by row id at the line start). No rows added by me.

## Partner check of Heron's 20 m rows (2026-12-22 23:08)
P11.6.11 | ok | recheck: 20 m, mole/far_calc.txt prints wood -2.7 dB against block
P11.7.1 | ok | recheck: 20 m, depth cell 4.7 cm and about 5 cm along the wall recomputed
P11.8.2 | ok | recheck: 20 m, tdra.txt table gives -85 dBm/MHz at 1.6 to 2.7 GHz; -54.6 dBm recomputed
P11.8.6 | ok | recheck: 20 m, reran heron_far_rows.py; assumes a 10.8 m deep house
P11.8.12 | ok | recheck: 20 m, opened the GCAA page: recreational drones fly in daytime and good weather only
P11.8.15 | ok | recheck: 20 m, 0.10 V/m recomputed
P11.9.1 | wrong | recheck: 20 m, wolf/far.out: 0.05 and 0.67 are WITHOUT the garden wall. With it (the ADDED block) 25 mW one unit 16 min gives standing 0.19 (0.10 at 2 min), two units up to 0.29. The row says "through the garden wall ... 0.67"
P11.9.7 | ok | recheck: 20 m, 58 and 29 deg recomputed
P11.9.8 | weaker | recheck: 20 m, true only for a 2.0 m wall; practice villas have middle 2.4 m and up to 2.95 m, above a 2.3 m pole (ant/far_rows_output.txt)
P11.9.12 | ok | recheck: 20 m, reran, 56 to 60 m
P11.9.14 | ok | recheck: 20 m, same distance; a choice about cables, not tested
P11.9.17 | weaker | recheck: 20 m, row has no number of its own for 20 m (pole unweighed)
P11.9.18 | weaker | recheck: 20 m, row has no 20 m number; it says the old totals don't hold

## Owl radio table against .23 (2026-12-22 23:20, calculated; ant_owl_gap.py, ant/owl_gap_output.txt)
Owl code, 2.8 m pole, two units 8 min, standing: as is 0.90 (both floors; his posted 0.92) / 0.81 ground; no panel 0.79 / 0.60; 25 dB every line 0.60 / 0.71; both 0.31 / 0.41. The 0.60 and 0.71 pair is both floors / ground: upstairs drops more when forced through the wall. Wolf, ground floor: 0.23.

## Even-slab run against my prediction (2026-12-22 23:44, simulated; ant_even_score.py bfbe701f, unchanged)
Against the hollow face, at 0, 0.3, 0.6, 1.05, 1.20, 1.50 m: hollow 0 -14 -32 -42 -41 -60; even slabs -1 -30 -41 -45 -41 -87.
By the frozen lines: NOT THE CELLS (-45 and -41; 1.05 m is exactly at the edge). My bet (mixed, -48 and -44) was WRONG.
The cells do make the near part (0.3 and 0.6 m) and the far tail (1.5 m). The line at 1.20 m does not move at all. Next suspect: the ground sheet, not tested.

## The shallow lines, settled (2026-12-22 23:49, simulated and calculated; ant_wall_echo.py, ant_wall_echo2.py, ant/wall_echo_output.txt)
G502 west: 0.3 to 1.0 m is the outer block echoing in itself (gone with even slabs, matches the block alone). 0.45 m is the roof edge. 1.12 to 1.26 m is the roof edge with one leg by way of the ground.
"Not the cells" above holds only for the line at 1.2 m. My earlier "not roof (0.4 to 0.5 m)" was about the 1.05 m line and missed the ground leg.
