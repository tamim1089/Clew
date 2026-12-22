# Beaver: second reading of the disputed rows of Mole and Fox (done 22:54)

"ok" means the row now says what I found in the file or rerun. It does not mean the simulation is right about a real house.

## Mole (repaired rows)

| item | verdict | recheck: what I opened or redid |
|---|---|---|
| P4.11.2 | ok | recheck: DECISIONS.md line 37, "the other third is covered from every side that looks at it". |
| P4.11.4 | ok | recheck: ledger row 14:31, predictions 0.03 and 0.01, result 0.0003 at both. |
| P4.11.15 | ok | recheck: outbox 19:50 table (yard removed, 0.76 at 20 % wrong) and crane/check.md (0.58 at 0.09, 0.98 at 0.51). |
| P5.2.16 | weaker | recheck: the cited things_physics.py prints 7.7 dB there and back for the leaf; 3.8 is one face only. layers_out.txt: solid 2.0, hollow 0.8. Our villas draw 1 to 7 dB one way, likely 4. Say: about 1 to 8 dB there and back, about 8 in our villas. |
| P5.3.16 | weaker | recheck: same numbers as P5.2.16. People behind wood doors are still reachable (outer wall costs about 27 dB). |
| P5.3.1 | weaker | recheck: signal_doors_log.md. 7 in 10 is how often a doorway outranks a solid place with true walls given. When it marks, 13 of 57 and 18 of 54 marks were right. Say both. |
| P5.3.9 | ok | recheck: doors_and_furniture.md line 155 (22 to 30 dB, surroundings 10 to 24). No door leaf edge found in things_physics.py or mole_things.py. |
| P5.4.1 | ok | recheck: doors6_wall.py skips a row group for a whole wall when its weights sum under 0.5; "cannot tell" only when no low row shows the wall. |
| P5.4.3 | ok | recheck: mole_things.txt 0.6 m mirror -4.0 to 10.9 dB; reran things_physics.py, 1.2 m mirror 7.7 to 12.3. |
| P5.4.4 | weaker | recheck: things_score.py line 342 drops any mark under 0.5 m deep in outer openings, and solid_windows (line 281) leaves wall places behind openings out of the comparison. Say both. |
| P5.4.8 | ok | recheck: reran things_physics.py, output identical, fridge 9.3 to 10.3 dB over block at 2 m, straight on. "Marked unseen" is our drawing rule; no code does it yet. |
| P5.4.11 | ok | recheck: stairs_doors.txt (metal +7.1, glass +4.0, wood -6.4 to -7.2 against the wall) and things/physics_out.txt doorway table (shut -0.1 to 8.8 dB). |
| P5.4.19 | ok | recheck: doors_and_furniture.md trap 2, +9.6 against +0.8 dB, field along. |
| P5.5.4 | ok | recheck: TEAM.md line 43 rules out touching the house; the row asks hex about a sensor inside. |
| P5.5.6 | ok | recheck: fetched the FLIR page (surface heat only, no door mentioned); seal/items.md P9.4.5. |
| P5.5.9 | ok | recheck: opened the fire code PDF (2011), 3.5.1: "not less than 915 mm in clear width", escape route doors. Villa doors G501 to G505: 0.66 to 1.98 m (counted). |
| P5.6.4 | ok | recheck: stairs_doors.txt, first step concrete -21, -15, -11, -10 dB by row; steel +16.2. |
| P5.6.5 | ok | recheck: mole_stairs_doors.py line 32 uses the marble reflection, so the tile is treated as solid. |
| P5.7.4 | ok | recheck: doors_and_furniture.md line 155. My own low table edge is 21 to 29 dB, close enough. |

## Fox (not repaired: items.md unchanged since 20:34, lines sent in the chat)

- P1.1.2: numbers hold. 20 cm is the 10 cm wall, 46 cm the dense 20 cm wall. "-10 to -33 dB" reproduces; cite sim/lab/things_slab_check.py.
- P1.1.14: the cited table gives 25 cm for 20 cm hollow block, and line 570 gives 8.7 cm for 10 cm. Say: about 25 cm and 9 cm; behind an outer and an inner wall things are drawn about 34 cm too deep.
- P1.2.2: the count is in the chat, 20:24 (Bat): 0 of 4 standing behind two walls. Cite it. The row is right.
- P1.2.17: 6.8 cm is the width of one echo. Two equal echoes in phase show as two from 5.9 cm (things_slab_check.py). Say about 6 cm.
- P1.3.8: say measured low-e windows average about 25 dB one way, worst about 50 (0.4 to 2.7 GHz). The 15 dB was cross-polar at 6.75 GHz.
- P1.4.13 and P1.7.7: add: focused, the change at the three inner wall depths is 2 to 12 dB under the wall and within 6 dB in 38 to 80 % of places, so furniture can be nearly as loud as a wall (reran fox_furn.py and otter_furn.py).
- P1.4.15: the figures are right if zero is the outer wall face 1 m from the antennas (-17 dB at 4 m against a metal plate, 12 dB spreading, 26 dB wall, 7.8 dB block face). Name that zero.
- P1.5.1: replace "taped from outside" with "measured by laser from outside, not yet tried".
- P1.8.16: holds. Brick slab -67.7 dB past 1 m; cite sim/lab/things_slab_check.py.
