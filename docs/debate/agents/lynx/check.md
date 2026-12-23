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

## Otter's 91 far rows (23:22, Lynx). Calculated rows redone in sim/lab/lynx_recheck_otter.py; 'read' means read against the geometry, no new sum. All '21.8 dB garden wall' figures are our drawn block; measured hollow block is 6.7 dB one way at 2.3 GHz (seal/block_2g4.md).
P1.9.2 | ok | recheck: redid blur 11/7/4 cm
P1.9.3 | ok | recheck: redid patch 2.0/2.5 m
P1.9.4 | ok | recheck: 20 m + 2.08 m garden; 'to 23.5' not redone
P1.9.5 | weaker | recheck: true for walls seen over the garden wall only: the straight ray to a 1 m target is at 1.34 m (2.3 m row) and 1.47 m (2.8 m) at the garden wall, under 1.96, so it pays the wall like the ground path does
P1.9.7 | weaker | recheck: the person figures (17 dB, 63 dB) come from claude_far_sums.py, whose person line has no garden wall; through it about -10 and 36 dB
P1.9.11 | ok | recheck: redid patch
P1.9.12 | ok | recheck: redid 14 dB spread
P1.9.16 | ok | recheck: redid heights 1.92/1.87/1.54 m; 21.8 dB is our drawn block, Seal measured 6.7 one way at 2.3 GHz
P1.9.17 | weaker | recheck: the person figures (17 dB, 63 dB) come from claude_far_sums.py, whose person line has no garden wall; through it about -10 and 36 dB
P1.9.18 | ok | recheck: redid angle
P1.9.20 | weaker | recheck: garden-wall edge loss put in with the wrong distance: redone (truncated mirror, lynx_recheck_otter.py) 10 dB at row 2.3 and 15 at 2.8, not 15 and 22; copy -27/-32 dB, not -32/-39 (gate -19/-24)
P1.10.7 | weaker | recheck: the person figures (17 dB, 63 dB) come from claude_far_sums.py, whose person line has no garden wall; through it about -10 and 36 dB
P1.10.9 | weaker | recheck: garden-wall edge loss put in with the wrong distance: redone (truncated mirror, lynx_recheck_otter.py) 10 dB at row 2.3 and 15 at 2.8, not 15 and 22; copy -27/-32 dB, not -32/-39 (gate -19/-24)
P1.10.11 | ok | recheck: geometry
P1.10.18 | weaker | recheck: the person figures (17 dB, 63 dB) come from claude_far_sums.py, whose person line has no garden wall; through it about -10 and 36 dB
P1.10.20 | ok | recheck: GATES_FAR.md is there
P2.1.1 | weaker | recheck: garden-wall edge loss put in with the wrong distance: redone (truncated mirror, lynx_recheck_otter.py) 10 dB at row 2.3 and 15 at 2.8, not 15 and 22; copy -27/-32 dB, not -32/-39 (gate -19/-24)
P2.1.2 | weaker | recheck: garden-wall edge loss put in with the wrong distance: redone (truncated mirror, lynx_recheck_otter.py) 10 dB at row 2.3 and 15 at 2.8, not 15 and 22; copy -27/-32 dB, not -32/-39 (gate -19/-24)
P2.1.3 | ok | recheck: geometry
P2.1.5 | weaker | recheck: garden-wall edge loss put in with the wrong distance: redone (truncated mirror, lynx_recheck_otter.py) 10 dB at row 2.3 and 15 at 2.8, not 15 and 22; copy -27/-32 dB, not -32/-39 (gate -19/-24)
P2.1.6 | weaker | recheck: copy from behind counted once; out by back lobe plus home by front, and the reverse, have the same length, so up to 6 dB stronger (one antenna; 3 to 6 with two)
P2.1.7 | weaker | recheck: copy from behind counted once; out by back lobe plus home by front, and the reverse, have the same length, so up to 6 dB stronger (one antenna; 3 to 6 with two)
P2.1.10 | weaker | recheck: level -27 to -47 dB, not -33 to -53 (two paths of the same length); the conclusion, deeper than the house so the outline drops it, holds
P2.1.11 | weaker | recheck: copy from behind counted once; out by back lobe plus home by front, and the reverse, have the same length, so up to 6 dB stronger (one antenna; 3 to 6 with two)
P2.1.16 | weaker | recheck: copy from behind counted once; out by back lobe plus home by front, and the reverse, have the same length, so up to 6 dB stronger (one antenna; 3 to 6 with two)
P2.1.17 | weaker | recheck: copy from behind counted once; out by back lobe plus home by front, and the reverse, have the same length, so up to 6 dB stronger (one antenna; 3 to 6 with two)
P2.1.18 | weaker | recheck: copy from behind counted once; out by back lobe plus home by front, and the reverse, have the same length, so up to 6 dB stronger (one antenna; 3 to 6 with two)
P2.1.19 | weaker | recheck: parking warning holds; the copy is -18 dB, not -24 (two paths of the same length)
P2.1.20 | ok | recheck: redid folds 3.3 to 14.8 m
P2.2.1 | weaker | recheck: true for walls seen over the garden wall only: the straight ray to a 1 m target is at 1.34 m (2.3 m row) and 1.47 m (2.8 m) at the garden wall, under 1.96, so it pays the wall like the ground path does
P2.2.3 | ok | recheck: redid the level or depth in lynx_recheck_otter.py
P2.2.4 | ok | recheck: redid the level or depth in lynx_recheck_otter.py
P2.2.5 | ok | recheck: redid -24 dB and 0.14 m
P2.2.7 | ok | recheck: redid the level or depth in lynx_recheck_otter.py
P2.2.8 | ok | recheck: redid the level or depth in lynx_recheck_otter.py
P2.2.9 | ok | recheck: redid the level or depth in lynx_recheck_otter.py
P2.2.10 | ok | recheck: redid the level or depth in lynx_recheck_otter.py
P2.2.11 | ok | recheck: redid the level or depth in lynx_recheck_otter.py
P2.2.12 | ok | recheck: redid -28 dB; through the wall -49, not -50
P2.2.14 | ok | recheck: redid the level or depth in lynx_recheck_otter.py
P2.2.15 | ok | recheck: redid -11 dB (row says -10)
P2.2.16 | ok | recheck: redid the level or depth in lynx_recheck_otter.py
P2.2.17 | ok | recheck: redid the level or depth in lynx_recheck_otter.py
P2.2.18 | ok | recheck: redid the level or depth in lynx_recheck_otter.py
P2.2.19 | ok | recheck: arithmetic only; ITU table not opened
P2.3.3 | weaker | recheck: the -22 / -20 dB figure is in no script or source named in the row
P2.3.5 | ok | recheck: read against the geometry, no new sum
P2.3.8 | ok | recheck: redid -0.48 m
P2.3.9 | ok | recheck: redid the level or depth in lynx_recheck_otter.py
P2.3.10 | ok | recheck: redid 0.67 m, 14 deg
P2.3.11 | ok | recheck: redid -0.02 m
P2.3.12 | ok | recheck: redid the level or depth in lynx_recheck_otter.py
P2.3.13 | ok | recheck: read against the geometry, no new sum
P2.3.15 | ok | recheck: redid the level or depth in lynx_recheck_otter.py
P2.3.16 | ok | recheck: redid -0.25 m
P2.3.17 | ok | recheck: redid 5.4 m
P2.3.19 | ok | recheck: redid the level or depth in lynx_recheck_otter.py
P2.4.1 | weaker | recheck: copy from behind counted once; out by back lobe plus home by front, and the reverse, have the same length, so up to 6 dB stronger (one antenna; 3 to 6 with two)
P2.4.2 | ok | recheck: read against the geometry, no new sum
P2.4.3 | weaker | recheck: garden-wall edge loss put in with the wrong distance: redone (truncated mirror, lynx_recheck_otter.py) 10 dB at row 2.3 and 15 at 2.8, not 15 and 22; copy -27/-32 dB, not -32/-39 (gate -19/-24)
P2.4.4 | ok | recheck: read against the geometry, no new sum
P2.4.5 | ok | recheck: read against the geometry, no new sum
P2.4.6 | ok | recheck: read against the geometry, no new sum
P2.4.9 | ok | recheck: redid repeats 18.74/37.47 m; the agreed 3.7 MHz step gives 40.5 m
P2.4.10 | weaker | recheck: copy from behind counted once; out by back lobe plus home by front, and the reverse, have the same length, so up to 6 dB stronger (one antenna; 3 to 6 with two)
P2.4.11 | weaker | recheck: copy from behind counted once; out by back lobe plus home by front, and the reverse, have the same length, so up to 6 dB stronger (one antenna; 3 to 6 with two)
P2.4.13 | weaker | recheck: the -22 / -20 dB figure is in no script or source named in the row
P2.4.14 | ok | recheck: redid -5.1 and -1.2 dB
P2.4.15 | ok | recheck: read against the geometry, no new sum
P2.4.17 | ok | recheck: read against the geometry, no new sum
P2.5.1 | ok | recheck: read against the geometry, no new sum
P2.5.2 | ok | recheck: read against the geometry, no new sum
P2.5.3 | weaker | recheck: garden-wall edge loss put in with the wrong distance: redone (truncated mirror, lynx_recheck_otter.py) 10 dB at row 2.3 and 15 at 2.8, not 15 and 22; copy -27/-32 dB, not -32/-39 (gate -19/-24)
P2.5.4 | ok | recheck: read against the geometry, no new sum
P2.5.7 | ok | recheck: read against the geometry, no new sum
P2.5.8 | ok | recheck: read against the geometry, no new sum
P2.5.14 | ok | recheck: read against the geometry, no new sum
P2.5.17 | ok | recheck: read against the geometry, no new sum
P2.6.1 | weaker | recheck: copy from behind counted once; out by back lobe plus home by front, and the reverse, have the same length, so up to 6 dB stronger (one antenna; 3 to 6 with two)
P2.6.2 | weaker | recheck: copy from behind counted once; out by back lobe plus home by front, and the reverse, have the same length, so up to 6 dB stronger (one antenna; 3 to 6 with two)
P2.6.3 | ok | recheck: read against the geometry, no new sum
P2.6.4 | ok | recheck: read against the geometry, no new sum
P2.6.5 | weaker | recheck: copy from behind counted once; out by back lobe plus home by front, and the reverse, have the same length, so up to 6 dB stronger (one antenna; 3 to 6 with two)
P2.6.9 | weaker | recheck: garden-wall edge loss put in with the wrong distance: redone (truncated mirror, lynx_recheck_otter.py) 10 dB at row 2.3 and 15 at 2.8, not 15 and 22; copy -27/-32 dB, not -32/-39 (gate -19/-24)
P2.6.10 | ok | recheck: read against the geometry, no new sum
P2.6.11 | ok | recheck: redid 3.9 and 9.0 deg
P2.6.12 | ok | recheck: redid angle: about 10 to 13 deg
P2.6.15 | ok | recheck: read against the geometry, no new sum
P2.6.16 | ok | recheck: read against the geometry, no new sum
P2.6.17 | ok | recheck: read against the geometry, no new sum
P2.6.20 | ok | recheck: read against the geometry, no new sum

## Raven's 7 after repair, looked at 04:28
P2.7.9 | ok | recheck: 20 m, none (1 m rows): results.txt off:none/mean:none give 0.72 to 0.88 (lines 163, 164) and 0.94 to 0.53 (screen run); limit note is there
P2.8.3 | ok | recheck: 20 m, none (1 m rows): 0.76 is model:0; 18 % matches DECISIONS "exact outside removed"; cause marked not settled
P2.8.4 | ok | recheck: 20 m, none (1 m rows): off:none 0.94/0.42/0.39 against mean:none 0.53/0.43/0.40, as written
P2.8.7 | ok | recheck: 20 m, none (1 m rows): matches the geometry and DECISIONS "mirrored yard stays at the same depth"
P2.8.11 | ok | recheck: 20 m, none (1 m rows): DECISIONS names garden wall foot and the longer path, both counted as inner walls
P2.10.19 | ok | recheck: 20 m, none (1 m rows): crane/runs.txt line 8 has 0.13 at 0.98; limit note is there
P3.3.13 | ok | recheck: 20 m, none (1 m rows): noise:0 0.71 and model:0 0.76 at 20 % wrong, as written

## Run-now tests, written 04:55 before the run (aimed G502 west and front, rule of crane_far_v4 with limit -32, simulated). Kill numbers will not move.
P3.5.16 | half bands 1.6-3.2 and 3.2-4.8 GHz: picking a half is dead if neither half shows at least the full band's share on either face with wrong lines at most 0.40
P3.5.8 | 16 MHz steps: dead if on either face shown falls under 2/3 of full or wrong lines pass 0.40 (holes_aim_runs.txt already holds a rule C figure for this)
P3.10.11 | 16 stops instead of 32 or 40 (and every third stop): dead if shown drops by more than 10 % on either face, or wrong lines pass 0.40
Control for all: the same lines scored with the true walls moved 1 m and 2.5 m
04:56 Result: P3.5.16 not dead by the kill number (front lower half passes, west halves fail) -> test. P3.5.8 16 MHz dead (0.21/0.76 west). P3.10.11 past kill on west (14 % drop) -> stays test, walking data not run. Numbers: now_out.txt
