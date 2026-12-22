# Finding a standing person in a hard villa (started 2026-12-17 22:20)

Simulated, exploratory, no prediction written beforehand. Code: sim/lab/people_points.py; night runs: PC 1, ~/clew-claude/hard/night_people.sh, scores in out/people_<villa>.jsonl.

**Setup.** The radar stands still at five spots over the garden wall (y -1.8 m, height 2.0 m) with eight antennas over 1.4 m, 16 pairs, 1.6 to 4.8 GHz, 1 uW EIRP per tone. A person stands at each free spot of a 1 m grid on the ground floor and sways 5 mm in depth. The person is a point at 1.2 m with -7 dBsm, the weak end of the values measured at 2.89 GHz by Schultz, Burgener and King (1958). The way in and the way out are ray traced through the furnished villa. Two looks are subtracted, so everything that stands still drops out. Threshold: one false alarm in 1000 empty pictures. Best of the five spots counts. "Right place" means within 1 m.

**First villa, G41 (126 spots)**

| Setting | Seen | Right place | Front rooms, seen (91 spots) | Behind one inner wall, seen (35 spots) |
|---|---|---|---|---|
| 6 s, -7 dBsm | 0.627 | 0.548 | 0.824 | 0.114 |
| 20 s, -7 dBsm | 0.738 | 0.611 | 0.923 | 0.257 |
| 6 s, -1.4 dBsm (strong end) | 0.770 | 0.635 | 0.923 | 0.371 |

**What is idealised.** The radar and its clock are perfectly steady in these three rows; the night run adds a static leftover at -60 and -80 dB. The other people, pets, fans and curtains do not move. A body is one point and blocks nothing. A cat is not tested, so this does not yet tell a person from a cat.
