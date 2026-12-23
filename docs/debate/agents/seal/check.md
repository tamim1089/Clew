# Seal checks Crow: all 78 rows marked solved or ruled out

P9.6.1 | ok | TEAM.md 'Ruled out' line: touching the house (hex). A stuck tag is touching.
P9.6.2 | ok | TEAM.md 'Ruled out' line: touching the house (hex). A pane is part of the house.
P9.6.3 | ok | TEAM.md 'Ruled out' line: touching the house (hex). A letter slot push is contact.
P9.6.5 | ok | TEAM.md 'Ruled out' line: touching the house (hex). A robot under a door touches it.
P9.6.6 | ok | TEAM.md 'Ruled out' line: touching the house (hex). A drain crawler is inside the house.
P9.6.7 | ok | TEAM.md 'Ruled out' line: touching the house (hex). Flying in is entry, which is more than touching.
P9.6.8 | ok | TEAM.md 'Ruled out' line: touching the house (hex). A unit resting on the roof is contact.
P9.6.9 | ok | TEAM.md 'Ruled out' line: touching the house (hex). Lowering into a vent is contact.
P9.6.10 | ok | TEAM.md 'Ruled out' line: touching the house (hex). A sticker must be fixed on.
P9.8.1 | weaker | FLIR page fetched by me: wall surface only, glass reflects. But 'helps only with open doors and windows' is too strong: calculated, rooms 8 K apart give a 1.4 K step on a plain outer wall (sim/lab/seal_senses.py part 9). Say: it sees no people or objects through walls, but can show which rooms are cooled.
P9.8.2 | ok | done.txt line P2.7.6 read: 18 % at 20 % wrong with a perfect model.
P9.8.7 | ok | TEAM.md 'Ruled out' line: touching the house (hex). Knock and pickups are contact.
P9.8.12 | weaker | TEAM.md holds nothing on this. Say: outside heat takes hours (time constant about 2.3 h, calculated) and gives no live view of a room.
P9.8.13 | weaker | Cited PDF returns 404 today (tried twice), so it is not an opened source. That light does not cross block holds as everyday physics; drop the 'shallow' claim or cite a page that loads.
P9.8.14 | ok | Redone mass law TL=20log10(f x 200)-47: 59 dB at 1 kHz, 91 dB at 40 kHz. The law is rough for a 20 cm block at 40 kHz. TEAM.md holds no such sum.
P9.8.20 | ok | DECISIONS.md line 23: a mirrored yard stays at one depth from any distance and height. It says opposite sides do count.
P9.9.6 | ok | people.md line 26: 32 places, 120 s each, 64 minutes.
P9.9.17 | ok | Owl's paper.md line 8: upper standing 33/51, lying 0/48, antennas 4.1 and 5.5 m.
P9.9.18 | ok | 3/108 in people.md line 33; the 0/48 upstairs is in people/paper.md line 8, not in the file cited.
P9.10.3 | wrong | crow/sources.md holds no such sum. If field falls as r^-3 out and r^-3 back, amplitude is r^-6, which is 120 dB per tenfold distance, not 60; radar's 40 dB is a power figure. The ruling still holds, more strongly.
P9.10.5 | ok | TEAM.md 'Ruled out' line: touching the house (hex). Pickups on the house are contact.
P9.10.6 | ok | Owl paper.md line 7: 0/166 and 0/33 give 0 of 199 under summed echo 20; people.md line 63 agrees.
P9.10.10 | weaker | Say: we record phase, but antenna positions on site are not known to under 1 mm (hand tools err 3 to 7 cm), so phase repair or autofocus is still open.
P9.10.12 | ok | TEAM.md 'Ruled out' line: touching the house (hex). A push on the house is contact.
P9.10.13 | weaker | Same Stanford link returns 404. Keep only: light does not pass block walls.
P9.10.18 | ok | DECISIONS.md: the yard echo is a real path. This rules out cleaning the yard echo only, not other sidelobe work.
P9.10.19 | ok | TEAM.md 'Ruled out' line: touching the house (hex). We may not go in to place a source.
P9.10.23 | ok | DECISIONS.md: 5 cm from the wall is contact and ruled out.
P9.10.25 | ok | sim/oneside.py read: per-pair profiles then summed over pairs, which is delay and sum.
P9.10.28 | ok | TEAM.md 'Ruled out' line: touching the house (hex). A pickup on the door is contact.
P9.10.29 | ok | test_protocol_99.md: nobody opens G401 to G440 before the score.
P10.1.1 | ok | Protocol table: 99 % within 0.25 m; handover table 0.138 shown.
P10.1.2 | ok | walls_ground_floor.md lines 30, 31: 0.072 once, refit mean 0.479.
P10.1.3 | ok | prompt-99.md: walls, both floors; protocol: each floor. TEAM.md says no valid upper number.
P10.1.4 | ok | Protocol table: doorways, open and shut separately.
P10.1.5 | ok | Protocol table and prompt-99.md: found with right state.
P10.1.6 | ok | START_HERE.md line 26: 46.5 % is from the faulty simulator.
P10.1.7 | ok | prompt-99.md: right place, size and type; names not yet done there.
P10.1.8 | ok | people.md line 30: 88 of 324.
P10.1.9 | ok | Reran crow_stats.py: 0.39, range 0.24 to 0.59.
P10.1.10 | ok | Reran crow_stats.py: 1/108, range 0.000 to 0.051.
P10.1.11 | ok | Protocol: walls 0.25 m; the 1 m for people is in the handover people notes.
P10.1.17 | ok | prompt-99.md: clutter alone adds 28 m of false wall in G42.
P10.1.18 | ok | prompt-99.md: worst villa G112, damp, 42 %.
P10.1.19 | ok | prompt-99.md: radar moving 0.02 mm sees false people.
P10.1.20 | ok | prompt-99.md: 2.5 m garden wall, 55 m false wall in 3 villas.
P10.2.1 | ok | Audit B008: detector settings chosen on villa A's scored map.
P10.2.2 | ok | Audit B036: four rules scored on A.
P10.2.3 | ok | walls_ground_floor.md line 102: 0.85, 0.79, none of 12; no verdict was drawn there.
P10.2.4 | ok | walls_ground_floor.md lines 50 and 193: 0.42 best side, 0.16 all four.
P10.2.6 | ok | walls_ground_floor.md lines 32 and 50: shares quoted at 0.50 wrong.
P10.2.7 | ok | Protocol confirms G401 to G440 unscored; that G501 and G502 were working villas is in people.md line 26.
P10.2.8 | ok | walls_ground_floor.md lines 77 to 80: 0.651, then 3.7 of 55.4 m, cause named as one shared garden distance.
P10.2.9 | ok | Protocol: rules, thresholds and code frozen and hashed.
P10.2.10 | ok | START_HERE.md line 45: 1725 against 1704.
P10.2.11 | ok | simulator_and_realism.md line 36: 0.0003 at 1 % wrong, 100 made-up houses.
P10.2.14 | ok | START_HERE.md line 48: 200 of 201 rivals dropped.
P10.2.15 | ok | Audit B006 covers wall thickness; the 1.000 and 0.999 ceiling numbers are in walls_ground_floor.md line 48, not in the audit.
P10.2.16 | ok | Reran crow_stats.py: standing 109 trials worth 54.
P10.2.17 | ok | results/neon/signal_doors_log.md via Bat's row: open doorways only in G503 (4) and G504 (5); protocol gives 720.
P10.2.18 | ok | Reran: range 0.57 to 0.81. 22/44 and 51/65 are in people/colab_copy/scores/postures_and_marks.txt.
P10.2.19 | ok | Ran proof_scan_check.py on 62 stored G50x files: 60 scans lack edge_fix and diffraction marks, none passes.
P10.2.20 | ok | walls_ground_floor.md line 31: mean 0.100 shown, 0.479 wrong.
P10.3.1 | ok | walls_ground_floor.md lines 48 and 98.
P10.3.5 | ok | walls_ground_floor.md line 98 draws nothing without data; 0.0003 in simulator notes.
P10.3.6 | ok | people.md lines 47 and 161: 300 noise-only houses, 4.8 against 6.0.
P10.4.1 | ok | Reran crow_stats.py: 300, 475, 776.
P10.4.2 | ok | Reran: 299, 473, 1950.
P10.4.3 | ok | Reran: 0.072 and 0.0100.
P10.4.8 | ok | Protocol order, point 4.
P10.4.9 | ok | walls_ground_floor.md line 62: predicted 0.08, got 0.105.
P10.4.10 | weaker | Dwork et al. opened: ordinary adaptive reuse overfits, but they give a noise method that lets a holdout be reused. Say: reuse without such a guard overfits; we use fresh villas.
P10.4.11 | ok | Protocol: practice is G501 to G540 and older.
P10.4.13 | ok | Protocol's named limit: 15 m wide type; no G401 to G440 file seen in results/oneside/around.
P10.4.14 | ok | Protocol order, points 1 to 4.
P10.4.15 | ok | Recomputed from results/oneside/around/v8/curve/scatter_clean1.txt: 0, 0.84, 0.69, 0.65, 0.22. START_HERE.md, the file cited, has no 0.84; the unclean set reaches 1.0.
P10.4.16 | ok | Numbers confirmed in people/colab_copy/scores/postures_and_marks.txt; the cited people.md does not contain them.
P10.4.19 | ok | START_HERE.md line 43: about ten filters closed.

## Crow's changed rows, 04:39
P9.9.6 | weaker | far_people_12dbi.txt: 0.55 is the 12 dBi line at 2.8 m; the 8 dBi line gives 0.35, and the antenna on the buying list is 8 to 11 dBi. Say both, with the height. The 64 minutes is in people.md.
P9.10.12 | weaker | contact is ruled out, but a push by sound is not: your own P9.8.11 leaves a wide open window "not shown short". Say "through a shut wall", or set test.
P9.8.20 | ok | far_aim_rerun_out.txt medians: west all lanes -28.7 dB at 2.49 m, front -27.4 dB at 1.82 m.
P9.10.18 | ok | DECISIONS.md: a mirrored yard stays at one depth; no cleaning run is claimed.
P9.10.25 | ok | neon_hood_reconstruct.py read: mirror focusing per side, pairs summed by height pair and stretch.
P9.9.16 | ok | hardware.md names no battery; the row is limited to a router with none.
P10.1.11 | ok | test_protocol_99.md: 0.25 m for walls and 1 m for people.
P10.2.6 | ok | walls_ground_floor.md lines 50 and 193.
P10.2.7 | ok | protocol and people.md line 26; "unscanned" is the protocol's date, I did not look for G401 files.
P10.2.9 | ok | protocol line 18: rules, thresholds and code hashed.
P10.2.10 | ok | START_HERE.md line 45.
P10.2.15 | ok | audit B006 and walls_ground_floor.md line 48.
P10.2.17 | ok | signal_doors_log.md line 71: only 2 villas have open doors.
P10.2.19 | ok | Badger's note of 20:12. Also ran proof_scan_check.py on the west aimed scan: it lacks paths_wanted, spec_table, ray_share and diffraction.
P10.3.5 | ok | walls_ground_floor.md line 98; simulator_and_realism.md line 36.
P9.9.6 | ok | re-read 04:40: both antenna figures and the height are now given.
P9.10.12 | ok | re-read: set to test, the open window is stated.

## Run-now tests, kill numbers written before the run (04:55)
- P9.3.19 (sum): kill if a person's echo of compressor noise at 22 m, best case (open gap or pane, quiet night, 10 min adding up), stays under 10 dB over the noise.
- P8.9.5 (stored G502 aimed west and front scans, crane_far_v4): kill if filling every second tone lowers walls shown or raises wrong share by more than 0.02. Control: all tones.
- P9.5.10 (sum): kill if a person on the floor in shoes changes the ground resistance reading by under 0.1 % (meter repeatability, assumed). Control: bare wet feet must come out above it.
- P8.9.3 (stored G502 aimed west and front, 07:12): kill if keeping every second place lowers walls shown or raises wrong share by more than 0.02. Control: all places.
