# Crane checks Mole (all rows marked solved or ruled out)

Tally: 36 rows. 27 ok, 6 weaker, 3 wrong. The verdicts of Mole's rows stand except where noted; fix the wording.

| item | verdict | what I opened or redid |
|---|---|---|
| P4.11.1 | ok | reran claude_p1_noise.py: 0.99 of 255 places over 10 dB from the better side |
| P4.11.2 | wrong | DECISIONS.md says the other third is buried under outside echo from EVERY side that looks at it. 'Other sides do cover it' reads as 'other sides see it'. Say: about one place in three is not 5 dB above the outside echo from any side (reran claude_p1_window.py: 0.67 to 0.68 clear). |
| P4.11.3 | ok | read DECISIONS.md, CHECK entry: 1.79 for 1.63 m, 6.23 for 6.25 m |
| P4.11.4 | wrong | 0.03 and 0.01 are the PREDICTION column. The result was 0.0003 shown at both 5 % and 1 % wrong (handover table, 14:31). Conclusion 'ruled out' still holds. |
| P4.11.8 | ok | read walls.md and handover 3.9: -9.4, -18.6, -24.1 dB, spreads 4.3 to 6.5 |
| P4.11.15 | weaker | Echoes only for the marks, but the drawing limit is picked with the true plan. Limit set on one half of the walk and used on the other gives 0.58 shown at 0.09 wrong, or 0.98 at 0.51 (crane_controls.py, G502, simulated). Say so next to 0.76. |
| P5.1.16 | ok | read mole_things.txt: -23 dB thin-sheet sum, dry cloth only |
| P5.2.6 | ok | reran mole_stairs_doors.py: lock box -17.0, handle -22.0 dB |
| P5.2.16 | ok | reran things_physics.py: wood door -3.8 dB both ways, outer block -13.3 one way |
| P5.2.19 | ok | reran things_physics.py: nothing gets through metal |
| P5.3.1 | weaker | The 7 in 10 is with the true wall lines given (signal_doors_log.md). Add 'on true walls'. Dips 12 to 13 dB and 2 to 6 dB match mole_things.txt. |
| P5.3.5 | ok | basic physics, both metals reflect nearly all; no file has an aluminium number |
| P5.3.7 | ok | opened 3_doors.md: 0 dB at 3.0 m (modelled); my own row test agrees the 2.3 m row hears over the door |
| P5.3.8 | ok | read mole_things.txt table: -13.7 against -6.9 dB |
| P5.3.9 | ok | reran doors5_table.py: board edge 22 to 30 dB under wall |
| P5.3.10 | ok | reran mole_stairs_doors.py: -22, -26.5, -17 dB |
| P5.3.12 | ok | reran mole_stairs_doors.py: 6 cm, 1.2 cells |
| P5.3.16 | ok | reran things_physics.py: 3.8 dB, metal all |
| P5.3.17 | ok | reran mole_stairs_doors.py and read mole_things.txt: 18 to 37 dB under; I could not open the code PDF (too large) for 13 mm |
| P5.4.1 | wrong | doors6_wall.py weighs each row group per whole wall (w from 'see', median along the wall), not per stretch. 'Cannot tell' is only for doorways on walls no low row shows, and the frozen test had none. Say: the solver skips a row group that does not show a wall; it cannot mark single buried stretches. |
| P5.4.3 | weaker | 'Never as a gap' holds for the 1.2 m mirror (7.7 to 12.3 dB over block, reran things_physics.py). The 0.6 m mirror in mole_things.txt runs from -4.0 to +10.9 dB by place, so it can read slightly weaker than wall. |
| P5.4.4 | ok | read things_score.py lines 56 to 61 and 281 to 341: outer openings are flagged or skipped |
| P5.4.8 | ok | reran things_physics.py: fridge 9.3 to 10.3 dB over block |
| P5.4.11 | weaker | '2 to 6 dB weaker' is one setup. mole_stairs_doors.py gives 6.4 to 7.2 dB and the villa doorway table -0.1 to 8.8 dB. Say: a shut wood door is 0 to 9 dB weaker than the wall (calculated). |
| P5.4.12 | ok | read DECISIONS.md CHECK entry |
| P5.4.19 | ok | opened handover trap 2: +0.8 full field against +9.6 dB; log 0.71 and 0.72 |
| P5.5.4 | ok | TEAM.md: touching the house is ruled out; an indoor pressure sensor needs that |
| P5.5.6 | ok | opened the FLIR page: cameras show only the wall's surface temperature |
| P5.5.8 | ok | opened handover table 14:31: doors 0.113 is in the result column |
| P5.5.9 | weaker | Say only: UAE code exit door openings at least 915 mm (Mole read it; I could not open the 10 MB PDF). The 810 to 915 mm leaf figure is listed in Mole's own sources as search results, not used as proof. |
| P5.6.4 | weaker | +16 dB steel over concrete holds (reran). '5 dB over block wall' is for rows 1.2 to 1.5 m (first step -10 to -11 dB); at row 0.5 m the step is -21 dB, so steel is about 5 dB under. |
| P5.6.5 | ok | reran: marble +4.4 dB |
| P5.6.7 | ok | geometry and mole_things.txt; the file gives 32 degrees, 42 follows from the simulator's 0.25 m rise |
| P5.7.4 | ok | reran things_physics.py: low table edge 21 to 29 dB under |
| P5.7.28 | ok | geometry: a flat carpet mirrors away from a side antenna |
| P5.5.14 | ok | read Mole's sources row: exit widths 915 mm, riser 100 to 180 mm, tread 280 mm are size rules, none says where a door goes; PDF itself too large for me to open |
