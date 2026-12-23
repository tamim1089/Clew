# Wolf checks Bee (14 solved or ruled out rows, checked 20:36)

| Row | Verdict | What I opened or redid |
|---|---|---|
| P7.1.10 | ok | Opened caworks.co/building-code: riser 100 to 180 mm, going 280 mm, width 1.0 m. 14 risers of 250 mm in sim/villa_gen.py. 20 risers and 5.3 m redone. |
| P7.1.11 | ok | Same page: 2.3 m Dubai. The Abu Dhabi 2.03 m is the general stair clause there, not a dwelling one. |
| P7.2.1 | weaker | Read the cogitatio PDF text and part of Frontiers: own entrance yes, "at the front" not found in either. |
| P7.2.2 | ok | Cogitatio 1974 and 2000 plans; Frontiers folk houses with two entrances. |
| P7.2.12 | ok | Cogitatio PDF: 1974 dirty kitchen outside; an industry person says the same for today. |
| P7.2.19 | weaker | Frontiers: approved extra bedroom, majlis, garage. Roof sleeping is described as use of the roof, not an addition. |
| P7.4.20 | ok | docs/handover/START_HERE.md line 23. |
| P7.5.2 | ok | plan_edits files: removed wall beats true plan 33, 62, 45, 50, 62 %. |
| P7.5.6 | ok | Same files: mirror ranks and 2 of 5 both ways. |
| P7.5.14 | ok | START_HERE: no valid furniture score. The "drawing has no furniture" part is plain reasoning. |
| P7.6.4 | ok | 12 mm two way at 3.2 GHz is 92 degrees, redone; rules_stats.txt. |
| P7.6.20 | ok | Margins -2.04, -3.34, -2.62, -3.67 dB in the files. |
| P7.7.2 | ok | rules_stats.txt 9 %; villa_gen.py, villa_real.py. |
| P7.7.6 | weaker | C_layout sec. 39 marks "no public UAE set" as a search summary. A search that found nothing is not solved. |

## Raven, rows redone for 20 m (checked 2026-12-23 04:00)

P2.7.6 | ok | recheck: 20 m, copy_check.txt: west pole 2.49 m reads -39 dB, above -34 dB in 47 %.
P2.8.1 | ok | recheck: 20 m, G502_west_far20_pole_aim.rank3.txt: false 31.0 to 10.0 m at -40 dB, true 16.1 m both times (one practice side).
P2.8.9 | weaker | recheck: 20 m, copy_check.txt: -39 dB is the west pole scan only, the drone reads -48 dB at that depth; "two men see it alike" is not shown by one scan.
P2.9.6 | ok | recheck: 20 m, remove_far.md line 114: front to back 13 to 28 dB, middle about 17 dB.
P2.10.14 | ok | recheck: 20 m, copy_check.txt -39 dB; no model run exists, as the row says.
P3.2.2 | ok | recheck: 20 m, raven_far_p3.py row and the 1.96 m wall geometry; 25 dB is assumed, as the row says.
P3.2.3 | ok | recheck: 20 m, reran mole_far_calc.py: open door at 2.3 m row -3.9 and -4.0 dB at 27 and 30 m.
P3.2.11 | weaker | recheck: 20 m, geometry: "under 1.96 m looks through the wall" is too broad; from a 2.8 m pole a 2.0 m point on the house face passes the wall at 2.08 m, and a drone sees lower; table height (0.75 m) is behind it (0.94 m at the wall).

## Bat and Gecko, rows on repair.txt (checked 2026-12-23 04:30, text as it stood then)

P5.8.15 | ok | recheck: 20 m, batch2.out: 1 mm leaves -17.1 dB, 10 mm +2.0 dB; calculation does not depend on distance.
P5.8.19 | weaker | recheck: 20 m, things4_house.py keeps sides=[f["side"]] only; the row still says antenna rows.
P6.3.20 | weaker | recheck: 20 m, fig_officer_view.py line 81 prints the sentence; 0.39 is in docs/handover/parts/people.md line 34, I did not find it in the cited agents file.
P10.6.2 | ok | recheck: 20 m, equations.md: c/(2 x 3.2 GHz) = 4.7 cm; 83 MHz gives 1.8 m.
P10.8.4 | ok | recheck: 20 m, du: data/oneside 6.6 GB, colab_home 2.1 GB; .gitignore line data/.
P10.8.17 | ok | recheck: 20 m, recounted done.txt: 667 item lines, 3 name a .py file.
P10.8.18 | ok | recheck: 20 m, my count 151 of 932 (stricter name match, one more script); all 146 list lines are still named nowhere.
P11.1.17 | ok | recheck: 20 m, materials_output.txt: foil 115.6 dB and up, once through.
P5.8.19 | ok | recheck: 20 m, things4_house.py: sides=[f["side"] for f in g]; the row no longer claims antenna rows.
P6.3.20 | ok | recheck: 20 m, handover/parts/people.md line 34: 0.39 a house; fig_officer_view.py writes the sentence.
P5.8.15 | ok | recheck: 20 m, batch2.out line 19: 1 mm -17.1 dB, 10 mm +2.0 dB; row is now test.
P5.9.20 | ok | recheck: 20 m, reran bat_small.py: echo -22.5 dB, once through -2.7 dB, so 5.4 dB there and back.
P5.11.15 | ok | recheck: 20 m, signal_doors_log.md lines 65-72: 9 open, 23 shut, ranges as written, open doors in two villas only.

Run-now tests, written before the run, 04:55. All calculated at 20 m, G501 to G505, no new trace.
P6.5.1 | kill | sitting share found under 0.50 with two opposite units, 8 min each, 25 mW (also killed if the gain over one unit 2 min is under 3 dB).
P6.5.2 | kill | the same for lying people: share found under 0.50.
P6.8.2 | kill | with the echo-strength line that keeps 9 in 10 people, more than 1 in 10 cats (12 dB weaker) pass. Control: shuffled labels, which must give about 9 in 10.
