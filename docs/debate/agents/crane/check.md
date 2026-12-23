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

## Second look at Otter's 25 rows (2026-12-23, after 03:46). Reran otter_far_rows.py (same output as stored) and claude_p1_window.py (runs; 1.0 m setup).

| item | verdict | what I opened or redid |
|---|---|---|
| P1.9.2 | ok | recheck: 20 m, rerun gives 11, 7, 4 cm |
| P1.9.3 | ok | recheck: 20 m, rerun gives 2.0 and 2.5 m patch |
| P1.9.5 | ok | recheck: 20 m, rerun: lowest seen 1.87 to 1.92 m at the face, so a 1 m target pays the garden wall from both rows |
| P1.9.7 | ok | recheck: 20 m, 13 dB, 44 and 19 dB, -8 to +4 dB as the rerun; all calculated |
| P1.9.11 | ok | recheck: 20 m, same patch sizes as the rerun |
| P1.9.20 | ok | recheck: 20 m, far_copy_out.txt gives -45/-27 and -40 dB; these are from the first west scan, not the aimed one, say so |
| P1.10.1 | weaker | recheck: 20 m, no 20 m answer: claude_p1_window.py stands inside the garden. The row must say "1 m setup" |
| P1.10.2 | weaker | recheck: 20 m, no 20 m answer: same script and values are of the 1 m setup. The row must say so |
| P1.10.19 | weaker | recheck: 20 m, the attack named is on the 76 % of the 1 m work. At 20 m the first attack is the failed unseen G503 front and G502 as the tuned house |
| P1.10.20 | ok | recheck: 20 m, GATES_FAR.md and far_low.md exist |
| P2.1.5 | weaker | recheck: 20 m, -40 + 8.5 holds, but "the front scan shows no line there" proves nothing: rule C does not look at the garden depth |
| P2.1.9 | weaker | recheck: 20 m, otter_decide_out.txt gives 11 and 2 dB, from a 1.6 m stand; no 20 m number |
| P2.1.10 | weaker | recheck: 20 m, -27 to -47 dB as the rerun; 11.7 m is just past the 11.4 m house, so the folded face of the 15 m house does not land inside it (rerun prints "folds outside the house") |
| P2.2.5 | ok | recheck: 20 m, rerun -24, -46 dB, 0.14 m |
| P2.2.12 | ok | recheck: 20 m, rerun -28 and -49 dB (row says -50, 1 dB rounding) |
| P2.3.2 | weaker | recheck: 20 m, 0.42 m peak is in otter_height_out.txt (1 m scan). "First 0.7 m as wall" is superseded: block repeats reach about 1.2 m and nothing nearer is drawn |
| P2.3.4 | weaker | recheck: 20 m, -15 to -1 dB as stored, from the 1 m scan; no 20 m number |
| P2.4.1 | ok | recheck: 20 m, rerun -15 to -24 dB and 20 dB less at 40 dB |
| P2.4.3 | ok | recheck: 20 m, median -39.5 dB in far_copy_out.txt; first west scan, say so |
| P2.4.8 | weaker | recheck: 20 m, -30 and -36 dB at 4.16 m in otter_height_out.txt, 1 m scan; no 20 m number |
| P2.4.9 | ok | recheck: 20 m, rerun 3.3 to 14.8 m at 8 MHz, 37.47 m at 4 MHz |
| P2.5.3 | ok | recheck: 20 m, far_copy_out.txt -47 and -40 dB |
| P2.5.12 | weaker | recheck: 20 m, numbers are of the 1 m scan; no 20 m number |
| P2.6.1 | ok | recheck: 20 m, car -15 dB at 20 dB becomes -35 at 40 dB |
| P2.6.2 | ok | recheck: 20 m, argument only, marked hardware |

## Second look at Heron's 23 rows (2026-12-23, 04:13)

| item | verdict | what I opened or redid |
|---|---|---|
| P11.4.1 | ok | recheck: 20 m, looked at scan_vs_truth_20m.png: 13.2 of 46.0 m; the picture says its west scan has the gate fault |
| P11.4.2 | ok | recheck: 20 m, my own aimed scores: upstairs 0.00 front, 0.17 west; both floors named on the 1440 and 390 png |
| P11.4.10 | ok | recheck: 20 m, looked at the 390 and 1440 png: no door mark, key line present |
| P11.4.11 | ok | recheck: 20 m, looked at both png: no stair |
| P11.4.13 | ok | recheck: 20 m, 'People: not known' on screen, 'someone here' in the code. Watch: the red cells with upright stubs (old walls) can read as figures |
| P11.4.17 | ok | recheck: 20 m, 2 of 101 in wolf/near_prediction.txt; 8 of 11 as Bat read it; paper not reopened |
| P11.5.14 | ok | recheck: 20 m, searched live.html for Audio, vibrate, speech: none |
| P11.5.19 | ok | recheck: 20 m, reloaded in headless Chrome: load event 30 ms, file 27437 bytes |
| P11.6.4 | ok | recheck: 20 m, refetched Police Magazine: a larger unit could show firearms |
| P11.6.5 | ok | recheck: 20 m, same page; no role words on the screen |
| P11.6.7 | ok | recheck: 20 m, people.md line 163: cat 1 of 48; over 1 in 100, now marked test |
| P11.6.15 | ok | recheck: 20 m, my aimed scores: 0.30 and 0.35, walls moved 1.0 m 0.00 and 0.00 |
| P11.7.4 | ok | recheck: 20 m, no tint on the png |
| P11.7.5 | ok | recheck: 20 m, no number or use written on the png |
| P11.7.6 | ok | recheck: 20 m, mole/far_doors.md: found 0.15, DEAD |
| P11.7.10 | ok | recheck: 20 m, looked at the 390 png: button, map, key whole |
| P11.7.11 | ok | recheck: 20 m, my own 1024 x 768 screenshot: nothing clipped (page is 786 px high, 18 px of scroll) |
| P11.7.12 | ok | recheck: 20 m, looked at the 1440 x 900 png, taken after the last page change |
| P11.7.14 | ok | recheck: 20 m, grey print render: old cells near black, the three fills stay apart |
| P11.8.2 | weaker | recheck: 20 m, tdra.txt 4.2.1: -54.6 dBm is 1.6 to 2.7 GHz only. The same column over 1.6 to 4.8 GHz adds to about -37.5 dBm (my sum), so about 7.5 dB under -30, not 25. Say which band |
| P11.8.13 | ok | recheck: 20 m, refetched GCAA: 5 km, individual and recreational users; organisation part as Gecko read it |
| P11.9.19 | ok | recheck: 20 m, wording now says prices seen; NIJ file not reopened (Gecko read 47,500 and 9,000) |
| P11.10.8 | ok | recheck: 20 m, refetched: price, battery, location, moving, breathing, phones |
| P11.8.2 | ok | recheck: 20 m, row now names the band; my sum of tdra.txt 4.2.1 over 1.6 to 4.8 GHz gives -37.5 dBm, 1.6 to 2.7 gives -54.6 |

## Second look at Mole's 7 rows (2026-12-23, 04:28)

| item | verdict | what I opened or redid |
|---|---|---|
| P4.11.3 | ok | recheck: 20 m, reran fox_far_nine_copy.py: -28.5 and -26.3 dB; my own band of +-0.12 m gives -28.7 and -27.4, over -32 dB in 100 % west and 80 % front of wall-free lanes |
| P5.1.15 | weaker | recheck: 20 m, reran mole_far_redo.py: hatch -0.4 and -0.3 dB on rows 2.3 and 2.8. Drone heights were not calculated, so "drones cannot see it" goes further than the numbers |
| P5.2.11 | ok | recheck: 20 m, rerun: open 3.7, shut wood 3.1 (row 2.3); -0.8, -1.8 (row 2.8) |
| P5.2.12 | ok | recheck: 20 m, rerun: air half 3.7, glass -2.3 at 2.3 m; under 1 dB at 2.8 m |
| P5.2.15 | ok | recheck: 20 m, reran mole_far_rows.py: with chair or washer behind, rows 2.3 and 2.8 read 3.7 and -0.8, the same as the bare opening |
| P5.2.16 | ok | recheck: 20 m, layers_out.txt 2.0 and 0.8 dB; reran things_physics.py: 7.7 dB for two faces, both ways |
| P5.3.6 | ok | recheck: 20 m, rerun: row 2.3 loses 3.7 dB, row 2.8 none |
| P5.1.15 | ok | recheck: 20 m, row now says pole rows only, drone heights not calculated; -0.4 and -0.3 dB as my rerun |
| P2.4.3 | ok | recheck: 20 m, reran otter_far_strip.py: 100 % and 80 % aimed, 10 % and 4 % first scans; 14.3 and 14.1 m wrong as in g503_break_out.txt |
| P2.6.9 | ok | recheck: 20 m, same rerun and file |

## Second look at Otter's rewritten rows (2026-12-23, 04:32): all six walls recomputed from the two aimed scans, own loop

| item | verdict | what I opened or redid |
|---|---|---|
| P1.9.12 | ok | recheck: 20 m, recomputed: west -25.0, -28.0, -24.4 dB; front -34.5, -28.1, -46.9 dB, as far_aim_rerun_out.txt |
| P1.10.1 | ok | recheck: 20 m, closet wall -46.9 dB, over -32 in 0 %; the other five over -32 in 48 to 100 %. Rule C does draw them (48 to 100 % of lanes), so "not yet a drawn wall" is more cautious than needed |
| P1.10.2 | ok | recheck: 20 m, all six medians match to 1 dB |
| P1.10.3 | ok | recheck: 20 m, my own drawn shares 84, 60, 100, 48, 97, 0 %, so five walls lose 0 to 52 % |
| P2.5.3 | ok | recheck: 20 m, copy peak on the 2.3 and 2.8 m rows alone: 2.34 m west on both, 1.65 m front on both (0.15 to 0.17 m nearer than the tape depth); height does not move it |
| P2.6.1 | ok | recheck: 20 m, car 3 m behind -15 dB at 20 dB front to back, so -35 at 40 (calculated); the garden wall stands in front, so front to back does not touch its copy |

## Second look at Otter's strip rows (2026-12-23, 04:40): 4.5 and 6.0 m rows of the west drone file read alone (old trace, no aimed rays)

| item | verdict | what I opened or redid |
|---|---|---|
| P2.5.3 | ok | recheck: 20 m, pole rows peak at 2.34 m on both (map reads 0.15 m nearer than tape); drone rows 2.46 m at 4.5 and 2.82 m at 6.0, so the copy does move deeper (simulated). This is the test the row asks for |
| P2.1.1 | weaker | recheck: 20 m, from 6 m the copy sits at 2.82 m, outside the blank, but at -50 dB with 0 % of lanes over -32, so nothing would be drawn from this file. "The blank does not hide it from a drone" needs: its strength with aimed rays is not known |
| P2.4.3 | weaker | recheck: 20 m, same drone check and same missing words as P2.1.1; the pole numbers stand |
| P2.6.9 | weaker | recheck: 20 m, same drone check and same missing words as P2.1.1; the pole numbers stand |
| P2.1.1 | ok | recheck: 20 m, last look: row now says -50 dB, nothing drawn, aimed strength unknown |
| P2.4.3 | ok | recheck: 20 m, same words added |
| P2.6.9 | ok | recheck: 20 m, same words added |

## Run now, written 04:55 before running (aimed G502 west and front, rule C at -32 dB, sim/lab/crane_now.py)
- P4.4.13: keep a line only where the 2.3 m and 2.8 m rows alone both draw it (same lane, 0.2 m). DEAD if, both faces pooled, the wrong share is 0.15 or more (full file 0.21) or shown falls under 0.25. Control: partner lanes shuffled; walls moved 1.0 m.
- P4.7.3: share of wrong lines of the 2.3 m row that the 2.8 m row also draws, against the same share for right lines. "False lines move with height" is DEAD if wrong lines are matched less than 0.2 below right ones.
- P4.4.15: map level where a face wall meets a crossing wall, against places on the same wall 0.6 m or more from any such meeting. DEAD if the meeting wins fewer than 8 times in 10.
