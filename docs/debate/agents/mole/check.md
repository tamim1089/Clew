# Mole checks Bat (all 31 rows marked solved or ruled out)

| item | verdict | what I opened or redid |
|---|---|---|
| P5.8.7 | ok | Compared with sim/lab/things_physics.py output, which I ran myself: the three material values match. |
| P5.8.13 | ok | Follows from what an echo carries; wood, chipboard values in sim/lab/things_physics.py output, which I ran myself overlap. |
| P5.8.14 | ok | No echo carries fixing or weight; nothing to recompute. |
| P5.8.19 | weaker | Read sim/lab/things4_house.py: each box stores its sides, not the antenna rows. Holds as: we can list which sides saw it. |
| P5.9.1 | ok | Fridge +10.3, washer +12.2, metal chair +10.0 dB in sim/lab/things_physics.py output, which I ran myself (best row, 2 m deep). |
| P5.9.4 | ok | Chipboard and wood values and through losses match sim/lab/things_physics.py output, which I ran myself. |
| P5.9.7 | ok | Reran sim/lab/bat_slabs.py: -35.1 and -0.1 dB. |
| P5.9.8 | ok | Reran bat_slabs.py: -12.2 and -12.1 dB. |
| P5.9.9 | ok | Reran bat_slabs.py: water 10 cm -2.0 and -57.3 dB. |
| P5.9.10 | ok | Mirror behaviour and the small face warning are in the doors and furniture handover. |
| P5.9.18 | ok | 5 cm and 23 cm match sim/lab/things_physics.py output, which I ran myself. |
| P5.9.19 | ok | Reran bat_slabs.py: -0.6 and -23.3 dB. |
| P5.11.3 | ok | My own pooling rerun showed no cannot tell; the four solve JSON files hold 4+10+10+8 = 32 doorways with blind 0. |
| P5.11.5 | ok | Signal doors log says true walls only for both frozen versions. |
| P5.11.12 | ok | 293 pieces in 27 villas is in docs/agents/2026-12-22/doors_furniture.md lines 54 and 70; the file Bat cites lacks the 293, so add that one. |
| P5.11.13 | ok | Read the four solve JSON files: shut False appears 4 times in G503 and 5 times in G504 only. |
| P5.11.14 | ok | 9 open doorways confirmed; the range 0.63 to 0.81 belongs to version 2 (version 1 is 0.65 to 0.75). |
| P5.11.16 | ok | 0.113 found and 0.864 wrong are in the handover table. |
| P6.1.1 | ok | Opened arXiv 2509.11767 page 1: 1 to 12 mm. Wavelength 6 to 19 cm from 1.6 to 4.8 GHz. |
| P6.1.2 | ok | Same page: 0.01 to 0.5 mm. The last sentence is an inference from our power, not a test. |
| P6.1.7 | ok | Read the Peabody PDF text: 20 cm concrete person found when walking; 1 W peak transmit. |
| P6.1.12 | ok | I had opened the same FLIR page: walls block it. |
| P6.1.19 | weaker | docs/agents/2026-12-22/people.md has nothing on rifles (searched rifle, weapon, gun, armed). Holds as: untested, we do not claim to see a weapon. |
| P6.2.4 | ok | Peabody text: standing with held breath is missed through 20 cm concrete, walking is found. |
| P6.2.11 | weaker | Paper text: the 9 and 13 dB are medians squared; its own average is a quarter of front (6 dB) and means are 0.54 and 0.35 (5 and 9 dB). Holds as: about 5 to 13 dB lower from the side. |
| P6.3.1 | ok | lit_pointbody.md lines 51 to 58: the extremes include bistatic angles up to 90 degrees. |
| P6.3.10 | ok | Peabody text matches all three wall cases. |
| P6.3.14 | ok | Reran bat_slabs.py: -0.7 dB; paper says sweatshirt does not significantly degrade breathing. |
| P6.3.15 | ok | Reran bat_slabs.py: -0.6 and -12.1 dB; paper Table III lying under blanket 14 against 14 breaths per minute. |
| P6.3.16 | ok | Reran bat_slabs.py: -57.3 dB. |
| P6.4.1 | ok | people/paper.md: 1.0 m gives +3.9, +4.5, +2.0 dB. |


## Fox, 20 m rows
| P1.1.1 | ok | recheck: 20 m, reran fox_highsums.py, table agrees. |
| P1.1.2 | ok | recheck: 20 m, geometry and arithmetic redone by hand. |
| P1.1.6 | weaker | recheck: 20 m, strip against long wall holds for one antenna place; in a picture focused over a 12 m walk narrow strips read stronger (5 cm steel -13 dB, mole_far_rows.py). |
| P1.1.7 | weaker | recheck: 20 m, one antenna place only; focused over 12 m a 5 cm steel strip is -13 dB, not -24 to -28 (mole_far_rows.py). |
| P1.1.8 | weaker | recheck: 20 m, scaled single-place figure; focusing along the walk raises narrow targets against a wall, not rerun for the pipe. |
| P1.1.15 | ok | recheck: 20 m, reran fox_far_rows.py, same numbers. |
| P1.1.16 | ok | recheck: 20 m, geometry and arithmetic redone by hand. |
| P1.1.19 | ok | recheck: 20 m, geometry and arithmetic redone by hand. |
| P1.1.20 | ok | recheck: 20 m, geometry and arithmetic redone by hand. |
| P1.2.1 | ok | recheck: 20 m, geometry and arithmetic redone by hand. |
| P1.2.2 | ok | recheck: 20 m, reran fox_far_rows.py, same numbers. |
| P1.2.6 | ok | recheck: 20 m, reran fox_highsums.py, table agrees. |
| P1.2.7 | weaker | recheck: 20 m, 9 dB holds for one place (2.3 m zone, ratio redone); focused over 12 m a 0.6 m strip reads 0 dB against a long wall (mole_far_rows.py). |
| P1.2.9 | ok | recheck: 20 m, reran fox_far_rows.py, same numbers. |
| P1.2.12 | ok | recheck: 20 m, reran fox_highsums.py, table agrees. |
| P1.2.16 | ok | recheck: 20 m, geometry and arithmetic redone by hand. |
| P1.3.12 | ok | recheck: 20 m, reran fox_far_rows.py for the 12 m depth; slab losses not rechecked. |
| P1.3.16 | ok | recheck: 20 m, reran the block part of fox_rows_a.py: 12.2 and 19.8 dB, ringing -12/-30/-34/-47 (20 deg figure is between). |
| P1.4.1 | ok | recheck: 20 m, geometry and arithmetic redone by hand. |
| P1.4.2 | ok | recheck: 20 m, geometry and arithmetic redone by hand. |
| P1.4.4 | ok | recheck: 20 m, reran the block part of fox_rows_a.py: 12.2 and 19.8 dB, ringing -12/-30/-34/-47 (20 deg figure is between). |
| P1.4.5 | ok | recheck: 20 m, reran fox_far_rows.py, same numbers. |
| P1.4.6 | ok | recheck: 20 m, geometry and arithmetic redone by hand. |
| P1.4.7 | ok | recheck: 20 m, claude_far_card.py removes neighbours and car and stands the radar far, so the 1 m riddle is moot. |
| P1.4.8 | ok | recheck: 20 m, geometry and arithmetic redone by hand. |
| P1.4.9 | weaker | recheck: 20 m, reran fox_far_rows.py: parapet 22.2 to 22.7 m right; the 27 to 29 m figure is a ground-floor inner wall corner, not a first-floor corner. |
| P1.4.12 | ok | recheck: 20 m, reran fox_highsums.py, table agrees. |
| P1.4.15 | ok | recheck: 20 m, reran fox_far_rows.py, same numbers. |
| P1.4.16 | ok | recheck: 20 m, reran fox_far_rows.py, same numbers. |
| P1.4.17 | ok | recheck: 20 m, reran fox_far_rows.py, same numbers. |
| P1.4.18 | ok | recheck: 20 m, reran fox_far_rows.py, same numbers. |
| P1.4.20 | ok | recheck: 20 m, reran fox_far_rows.py, same numbers. |
| P1.6.2 | ok | recheck: 20 m, redid the angle and lambda R formulas by hand; near figures not rerun. |
| P1.6.3 | ok | recheck: 20 m, redid the angle and lambda R formulas by hand; near figures not rerun. |
| P1.6.7 | ok | recheck: 20 m, redid the angle and lambda R formulas by hand; near figures not rerun. |
| P1.6.8 | ok | recheck: 20 m, redid the angle and lambda R formulas by hand; near figures not rerun. |
| P1.6.9 | ok | recheck: 20 m, reran fox_highsums.py, table agrees. |
| P1.6.11 | ok | recheck: 20 m, redid the angle and lambda R formulas by hand; near figures not rerun. |
| P1.6.19 | ok | recheck: 20 m, redid the angle and lambda R formulas by hand; near figures not rerun. |
| P1.7.2 | ok | recheck: 20 m, reran fox_highsums.py for the 29 and 12 dB; the mm bound itself not redone. |
| P1.7.9 | ok | recheck: 20 m, reran fox_highsums.py, table agrees. |
| P1.8.1 | ok | recheck: 20 m, claude_far_card.py removes neighbours and car and stands the radar far, so the 1 m riddle is moot. |
| P1.8.6 | ok | recheck: 20 m, reran fox_highsums.py, table agrees. |
| P1.8.11 | ok | recheck: 20 m, claude_far_card.py removes neighbours and car and stands the radar far, so the 1 m riddle is moot. |
| P1.8.16 | ok | recheck: 20 m, reran the block part of fox_rows_a.py: 12.2 and 19.8 dB, ringing -12/-30/-34/-47 (20 deg figure is between). |
| P1.8.17 | ok | recheck: 20 m, reran fox_far_rows.py, same numbers. |
| P1.8.18 | ok | recheck: 20 m, claude_far_card.py removes neighbours and car and stands the radar far, so the 1 m riddle is moot. |

## Fox, redo list 20 m (04:04)
| P1.4.6 | weaker | recheck: 20 m, reran fox_far_nine.py and fox_far_nine_copy.py on the two aimed pole files: 100 and 88 %, -28.5 and -26.3 dB hold. "No cure is shown" leaves out that rule C drops marks within 0.25 m of that depth; say the strip is then not looked at. |
| P1.6.17 | weaker | recheck: 20 m, reran fox_far_nine.py and fox_far_nine_copy.py on the two aimed pole files: 88/89 and 35/30 % hold. No moved-walls control on the peak count, and with no limit only 54 and 75 % are shown, so the limit is not the only loss. |
| P1.6.18 | ok | recheck: 20 m, reran fox_far_nine.py and fox_far_nine_copy.py on the two aimed pole files: 54 and 75 % shown, 75 and 81 % of marks wrong. |
| P1.6.20 | ok | recheck: 20 m, reran fox_far_nine.py and fox_far_nine_copy.py on the two aimed pole files: the copy is over -32 dB in 100 % of empty lanes on west. Opposite sides not scored, as the row says. |
| P1.7.3 | weaker | recheck: 20 m, reran fox_far_nine.py and fox_far_nine_copy.py on the two aimed pole files: -50.6 and -28.5 dB hold, but medians 22 dB apart do not show "cannot be told apart". Say: the copy is louder than the walls, so no lower limit keeps the walls and drops the copy (west). |
| P1.7.8 | ok | recheck: 20 m, reran fox_far_nine.py and fox_far_nine_copy.py on the two aimed pole files: 0.35 shown at 0.21 wrong on west. |
| P1.7.13 | ok | recheck: 20 m, reran fox_far_nine.py and fox_far_nine_copy.py on the two aimed pole files: 0.34 west at -31 dB, 0.04 front at -25 dB. |
| P1.7.14 | ok | recheck: 20 m, reran fox_far_nine.py and fox_far_nine_copy.py on the two aimed pole files: 0.06 against 0.35 west, 0.00 against 0.30 front. |
| P1.8.15 | ok | recheck: 20 m, reran fox_far_nine.py and fox_far_nine_copy.py on the two aimed pole files: 2232 and 2836 pairs, walks -0.5 to 11.9 and 15.1 m, about 180 pairs a metre. |
| P1.4.6 | ok | recheck: 20 m, reran sim/lab/fox_far_three.py on the aimed pole files: 0 of 369 and 0 of 237 wall places in the dropped strips. |
| P1.6.17 | ok | recheck: 20 m, reran sim/lab/fox_far_three.py on the aimed pole files: 0.88 against 0.97 and 0.98 moved on west, 0.89 against 0.91 and 0.92 on front. |
| P1.7.3 | weaker | recheck: 20 m, reran sim/lab/fox_far_three.py on the aimed pole files: 75/86 and 69/70 % hold. Say that the level cut was picked with the true plan. |

## Fox, six repaired rows (04:13, my last word on them)
| P1.1.6 | ok | recheck: 20 m, reran fox_focus_narrow.py: 10 cm end -7.8 dB focused; row is a test. |
| P1.1.7 | ok | recheck: 20 m, reran fox_focus_narrow.py: 5 cm frame -13.5 and 10 cm lintel width -7.8 dB; row is a test. |
| P1.1.8 | ok | recheck: 20 m, reran fox_focus_narrow.py: 2.2 cm strip -19.4 dB; row says it is not tried on a scan. |
| P1.2.6 | ok | recheck: 20 m, reran fox_highsums.py: 29 and 51 dB on tile, 40 and 48 on carpet, H lifts the facade corner by 31 dB; noise only, row is a test. |
| P1.2.7 | ok | recheck: 20 m, reran fox_focus_narrow.py: 0.8 m wall 0.0 dB focused, 9 dB under at one place by 20 log(0.8 / 2.26). |
| P1.6.9 | ok | recheck: 20 m, reran fox_highsums.py: 29 and 12 dB on tile, 40 and 20 on carpet, 25 mW adds 44 dB; noise only as the row says. |

## Crane, 4 repaired rows, 04:28

| P4.4.12 | ok | recheck: 20 m, opened far_aim_rows.txt: low half 0.13 shown, 0.61 wrong; full band 0.35; the text matches and leaves half bands open |
| P4.10.1 | ok | recheck: 20 m, opened both auto/ aim outputs: moved walls 0.00/0.06 west, 0.00/0.00 front, against 0.35 and 0.30 |
| P4.10.2 | ok | recheck: 20 m, opened far_aim_rows.txt: other villas' plans 0.00 to 0.06 west, 0.00 to 0.11 front |
| P4.10.20 | ok | recheck: 20 m, looked at far_walls_vs_truth.png and read far_break.txt: three upstairs walls missed, false marks 5.6 to 5.9 m, front 0.23 wrong all at doorways |

## Test run, 04:58 (rows P5.3.7 and P5.2.16 area, doors), written before running
sim/lab/mole_now.py: on raw_hollow_G502 west and front far20_pole_aim, drop = (row 2.8 minus row 2.3, dB, strongest within 0.15 m of the true wall depth), ground walls. AUC = chance a doorway lane drops more than a blank lane of the same wall. Control: doorways shifted along the same wall. KILL: pooled AUC under 0.70, or under 9 in 10 of the shifted placements.

## Test run 2, 04:56 (P5.4.18, P5.4.12), written before running
P5.4.18: same measure with the drop = row 2.8 minus row 1.2 m (and minus 1.5 m). KILL: pooled AUC under 0.70, or under 9 in 10 of the shifted placements.
P5.4.12: rule C's lines on the aimed west and front files; share of drawn length lying only on an upstairs wall (would be read as ground). The idea "a line can be read as a ground wall" dies if that share is over 0.10.

Results 04:56: run 1 AUC 0.87, above all shifted placements (kill not met; doors all shut; depth from the plan). Run 2: P5.4.18 not run, no far low-row scan; P5.4.12 upstairs-only share 0.37 west, over 0.10, so a line cannot be read as ground.

## Last pass, written before running (sim/lab/mole_last.py, stored 20 m files only)
P5.4.14: share of wall places with a rule C line, in the last 0.3 m of each wall against the rest. "Ends are drawn early" dies if the end share is 0.8 of the middle share or more.
P5.4.15: the row 2.8 minus 2.3 m door score on G502 with the wall depth moved -0.2, -0.1, 0.1, 0.2 m. The cue survives a 0.1 m error only if it stays 0.70 or more at both signs.
