P7.9.3 | ok | plan_tests_output.txt; my own bee_plan.py gives the same ranks: truth picked only in G502, other picks 0 to 7.8 m right, 22 to 44 m wrong.
P7.9.4 | ok | plan_tests_output.txt: 43 true walls, AUC 0.65, 5 % pass. Holds for this score on raw scans only.
P7.9.5 | ok | plan_tests_output.txt: 26 % of true walls under the middle wrong wall. This score, raw scans only.
P7.9.9 | wrong | DECISIONS.md P1 gives 0.00 and 0.18 for the old antenna distances on four sides, not for 1 m. Drop "at 1 m".
P7.9.11 | ok | plan_tests_output.txt: 0.0 to 7.8 m right of 47.0 to 51.0 m in the four other villas.
P7.9.12 | ok | plan_tests_output.txt typical-plan lines: 0.0 to 5.4 m right.
P7.9.13 | ok | Summed the output again: radar 26.8 right, 168.4 wrong; no radar 14.7 and 124.6 m; 14 % and 11 %.
P7.9.14 | ok | plan_tests_output.txt, true plan absent: 22.4 to 44.1 m wrong.
P7.10.1 | ok | plan_tests_output.txt typical-plan lines: 0.0 to 5.4 right, 22 to 29 m wrong.
P7.10.2 | ok | plan_tests_output.txt front side: ranks 45, 6, 109, 60, 107. bee_plan.py per-side ranks agree.
P7.10.3 | ok | plan_tests_output.txt; bee_plan.py independently gives 21, 1, 128, 19, 98 (one place differs in G504).
P7.10.4 | ok | plan_tests_output.txt: leads 0.28, 0.26, 0.53, 1.30, 0.81 dB against 0.16 dB.
P7.10.5 | ok | plan_tests_output.txt moved-wall counts; bee_plan.py shows the same effect.
P7.10.6 | ok | plan_tests_output.txt door lines: at most 0.25 dB.
P7.10.7 | ok | plan_tests_output.txt 100-rival ranks 12, 1, 65, 10, 50.
P7.10.8 | ok | plan_tests_output.txt second-generator ranks 10, 1, 134, 12, 54.
P7.10.9 | ok | plan_tests_output.txt: copied plans 2.64 to 5.26 dB; in G503 3.42 beats true 3.27.
P7.10.10 | ok | Read the 5 by 5 table: ranks 6 to 198; another plan beats the own one in G501, G503, G505.
P7.10.11 | ok | plan_tests_output.txt noise lines: 1 of 40, median 118, 2.3 dB against 6.6 to 8.9 dB.
P7.10.12 | weaker | First place once is in the output. "Nothing was tuned on them" is not shown there; say "practice villas".
P7.10.14 | ok | grep of sim/lab/ant_*.py finds no G40 to G44 villa.
P7.10.15 | weaker | A judgement about how to report, not a result. The ranks it uses are right.
P7.10.16 | ok | plan_tests_output.txt: wrong winners 2.0 to 3.7 dB over true, right one 0.16 dB.
P7.10.17 | ok | plan_tests_output.txt metres right: 3.4, 28.1, 0.0, 6.9, 7.8.
P7.10.18 | ok | plan_tests_output.txt metres wrong: 22.4, 0.0, 44.1, 27.6, 36.8.
P7.10.19 | weaker | The stored output shows 0.13 to 0.38 s, not up to 0.60 s.
P7.10.20 | ok | plan_tests_output.txt: right winner 8.3 dB lies inside the wrong winners' 6.6 to 8.9 dB. One right case only.
P8.1.3 | ok | TEAM.md: touching the house is ruled out.
P8.1.4 | ok | simulation_realism, solver table and list: wall end 1.0 and -1.3 dB, wood corners 6 to 16 dB.
P8.1.7 | ok | Reran ant_small.py through slot.sh: output identical; roughness values match.
P8.1.8 | ok | hard_villa_sources question 9: 2.8 and 0.9 dB alone, about 2 dB added in concrete (NIST grid).
P8.1.12 | ok | simulation_realism line 227: 22 dB or more under, 0.5 to 10 m, G501 back, two places.
P8.1.17 | weaker | Reasoning only, TEAM.md tests nothing. Say "should not appear in a tone receiver (not tested)".
P8.1.18 | ok | Reran ant_small.py: identical; 1 m/s for 0.1 s is 10 cm.
P8.1.20 | ok | Reran ant_small.py: 1.2 mm, 2.7 mm, at most 10 degrees.
P8.2.1 | ok | simulation_realism edge table and "Still open": 0.45 m within about 3 dB, 0.2 m square 8 dB, under 0.2 m 4 to 35 dB.
P8.2.2 | ok | Table: across 0.126 to 0.004; along the edge 0.039 stays. sim/edge_fix.py exists.
P8.2.3 | ok | "False edges at seams" paragraph matches all four numbers; sim/seam_rays.py exists.
P8.2.4 | ok | "Sixth fault" scan settings (8.4 million room) and paths_wanted test in scan_check.py.
P8.2.5 | wrong | -92 dB compares 268 with 536 million table slots, not two seeds. Seeds differ by ray error 10 to 21 dB under the echo, 2 to 7 m deep.
P8.2.6 | ok | "Seventh fault": 2.77 against 2.78 dB; sim/s_fix.py exists.
P8.2.7 | ok | Lines 210 and 238: 0.92 to 0.01; solver list: 0.5 to 7.5 dB too strong for 2 cm wood.
P8.2.8 | ok | "Twelfth fault" table, G503 west, 2.0/2.0 m: -62.4 to -24.9 dB.
P8.2.9 | ok | Repair line: senders 2 mm lower, receivers 2 mm higher.
P8.2.11 | ok | "Ninth fault": 0 to 7 dB off the moment method (thin sheets, one polarisation).
P8.2.12 | weaker | 0.013 holds at block walls; within about 1 m of pane, concrete and block meeting, jumps of 0.16 to 0.40 stay.
P8.2.13 | ok | Reflection table: door leaf -20.0 used, -10.2 true (9.8 dB); hollow.py header says each tone.
P8.2.14 | ok | "Tenth fault": 0.96 to 0.013 at block walls.
P8.2.15 | weaker | Rule holds, wrong file: up_subtract.py removes neighbour copies. The one-batch code is sim/lab/people_around.py line 51.
P8.2.16 | ok | marks_output.txt: 60 scan lines, all short_bounces=1; the side scans are among them.
P8.2.18 | ok | ls: edge_all.py, joint_check.py, fdtd2.c exist. Not rerun.
P8.2.19 | wrong | scan_check.py does test the marks, short_bounces included (made(), lines 20 to 35). One script covers both.
P8.3.1 | ok | Reflection table: door 9.8 dB too weak at 1.6 to 2.4, chipboard 5.5 dB at 4 to 4.8 GHz.
P8.3.2 | ok | Shut door table: 10.5 and 11.2 dB too strong; full wave shut minus open +0.8 and -1.6 dB.
P8.3.3 | ok | Line 347: smallest distance 13 to 17 dB, 12 places, 200,000 rays.
P8.3.4 | ok | Solver list: 0.5 to 7.5 dB, lone leaf 14.6 to 15.6 dB.
P8.3.7 | ok | Reran ant_small.py: identical; 5 mm at cos 0.3 takes 0.4 dB at most.
P8.3.10 | weaker | 0.9 to 2.8 dB is the bare grid alone. In concrete the added loss is about 2 dB once through, 4 dB there and back.
P8.3.19 | ok | "Own body" section: 10 to 19 dB under, filter 7.4 to 19.0 dB. Assumes a full 45 by 40 cm metal panel.
P8.4.1 | ok | NIST table in hard_villa_sources; opened Zhekov: 13.16 and 12.37 dB, 0.4 to 2.7 GHz.
P8.4.3 | ok | Reran ant_materials.py: identical; plain foam 0.2 dB.
P8.4.4 | ok | Outer wall table: 12.9 to 16.2 dB; "lose more" is 2.0 to 6.5 dB.
P8.4.6 | ok | Opened Zhekov: brick 5.24 and 5.54 dB; reran ITU 100 mm: 3.2 to 3.5 dB.
P8.4.9 | ok | Reran: 0.9 to 1.4 dB; Zhekov calls plasterboard negligible.
P8.4.10 | ok | "Plaster" paragraph: 12.9 to 13.4 to 14.8 dB; block_plaster.py exists.
P8.4.13 | ok | Reran: marble 1.0 to 3.4 dB, echo -3.0 to -8.3 dB.
P8.4.15 | ok | Reran: 0.2 dB, -29 dB.
P8.4.16 | ok | Reran: foil 115.6 to 136.1 dB.
P8.4.17 | weaker | Reran: 1.5 to 3.2 dB. Shakya's table says 1 cm clear glass, the text says 0.5 cm; give both.
P8.4.18 | ok | Reran: 0.6 dB in 1.6 to 2.4 GHz, 8.6 dB in 4.0 to 4.8 GHz.
P8.4.19 | ok | Opened Zhekov: 23.6 and 26.3 dB means, about 50 dB peak, low-e windows.
P8.4.20 | ok | Opened Shakya table II: 4.5 cm door 5.8 dB; reran wood 0.7 to 1.4 dB.
P8.4.21 | ok | Opened Shakya table II: steel door 43.2 dB co-pol.
P8.4.22 | ok | Reran ant_materials.py: metal sheet opaque, echo 0 dB.
P8.4.25 | ok | Reran: muscle 51.8, 2.30 S/m, 1.7 cm, fat 8.7 cm, body echo matches. Gabriel page not reopened.
P8.4.26 | ok | Reran: dry sand -11.4, paving -4.7 to -4.9 dB.
P8.4.27 | ok | Reran: wet ground -3.7 to -4.2 dB.
P8.4.29 | ok | Reran ant_small.py: pool -2.0 dB.
P8.6.1 | ok | simulation_realism spread paragraph: width 15.00 m in all 200.
P8.6.3 | ok | Recounted real_villa_plans.csv: 11.8 to 33.7 by 15.1 to 34.0 m.
P8.6.5 | ok | Spread paragraph: 4 to 13 closed areas, middle 9.
P8.6.7 | ok | Reran ant_houses.py; wall table: second wall -5.5 (-9.4 to -1.9) dB. Against the even slab scans it is -11.1 dB.
P8.6.8 | ok | Reran ant_houses.py: 1.89 to 2.95, middle 2.44 m. The Al Raha rules I read give no wall height.
P8.6.9 | ok | Reran ant_houses.py: 3.5 to 7.4 m, 2.25 sides.
P8.6.10 | ok | Reran ant_houses.py: 7 to 19 windows, 18.3 to 46.5 dB.
P8.6.11 | ok | Reran ant_houses.py furniture counts.
P8.6.12 | ok | Reran ant_houses.py: floor things 0.
P8.6.14 | ok | Spread paragraph: same outline on both floors.
P8.6.17 | weaker | 0.0003 is at 1 % wrong. Drawing 15 % of the metres shows 5.7 % of walls, and a typical plan gets up to 5.4 m (P7.9.12).
P8.6.18 | ok | Clutter table, G42 10 %: 45.1 and 11.1 m, old scans.
P8.6.19 | ok | Reran ant_houses.py: share 0.13, identical 0.
P8.6.20 | ok | Recounted the csv: 11 of 13 inside 11 to 28 by 10 to 24 m; 0.41 against 0.28 and 0.26 m per m2.

## Raven, 20 m rows (23:08)
P2.7.1 | ok | recheck: 20 m, reran raven_far_p2/p3.py without writing (text identical), heights, gaps and neighbour distances checked against villa G502
P2.7.3 | ok | recheck: 20 m, reran raven_far_p2/p3.py without writing (text identical), heights, gaps and neighbour distances checked against villa G502
P2.7.5 | ok | recheck: 20 m, reran raven_far_p2/p3.py without writing (text identical), heights, gaps and neighbour distances checked against villa G502
P2.7.12 | ok | recheck: 20 m, reran raven_far_p2/p3.py without writing (text identical), heights, gaps and neighbour distances checked against villa G502
P2.7.14 | ok | recheck: 20 m, reran raven_far_p2/p3.py without writing (text identical), heights, gaps and neighbour distances checked against villa G502
P2.7.18 | ok | recheck: 20 m, reran raven_far_p2/p3.py without writing (text identical), heights, gaps and neighbour distances checked against villa G502
P2.7.19 | ok | recheck: 20 m, reran raven_far_p2/p3.py without writing (text identical), heights, gaps and neighbour distances checked against villa G502
P2.8.6 | ok | recheck: 20 m, reran raven_far_p2/p3.py without writing (text identical), heights, gaps and neighbour distances checked against villa G502
P2.9.5 | ok | recheck: 20 m, reran raven_far_p2/p3.py without writing (text identical), heights, gaps and neighbour distances checked against villa G502
P2.9.6 | ok | recheck: 20 m, reran raven_far_p2/p3.py without writing (text identical), heights, gaps and neighbour distances checked against villa G502
P2.9.9 | ok | recheck: 20 m, reran raven_far_p2/p3.py without writing (text identical), heights, gaps and neighbour distances checked against villa G502
P2.9.12 | ok | recheck: 20 m, reran raven_far_p2/p3.py without writing (text identical), heights, gaps and neighbour distances checked against villa G502
P2.9.17 | ok | recheck: 20 m, reran raven_far_p2/p3.py without writing (text identical), heights, gaps and neighbour distances checked against villa G502
P2.9.18 | ok | recheck: 20 m, reran raven_far_p2/p3.py without writing (text identical), heights, gaps and neighbour distances checked against villa G502
P2.9.20 | ok | recheck: 20 m, reran raven_far_p2/p3.py without writing (text identical), heights, gaps and neighbour distances checked against villa G502
P2.10.9 | ok | recheck: 20 m, reran raven_far_p2/p3.py without writing (text identical), heights, gaps and neighbour distances checked against villa G502
P2.10.13 | ok | recheck: 20 m, reran raven_far_p2/p3.py without writing (text identical), heights, gaps and neighbour distances checked against villa G502
P3.1.1 | ok | recheck: 20 m, reran raven_far_p2/p3.py without writing (text identical), heights, gaps and neighbour distances checked against villa G502
P3.1.2 | ok | recheck: 20 m, reran raven_far_p2/p3.py without writing (text identical), heights, gaps and neighbour distances checked against villa G502
P3.1.5 | ok | recheck: 20 m, reran raven_far_p2/p3.py without writing (text identical), heights, gaps and neighbour distances checked against villa G502
P3.1.6 | ok | recheck: 20 m, reran raven_far_p2/p3.py without writing (text identical), heights, gaps and neighbour distances checked against villa G502
P3.1.7 | ok | recheck: 20 m, reran raven_far_p2/p3.py without writing (text identical), heights, gaps and neighbour distances checked against villa G502
P3.1.8 | ok | recheck: 20 m, reran raven_far_p2/p3.py without writing (text identical), heights, gaps and neighbour distances checked against villa G502
P3.1.9 | ok | recheck: 20 m, reran raven_far_p2/p3.py without writing (text identical), heights, gaps and neighbour distances checked against villa G502
P3.1.10 | ok | recheck: 20 m, reran raven_far_p2/p3.py without writing (text identical), heights, gaps and neighbour distances checked against villa G502
P3.1.11 | ok | recheck: 20 m, reran raven_far_p2/p3.py without writing (text identical), heights, gaps and neighbour distances checked against villa G502
P3.1.12 | ok | recheck: 20 m, reran raven_far_p2/p3.py without writing (text identical), heights, gaps and neighbour distances checked against villa G502
P3.1.13 | ok | recheck: 20 m, reran raven_far_p2/p3.py without writing (text identical), heights, gaps and neighbour distances checked against villa G502
P3.1.14 | ok | recheck: 20 m, reran raven_far_p2/p3.py without writing (text identical), heights, gaps and neighbour distances checked against villa G502
P3.1.15 | ok | recheck: 20 m, reran raven_far_p2/p3.py without writing (text identical), heights, gaps and neighbour distances checked against villa G502
P3.1.17 | ok | recheck: 20 m, reran raven_far_p2/p3.py without writing (text identical), heights, gaps and neighbour distances checked against villa G502
P3.1.18 | ok | recheck: 20 m, reran raven_far_p2/p3.py without writing (text identical), heights, gaps and neighbour distances checked against villa G502
P3.1.19 | ok | recheck: 20 m, reran raven_far_p2/p3.py without writing (text identical), heights, gaps and neighbour distances checked against villa G502
P3.1.20 | ok | recheck: 20 m, reran raven_far_p2/p3.py without writing (text identical), heights, gaps and neighbour distances checked against villa G502
P3.2.1 | ok | recheck: 20 m, reran raven_far_p2/p3.py without writing (text identical), heights, gaps and neighbour distances checked against villa G502
P3.2.2 | ok | recheck: 20 m, reran raven_far_p2/p3.py without writing (text identical), heights, gaps and neighbour distances checked against villa G502
P3.2.4 | ok | recheck: 20 m, reran raven_far_p2/p3.py without writing (text identical), heights, gaps and neighbour distances checked against villa G502
P3.2.7 | ok | recheck: 20 m, reran raven_far_p2/p3.py without writing (text identical), heights, gaps and neighbour distances checked against villa G502
P3.2.8 | ok | recheck: 20 m, reran raven_far_p2/p3.py without writing (text identical), heights, gaps and neighbour distances checked against villa G502
P3.2.9 | ok | recheck: 20 m, reran raven_far_p2/p3.py without writing (text identical), heights, gaps and neighbour distances checked against villa G502
P3.2.10 | ok | recheck: 20 m, reran raven_far_p2/p3.py without writing (text identical), heights, gaps and neighbour distances checked against villa G502
P3.2.11 | ok | recheck: 20 m, reran raven_far_p2/p3.py without writing (text identical), heights, gaps and neighbour distances checked against villa G502
P3.2.12 | ok | recheck: 20 m, reran raven_far_p2/p3.py without writing (text identical), heights, gaps and neighbour distances checked against villa G502
P3.2.14 | ok | recheck: 20 m, reran raven_far_p2/p3.py without writing (text identical), heights, gaps and neighbour distances checked against villa G502
P3.2.15 | ok | recheck: 20 m, reran raven_far_p2/p3.py without writing (text identical), heights, gaps and neighbour distances checked against villa G502
P3.2.16 | ok | recheck: 20 m, reran raven_far_p2/p3.py without writing (text identical), heights, gaps and neighbour distances checked against villa G502
P3.2.18 | ok | recheck: 20 m, reran raven_far_p2/p3.py without writing (text identical), heights, gaps and neighbour distances checked against villa G502
P3.2.19 | ok | recheck: 20 m, reran raven_far_p2/p3.py without writing (text identical), heights, gaps and neighbour distances checked against villa G502
P3.3.4 | ok | recheck: 20 m, reran raven_far_p2/p3.py without writing (text identical), heights, gaps and neighbour distances checked against villa G502
P3.3.5 | ok | recheck: 20 m, reran raven_far_p2/p3.py without writing (text identical), heights, gaps and neighbour distances checked against villa G502
P3.3.6 | ok | recheck: 20 m, reran raven_far_p2/p3.py without writing (text identical), heights, gaps and neighbour distances checked against villa G502
P3.3.7 | ok | recheck: 20 m, reran raven_far_p2/p3.py without writing (text identical), heights, gaps and neighbour distances checked against villa G502
P3.3.10 | ok | recheck: 20 m, reran raven_far_p2/p3.py without writing (text identical), heights, gaps and neighbour distances checked against villa G502
P3.3.11 | ok | recheck: 20 m, reran raven_far_p2/p3.py without writing (text identical), heights, gaps and neighbour distances checked against villa G502
P3.3.15 | ok | recheck: 20 m, reran raven_far_p2/p3.py without writing (text identical), heights, gaps and neighbour distances checked against villa G502
P3.3.16 | ok | recheck: 20 m, reran raven_far_p2/p3.py without writing (text identical), heights, gaps and neighbour distances checked against villa G502
P3.3.18 | ok | recheck: 20 m, reran raven_far_p2/p3.py without writing (text identical), heights, gaps and neighbour distances checked against villa G502
P3.3.19 | ok | recheck: 20 m, reran raven_far_p2/p3.py without writing (text identical), heights, gaps and neighbour distances checked against villa G502
P3.3.20 | ok | recheck: 20 m, reran raven_far_p2/p3.py without writing (text identical), heights, gaps and neighbour distances checked against villa G502
P3.4.1 | ok | recheck: 20 m, reran raven_far_p2/p3.py without writing (text identical), heights, gaps and neighbour distances checked against villa G502
P3.4.3 | ok | recheck: 20 m, reran raven_far_p2/p3.py without writing (text identical), heights, gaps and neighbour distances checked against villa G502
P3.4.4 | ok | recheck: 20 m, reran raven_far_p2/p3.py without writing (text identical), heights, gaps and neighbour distances checked against villa G502
P3.4.6 | ok | recheck: 20 m, reran raven_far_p2/p3.py without writing (text identical), heights, gaps and neighbour distances checked against villa G502
P3.4.7 | ok | recheck: 20 m, reran raven_far_p2/p3.py without writing (text identical), heights, gaps and neighbour distances checked against villa G502
P3.4.8 | ok | recheck: 20 m, reran raven_far_p2/p3.py without writing (text identical), heights, gaps and neighbour distances checked against villa G502
P3.4.9 | ok | recheck: 20 m, reran raven_far_p2/p3.py without writing (text identical), heights, gaps and neighbour distances checked against villa G502
P3.4.10 | ok | recheck: 20 m, reran raven_far_p2/p3.py without writing (text identical), heights, gaps and neighbour distances checked against villa G502
P3.4.13 | ok | recheck: 20 m, reran raven_far_p2/p3.py without writing (text identical), heights, gaps and neighbour distances checked against villa G502
P3.4.17 | ok | recheck: 20 m, reran raven_far_p2/p3.py without writing (text identical), heights, gaps and neighbour distances checked against villa G502

## Raven's rewritten 20 m rows (23:45)
P2.7.2 | ok | recheck: 20 m, reran raven_far_fix.py (27 rows identical), raven_copy_check.py on the west and front pole and west drone scans, otter_far_rows.py, mole_far_calc.py
P2.7.6 | ok | recheck: 20 m, reran raven_far_fix.py (27 rows identical), raven_copy_check.py on the west and front pole and west drone scans, otter_far_rows.py, mole_far_calc.py
P2.7.11 | ok | recheck: 20 m, reran raven_far_fix.py (27 rows identical), raven_copy_check.py on the west and front pole and west drone scans, otter_far_rows.py, mole_far_calc.py
P2.7.13 | ok | recheck: 20 m, reran raven_far_fix.py (27 rows identical), raven_copy_check.py on the west and front pole and west drone scans, otter_far_rows.py, mole_far_calc.py
P2.8.1 | ok | recheck: 20 m, reran raven_far_fix.py (27 rows identical), raven_copy_check.py on the west and front pole and west drone scans, otter_far_rows.py, mole_far_calc.py
P2.8.9 | ok | recheck: 20 m, reran raven_far_fix.py (27 rows identical), raven_copy_check.py on the west and front pole and west drone scans, otter_far_rows.py, mole_far_calc.py
P2.9.2 | ok | recheck: 20 m, reran raven_far_fix.py (27 rows identical), raven_copy_check.py on the west and front pole and west drone scans, otter_far_rows.py, mole_far_calc.py
P2.9.3 | ok | recheck: 20 m, reran raven_far_fix.py (27 rows identical), raven_copy_check.py on the west and front pole and west drone scans, otter_far_rows.py, mole_far_calc.py
P2.9.7 | ok | recheck: 20 m, reran raven_far_fix.py (27 rows identical), raven_copy_check.py on the west and front pole and west drone scans, otter_far_rows.py, mole_far_calc.py
P2.9.8 | ok | recheck: 20 m, reran raven_far_fix.py (27 rows identical), raven_copy_check.py on the west and front pole and west drone scans, otter_far_rows.py, mole_far_calc.py
P2.9.10 | ok | recheck: 20 m, reran raven_far_fix.py (27 rows identical), raven_copy_check.py on the west and front pole and west drone scans, otter_far_rows.py, mole_far_calc.py
P2.9.19 | ok | recheck: 20 m, reran raven_far_fix.py (27 rows identical), raven_copy_check.py on the west and front pole and west drone scans, otter_far_rows.py, mole_far_calc.py
P2.10.4 | ok | recheck: 20 m, reran raven_far_fix.py (27 rows identical), raven_copy_check.py on the west and front pole and west drone scans, otter_far_rows.py, mole_far_calc.py
P2.10.14 | ok | recheck: 20 m, reran raven_far_fix.py (27 rows identical), raven_copy_check.py on the west and front pole and west drone scans, otter_far_rows.py, mole_far_calc.py
P3.2.3 | ok | recheck: 20 m, reran raven_far_fix.py (27 rows identical), raven_copy_check.py on the west and front pole and west drone scans, otter_far_rows.py, mole_far_calc.py
P3.2.5 | ok | recheck: 20 m, reran raven_far_fix.py (27 rows identical), raven_copy_check.py on the west and front pole and west drone scans, otter_far_rows.py, mole_far_calc.py
P3.2.13 | ok | recheck: 20 m, reran raven_far_fix.py (27 rows identical), raven_copy_check.py on the west and front pole and west drone scans, otter_far_rows.py, mole_far_calc.py
P3.2.17 | ok | recheck: 20 m, reran raven_far_fix.py (27 rows identical), raven_copy_check.py on the west and front pole and west drone scans, otter_far_rows.py, mole_far_calc.py
P3.3.8 | ok | recheck: 20 m, reran raven_far_fix.py (27 rows identical), raven_copy_check.py on the west and front pole and west drone scans, otter_far_rows.py, mole_far_calc.py
P3.3.14 | ok | recheck: 20 m, reran raven_far_fix.py (27 rows identical), raven_copy_check.py on the west and front pole and west drone scans, otter_far_rows.py, mole_far_calc.py
P3.4.2 | ok | recheck: 20 m, reran raven_far_fix.py (27 rows identical), raven_copy_check.py on the west and front pole and west drone scans, otter_far_rows.py, mole_far_calc.py

## Raven's six rows, second look (00:13)
P2.7.4 | ok | recheck: 20 m, row now says the strip is unseen and height does not tell copy from wall
P2.9.1 | ok | recheck: 20 m, same; masking also hides a real wall there
P2.9.4 | ok | recheck: 20 m, with the garden wall 16 and 63 dB become -8 and +38, matching otter_far_rows.py
P3.1.3 | ok | recheck: 20 m, same numbers as P2.9.4
P3.1.16 | ok | recheck: 20 m, -24/-15/-15 dB match the [BOTH] lines of otter_far_rows.py
P2.9.11 | ok | recheck: 20 m, the 0.20-wrong condition and the 0.52 figure are now stated

## Crane's 20 m rows (03:50)
P4.3.5 | ok | recheck: 20 m, reran crane_far_rows_aim.py west front (same as far_aim_rows.txt but one shuffle value, 0.14 for 0.15) and read the aimed score files
P4.3.10 | weaker | recheck: 20 m, the 4 MHz file it asks for exists (G502_west_far20_pole_fine) and was not read for the -3.69 m line
P4.4.5 | weaker | recheck: 20 m, no 20 m result of its own, only 'not run'; honest as a test, not solved
P4.4.8 | weaker | recheck: 20 m, no 20 m result of its own, only 'not run'; honest as a test, not solved
P4.4.11 | ok | recheck: 20 m, reran crane_far_rows_aim.py west front (same as far_aim_rows.txt but one shuffle value, 0.14 for 0.15) and read the aimed score files
P4.4.12 | ok | recheck: 20 m, reran crane_far_rows_aim.py west front (same as far_aim_rows.txt but one shuffle value, 0.14 for 0.15) and read the aimed score files
P4.4.13 | ok | recheck: 20 m, reran crane_far_rows_aim.py west front (same as far_aim_rows.txt but one shuffle value, 0.14 for 0.15) and read the aimed score files
P4.4.14 | ok | recheck: 20 m, reran crane_far_rows_aim.py west front (same as far_aim_rows.txt but one shuffle value, 0.14 for 0.15) and read the aimed score files
P4.4.16 | weaker | recheck: 20 m, no 20 m result of its own, only 'not run'; honest as a test, not solved
P4.4.19 | ok | recheck: 20 m, reran crane_far_rows_aim.py west front (same as far_aim_rows.txt but one shuffle value, 0.14 for 0.15) and read the aimed score files
P4.5.4 | ok | recheck: 20 m, reran crane_far_rows_aim.py west front (same as far_aim_rows.txt but one shuffle value, 0.14 for 0.15) and read the aimed score files
P4.5.5 | ok | recheck: 20 m, reran crane_far_rows_aim.py west front (same as far_aim_rows.txt but one shuffle value, 0.14 for 0.15) and read the aimed score files
P4.5.6 | weaker | recheck: 20 m, ruled out by access (my finding), not by a test; a corner or open plot does have two sides
P4.5.8 | weaker | recheck: 20 m, 0.00 only says G502 has no true wall at those depths; a wall there on another house is lost in the dropped strip
P4.5.18 | ok | recheck: 20 m, reran crane_far_rows_aim.py west front (same as far_aim_rows.txt but one shuffle value, 0.14 for 0.15) and read the aimed score files
P4.5.19 | weaker | recheck: 20 m, no 20 m result of its own, only 'not run'; honest as a test, not solved
P4.6.1 | ok | recheck: 20 m, reran crane_far_rows_aim.py west front (same as far_aim_rows.txt but one shuffle value, 0.14 for 0.15) and read the aimed score files
P4.6.20 | ok | recheck: 20 m, reran crane_far_rows_aim.py west front (same as far_aim_rows.txt but one shuffle value, 0.14 for 0.15) and read the aimed score files
P4.7.1 | weaker | recheck: 20 m, west numbers reproduce; the front face gives 0.2 m of upstairs lines and none on a wall, not said
P4.7.3 | weaker | recheck: 20 m, the aimed one-height rows show 0.25 to 0.36, not 0.19 to 0.35
P4.7.4 | wrong | recheck: 20 m, the row says only pole and 8 to 10 m files exist; results/neon has raw_hollow_G502_west_far20_drone.npz (4.5 and 6.0 m), so the test it asks for can be run now
P4.7.14 | ok | recheck: 20 m, reran crane_far_rows_aim.py west front (same as far_aim_rows.txt but one shuffle value, 0.14 for 0.15) and read the aimed score files
P4.7.15 | ok | recheck: 20 m, a question for hex; the law text was not reread by me either
P4.7.16 | ok | recheck: 20 m, a question for hex; the law text was not reread by me either
P4.7.18 | ok | recheck: 20 m, reran crane_far_rows_aim.py west front (same as far_aim_rows.txt but one shuffle value, 0.14 for 0.15) and read the aimed score files
P4.7.19 | weaker | recheck: 20 m, upstairs lines were scored from the pole files (P4.7.1) and a 4.5/6.0 m west file exists
P4.8.1 | weaker | recheck: 20 m, 27.5 m and 0.21 reproduce, but it is a limit chosen on G502 that failed on the unseen face; not solved as a way to draw walls
P4.8.15 | ok | recheck: 20 m, reran crane_far_rows_aim.py west front (same as far_aim_rows.txt but one shuffle value, 0.14 for 0.15) and read the aimed score files
P4.9.2 | weaker | recheck: 20 m, no 20 m result of its own, only 'not run'; honest as a test, not solved
P4.9.3 | weaker | recheck: 20 m, no 20 m result of its own, only 'not run'; honest as a test, not solved
P4.9.13 | weaker | recheck: 20 m, no 20 m result of its own, only 'not run'; honest as a test, not solved
P4.9.19 | weaker | recheck: 20 m, no 20 m number; ruled out because the old inputs do not exist far out
P4.10.1 | ok | recheck: 20 m, reran crane_far_rows_aim.py west front (same as far_aim_rows.txt but one shuffle value, 0.14 for 0.15) and read the aimed score files
P4.10.2 | ok | recheck: 20 m, reran crane_far_rows_aim.py west front (same as far_aim_rows.txt but one shuffle value, 0.14 for 0.15) and read the aimed score files
P4.10.4 | ok | recheck: 20 m, reran crane_far_rows_aim.py west front (same as far_aim_rows.txt but one shuffle value, 0.14 for 0.15) and read the aimed score files
P4.10.5 | ok | recheck: 20 m, reran crane_far_rows_aim.py west front (same as far_aim_rows.txt but one shuffle value, 0.14 for 0.15) and read the aimed score files
P4.10.7 | weaker | recheck: 20 m, circular: no true G502 wall lies at those depths, so 0.00 says nothing about copies on another house
P4.10.13 | weaker | recheck: 20 m, no 20 m result of its own, only 'not run'; honest as a test, not solved
P4.10.16 | ok | recheck: 20 m, reran crane_far_rows_aim.py west front (same as far_aim_rows.txt but one shuffle value, 0.14 for 0.15) and read the aimed score files

## Crane's 12 repaired rows (04:13)
P4.3.10 | ok | recheck: 20 m, reread G502 west raw echo at -3.69 m: -0.8 dB at 8 MHz, -104.0 dB at 4 MHz.
P4.5.6 | ok | recheck: 20 m, text says not measured; matches my street-side finding.
P4.5.8 | ok | recheck: 20 m, text now limits the 0.00 to G502 and names the test.
P4.7.1 | ok | recheck: 20 m, auto files: west upstairs 8.2 m, 0.82 on wall, 0.17 of places; front 0.2 m, 0.00.
P4.7.3 | ok | recheck: 20 m, far_aim_rows.txt has the one-height figures; text says the line-by-line move was not compared.
P4.7.4 | ok | recheck: 20 m, reran crane_far_bee.py drone: 0.27 of 30.4 m, 0.79 on wall.
P4.7.19 | ok | recheck: 20 m, same rerun: 0.27 of 30.4 m; noise margin marked calculated only.
P4.8.1 | ok | recheck: 20 m, 18.4 + 9.1 = 27.5 m at 0.21 wrong from the two aimed runs; failure on G503 front is said.
P4.9.13 | ok | recheck: 20 m, claude_pos_error.txt echo 5 mm: west 0.34 to 0.36 shown, front 0.30. Wrong share rose to 0.24 west.
P4.9.19 | ok | recheck: 20 m, no number claimed.
P4.10.7 | ok | recheck: 20 m, text calls the 0.00 circular and names the test.
P4.10.13 | ok | recheck: 20 m, reran the depth split: 0.29, 0.39, 0.39, 0.37, 0.28.

## Crow's 27 rows (04:14)
P9.6.11 | ok | recheck: 20 m, Beaver's attack file: 8.3 to 15 dB a wall, five walls add to about 7.5 dB of spread.
P9.6.12 | ok | recheck: 20 m, far.txt: repeater at 20 m is -54.1 dB (6 dBi) and -36.1 dB (15 dBi) under the direct echo.
P9.7.7 | ok | recheck: 20 m, walkers.md: whole echo moving +6.5 dB, one inner wall about 30 dB.
P9.7.9 | wrong | recheck: 20 m, walkers.md table: the +20 dB case (0.06) is already behind one wall, so 18 dB is 2 dB short of it, not 12. The wall is counted twice. If garden wall loss is meant, say that.
P9.7.10 | weaker | recheck: 20 m, the 0.00 is the 1 microwatt column; 25 mW is near the +20 dB column, which heard 0.06 behind one wall. Say "at most about 6 looks in 100".
P9.8.1 | ok | recheck: 20 m, reran seal_senses.py: two rooms 8 K apart give 1.36 K.
P9.8.11 | ok | recheck: 20 m, reran crow_senses.py: 109 dB through block, 82 dB window open; 44 + 44 = 88 dB at 25 mW with no garden wall.
P9.8.12 | ok | recheck: 20 m, reran seal_senses.py: 2.3 h time constant through 20 cm block.
P9.8.13 | weaker | recheck: 20 m, true for block only; light passes window glass, so a laser can reach a curtain or object behind a bare window. Say "through block walls".
P9.9.1 | ok | recheck: 20 m, text says reasoning, 0 runs, state test.
P9.9.2 | ok | recheck: 20 m, text calls it a prediction, state test.
P9.9.12 | ok | recheck: 20 m, hardware with one night recording named.
P9.9.14 | ok | recheck: 20 m, materials_output.txt: 200 mm foam 0.2 dB one way.
P9.9.15 | ok | recheck: 20 m, materials_output.txt: aluminium foil 115.6 dB and up; shutter claim now limited to solid metal.
P9.9.16 | ok | recheck: 20 m, now limited to a router with no battery; our units' batteries are a design choice.
P9.9.17 | ok | recheck: 20 m, matches Bat P6.4.13; state test.
P9.10.3 | ok | recheck: 20 m, reran crow_senses.py: 120 dB against 40 dB per tenfold distance.
P9.10.10 | ok | recheck: 20 m, lynx/radio.md gives 12 mm at 1.5 GHz; state now test.
P9.10.13 | weaker | recheck: 20 m, "cannot work from outside" holds through block only; light passes window glass. No source opened.
P10.3.3 | ok | recheck: 20 m, far_ctrl.txt: mirrored 0.00, 0.01, 0.00 against 0.60, 0.50, 0.44.
P10.3.7 | ok | recheck: 20 m, far_ctrl.txt: 0.29, 0.25 on G502, 0.49 on G503 front.
P10.3.9 | weaker | recheck: 20 m, crow_far_ctrl.py only flips each file's depths (the P10.3.3 control); no side's lines were scored against another side. Run that swap or set test.
P10.3.11 | ok | recheck: 20 m, far_ctrl.txt: 0.02 to 0.04 shown, 0.94 to 0.95 wrong.
P10.3.18 | ok | recheck: 20 m, rows_saved.txt: 88 of 89 people, 1 of 7 cats; near only, state test.
P10.4.5 | ok | recheck: 20 m, boot.txt: 0.72 to 0.76 at 2 houses, 0.86 to 0.87 at 5, 0.92 at 12, 0.95 at 50.
P10.4.10 | ok | recheck: 20 m, row cites Dwork and others (arXiv 1506.02629); claim matches what I know of the paper, not reopened tonight.
P10.4.18 | ok | recheck: 20 m, shift_add.txt: 0.07 to 0.14 sitting is 7 to 15 of 107; near only, state test.

## Rows closed on hex's order: Crow 2, Ant 5 (04:21)
P9.7.4 | ok | recheck: 20 m, NIGHT.md 22:59 line records the no-plans order; text matches.
P9.8.8 | ok | recheck: 20 m, same order line; text matches.
P7.9.16 | ok | recheck: 20 m, opened the Law 3 of 2026 page: article 5 item 9 orders a building data platform; no police access to drawings.
P7.9.17 | weaker | recheck: 20 m, text fine, but validate.py Ant faults it: no file or link. Add docs/debate/NIGHT.md.
P7.9.18 | weaker | recheck: 20 m, same fault: add docs/debate/NIGHT.md. Law 45 of 2021 is rightly marked not opened.
P7.9.19 | weaker | recheck: 20 m, same fault: add docs/debate/NIGHT.md.
P7.9.20 | ok | recheck: 20 m, plan_tests_output.txt ranks 21, 1, 128, 20, 98 of 202: first in 1 of 5. That is a 1 m simulation; say so if space.
P7.9.17 | ok | recheck: 20 m, evidence now has NIGHT.md; validate.py Ant passes (04:21).
P7.9.18 | ok | recheck: 20 m, same.
P7.9.19 | ok | recheck: 20 m, same.
