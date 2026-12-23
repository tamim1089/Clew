# Ibis: Otter's 30 rewritten far rows (calculated; 20 m)

| item | verdict | what I reran or worked out |
|---|---|---|
| P1.9.5 | ok | recheck: 20 m, own sum: ray to 1 m at 27 m is 1.34/1.47 m at the garden wall, under 1.96. The 21.8 dB is our drawn block; "no gain" holds either way |
| P2.2.1 | ok | recheck: 20 m, own sum: straight ray to 1 m targets crosses under the wall top; row claims less only for targets seen over it. 21.8 dB is our drawn block |
| P2.4.1 | ok | recheck: 20 m, reran lynx_recheck_otter.py (same output); range -15 to -24 dB at 3 m matches, antenna still to be measured |
| P2.6.5 | ok | recheck: 20 m, reran lynx_recheck_otter.py (same output); car 1.5 m high cannot block a 2.3 m row, copy -15 dB at 3 m |

# Ibis: Mole's 20 m rows in P4.11 and P5 (27 rows, all calculated or simulated)

| item | verdict | what I reran or worked out |
|---|---|---|
| P4.11.1 | ok | recheck: 20 m, by hand 44 - 25 = 19 dB; the 25 dB block is assumed |
| P4.11.2 | ok | recheck: 20 m, far_c_practice.txt rule C 0.37 west, 0.38 front |
| P4.11.11 | ok | recheck: 20 m, far_c_practice.txt 0.37/0.38 at 0.12/0.18 wrong |
| P4.11.12 | ok | recheck: 20 m, far_c_practice.txt rule B 0.41 and 0.33 at 0.30 wrong |
| P4.11.13 | ok | recheck: 20 m, far_c_practice.txt best 0.41 of places |
| P5.3.1 | ok | recheck: 20 m, reran mole_far_rows.py (same output): 11, 6, -8, 4, -1 dB. A test only: a shut wood leaf (6 dB) passes the 3 dB door call, so no door state may be shown |
| P5.3.2 | ok | recheck: 20 m, reran mole_far_calc.py: edge 28 and 30 cm |
| P5.3.3 | ok | recheck: 20 m, reran mole_far_rows.py (same output): steel strip -6.4 dB, width 11 cm |
| P5.3.6 | ok | recheck: 20 m, reran mole_far_rows.py (same output): 3.7 dB at 2.3 m, none at 2.8 m; mole_far_calc.py 3.9 |
| P5.3.7 | ok | recheck: 20 m, reran mole_far_rows.py (same output): 3.7 and -0.8 dB; a test of the lintel rows, no door state claimed |
| P5.3.9 | ok | recheck: 20 m, reran mole_far_rows.py (same output): table edge -37.4 to -38.5 dB; upright edge still open |
| P5.3.11 | ok | recheck: 20 m, by hand 27 tan 10 = 4.8 m, 27 tan 30 = 15.6 m |
| P5.3.13 | ok | recheck: 20 m, door_calc.txt -16.8 dB; 19 - 17 = 2 dB |
| P5.3.14 | ok | recheck: 20 m, in words: 0.5 m is many 4.7 cm depth cells. Untested, as the row says |
| P5.3.16 | ok | recheck: 20 m, own sum: 3 cm ITU wood 1.4 dB there and back, villa door two 2 cm skins about 8 dB (2 x 3.9). Range is 1 to 8, not 2 to 7; steel takes all |
| P5.3.19 | ok | recheck: 20 m, by hand 19 - 10 = 9 dB; 9.8 dB is from stairs_doors.txt as Finch read it, not rerun by me |
| P5.4.3 | ok | recheck: 20 m, reran mole_far_rows.py (same output): mirrors 3.6 to 5.8 dB over at 1.2 and 1.5 m, 1.6 to 8.9 under at 2.3 and 2.8 m |
| P5.4.13 | ok | recheck: 20 m, by hand 10.5 and 21 cm |
| P5.4.18 | ok | recheck: 20 m, by hand 27 tan 5 = 2.36 m |
| P5.4.20 | ok | recheck: 20 m, by hand c / (2 x 3.2 GHz) = 4.7 cm; still a test |

# Ibis, second look: Otter's rewritten rows, Mole's 7 reworded and 5 new (these replace my earlier rows with the same number)

| item | verdict | what I reran or worked out |
|---|---|---|
| P1.9.12 | ok | recheck: 20 m, far_copy_out.txt: west -45/-27/-23, front median -31 |
| P1.9.20 | ok | recheck: 20 m, far_copy_out.txt -27 and -40 dB (medians); person range -8 to +4 dB as my hand sum, block unsettled |
| P1.10.9 | weaker | recheck: 20 m, -47 and -40 dB hold for 2.3 and 2.8 m only. Drone rows 4.5+6 read -48, 8 dB under the pole pair, and never pass -32 (my rerun). "Raising does not lower" holds only from 2.3 to 2.8 m |
| P2.1.1 | weaker | recheck: 20 m, otter_far_copy numbers match far_copy_out.txt. Rule C's limit is -32 dB: median is under, but 10% of wall-free lanes west (front 4 to 6%) are over it (my rerun). No copy is drawn because rule C blanks the garden depth +-0.25 m, which also hides real walls there. Say: not drawn because blanked; strip shows as not looked at |
| P2.4.3 | weaker | recheck: 20 m, otter_far_copy numbers match far_copy_out.txt. Rule C's limit is -32 dB: median is under, but 10% of wall-free lanes west (front 4 to 6%) are over it (my rerun). No copy is drawn because rule C blanks the garden depth +-0.25 m, which also hides real walls there. Say: not drawn because blanked; strip shows as not looked at |
| P2.6.9 | weaker | recheck: 20 m, otter_far_copy numbers match far_copy_out.txt. Rule C's limit is -32 dB: median is under, but 10% of wall-free lanes west (front 4 to 6%) are over it (my rerun). No copy is drawn because rule C blanks the garden depth +-0.25 m, which also hides real walls there. Say: not drawn because blanked; strip shows as not looked at. "Under the limit at every height" is true of medians only |
| P2.1.2 | ok | recheck: 20 m, rerun: medians -47, -40, -48 dB for 2.3, 2.8, drone; the row claims only that the predicted order failed |
| P2.5.3 | ok | recheck: 20 m, geometry; -47 and -40 dB as far_copy_out.txt |
| P2.1.20 | weaker | recheck: 20 m, the fold sum holds, but the stored pole scans have 8 MHz tones (read from the npz; only the fine file has 4). "The sweep uses 4 MHz" is a plan |
| P2.2.19 | weaker | recheck: 20 m, a 0.5 mm film is 4.6 dB two ways and inner walls sit at a median -27 dB with the limit at -32 (5 dB margin), so about half would be at or under it (by hand). "Neither hides a wall" is not shown: test |
| P2.3.3 | weaker | recheck: 20 m, reran otter_far_hollow.py, same output, G502 straight on. On G503 front the block repeats were drawn as lines at -28 to -34 dB (Crane 23:44, inferred). Say G502 only |
| P2.4.13 | weaker | recheck: 20 m, same rerun. G503 front drew its block repeats as false lines (Crane 23:44, inferred), so "not a deep false wall" holds for the G502 block only |
| P2.3.12 | wrong | recheck: 20 m, the map starts at raw depth 0.6 m (crane_far_score.py dv from .6) and the 15 cm shift is applied after drawing. A ledge at raw 0.67 m is inside the map and would be drawn at 0.52 m |
| P1.9.7 | ok | recheck: 20 m, person range matches my sum, labelled not a detection |
| P1.9.17 | ok | recheck: 20 m, same range as my sum; 1.66 m by hand |
| P1.10.7 | ok | recheck: 20 m, same range as my sum |
| P1.10.18 | ok | recheck: 20 m, same range as my sum; a question, no claim |
| P2.1.5 | ok | recheck: 20 m, -40 + 8.5 = -31.5 dB; marked test |
| P2.1.6 | ok | recheck: 20 m, -32 - (-34) gives 20 - 2 = 18 dB |
| P2.1.7 | ok | recheck: 20 m, 20 + 8 = 28 dB |
| P2.1.10 | ok | recheck: 20 m, -27 to -47 dB and -37 dB at 11.7 m as my sum |
| P2.1.11 | ok | recheck: 20 m, 20 + 17 = 37 dB |
| P2.1.16 | ok | recheck: 20 m, 20 + 8 = 28 dB |
| P2.1.17 | ok | recheck: 20 m, 20 + 9 = 29 dB |
| P2.1.18 | ok | recheck: 20 m, 20 + 0 = 20 dB; needs the 4 MHz sweep |
| P2.1.19 | ok | recheck: 20 m, 20 + 14 = 34 dB; needs the 4 MHz sweep |
| P2.2.6 | ok | recheck: 20 m, 2.5 m is far in front of a face at 22 m with 4 or 8 MHz tones |
| P2.2.13 | ok | recheck: 20 m, 0.14 m is short of the 0.6 m map start |
| P2.3.6 | ok | recheck: 20 m, 0.3 m is short of the 0.6 m map start |
| P2.3.16 | ok | recheck: 20 m, -0.25 m as far_rows output |
| P2.4.10 | ok | recheck: 20 m, 20 + 11 = 31 dB |
| P2.4.11 | ok | recheck: 20 m, 20 + 17 = 37 dB |
| P2.5.13 | ok | recheck: 20 m, no claim about a door state or a room |
| P2.5.15 | ok | recheck: 20 m, 9 dB against 21.8 (or 13.4) dB: still weaker |
| P2.6.1 | ok | recheck: 20 m, -15 - 20 = -35 dB |
| P2.6.2 | ok | recheck: 20 m, now says what I found: hardware |
| P2.6.14 | ok | recheck: 20 m, geometry: same direction, same delay |
| P4.11.3 | ok | recheck: 20 m, now says both dropped strips show as "not looked at" |
| P5.1.15 | ok | recheck: 20 m, reworded text read; numbers as my earlier rerun; no door state is claimed |
| P5.2.11 | ok | recheck: 20 m, reworded text read; numbers as my earlier rerun; no door state is claimed |
| P5.2.12 | ok | recheck: 20 m, reworded text read; numbers as my earlier rerun; no door state is claimed |
| P5.2.15 | ok | recheck: 20 m, reworded text read; numbers as my earlier rerun; no door state is claimed |
| P5.3.15 | ok | recheck: 20 m, reworded text read; numbers as my earlier rerun; no door state is claimed |
| P5.4.12 | ok | recheck: 20 m, copy depths as far_ghosts.md, strips "not looked at", upstairs part now test |
| P5.1.8 | ok | recheck: 20 m, reran mole_far_more.py: 15.0/10.6, mean head height 14.2/9.7 dB. A dip is not a door state |
| P5.2.1 | weaker | recheck: 20 m, 15 and 11 dB hold in the flat model. "It reads as open" must go: a shut wood leaf also dips 3 to 6 dB and no scan has shown this. Say: the flat model dips; never report open from it |
| P5.4.5 | ok | recheck: 20 m, reran: niche -0.1, 0.0, 3.6, -0.8 dB |
| P5.6.5 | ok | recheck: 20 m, reran: +2.0, +0.8, +1.2 dB |
| P5.6.13 | ok | recheck: 20 m, reran and by hand: 0.0937 x 27 / 3.2 = 0.79 m, / 9.6 = 0.26 m |

# Ibis: Crow's 9 rows and Ant's 25 plan rows

| item | verdict | what I reran or worked out |
|---|---|---|
| P9.8.11 | weaker | recheck: 20 m, reran crow_senses.py: through block needs 109 dB, window open 82 dB. My sum from 44 dB at 1 microwatt gives 88 dB at 25 mW with no garden wall, 63 through it; the row's 71 has no line in the script. So window open is not shown short, and a free door ignores panel resonance. Holds: through block at these powers (short by 21 dB or more). Window open: test |
| P9.9.1 | weaker | recheck: 20 m, a list of helpers, no sum or source that could have gone the other way; "none draws a wall or finds furniture" is untested |
| P9.9.2 | weaker | recheck: 20 m, reasoning; senses.md itself says radio flicker is not measured. "Shares our errors" is a prediction |
| P9.9.12 | weaker | recheck: 20 m, physics argument only, no number or opened source; night noise not measured, as the row says |
| P9.9.15 | weaker | recheck: 20 m, the over 100 dB figure is aluminium foil (ant materials_output.txt: 115 dB and up, one way), not a shutter. A wood or plastic shutter is not shown to reflect. Holds for a solid metal shutter only |
| P9.9.16 | weaker | recheck: 20 m, reasoning, no source; a router on a battery or UPS still sends. "Dies" holds only for a router with no backup |
| P9.10.10 | weaker | recheck: 20 m, read lynx/radio.md lines on position. The row says only strength is used between the two units, so phase IS lost there, which is the case phase recovery is for. "No target" holds for one unit's own echoes only |
| P9.10.16 | ok | recheck: 20 m, reran: c/2B gives 7.50 m at 20 MHz and 0.94 m at 160 MHz; against 4.7 cm this could have come out otherwise |
| P9.10.26 | ok | recheck: 20 m, senses.md table read: thermal stops at glass and block, laser needs sound, geophone needs steps. Physics argument; a cat that calls could be heard by the window laser, which is not a shoe or cat call by sight |
| P7.9.3 | ok | recheck: 20 m, item is about a wall or score taken from a plan; needs a plan |
| P7.9.4 | ok | recheck: 20 m, item is about a wall or score taken from a plan; needs a plan |
| P7.9.5 | ok | recheck: 20 m, item is about a wall or score taken from a plan; needs a plan |
| P7.9.11 | ok | recheck: 20 m, item is about a wall or score taken from a plan; needs a plan |
| P7.9.13 | ok | recheck: 20 m, item is about a wall or score taken from a plan; needs a plan |
| P7.9.6 | weaker | recheck: 20 m, a wall nobody has checked exists without a plan too (rule guesses, blanked strips, areas not scanned). Must stay open |
| P7.9.8 | weaker | recheck: 20 m, the officer can take a rule guess or a floor-unknown line as measured with no plan at all. Must stay open |
| P7.9.14 | weaker | recheck: 20 m, a house type never seen also breaks rules and limits tuned on generator villas (rule C failed on unseen G503). Must stay open |
| P7.9.15 | weaker | recheck: 20 m, a hidden room is in the real house with or without a plan, and finding it is the radar's job. Must stay open |
| P7.10.2 | ok | recheck: 20 m, a test of picking a plan from a list; needs plans |
| P7.10.3 | ok | recheck: 20 m, a test of picking a plan from a list; needs plans |
| P7.10.4 | ok | recheck: 20 m, a test of picking a plan from a list; needs plans |
| P7.10.5 | ok | recheck: 20 m, a test of picking a plan from a list; needs plans |
| P7.10.6 | ok | recheck: 20 m, a test of picking a plan from a list; needs plans |
| P7.10.7 | ok | recheck: 20 m, a test of picking a plan from a list; needs plans |
| P7.10.8 | ok | recheck: 20 m, a test of picking a plan from a list; needs plans |
| P7.10.9 | ok | recheck: 20 m, a test of picking a plan from a list; needs plans |
| P7.10.10 | ok | recheck: 20 m, a test of picking a plan from a list; needs plans. The same control (noise only, wrong house) is still wanted for the live rules |
| P7.10.11 | ok | recheck: 20 m, a test of picking a plan from a list; needs plans. The same control (noise only, wrong house) is still wanted for the live rules |
| P7.10.12 | ok | recheck: 20 m, a test of picking a plan from a list; needs plans |
| P7.10.13 | ok | recheck: 20 m, a test of picking a plan from a list; needs plans |
| P7.10.16 | ok | recheck: 20 m, a test of picking a plan from a list; needs plans |
| P7.10.17 | ok | recheck: 20 m, a test of picking a plan from a list; needs plans |
| P7.10.18 | ok | recheck: 20 m, a test of picking a plan from a list; needs plans |
| P7.10.20 | ok | recheck: 20 m, a test of picking a plan from a list; needs plans. A failed result must still show as failed on the live picture (see P7.9.8) |

# Ibis: Badger's 20 m rows in proof/items.md (41 found), then Otter's nine

| item | verdict | what I reran or worked out |
|---|---|---|
| P8.1.20 | ok | recheck: 20 m, own air sum: 3.9 and 6.6 mm over 50 m, 25 degrees. A uniform change, so it bounds layers; 6.6 mm is over 1/16 wave (5.9 mm), harmless only because it is the same for every antenna place |
| P8.1.5 | ok | recheck: 20 m, words only: tracer bends once, size not known, stays a test |
| P8.3.7 | ok | recheck: 20 m, own roughness sum: 9 degrees, 0.11 and 1.72 dB |
| P8.7.1 | ok | recheck: 20 m, lynx/radio.md 12 mm at 1.5 GHz, 5.9 mm at 3.2; 320 MHz part is simulated only, as said |
| P8.9.1 | ok | recheck: 20 m, seen.txt: 294 s and 177 s for the far pole files |
| P8.9.2 | ok | recheck: 20 m, badger_far_check.txt worst -5 dB; union_check.txt still says wrong scan; row is open |
| P10.4.12 | ok | recheck: 20 m, finch/audit.md line 6 read |
| P10.4.16 | ok | recheck: 20 m, far_rules.md: 0.18 shown, 0.73 wrong on G503 front |
| P10.5.12 | ok | recheck: 20 m, my own rule C rerun: 1.1 m with the blank off; one house, west side only |
| P10.5.19 | ok | recheck: 20 m, hardware.md Law: wall class is about 1 m; a question to hex |
| P10.5.20 | ok | recheck: 20 m, rejects reliance; far_rules.md G503 numbers |
| P11.3.5 | ok | recheck: 20 m, villa_hard: street 12.0 to 14.9 m in G501 to G504 with houses 2 to 4 m further, so 20 m is past the house front |
| P11.3.8 | ok | recheck: 20 m, far_rules.md 0.18 and 0.73 |
| P11.6.11 | ok | recheck: 20 m, mole/far_doors.md: found 0.15, dead; open, no door state. That file also says the scan is in doubt behind 6 m |
| P11.8.6 | ok | recheck: 20 m, own sum 13.9 m beam at 22 m; the 35 degrees is assumed |
| P11.8.15 | ok | recheck: 20 m, own sum 0.043 and 0.087 V/m, 69 and 35 times under 3 V/m, at 20 m only |
| P11.9.4 | ok | recheck: 20 m, lynx/leak.md: direct path as reference, calculated; untested as said |
| P11.9.7 | ok | recheck: 20 m, bat/radio_demand.md 0.5 to 1 mm, made-up data as said |
| P8.6.8 | ok | recheck: 20 m, own scene load: walls 1.96 to 2.64 m, hidden below 1.9 to 2.6 m (front faces) |
| P10.1.20 | ok | recheck: 20 m, own sum 4.15 m and 28 m |
| P10.5.7 | ok | recheck: 20 m, own sum 4.68 and 8.4 cm; theory only |
| P10.5.17 | ok | recheck: 20 m, kept as test; 15 s is walking time only |
| P10.6.17 | ok | recheck: 20 m, hardware.md line 34: two radios first, USD 1,645 |
| P10.3.10 | weaker | recheck: 20 m, the -32 dB limit was chosen on G502 partly so that nothing is drawn with inner walls removed, so this could not fail. On unseen G503 rule C draws 10.7 m with them removed (street_rules.md). Say that |
| P10.5.5 | weaker | recheck: 20 m, says what the law allows, not why this band; no number or source for the choice of 1.6 to 4.8 GHz |
| P10.5.6 | weaker | recheck: 20 m, 1 microwatt is called the team's reading, not a source (audit B004 says it came from the wrong table) |
| P10.6.19 | weaker | recheck: 20 m, "only level found" is a search result, V5 rules unread and customs unchecked (hardware.md). Not settled |
| P11.8.2 | weaker | recheck: 20 m, EN 302 066 was never opened (audit/20_end-to-end L04 asks for it) and docs/hardware.md does not name it. The 1 m rule is from the TDRA page |
| P11.3.11 | weaker | recheck: 20 m, a description of the plan; no measured or simulated walk time, nothing that could have failed |
| P8.3.18 | weaker | recheck: 20 m, antenna spacing does not answer "antenna pattern"; the row itself says the pattern is not measured. Should be open |
| P8.3.20 | weaker | recheck: 20 m, stays hardware, but docs/hardware.md says nothing about carbon or propellers |
| P8.6.9 | weaker | recheck: 20 m, own scene load: neighbours at 4.85 and 6.34 m (G501), 4.15 to 5.85 (G502), 3.55 and 3.81 (G504), none G503. Range is 3.6 to 6.3, not 3.6 to 5.9 |
| P8.7.10 | weaker | recheck: 20 m, stress.py also leaves 3.8 to 4.8 GHz free (1 GHz), so "one gap" is false. Say: one gap below 4.0 GHz. The band list is an assumption |
| P8.9.3 | weaker | recheck: 20 m, 21 to 46 and 43 to 81 % are what geometry could see at most (Bee), not what "shows". Unseen G503 front shows 0.18 with 0.73 wrong |
| P11.3.15 | weaker | recheck: 20 m, the 21 to 46 % is for the street unit; if that one dies the side unit is left, and "still draws" has no scan behind it |
| P11.9.1 | weaker | recheck: 20 m, choice is in hardware.md, but "24 to 77 GHz do not pass block" is not there; lynx/radio.md states it with no number or source |
| P11.9.8 | weaker | recheck: 20 m, 10 to 16 mm: I found no script or source for it, and docs/hardware.md has none |
| P11.9.14 | weaker | recheck: 20 m, needs above -81 dBm but the range runs to -82, so the far end fails. docs/hardware.md has none of these numbers; lynx/split.md gives -66 to -78 and -82 for a corner plot |
| P11.6.3 | wrong | recheck: 20 m, ant/wall_delay.md: outer wall 22 cm, each inner wall 14. Behind one INNER wall is 36 cm (22 + 14), behind two 50. The row has them one wall short |
| P11.9.17 | wrong | recheck: 20 m, hardware.md: 3 antennas of 200 g per unit, not two. 0.36 + 0.6 + 0.18 + 2.15 = 3.3 kg plus laptop |
| P11.9.18 | wrong | recheck: 20 m, hardware.md now says step B about USD 916 plus AED 805 (analyser extra, only if needed) and second unit about USD 816 plus one pole AED 402; the row has 1,105 and 865 |
| P1.10.9 | ok | recheck: 20 m, -47, -40, -48 dB and 0 % of drone lanes over -32, as my rerun |
| P2.1.1 | ok | recheck: 20 m, -39 dB, 10 %, 1.1 m west as my rerun; front 4 to 6 % |
| P2.1.20 | ok | recheck: 20 m, stored pole files 8 MHz, fine file 4 MHz, read from the npz |
| P2.2.19 | ok | recheck: 20 m, -27 less 4.6 is -31.6 against -32: "about half may" is fair (by hand) |
| P2.3.3 | ok | recheck: 20 m, wording true. Evidence should name otter_far_hollow.py and far_hollow_out.txt, not the copy script |
| P2.3.12 | ok | recheck: 20 m, 0.67 less 0.15 is 0.52 m; map starts at 0.6 raw |
| P2.4.3 | ok | recheck: 20 m, same numbers as my rerun |
| P2.4.13 | weaker | recheck: 20 m, the cause of the G503 lines is not proven, so "does not carry to other blocks" is too strong. Say "not shown to carry". Evidence should name otter_far_hollow.py |
| P2.6.9 | ok | recheck: 20 m, -40 to -48 median, 10 % over, 1.1 m, as my rerun |

## Batch of 00:10 (Badger 18, Ant 14, Lynx 3, Bat 40, Mole 1). OK rows are in items.md

| id | verdict | why |
|---|---|---|
| P5.9.5 | wrong | Bat: things_physics.py computes no glass table. The -21 to -32 dB rows are a WOODEN table top edge and a low wooden table edge (reran; 'glass' is not in the script). |
| P8.9.3 | wrong | Badger: The G503 '18 %, 73 % false' is superseded: crane/far_rules.md line 76, with the not-looked-at strips left out it is 0.00 shown of 34.6 m and 1.00 wrong. The row also cites things/far_rules.md, which does not exist (crane/). |
| P10.3.10 | weaker | Badger: 'rule C draws nothing on G502' is the front file only. G502 west full band draws 4.5 m with the walls cut (lynx/band_runs.txt, my rerun the same). |
| P10.5.6 | weaker | Badger: The cited audit/04 B004 is about the satellite band. The unwanted-emission finding is audit/20_end-to-end.md B004 (also 04 B002). |
| P11.8.2 | weaker | Badger: 'EN 302 066 was not opened' is out of date: audit/04 B001 quotes it (contact or within 1 m), which supports the row. |
| P11.9.8 | weaker | Badger: bat/shake_method.md, cited for 'correction fails from 2 mm', says 4 cm drone shake was corrected with three rulers on made-up data; its 2 mm is RULER error. The 2 mm shake limit is the older people.md method. |
| P10.5.5 (lynx/band.md) | weaker | Lynx: 1.6 to 4.4 = full band HOLDS on G502. 'Walls need 1.6 to 4.4' does not: 2.0 to 4.4 scores 0.38/0.12 west, 0.39/0.18 front (full 0.37/0.12, 0.38/0.18). G503 2.0 to 4.4 falls to 0.09. |
| P2.4.19 | weaker | Lynx: The taper on G502 west did nothing (script uses column 1, depth; the row is column 0). Applied correctly: west 0.34/0.12 against 0.37/0.12, so the conclusion survives but 'three faces' was two. |
| P6.6.1 | weaker | Ant: The row question (fan folding into the breathing band) is not answered; 0 of 6 fan marks pass the rhythm test, and 'can be called a person' means 'can be mistaken for one'. |
| P6.8.8 | weaker | Ant: The 'walker' jumps to a new traced spot every 4 s; continuous walking is not modelled. |
| P6.9.4 | weaker | Ant: Free space: no garden wall or house wall between the mover and the radar. The row does not say so (P6.6.13 does). |
| P6.1.4 | weaker | Bat: Pass line 'at least 1 of 8 more than the still body': one spot out of 8 can come from luck, so the test cannot tell. |
| P6.1.5 | weaker | Bat: Pass line 'at least 1 of 8 more than the still body': one spot out of 8 can come from luck, so the test cannot tell. |
| P6.1.6 | weaker | Bat: Pass line 'at least 1 of 8 more than the still body': one spot out of 8 can come from luck, so the test cannot tell. |
| P6.1.8 | weaker | Bat: Pass line 'at least 1 of 8 more than the still body': one spot out of 8 can come from luck, so the test cannot tell. |
| P6.1.9 | weaker | Bat: Pass line 'at least 1 of 8 more than the still body': one spot out of 8 can come from luck, so the test cannot tell. |
| P6.2.1 | weaker | Bat: Quotes a '6 m drone' rate; a hovering drone listening is not shown (P11.9.8). 12 dBi is above the listed antenna (8 to 11 dBi); at 8 dBi, 2.8 m, standing 0.35 and sitting 0.11 (far_people_12dbi.txt). |
| P6.2.6 | weaker | Bat: Quotes a '6 m drone' rate; a hovering drone listening is not shown (P11.9.8). 12 dBi is above the listed antenna (8 to 11 dBi); at 8 dBi, 2.8 m, standing 0.35 and sitting 0.11 (far_people_12dbi.txt). |
| P6.2.14 | weaker | Bat: Quotes a '6 m drone' rate; a hovering drone listening is not shown (P11.9.8). 12 dBi is above the listed antenna (8 to 11 dBi); at 8 dBi, 2.8 m, standing 0.35 and sitting 0.11 (far_people_12dbi.txt). |

bat/shake_far.md: reran sway and drift seed 1, same numbers; holds. Note: drift has no randomness, so its 3 seeds are one run.
Lynx band reruns: sim/lab/ibis_band.py. All ant rows: at 2.8 m a sitting person is marked 0.12 against 0.03 by chance.
P10.5.5 | ok | recheck: 20 m, reran the bands: 1.6-4.4 keeps every full-band mark on G502; 1.6-4.0 0.73 to 0.79 of full; 1.6-3.2 almost nothing; G503 fails.
P10.6.19 | ok | recheck: 20 m, hardware.md: 320 MHz between 1.3 and 4.0, permit.
P11.3.11 | ok | recheck: 20 m, open, states it is a plan.
P8.3.18 | ok | recheck: 20 m, open, claims only that the pattern is unmeasured.
P8.3.20 | ok | recheck: 20 m, hardware.md line on drones left off.
P8.6.9 | ok | recheck: 20 m, built G501-G504: neighbours 3.55 to 6.34 m, G503 none, house across 16.9 to 22.6 m.
P8.7.10 | ok | recheck: 20 m, stress.py band list: gaps 2.69-3.30 and 3.80-4.80.
P11.3.15 | ok | recheck: 20 m, hardware.md 21 to 46 %.
P11.9.1 | ok | recheck: 20 m, radio.md line has no source and the row says so.
P11.9.14 | ok | recheck: 20 m, split.md: -66 to -78 against -81, corner -82.
P11.6.3 | ok | recheck: 20 m, wall_delay.md medians 22 and 36 cm, code removes 15.3 (calculated, one median; drawn blocks span wider).
P11.9.17 | ok | recheck: 20 m, hardware.md weights: 0.6 + 0.18 + 2.15 + radio.
P11.9.18 | ok | recheck: 20 m, hardware.md prices.
P5.10.17 | ok | recheck: 20 m, table rerun matches movers.md: lamp 0.38 / 0.00, sitter 0.62 / 0.12. G501/G503, two opposite units 8 min, old trace.
P6.6.5 | ok | recheck: 20 m, table rerun matches movers.md: 0.38 / 0.00. G501/G503, two opposite units 8 min, old trace.
P6.6.13 | ok | recheck: 20 m, table rerun matches movers.md: 6 marks in 16 of 16, free space. G501/G503, two opposite units 8 min, old trace.
P6.7.2 | ok | recheck: 20 m, table rerun matches movers.md: 1 of 16. G501/G503, two opposite units 8 min, old trace.
P6.7.4 | ok | recheck: 20 m, table rerun matches movers.md: detector has no class. G501/G503, two opposite units 8 min, old trace.
P6.7.5 | ok | recheck: 20 m, table rerun matches movers.md: dog 0.31 / 0.12. G501/G503, two opposite units 8 min, old trace.
P6.7.11 | ok | recheck: 20 m, table rerun matches movers.md: toy 0.38 / 0.25. G501/G503, two opposite units 8 min, old trace.
P6.7.17 | ok | recheck: 20 m, table rerun matches movers.md: curtain 0.94 / 1.00. G501/G503, two opposite units 8 min, old trace.
P6.12.9 | ok | recheck: 20 m, table rerun matches movers.md: cat 1 of 16 at both heights. G501/G503, two opposite units 8 min, old trace.
P6.12.18 | ok | recheck: 20 m, table rerun matches movers.md: fan 0.38 / 0.06, none breathing-like. G501/G503, two opposite units 8 min, old trace.
P9.10.20 | ok | recheck: 20 m, table rerun matches movers.md: curtain 14/15, chair 8/14, sitter 1/10, one fixed gate. G501/G503, two opposite units 8 min, old trace.
P5.8.3 | ok | recheck: 20 m, test with a pass line; its arithmetic matches bat/far_two.out, far_block1.out or the handover line.
P5.8.4 | ok | recheck: 20 m, test with a pass line; its arithmetic matches bat/far_two.out, far_block1.out or the handover line.
P5.9.14 | ok | recheck: 20 m, test with a pass line; its arithmetic matches bat/far_two.out, far_block1.out or the handover line.
P5.9.16 | ok | recheck: 20 m, test with a pass line; its arithmetic matches bat/far_two.out, far_block1.out or the handover line.
P5.9.17 | ok | recheck: 20 m, test with a pass line; its arithmetic matches bat/far_two.out, far_block1.out or the handover line.
P5.10.7 | ok | recheck: 20 m, test with a pass line; its arithmetic matches bat/far_two.out, far_block1.out or the handover line.
P5.11.1 | ok | recheck: 20 m, test with a pass line; its arithmetic matches bat/far_two.out, far_block1.out or the handover line.
P6.1.3 | ok | recheck: 20 m, test not yet run, pass line stated (4 of 8 or count), can fail.
P6.2.2 | ok | recheck: 20 m, test not yet run, pass line stated (4 of 8 or count), can fail.
P6.2.3 | ok | recheck: 20 m, test not yet run, pass line stated (4 of 8 or count), can fail.
P6.2.7 | ok | recheck: 20 m, test not yet run, pass line stated (4 of 8 or count), can fail.
P6.2.8 | ok | recheck: 20 m, test not yet run, pass line stated (4 of 8 or count), can fail.
P6.2.9 | ok | recheck: 20 m, test not yet run, pass line stated (4 of 8 or count), can fail.
P6.2.10 | ok | recheck: 20 m, test not yet run, pass line stated (4 of 8 or count), can fail.
P6.2.11 | ok | recheck: 20 m, test not yet run, pass line stated (4 of 8 or count), can fail.
P6.2.12 | ok | recheck: 20 m, test not yet run, pass line stated (4 of 8 or count), can fail.
P6.2.13 | ok | recheck: 20 m, test not yet run, pass line stated (4 of 8 or count), can fail.
P6.2.17 | ok | recheck: 20 m, test not yet run, pass line stated (4 of 8 or count), can fail.
P6.2.18 | ok | recheck: 20 m, test not yet run, pass line stated (4 of 8 or count), can fail.
P6.3.2 | ok | recheck: 20 m, test not yet run, pass line stated (4 of 8 or count), can fail.
P6.3.3 | ok | recheck: 20 m, test not yet run, pass line stated (4 of 8 or count), can fail.
P6.3.5 | ok | recheck: 20 m, test not yet run, pass line stated (4 of 8 or count), can fail.
P6.3.6 | ok | recheck: 20 m, test not yet run, pass line stated (4 of 8 or count), can fail.
P6.3.7 | ok | recheck: 20 m, test not yet run, pass line stated (4 of 8 or count), can fail.
P6.3.19 | ok | recheck: 20 m, test not yet run, pass line stated (4 of 8 or count), can fail.
P6.2.15 | ok | recheck: 20 m, rates match far_people_12dbi.txt; 12 dBi assumed, above the listed antenna.
P6.2.16 | ok | recheck: 20 m, rates match far_people_12dbi.txt; 12 dBi assumed, above the listed antenna.
P6.3.4 | ok | recheck: 20 m, rates match far_people_12dbi.txt; 12 dBi assumed, above the listed antenna.
P6.3.8 | ok | recheck: 20 m, rates match far_people_12dbi.txt; 12 dBi assumed, above the listed antenna.
P6.3.9 | ok | recheck: 20 m, rates match far_people_12dbi.txt; 12 dBi assumed, above the listed antenna.
P6.4.3 | ok | recheck: 20 m, rates match far_people_12dbi.txt; 12 dBi assumed, above the listed antenna.
P3.6.1 | ok | recheck: 20 m, band_runs.txt: 80 MHz shown 0.00 to 0.12, wrong 0.83 to 1.00 (walls only).
P5.2.1 | ok | recheck: 20 m, mole_far_rows.py rerun earlier: 15.0 and 10.6 dB, wood 2.6 to 6.1; row forbids reporting a door open.

Bat fixed all nine (00:2x); rechecked, ok, in items.md.

Ant fixed P6.6.1, 6.8.8, 6.9.4; rechecked, ok, in items.md.

Lynx fixed P10.5.5 and P2.4.19; ok. Left: band.md line 35 (For Seal) still says "needs about 2.0 to 4.4 at least".

## 04:10 desk checks (claude_pos_error, hardware.md, desk_test.md)
- README position claim holds against a harsher run (sim/lab/ibis_pos.py, error shared by one stop, 3 seeds, aimed G502): 5 mm west 0.33-0.34 shown / 0.15-0.25 wrong, front 0.33-0.37 / 0.19-0.27; 10 mm west 0.32-0.34 / 0.20-0.25, front 0.31-0.35 / 0.22-0.28. No error: west 0.35/0.21, front 0.30/0.23.
- README height sentence: the run was a fresh random 5 mm per antenna, not a pole held 5 mm off; 32 % is west only (front 21 % wrong, 38 % shown).
- hardware.md: "people can be tried from any street" and "it works from a corner plot" come from a cable-only test. Rows 4 and 5 pass lines and the B210 prices are not marked as ours or as opened.
- Lynx's 23 redo rows: not in yet at report time.

## Lynx's 23 rows redone for 20 m (second look, 04:10)

| id | verdict | recheck: 20 m, what I did |
|---|---|---|
| P3.5.6 | ok | recheck: 20 m, redo_runs.txt: filled 0.35/0.30, same as base. |
| P3.5.11 | ok | recheck: 20 m, was weaker (lynx_calc.py stops at 0.25 s; a repeated code's side lobes stand still and the movement filter removes them, so "39 dB s); repaired by Lynx 04:11 and rechecked against items.md, redo_runs.txt and lynx_far_redo.py |
| P3.5.12 | ok | recheck: 20 m, was wrong (Same 0.25 s: with fresh noise over the 120 s listened, side lobes are 10 log(83.5e6 x 120) = -100 dB, past the 89 dB gap); repaired by Lynx 04:11 and rechecked against items.md, redo_runs.txt and lynx_far_redo.py |
| P3.5.18 | ok | recheck: 20 m, was weaker ("16 dB short" rests on the same 0.25 s.); repaired by Lynx 04:11 and rechecked against items.md, redo_runs.txt and lynx_far_redo.py |
| P3.6.9 | ok | recheck: 20 m, was weaker (lynx_far_redo.py adds a fresh error to every reading, not to each place; the mildest kind. hardware.md asks under 5 mm, ); repaired by Lynx 04:11 and rechecked against items.md, redo_runs.txt and lynx_far_redo.py |
| P3.6.10 | ok | recheck: 20 m, radio.py sum: garden wall arrives from the front. |
| P3.6.13 | ok | recheck: 20 m, radio.md line 38. |
| P3.6.19 | ok | recheck: 20 m, was weaker (Error is fresh per reading, not per antenna or channel as a cheap antenna is; "cheap antennas pass" not shown.); repaired by Lynx 04:11 and rechecked against items.md, redo_runs.txt and lynx_far_redo.py |
| P3.7.2 | ok | recheck: 20 m, split.md table, 65 and 90. |
| P3.7.3 | ok | recheck: 20 m, was weaker (0.29 is at 16 minutes; "0.10 to 0.19" spans 2 to 16. Like for like: 0.29 against 0.19 (16 min), 0.16 against 0.10 (2 min); repaired by Lynx 04:11 and rechecked against items.md, redo_runs.txt and lynx_far_redo.py |
| P3.7.4 | ok | recheck: 20 m, follows from the order. |
| P3.7.18 | ok | recheck: 20 m, from the marks in redo_runs.txt: 0.92 and 0.58. |
| P3.8.7 | ok | recheck: 20 m, runs match (front does not change at 5 degrees; one draw). |
| P3.9.14 | ok | recheck: 20 m, wolf/far.out. |
| P3.10.10 | ok | recheck: 20 m, wolf/far.out (16 minutes each). |
| P3.10.18 | ok | recheck: 20 m, was weaker (0.19 to 0.53 is noise only (gecko); wolf/far.out for the same radio and wall gives 0.10 to 0.19 from 2 to 16 minutes, so); repaired by Lynx 04:11 and rechecked against items.md, redo_runs.txt and lynx_far_redo.py |
| P3.10.19 | ok | recheck: 20 m, wolf/far.out. |
| P4.1.1 | ok | recheck: 20 m, base line of redo_runs.txt. |
| P4.1.18 | ok | recheck: 20 m, was wrong (Rule B is not "without the garden step": it drops the same echoes with a garden depth guessed from the data, and uses li); repaired by Lynx 04:11 and rechecked against items.md, redo_runs.txt and lynx_far_redo.py |
| P4.2.8 | ok | recheck: 20 m, was wrong (The script moves the TRUTH when scoring, not the outline given to the program, so no outline error was tested (and -20 c); repaired by Lynx 04:11 and rechecked against items.md, redo_runs.txt and lynx_far_redo.py |
| P4.2.10 | ok | recheck: 20 m, open test; wall_delay.md 22 cm. |
| P4.2.12 | ok | recheck: 20 m, was weaker (True of G502 only; on G503 both halves draw (0.21 and 0.26, mostly false), older scans.); repaired by Lynx 04:11 and rechecked against items.md, redo_runs.txt and lynx_far_redo.py |
| P4.2.13 | ok | recheck: 20 m, was wrong (From the marks: median 3 cm holds, but 9 in 10 is 45 to 51 cm, not 21 (83 to 84 % within 20 cm).); repaired by Lynx 04:11 and rechecked against items.md, redo_runs.txt and lynx_far_redo.py |

Lynx fixed all 11 (04:11): rechecked against items.md, redo_runs.txt and lynx_far_redo.py; all ok. band.md line 35 ok.
(Claude, 04:15: put 'recheck: 20 m' into the 23 rows above and set the 11 repaired ones to ok, as Ibis's line above says, so that the page counts them.)
