# Lynx check of Crane, every solved or ruled out row

P4.3.6 | ok | read scorer: places run from 0.5 m to 0.5 m before the end
P4.3.10 | ok | read the depth and walk limits in crane_controls.py
P4.3.15 | ok | walls.md log 07:28 says G301, G302 have 2 free ends, up to 3.2 m
P4.4.1 | weaker | 76 % is with the limit picked on the same villa; crane_controls2.py rerun gives 58 % shown at 9 % wrong or 98 % at 51 % wrong when the limit is set on one half of the walk
P4.4.6 | weaker | the run was on the east side only, which hears almost nothing (0.04); ruled out for that side of G502, not for the method
P4.4.8 | ok | walls_ground_floor.md line 113: 0.00, 0.17, 0.50 and 17 false per 100 m
P4.4.10 | weaker | same east side run; failed there, the west side was not tried
P4.4.11 | wrong | reran crane_door_gaps.py with BOX=1 (no adding with phase): a 7 place median gives 0.76 and 0.18, 5 places 0.75. The 0.65 had only a 3 place median. The along wall median does the work, adding with phase does not
P4.4.12 | ok | reran crane_join.py rows: 0.64, 0.21, 0.41 at 20 % wrong
P4.4.14 | wrong | BOX=1 with median of 5, 7 or 11 places gives 0.18 at 1 % wrong, not 0.00 to 0.09. What holds: marks need some smoothing along the wall, a median of 5 or more is enough
P4.4.17 | ok | walls.md line 214: 29, 42, 56 cm, spreads 21, 17, 26
P4.4.18 | ok | walls.md line 214 and handover line 122: same levels, kept 0.15
P4.4.19 | ok | reran crane_door_rows.py: 6.2, 5.4, -3.0, 0.3 dB
P4.4.20 | weaker | crossed polarisation is ruled out for flat walls; DECISIONS.md also has HH minus VV of 13 to 29 dB, so two linear channels are not shown to be useless
P4.5.1 | ok | reran crane_controls.py ends: west 0.76, east 0.56
P4.5.4 | ok | reran crane_sides.py: step wall 2.2 m west, 0.0 m east
P4.5.8 | ok | reran crane_sides.py: same six depths, closest 0.63 m
P4.5.9 | ok | reran crane_join.py join: not mirrored 0.48
P4.5.12 | ok | reran crane_join.py join: 0.48; npz files do carry a side label
P4.5.13 | ok | reran crane_sides.py: 2 of 9
P4.5.14 | ok | walls_ground_floor.md line 122: kept 0.15, false 0.01
P4.5.18 | weaker | numbers reran (0.76 without east, 0.56 without west); which side to scan first cannot be taken from one villa
P4.5.20 | ok | the join is a maximum, so order cannot matter; read crane_join.py
P4.6.1 | ok | redid geometry: 2.0 and 2.3 m less 1.0 m
P4.6.15 | ok | reran crane_sides.py: 2 of 9
P4.6.20 | ok | printed G502 plan: east outer door 6.34 to 7.25 m, plus 0.3 m each side is 1.5 m
P4.7.1 | weaker | holds for the mirror like echo off a flat wall; edges and corners still scatter to other heights
P4.7.2 | ok | reran crane_upper.py: 36 and 44 dB for 20 cm concrete
P4.7.5 | ok | redid geometry
P4.7.12 | ok | reran crane_sides.py: 7 of 9
P4.7.13 | ok | redid geometry
P4.7.18 | ok | redid 20 log10((1+d)/2): 6, 13, 16 dB
P4.7.19 | weaker | geometry only, no upstairs scan was scored
P4.8.1 | ok | opened walls_vs_truth.png: lines are drawn
P4.8.4 | ok | walls.md log 07:28: all ends touch in 34 villas, G301 and G302 do not
P4.8.5 | ok | walls.md log line 28 and 46: 0.6 to 0.9 m closets, G50 loss
P4.8.6 | ok | walls.md log 07:42: corridors 1.0 to 1.5 m
P4.8.15 | ok | walls_ground_floor.md line 161: 0.57 of 27.6 m
P4.8.16 | ok | read neon_hood_reconstruct.py: outer doors plus 0.3 m are blanked
P4.8.18 | ok | reran crane_sides.py: 7 of 9
P4.9.1 | ok | done.txt P10.5.14: 76 % to 0 % with the yard; reran crane_controls.py
P4.9.2 | ok | walls_ground_floor.md line 107: 0.32 and 0.49
P4.9.3 | ok | walls_ground_floor.md lines 30 and 31: same numbers
P4.9.8 | ok | walls_ground_floor.md line 20: G401 to G440 untouched
P4.9.9 | ok | walls_ground_floor.md line 185: 1725 and 1704
P4.9.16 | weaker | G501 also had corrected edges, so two things changed at once; the failure cannot all be put on garden distance
P4.9.18 | ok | handover line 31 and reran five noise seeds
P4.9.19 | ok | walls_ground_floor.md line 30: 28.7 of 208.3 m, 0.072
P4.10.1 | ok | reran crane_controls.py cheat: moved walls 0.00
P4.10.2 | ok | reran cheat: 0.00, 0.00, 0.03
P4.10.4 | ok | reran cheat: 0.35 shown at 0.60 wrong, 3 shuffles
P4.10.5 | ok | reran cheat: 0.13 at 0.98 wrong
P4.10.6 | ok | reran cheat: 0.00
P4.10.7 | ok | reran cheat: 0.00
P4.10.8 | ok | reran cheat: 0.72 and 0.88
P4.10.9 | ok | reran cheat: 0.72 and 0.88
P4.10.10 | ok | reran cheat: 0.88, 0.63, 0.96
P4.10.12 | ok | reran ends: west 0.76, east 0.56
P4.10.15 | ok | reran seeds and ends: 0.19 strict and 0.76 forgiven at 1 %
P4.10.16 | ok | ran neon_p2_scorer.py pair myself: it runs and uses its own imaging function
P4.10.17 | weaker | the two scorers agree on this scan; the second was not written by a person and may share the method
P4.10.19 | ok | reran crane_controls.py seeds: 0.18 to 0.19 and 0.76
P4.10.20 | weaker | opened the picture: both doorways are drawn across in part, not one; about 2 m of the long wall is missing
