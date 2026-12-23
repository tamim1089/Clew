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
