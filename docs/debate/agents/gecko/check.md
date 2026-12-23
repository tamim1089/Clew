# Gecko's check of Heron's and Seal's lists

ok = the evidence says it. weaker = the wording after "holds:" (or the stated limit) is what holds. wrong = the evidence says otherwise.

## Heron (45 rows solved or ruled out at 20:34; its list appeared about 20:28 and was edited at 20:30)

P11.4.1 | weaker | code cuts walls at 1.5 m; screenshots not redone. holds: drawn so; readability untested.
P11.4.2 | ok | code draws both floors with titles.
P11.4.3 | ok | opened Few: pitfall 1 is the single screen.
P11.4.13 | weaker | code: under 600 px the labels read P1 and P?, not Person 1. holds: red figure, label and top line.
P11.5.1 | ok | code read: no range or echo plot.
P11.5.2 | ok | grep: no dB as screen text.
P11.5.3 | ok | code: villa, view and angle controls only.
P11.5.9 | ok | Math.round, no toFixed; Few pitfall 3.
P11.5.14 | weaker | page has no audio or vibration code (grep). The DHS report did not open for me.
P11.5.16 | ok | min-height 44px; opened WCAG 2.5.5. Width not measured.
P11.5.17 | ok | grep: no alert, confirm, dialog.
P11.5.18 | ok | grep: no img or logo.
P11.6.4 | weaker | Police Magazine page says a larger unit could show firearms. holds: the planned radar cannot name roles.
P11.6.5 | weaker | same page. holds: breathing alone does not say who is armed; the screen shows person.
P11.6.14 | ok | code puts the upper floor top or right.
P11.7.2 | ok | one sun and a sky light in code.
P11.7.3 | ok | CUT 1.5, LOW 0.35, 0.14 m in code.
P11.7.5 | weaker | code numbers only rooms with 0.3 m of free floor, not each room over 2 m2; screenshot not redone.
P11.7.12 | weaker | screenshot not redone. holds: unverified.
P11.8.2 | ok | tdra.txt lines 823 to 828 and 989 match; -65 redone.
P11.8.11 | ok | opened GCAA page: organisations need an operator authorisation. The aircraft exclusion rests on a channel note.
P11.8.13 | weaker | GCAA page: the 5 km ban is written for individual and recreational users. holds: organisations apply for permission per flight near airports, so police need GCAA permission.
P11.8.14 | ok | redid 8.8e-7 and 0.022 W per m2.
P11.9.2 | ok | buy list: about 1,471 and 50 to 60 dB.
P11.9.3 | ok | reworded by Heron at 20:30; opened Ettus page: USD 116.
P11.9.5 | ok | reworded at 20:30; opened SparkFun: USD 399, in stock.
P11.9.9 | ok | opened Apple UAE: AED 1,899.
P11.9.11 | ok | opened Adafruit: USD 29.50, in stock.
P11.9.13 | ok | TEAM.md rules out touching.
P11.9.19 | weaker | NIJ 2012 has 47,500 and 9,000; that these are the last public prices is not shown.
P11.10.1 | ok | NIJ 2014 tables 1 and 8: 62, 91, 44 %, 10 s.
P11.10.2 | ok | NIJ 2014 tables 8 and 11: 93, 90, 47, 41 %.
P11.10.3 | ok | opened article; maker claims.
P11.10.4 | ok | NIJ 2014: 74, 100, 58 %, 33 % still through cinder block; USD 6,000 in 2012 survey.
P11.10.6 | ok | opened maker page.
P11.10.8 | weaker | Police Magazine confirms count, place, breathing, phones, 10 h, USD 15,000; the DHS misses not rechecked.
P11.10.9 | ok | prior systems note line 10: 10 cm concrete.
P11.10.12 | ok | opened article, 17 March 2026, no figures.
P11.10.13 | ok | reworded at 20:30; opened DJI specs: visible and thermal cameras, no through-wall sensing.
P11.10.14 | ok | opened maker page.
P11.10.15 | ok | opened article: up to four views, no price.
P11.10.16 | ok | reworded at 20:30 without Lux; matches NIJ 2012 and 2014 and the maker claims.
P11.10.17 | ok | reworded at 20:30; NIJ 2014 shows ghost targets (figure 9) and a small sitting and lying trial. Lying on the side was sometimes found.
P11.10.18 | ok | prices in NIJ 2012 and Police Magazine.
P11.10.19 | ok | NIJ 2012 text on FCC certification.

## Seal (checked while Heron had no list)

55 rows marked solved or ruled out. 

P8.7.7 | weaker | sim/walk.py has no camera in it. holds: the radar sends its own waves so darkness does not change the echo; the camera tracking claim has no source.
P8.7.19 | weaker | opened arXiv 1810.10109: it needs devices inside that transmit. holds: passive Wi-Fi dies with the house power; our radar is not built, so battery running is a plan.
P8.8.1 | ok | simulator part file line 137: plain wall 0.1 dB, corner 0.3 to 0.8 dB. The same line has window front 4.7 and box corner 10 dB too strong.
P8.8.2 | ok | fault table row 0b: 0.45 m face about 3 dB, 0.2 m square 8 dB too strong.
P8.8.6 | ok | fault checks in the part file give 0.110 and 0.126 against 0.039 and 0.004; sim/lab/edge_exact.py exists, not rerun.
P8.8.12 | ok | part file fault 2 (3.0 dB at 8 million against 16 million) and line 273 (10 to 11 dB from 4 m).
P8.8.13 | ok | fault table row 6: -67 dB with 134 million slots, -45 dB with 64 million.
P8.8.14 | ok | part file jiggle test line: 3 and 15 mm, 2,304 comparisons, 4 over, one unrepaired case.
P8.8.16 | ok | part file line 137: full field code with no shared lines, 4.7, 10 and 1.0 dB.
P8.8.17 | ok | reran sim/lab/block_nist.py: gated differences -0.9 dB (5, 0.08) and +0.5 dB (6, 0.05); the other three cases are 0.4, 1.9 and -2.6 dB.
P8.9.1 | weaker | section 7 of the part file has no 55 minutes; it is in START_HERE section 2 table of machines and ARCHIVES.md. holds: the number, with that pointer, and on an L4 (tonight's card is a T4).
P8.9.2 | ok | fault 2: 4.9, 2.3 and 0.5 dB behind two walls; three or more walls still 3 dB short.
P8.9.4 | ok | sim/walk.py: FC 3.2 GHz is traced, line 446 sums all 401 tones from the delays.
P8.9.5 | wrong | results/cpu_logs/lead_prof.log: with hollow block the sum hollow.py:116 takes 9.3 s of 62.8 s (1.2 s is only its own time without the calls under it). Without hollow block tone_sums is 1.55 of 34.1 s. So interpolating could save up to about 15 %: test.
P8.9.14 | ok | reran sim/lab/seal_senses.py part 8: rank 1 for 99 %, 6 or 7 of 117 for 99.99 %.
P8.9.17 | ok | part file line 102: 12.5, 5.2, 2.6 GB and the two error names.
P8.9.18 | weaker | lead_comp.log agrees (4.3 s of 35 s), but lead_prof.log with hollow block shows a first window of 129.9 s against about 31 s later. holds: small for even slabs; not shown for hollow block scans.
P8.10.19 | wrong | docs/research/one-side/G_buy_list.md Kit 1 minimum is about USD 1,471 (comfortable 3,219), not about 1,000. LibreVNA alone is about 650 to 700.
P9.1.2 | weaker | opened the paper, table IV: 86.8 % and 2.9 % assume the attacker knows each device's room. holds: end to end, table VI: 80.6 % found, 3.6 % false, one device per room.
P9.1.17 | wrong | the paper's device table III has no printer; page 3 names printers as usable devices. holds: not measured, so test.
P9.1.18 | weaker | only reasoning, seal/sources.md lists no source. holds: plain argument, not tested.
P9.2.4 | weaker | -130 dBm is from memory and no sum is shown. holds: test (a link sum would settle it).
P9.2.7 | weaker | 25 kHz from memory. The range cell c/2B is 6 km, so no distance is right; the rest is unsourced.
P9.2.9 | weaker | no source for how rare lightning is in the UAE. holds: cannot be scheduled.
P9.2.11 | weaker | no source or count sum for muons. holds: test.
P9.2.12 | ok | reran part 2: 2.3 h through 20 cm block. That it drowns a person is judgement.
P9.2.16 | weaker | seal_senses.py part 5 has no aircraft case. holds: not calculated.
P9.3.1 | ok | TEAM.md rules out touching the house; the 15 dB is from assumed 60 dB voice and 45 dB wall.
P9.3.2 | ok | TEAM.md: touching the house is ruled out by hex.
P9.3.3 | ok | opened the Walker paper: glass surface, loud loudspeaker 0.08 % average, 3.7 % best; units about 28 and 47 thousand USD. The 3 m was not checked.
P9.3.7 | weaker | part 5 assumes the 45 dB wall loss, it does not calculate it. holds: with an assumed 45 dB.
P9.3.8 | ok | knocking needs contact, which TEAM.md lists as ruled out.
P9.3.9 | ok | pipe knocking is contact with the house, ruled out in TEAM.md.
P9.3.10 | ok | row says the 45 dB each way is assumed; part 5 uses the same figure.
P9.3.13 | weaker | part 5 has no bass case. holds: physics reasoning, not calculated.
P9.3.14 | ok | opened arXiv 1507.01479: 4.3 cm wooden door, sitting people 6 and 8 ft behind, weak signal.
P9.3.16 | ok | impact echo strikes the wall, so hex's no touching rule covers it.
P9.3.20 | weaker | the -30 dB comes from an assumed 15 dB breathing level and 45 dB wall. holds: the screen rule; the level is assumed.
P9.4.1 | wrong | reran the script: part 9 gives 0.117 K for a concrete inner wall and 1.36 K between two rooms 8 K apart, above the 0.05 K camera noise it quotes. holds: a person's heat (0.05 K after a day) is not usable; some inner walls may show as stripes on the facade: test.
P9.4.6 | ok | opened the FLIR page: glass reflects infrared, the camera does not show the scene behind.
P9.4.9 | ok | same FLIR page says glass acts like a mirror; the 8 to 14 micrometre band is not on it.
P9.4.15 | wrong | opened the article page: 3D RMSE 4.6 cm, length error 1.2 cm, and 2.9 cm is the vertical error, not window corners. No 5.4 cm on the page. holds: about 5 cm in 3D.
P9.4.16 | weaker | no source; the line of sight argument is reasoning.
P9.4.18 | weaker | no source for terahertz in damp masonry. holds: textbook memory.
P9.4.20 | weaker | a remark, not a test or calculation.
P9.5.1 | weaker | no law or dose source opened. holds: hex or legal question, very unlikely.
P9.5.2 | ok | arXiv 1507.01479 page 2: gamma radiation is not allowed on humans for through-wall use.
P9.5.3 | weaker | no dose or depth source. holds: from memory.
P9.5.4 | weaker | no muon rate source. holds: from memory.
P9.5.5 | ok | redid 6.7e-11 x 70 / 9 = 5.2e-10 m/s2, about 0.05 billionths of g.
P9.5.7 | ok | rebar detectors work at the surface, and touching is ruled out in TEAM.md.
P9.5.10 | weaker | electrodes in the ground do not touch the house, so the only ground is unsourced reasoning.
P9.5.11 | weaker | reasoning only, no source or sum.
P9.5.15 | ok | a fan in the door touches the house, ruled out in TEAM.md.
P9.5.19 | ok | a plate against the wall is contact, ruled out in TEAM.md.

## Seal second pass (items.md of 20:34)

The other rows I flagged are now test or hex, so they need no second key.

P8.7.19 | ok | second pass: paper says devices inside must send; row calls the battery case a plan.
P8.9.1 | ok | second pass: START_HERE.md line 89: 55 minutes; 40 x 55 is 37 h.
P8.9.18 | ok | second pass: lead_comp.log 4.3 of 35 s; lead_prof.log 129.9 s then about 31 s.
P8.10.19 | ok | second pass: buy list: 1,471 and 3,219; LibreVNA 650 to 700.
P9.1.2 | ok | second pass: paper tables IV and VI match the numbers.
P9.2.7 | ok | second pass: reran part 10: 6.0 km cells.
P9.2.11 | ok | second pass: reran part 10: 653 muons, 26, 13, 20.
P9.3.20 | ok | second pass: reran part 5: -30 dB, with assumed levels as the row says.
P9.4.15 | ok | second pass: article page: 4.6 cm, 1.2 cm, 2.9 cm vertical.
P9.4.18 | ok | second pass: reran part 10: 82 and 356 dB.
P9.5.4 | ok | second pass: reran part 10: 3.2 hours.
P8.7.7 | weaker | second pass: sim/walk.py has no light or darkness case. holds: physics reasoning, not shown by the file. No second key.
P9.4.16 | weaker | second pass: source is a summary only, so it is not opened. holds: test. No second key.

## Ant P8.3 to P8.6 (stopped on the coordinator's word; only what I had opened)

Reran ant_materials.py, ant_small.py, ant_houses.py: outputs identical (calculated). Matched and ok: P8.3.7, P8.3.19, P8.4.1, P8.4.3, P8.4.6, P8.4.9, P8.4.10, P8.4.13, P8.4.15 to P8.4.22, P8.4.25 to P8.4.27, P8.4.29, P8.6.19, P8.6.20.
P8.3.1 | weaker | numbers match the table; say calculated (one_tone_error.py).
P8.3.2 | weaker | numbers match; say simulated, checked against sim/lab/fdtd2.c, two sender places and one door width.
P8.3.3 | weaker | say simulated; a stand-in at 200,000 rays, fault not repaired: test.
P8.3.4 | weaker | say simulated (fdtd2.c); free edges not repaired, so it names a fault: test.
P8.3.10 | weaker | 0.9 and 2.8 dB are for a bar grid alone; our source note says about 2 dB added inside concrete.
P8.6.1, P8.6.3, P8.6.5, P8.6.7, P8.6.8, P8.6.9, P8.6.10, P8.6.11, P8.6.12, P8.6.14, P8.6.18 | weaker | the numbers name a weakness of the test villas; nothing is solved. holds: test.
P8.6.17 | weaker | say calculated with no radar.

## Raven, Otter, Mole, Lynx: new decisions (this round)

Reran their scripts through slot.sh. ok means I matched the row to the output.

### Raven (15)
P2.7.6 | ok | numbers match the rerun or saved output, or plain geometry as the row says.
P2.7.9 | weaker | numbers match; the row does not say the drawing limit was picked with the true plan.
P2.7.11 | ok | numbers match the rerun or saved output, or plain geometry as the row says.
P2.8.1 | ok | numbers match the rerun or saved output, or plain geometry as the row says.
P2.10.14 | ok | numbers match the rerun or saved output, or plain geometry as the row says.
P2.10.19 | weaker | 0.13 at 0.98 matches runs.txt; say the limit was picked with the true plan.
P3.1.5 | ok | numbers match the rerun or saved output, or plain geometry as the row says.
P3.1.7 | ok | numbers match the rerun or saved output, or plain geometry as the row says.
P3.2.2 | ok | numbers match the rerun or saved output, or plain geometry as the row says.
P3.2.11 | ok | numbers match the rerun or saved output, or plain geometry as the row says.
P3.3.1 | ok | numbers match the rerun or saved output, or plain geometry as the row says.
P3.3.13 | wrong | reran noise:0 (PAIRS=west): 71 % at 20 % wrong without noise, not 76 (results.txt agrees). The idea that averaging noise does not help still holds.
P3.3.18 | ok | numbers match the rerun or saved output, or plain geometry as the row says.
P3.4.10 | ok | numbers match the rerun or saved output, or plain geometry as the row says.
P3.4.17 | ok | numbers match the rerun or saved output, or plain geometry as the row says.

### Otter (41)
P1.9.1 | ok | numbers match the rerun or saved output, or plain geometry as the row says.
P1.9.2 | ok | numbers match the rerun or saved output, or plain geometry as the row says.
P1.9.3 | ok | numbers match the rerun or saved output, or plain geometry as the row says.
P1.9.5 | ok | numbers match the rerun or saved output, or plain geometry as the row says.
P1.9.10 | ok | numbers match the rerun or saved output, or plain geometry as the row says.
P1.9.11 | ok | numbers match the rerun or saved output, or plain geometry as the row says.
P1.9.15 | ok | numbers match the rerun or saved output, or plain geometry as the row says.
P1.9.19 | weaker | own sorting; the cited script does not produce it.
P1.10.3 | weaker | 88, 63, 96 % match; say the limit was picked with the true plan.
P1.10.13 | weaker | 76, 30, 48 % match; say the limit was picked with the true plan.
P2.1.5 | ok | numbers match the rerun or saved output, or plain geometry as the row says.
P2.1.9 | ok | numbers match the rerun or saved output, or plain geometry as the row says.
P2.1.10 | ok | numbers match the rerun or saved output, or plain geometry as the row says.
P2.2.2 | ok | numbers match the rerun or saved output, or plain geometry as the row says.
P2.2.5 | ok | numbers match the rerun or saved output, or plain geometry as the row says.
P2.2.12 | ok | numbers match the rerun or saved output, or plain geometry as the row says.
P2.2.14 | ok | numbers match the rerun or saved output, or plain geometry as the row says.
P2.3.1 | ok | numbers match the rerun or saved output, or plain geometry as the row says.
P2.3.2 | ok | numbers match the rerun or saved output, or plain geometry as the row says.
P2.3.3 | ok | numbers match the rerun or saved output, or plain geometry as the row says.
P2.3.4 | ok | numbers match the rerun or saved output, or plain geometry as the row says.
P2.3.19 | ok | numbers match the rerun or saved output, or plain geometry as the row says.
P2.3.20 | ok | numbers match the rerun or saved output, or plain geometry as the row says.
P2.4.5 | ok | numbers match the rerun or saved output, or plain geometry as the row says.
P2.4.6 | ok | numbers match the rerun or saved output, or plain geometry as the row says.
P2.4.9 | ok | numbers match the rerun or saved output, or plain geometry as the row says.
P2.4.13 | ok | numbers match the rerun or saved output, or plain geometry as the row says.
P2.4.18 | ok | numbers match the rerun or saved output, or plain geometry as the row says.
P2.4.20 | ok | numbers match the rerun or saved output, or plain geometry as the row says.
P2.5.1 | weaker | the saved outputs hold only the 1.0 m scans; 1.83 m rests on geometry. holds: calculated, not simulated.
P2.5.3 | ok | numbers match the rerun or saved output, or plain geometry as the row says.
P2.5.9 | weaker | 0 % matches; say the limit was picked with the true plan.
P2.5.10 | weaker | 1.2 and 0.4 m match; say the limit was picked with the true plan.
P2.5.12 | ok | numbers match the rerun or saved output, or plain geometry as the row says.
P2.5.16 | ok | numbers match the rerun or saved output, or plain geometry as the row says.
P2.6.2 | ok | numbers match the rerun or saved output, or plain geometry as the row says.
P2.6.5 | ok | numbers match the rerun or saved output, or plain geometry as the row says.
P2.6.11 | ok | numbers match the rerun or saved output, or plain geometry as the row says.
P2.6.15 | ok | numbers match the rerun or saved output, or plain geometry as the row says.
P2.6.19 | ok | numbers match the rerun or saved output, or plain geometry as the row says.
P2.6.20 | ok | numbers match the rerun or saved output, or plain geometry as the row says.

### Mole (28)
P5.1.3 | ok | numbers match the rerun or saved output, or plain geometry as the row says.
P5.1.9 | ok | numbers match the rerun or saved output, or plain geometry as the row says.
P5.1.15 | ok | numbers match the rerun or saved output, or plain geometry as the row says.
P5.1.16 | ok | numbers match the rerun or saved output, or plain geometry as the row says.
P5.2.5 | ok | numbers match the rerun or saved output, or plain geometry as the row says.
P5.2.6 | ok | numbers match the rerun or saved output, or plain geometry as the row says.
P5.2.11 | ok | numbers match the rerun or saved output, or plain geometry as the row says.
P5.2.12 | ok | numbers match the rerun or saved output, or plain geometry as the row says.
P5.2.15 | ok | numbers match the rerun or saved output, or plain geometry as the row says.
P5.2.18 | ok | numbers match the rerun or saved output, or plain geometry as the row says.
P5.2.19 | ok | numbers match the rerun or saved output, or plain geometry as the row says.
P5.2.20 | ok | numbers match the rerun or saved output, or plain geometry as the row says.
P5.3.1 | ok | numbers match the rerun or saved output, or plain geometry as the row says.
P5.3.4 | ok | numbers match the rerun or saved output, or plain geometry as the row says.
P5.3.5 | ok | numbers match the rerun or saved output, or plain geometry as the row says.
P5.3.8 | ok | numbers match the rerun or saved output, or plain geometry as the row says.
P5.3.10 | ok | numbers match the rerun or saved output, or plain geometry as the row says.
P5.3.12 | ok | numbers match the rerun or saved output, or plain geometry as the row says.
P5.3.15 | ok | numbers match the rerun or saved output, or plain geometry as the row says.
P5.3.17 | ok | numbers match the rerun or saved output, or plain geometry as the row says.
P5.4.2 | ok | numbers match the rerun or saved output, or plain geometry as the row says.
P5.4.3 | weaker | 0.6 m mirror matches; the 1.2 m figure is not in the output I ran.
P5.4.8 | weaker | fridge figure not reproduced by my rerun of things_physics.py.
P5.4.10 | ok | numbers match the rerun or saved output, or plain geometry as the row says.
P5.4.11 | weaker | steel and glass louder matches; "same to 9 dB weaker" for wood has no line I found (about 7 dB).
P5.6.4 | ok | numbers match the rerun or saved output, or plain geometry as the row says.
P5.6.7 | ok | numbers match the rerun or saved output, or plain geometry as the row says.
P5.7.28 | ok | numbers match the rerun or saved output, or plain geometry as the row says.

### Lynx (22)
P3.7.2 | ok | numbers match the rerun or saved output, or plain geometry as the row says.
P3.7.3 | ok | numbers match the rerun or saved output, or plain geometry as the row says.
P3.8.1 | ok | numbers match the rerun or saved output, or plain geometry as the row says.
P3.8.2 | weaker | leak -7 to -47 dBm matches; the -121 dBm floor is not in lynx_ruler output.
P3.8.10 | ok | numbers match the rerun or saved output, or plain geometry as the row says.
P3.9.5 | ok | numbers match the rerun or saved output, or plain geometry as the row says.
P3.9.13 | ok | numbers match the rerun or saved output, or plain geometry as the row says.
P3.9.14 | ok | numbers match the rerun or saved output, or plain geometry as the row says.
P3.10.7 | ok | numbers match the rerun or saved output, or plain geometry as the row says.
P3.10.10 | ok | numbers match the rerun or saved output, or plain geometry as the row says.
P3.10.19 | ok | numbers match the rerun or saved output, or plain geometry as the row says.
P4.2.1 | ok | numbers match the rerun or saved output, or plain geometry as the row says.
P4.2.2 | ok | numbers match the rerun or saved output, or plain geometry as the row says.
P4.2.3 | ok | numbers match the rerun or saved output, or plain geometry as the row says.
P4.2.4 | ok | numbers match the rerun or saved output, or plain geometry as the row says.
P4.2.5 | ok | numbers match the rerun or saved output, or plain geometry as the row says.
P4.2.6 | ok | numbers match the rerun or saved output, or plain geometry as the row says.
P4.2.7 | weaker | dB figures match; "walls need 5 mm" is contradicted by Raven jit:10, 71 % against 76 % (simulated).
P4.2.9 | ok | numbers match the rerun or saved output, or plain geometry as the row says.
P4.2.15 | ok | numbers match the rerun or saved output, or plain geometry as the row says.
P4.2.16 | ok | numbers match the rerun or saved output, or plain geometry as the row says.
P4.2.18 | ok | numbers match the rerun or saved output, or plain geometry as the row says.

## Bee P7.4 to P7.8 new decisions

bee_plan.py G502 and bee_rules.py reran identical. Others matched against saved outputs (ant_vote.py needs a cache file, not rerun).
P7.5.1 | ok | numbers match the saved output; the row's scope is stated (this score, simulated).
P7.5.3 | ok | numbers match the saved output; the row's scope is stated (this score, simulated).
P7.5.5 | ok | numbers match the saved output; the row's scope is stated (this score, simulated).
P7.5.8 | ok | numbers match the saved output; the row's scope is stated (this score, simulated).
P7.5.11 | weaker | only one villa had a right winner. holds: in this set no fit level separates it; test on more.
P7.5.16 | ok | numbers match the saved output; the row's scope is stated (this score, simulated).
P7.5.17 | weaker | same single right winner. holds: no threshold seen in five villas, not ruled out for good.
P7.5.19 | ok | numbers match the saved output; the row's scope is stated (this score, simulated).
P7.5.20 | ok | numbers match the saved output; the row's scope is stated (this score, simulated).
P7.5.12 | ok | numbers match the saved output; the row's scope is stated (this score, simulated).
P7.5.13 | ok | numbers match the saved output; the row's scope is stated (this score, simulated).
P7.6.1 | ok | numbers match the saved output; the row's scope is stated (this score, simulated).
P7.6.8 | ok | numbers match the saved output; the row's scope is stated (this score, simulated).
P7.6.9 | ok | numbers match the saved output; the row's scope is stated (this score, simulated).
P7.6.10 | ok | numbers match the saved output; the row's scope is stated (this score, simulated).
P7.6.12 | weaker | the quoted leads are over the true plan, unknown in use. Winner over second is 0.28 to 1.30 dB when wrong, 0.16 when right (one case). holds: not shown to work.
P7.6.14 | weaker | no same-compound variants were run; one removed wall stands in for them.
P7.6.16 | ok | numbers match the saved output; the row's scope is stated (this score, simulated).
P7.6.13 | ok | numbers match the saved output; the row's scope is stated (this score, simulated).
P7.6.15 | ok | numbers match the saved output; the row's scope is stated (this score, simulated).
P7.6.18 | ok | numbers match the saved output; the row's scope is stated (this score, simulated).
P7.6.19 | ok | numbers match the saved output; the row's scope is stated (this score, simulated).
P7.7.7 | weaker | no sampler was run; it follows from the score preferring edits. holds: test.
P7.7.9 | weaker | 19.5 of 50 m matches; per villa the wrong share at 10 m drawn is 40 to 80 %, pooled 61 % at 50 m and 74 % at 100 m.
P7.7.17 | ok | numbers match the saved output; the row's scope is stated (this score, simulated).
P7.7.18 | weaker | one villa only, and R3 is 0.82 to 0.91 wrong, not 0.60 at most. holds: these rules failed on G502.
P7.7.11 | ok | numbers match the saved output; the row's scope is stated (this score, simulated).
P7.7.12 | ok | numbers match the saved output; the row's scope is stated (this score, simulated).
P7.7.13 | weaker | same range as P7.7.9: pooled 61 % wrong, per villa 40 to 80 %.
P7.7.16 | ok | numbers match the saved output; the row's scope is stated (this score, simulated).
P7.8.3 | ok | numbers match the saved output; the row's scope is stated (this score, simulated).
P7.8.4 | ok | numbers match the saved output; the row's scope is stated (this score, simulated).
P7.8.7 | weaker | tried once, on G502. holds: that fit failed there.
P7.8.9 | weaker | one villa (G502). holds: these rules failed there.
P7.8.15 | weaker | no search was run. holds: a risk to test.
P7.4.20 | weaker | numbers match START_HERE; the 0.16 shown with half wrong uses a limit picked with the true plan and must say so.


## Second keys, Lynx (18) and Bat (8), 2026-12-22 21:15
Lynx: 5 ok, 12 weaker, 1 wrong. Bat: 7 ok, 1 weaker.

P3.5.6 | weaker | Rerun lynx_walls.py tones matches. Say: limits picked with the true plan; simulated G502.
P3.5.7 | weaker | Rerun matches (0.59, 0.66, 0.76). The "new limit" is picked with the true plan. Say so.
P3.5.11 | ok | lynx_calc.py rerun: -73 dB, leak -103 dB, person -90 dB.
P3.5.12 | ok | lynx_calc.py rerun: -127 dB under a -54 dB wall echo.
P3.5.18 | weaker | No coded pair is simulated. Say: by the code length rule alone, ideal codes would leave -127 dB of cross talk.
P3.6.9 | weaker | Matches results_hand.txt (not rerun). Say: drawing limit picked with the true plan.
P3.6.11 | ok | rerun: 14 cm thick, 19 kg.
P3.6.19 | weaker | Rerun matches (0.759, 1.2 to 2.3 m). Say: limit picked with the true plan.
P3.7.4 | weaker | Rerun matches (0.46/0.79 against 0.46/0.78). Say "at best": simulator people are too loud.
P3.7.18 | weaker | Rerun matches (0.61 of 85 true, 0 of 12 false). Say: limit set 6 dB under the true-plan limit.
P3.8.7 | wrong | The 0.74 and 0.72 limits are not set from the scan: lynx_walls.py sc() picks the best limit against the true walls. Numbers rerun match. Say "with a new limit picked with the true plan".
P3.10.18 | weaker | Rerun matches. Say "at best": simulator people are too loud.
P4.1.13 | ok | rerun: 1.6 dB, 3.9 dB, 2.2 cm.
P4.1.17 | ok | rerun: 0.5 and 11.7 dB; foil blocks all.
P4.2.8 | weaker | Rerun matches (0.75 to 0.76, 0.00). Say: limit picked with the true plan.
P4.2.10 | weaker | Rerun matches (24, 32.7 cm, 72 places). Say: peaks picked within 30 cm of the true wall, which caps the gap.
P4.2.12 | weaker | Rerun matches (15, 18 cm). Say: peaks picked within 30 cm of the true wall.
P4.2.13 | weaker | Rerun matches (3, 24 cm, 103 places). Say: peaks picked within 30 cm of the true wall.
P5.9.3 | ok | bat_small.py rerun: -29.4 and -20.5 dBsm.
P5.9.11 | weaker | Rerun: 10.0 against 21.1 dBsm, but the flat face is 0.3 by 1.0 m, not a 30 cm square. Say so.
P5.9.15 | ok | rerun: washer +11.3 and +15.9 dB, fridge and wardrobe under 1 dB.
P5.9.20 | ok | rerun: -22.5 dB, 2.7 dB.
P5.11.15 | ok | signal_doors_log.md: totals 9 open, 23 shut, scored apart.
P6.1.18 | ok | rerun: 5 cm plate -20.5 dBsm.
P6.2.20 | ok | wolf/near.out: 64 and 79 % (not rerun).
P6.4.11 | ok | rerun: 1167 dB, skin depth 7.4 um.

## Bee repaired rows, second reading in the ring (Gecko, 2026-12-22 about 23:00)

P7.8.7 | ok | recheck: raven/results.txt crude fit lines: yard part left -0.2 to -0.9 dB, shown 0.00; row now says G502 and "did not work as tried"
P7.4.20 | weaker | recheck: true-plan condition now said, but "no rule passes" is out of date: claude_wall_rule.py passed G501 and G505 front to back (claude_wall_rule_G501_G505.txt). Holds: add "except front to back walls on G501 and G505, outer wall from the house file"
P7.7.18 | wrong | recheck: crane/limit.md table: R3 is 0.82 to 0.91 wrong, not 0.60 at most. Holds: R1 and R2 are 0.35 to 0.60 wrong, R3 0.82 to 0.91, on G502
P7.8.9 | wrong | recheck: claude_wall_rule.py reads its limit from the scan's own inner echoes and passed G501 and G505 front to back. Holds: Crane's empty-strip rules failed on G502
P7.2.1 | weaker | recheck: items.md still says "at the front", which the first reading did not find in either paper
P7.2.19 | weaker | recheck: items.md still counts roof sleeping as an addition
P7.5.11 | weaker | recheck: text unchanged in substance, one right winner only
P7.5.17 | weaker | recheck: same single right winner
P7.6.12 | weaker | recheck: leads are still quoted over the true plan
P7.6.14 | weaker | recheck: still no same-compound variants run
P7.7.6 | weaker | recheck: a search that found nothing is still marked solved
P7.7.7 | weaker | recheck: no sampler was run; "would pick" is still an inference
P7.7.9 | weaker | recheck: ant/vote_output.txt range: pooled 61 % wrong at 50 m, per villa 40 to 80 %; row says 61 to 80 %
P7.7.13 | weaker | recheck: same range as P7.7.9
P7.8.15 | weaker | recheck: no search was run

## 20 m rows: Crane (39) and Mole (top 14), Gecko 2026-12-22 about 23:35

P4.3.5 | weaker | recheck: 20 m, waits for the aimed scans: reran crane_far_c.py and crane_far_rows.py, numbers match, the 0.37/0.38 rest mostly on depth beyond 6 m
P4.3.10 | ok | recheck: 20 m, reran crane_far_c.py; the -3.69 m fold is geometry (15 m wall, 18.74 m repeat: -3.74)
P4.4.5 | ok | recheck: 20 m, read crane_far_c.py: fixed limit and run length, no jamb fit exists
P4.4.8 | ok | recheck: 20 m, test not run, kill line stated
P4.4.11 | weaker | recheck: 20 m, waits for the aimed scans: reran crane_far_c.py and crane_far_rows.py, numbers match, one place alone not run
P4.4.12 | weaker | recheck: 20 m, waits for the aimed scans: reran crane_far_c.py and crane_far_rows.py, numbers match, half bands 0.06/0.00 and 0.00 also use the full band limit, never tuned per band
P4.4.13 | weaker | recheck: 20 m, waits for the aimed scans: reran crane_far_c.py and crane_far_rows.py, numbers match, rows 0.19 to 0.35, wrong 0.09 to 0.45
P4.4.14 | weaker | recheck: 20 m, waits for the aimed scans: reran crane_far_c.py and crane_far_rows.py, numbers match, summing length not varied
P4.4.16 | ok | recheck: 20 m, test not run, kill line stated
P4.4.19 | weaker | recheck: 20 m, mole_far_rows.py rerun: row 2.3 m still dips 7.4 dB in an open door seen from 27 m, so 'no drop expected' is too strong. Holds: 2.3 m dips about 7 dB, 2.8 m none
P4.5.4 | weaker | recheck: 20 m, waits for the aimed scans: gecko split: on west nearly all drawn lines sit beyond 6 m, so 'near walls' does not hold there
P4.5.5 | ok | recheck: 20 m, listed results/neon: no east far file
P4.5.6 | weaker | recheck: 20 m, not run; bee/far_plots.md allows two sides or more on corner and open plots, so holds only for plots in a row
P4.5.8 | ok | recheck: 20 m, reran crane_far_rows.py: full lines at 2.49/4.98 and 1.82/3.64 show 0.00
P4.5.18 | weaker | recheck: 20 m, waits for the aimed scans: reran crane_far_c.py and crane_far_rows.py, numbers match, 0.37 and 0.38
P4.5.19 | ok | recheck: 20 m, claude_far_card.py removes neighbours; test not run
P4.6.1 | ok | recheck: 20 m, hand sum: 2.3 to 2.8 m minus 22.5 m plus 18.74 m = 1.5 to 1.0 m in front
P4.6.20 | ok | recheck: 20 m, reran crane_far_rows.py: 1.7 m front, 0.0 m west
P4.7.1 | weaker | recheck: 20 m, waits for the aimed scans: reran crane_far_up.py, 4.2 of 7.6 m matches, but the two walls stand 6.0 and 6.3 m deep
P4.7.3 | weaker | recheck: 20 m, waits for the aimed scans: row numbers 0.19 to 0.35 match; comparison not run
P4.7.4 | weaker | recheck: 20 m, a west drone file and a front high file are now in results/neon, so 'only pole and 8 to 10 m files' is out of date; not scored by me
P4.7.14 | ok | recheck: 20 m, hand sum: 6 m antenna against 3.5 m slab at 26 m is 5 degrees; test not run
P4.7.15 | ok | recheck: 20 m, a question for hex; TDRA wording as in FAR.md, not reread
P4.7.16 | ok | recheck: 20 m, a question for hex
P4.7.18 | ok | recheck: 20 m, 20 log(d/22.5) = 1.1, 2.5, 3.6 dB, rerun matches; margins match claude_far_sums.py
P4.7.19 | ok | recheck: 20 m, claude_far_sums.txt: 44 and 19 dB at 5 m; upstairs scan not scored
P4.8.1 | weaker | recheck: 20 m, waits for the aimed scans: reran crane_far_c.py and crane_far_rows.py, numbers match, 16.5 and 11.7 m drawn; west lines are beyond 6 m
P4.8.15 | weaker | recheck: 20 m, waits for the aimed scans: reran crane_far_c.py and crane_far_rows.py, numbers match, 0.37 and 0.38
P4.9.2 | ok | recheck: 20 m, test not run
P4.9.3 | ok | recheck: 20 m, test not run
P4.9.13 | ok | recheck: 20 m, test not run
P4.9.19 | ok | recheck: 20 m, moot: nothing far uses that rule
P4.10.1 | weaker | recheck: 20 m, waits for the aimed scans: reran crane_far_c.py and crane_far_rows.py, numbers match, moved walls 0.00 to 0.05
P4.10.2 | weaker | recheck: 20 m, waits for the aimed scans: reran crane_far_c.py and crane_far_rows.py, numbers match, other villas 0.00 to 0.13
P4.10.4 | weaker | recheck: 20 m, waits for the aimed scans: reran crane_far_c.py and crane_far_rows.py, numbers match, shuffled 0.25 and 0.19
P4.10.5 | ok | recheck: 20 m, test not run, kill line stated
P4.10.7 | ok | recheck: 20 m, reran: 0.00 at both garden depths; this control does not depend on the echoes
P4.10.13 | ok | recheck: 20 m, test not run
P4.10.16 | ok | recheck: 20 m, no second program claimed; test stated
P4.11.1 | ok | recheck: 20 m, reran claude_far_sums.py: 44 and 19 dB at 5 m (spread and noise only, one depth)
P4.11.2 | weaker | recheck: 20 m, waits for the aimed scans: 0.37 and 0.38 match but count both floors, not ground walls
P4.11.3 | weaker | recheck: 20 m, read the west pole map: at 2.49 m median -39 dB against the face, at 4.98 m -55, not -32 to -39; other false lines exist too (upstairs walls, folds in otter/far_ghosts.md)
P4.11.11 | weaker | recheck: 20 m, waits for the aimed scans: reran crane_far_c.py: 0.37/0.38 at 0.12/0.18
P4.11.12 | weaker | recheck: 20 m, waits for the aimed scans: rerun: B shows 0.41 and 0.33 at 0.30 wrong, both floors
P4.11.13 | weaker | recheck: 20 m, waits for the aimed scans: rerun: best 0.41
P5.1.15 | ok | recheck: 20 m, reran mole_far_rows.py: hatch 5.0 and 7.6 dB, none high, open door 29.9 and 21.3
P5.2.11 | weaker | recheck: 20 m, rerun matches (30/21, 5/12 dB; width 11 cm mid walk, 21 cm at walk end). Calculated with no noise and no garden wall, so 'now shows' is unproven
P5.2.12 | ok | recheck: 20 m, rerun: glass 10.8 and 9.2 dB louder, air 30 and 21 weaker
P5.2.15 | ok | recheck: 20 m, rerun: worst 25.5 against 29.9 dB
P5.3.1 | ok | recheck: 20 m, rerun: 21.3, 12.1, -15.9 dB; rows 2.3 and 2.8 give 7.4 and -1.5
P5.3.2 | ok | recheck: 20 m, reran mole_far_calc.py: edge 28 and 30 cm
P5.3.3 | ok | recheck: 20 m, rerun: steel strip -12.7 dB, 11 cm width; the 1 m figure not checked
P5.3.6 | ok | recheck: 20 m, rerun: 7.4 dB at 2.3 m, none at 2.8, Fresnel radius 1.13 m

## 20 m rows: Fox (47), Gecko 2026-12-22 about 23:45

All Fox rows here are calculations; none rests on the unaimed far scans.

P1.1.1 | weaker | recheck: 20 m, reran fox_highsums.py: the V and H numbers are for a smooth bare tile floor at 10 m height only; '6 to 23 dB under' is tile; carpet gives 11 to 31
P1.1.2 | wrong | recheck: 20 m, hand sum: optical depth is t x sqrt(eps - sin^2), so a 20 degree look shortens it 1 to 2 percent, it does not stretch it 6 percent. The 20 to 46 cm holds (fox_echoes.py)
P1.1.6 | ok | recheck: 20 m, reran fox_echoes.py: -12.7 dB at 4 m, minus 10 log(27/4) = -21
P1.1.7 | ok | recheck: 20 m, reran fox_echoes.py and scaled by hand: frame -27, lintel -21
P1.1.8 | ok | recheck: 20 m, reran fox_echoes.py: -25.9 at 4 m, -34 at 27 m
P1.1.15 | ok | recheck: 20 m, reran fox_far_rows.py: 35, 15, -5 dB; assumes the line clears the garden wall
P1.1.16 | ok | recheck: 20 m, geometry: reflection losses of a repeat do not change; only the spread part shrinks from far
P1.1.19 | ok | recheck: 20 m, geometry: both antennas on one line, mirror point falls on that line
P1.1.20 | ok | recheck: 20 m, geometry
P1.2.1 | weaker | recheck: 20 m, 'invisible' is too strong: no mirror echo, but their ends still scatter at -18 to -23 dB (P1.1.6)
P1.2.2 | ok | recheck: 20 m, reran fox_far_rows.py: 15/-5/-25 and 59/39/19; no garden wall in the line, through it take about 25 dB off
P1.2.6 | weaker | recheck: 20 m, reran fox_highsums.py: the V and H numbers are for a smooth bare tile floor at 10 m height only; H minus V is 22 dB there, 14 at 8 m, 8 and 6 on carpet. H also raises the facade corner 31 dB, so against that clutter H is 9 dB worse, not better
P1.2.7 | ok | recheck: 20 m, hand sum: zone 2.25 m, 0.8 m gives -9 dB
P1.2.9 | ok | recheck: 20 m, atan(10/27)=20 and atan(20/27)=37 degrees
P1.2.12 | ok | recheck: 20 m, geometry: a level mirror echo needs antenna height within 0.9 m
P1.2.16 | ok | recheck: 20 m, 22.1 to 37.1 m is under one 18.74 m period apart
P1.3.12 | ok | recheck: 20 m, reran fox_far_rows.py (12 m); materials.md concrete figures agree with '50 and more' above 3.2 GHz
P1.3.16 | wrong | recheck: 20 m, ran the block solver at 20 degrees: 15.3 dB one way, not 13.5 (13.5 was never computed). The solver angle is sideways, not a drone's look down, and only covers upright waves
P1.4.1 | ok | recheck: 20 m, 18.74 and 37.48 m; 37.48 - 37.1 = 0.4 m
P1.4.2 | ok | recheck: 20 m, -49 - 20 log 22.1 = -76
P1.4.4 | ok | recheck: 20 m, reran fox_rows_a.py block part: -12, -30, -34, -47 dB
P1.4.5 | ok | recheck: 20 m, reran fox_far_rows.py: 0.28 and 1.11 m late
P1.4.6 | weaker | recheck: 20 m, garden depth on G502 is 2.49 m west and 1.82 m front, not 2.1; and the level has been read: median -39 dB against the face on the west pole file
P1.4.7 | weaker | recheck: 20 m, removing the neighbours in the simulator does not make them moot; bee/far_plots.md puts a neighbour's house 0 to 5 m behind the shared wall
P1.4.8 | ok | recheck: 20 m, 41 - 18.74 = 22.3, 56 - 18.74 = 37.3
P1.4.9 | ok | recheck: 20 m, reran fox_far_rows.py: parapet 22.2 to 22.7 m, corner 27.2 to 28.9 m
P1.4.12 | weaker | recheck: 20 m, reran fox_highsums.py: the V and H numbers are for a smooth bare tile floor at 10 m height only; H gain is 22 dB only there, 6 to 8 on carpet, and the facade corner gains more
P1.4.15 | ok | recheck: 20 m, reran fox_far_rows.py: -56, -62, -66
P1.4.16 | ok | recheck: 20 m, hand sum: -103 minus -186 = 83 dB
P1.4.17 | ok | recheck: 20 m, -30 minus -165 = 135 dB; a real receiver must say
P1.4.18 | ok | recheck: 20 m, 20 log(2 pi f tau): 1 ps gives -34 to -30 dB, 0.1 ps -54 to -50
P1.4.20 | ok | recheck: 20 m, reran fox_far_rows.py
P1.6.2 | ok | recheck: 20 m, 4 x 15 x sin 20 / 0.094 = 218
P1.6.3 | ok | recheck: 20 m, lambda R/(2H) = 63 and 23 cm
P1.6.7 | weaker | recheck: 20 m, fox_dof.py's formula grows with the angle itself, so 20 of 56 degrees gives about 460 modes, not 530
P1.6.8 | ok | recheck: 20 m, 0.4 of 4 x 1.03 thousand is about 1700; assumes four free sides, which a plot in a row lacks
P1.6.9 | weaker | recheck: 20 m, reran fox_highsums.py: the V and H numbers are for a smooth bare tile floor at 10 m height only; 29 and 12 dB are tile; carpet 40 and 20
P1.6.11 | ok | recheck: 20 m, an upper bound; the angle ratio gives less
P1.6.19 | ok | recheck: 20 m, lambda R/(2 x walk) = 6.3 cm
P1.7.2 | ok | recheck: 20 m, range bound by hand: 4.6 mm at 12 dB, 0.65 mm at 29
P1.7.9 | weaker | recheck: 20 m, reran fox_highsums.py: the V and H numbers are for a smooth bare tile floor at 10 m height only; 12 and -8 dB are tile; on carpet the second wall has 20
P1.8.1 | ok | recheck: 20 m, moot: that east/west case was the 1 m yard
P1.8.6 | weaker | recheck: 20 m, reran fox_highsums.py: the V and H numbers are for a smooth bare tile floor at 10 m height only; 29 against 12 is 17 dB, tile floor only
P1.8.11 | ok | recheck: 20 m, moot: the named 6 to 9 m belonged to the 1 m scan; 20 m has its own copies
P1.8.16 | ok | recheck: 20 m, reran fox_rows_a.py: -30 at 0.5 m, -47 at 1 m
P1.8.17 | ok | recheck: 20 m, receiver noise does not depend on the garden; a garden wall in the line still costs signal
P1.8.18 | ok | recheck: 20 m, moot: a 1 m number

Brewster and H waves (gecko_brew.py in scratchpad, fox_highsums.py rerun): floor Brewster 23 deg for tile and concrete, 37 for carpet; a drone at 8 or 10 m looks down 16 or 20 deg. V is weak, not dead (29 dB over noise on tile). From a 2.5 m pole (5 deg) the effect is small. Outer wall: a solid 20 cm slab costs H 0.3 dB more a pass at 20 deg; H through a hollow block with webs was never computed.

## Correction to my Mole rows (Finch: mole_far_rows.py puts power ratios into 20 log, so its door and hatch dB are doubled; confirmed, things_physics.db is 20 log10)
P5.1.15 | wrong | recheck: 20 m, hatch 2.5 and 4 dB, open door 15 and 11 dB
P5.2.11 | wrong | recheck: 20 m, open half 15 and 11 dB, wood 2.6 and 6
P5.2.12 | wrong | recheck: 20 m, glass 5.4 and 4.6 dB louder, air 15 and 11 weaker
P5.2.15 | wrong | recheck: 20 m, door dip 13 to 15 dB, change under 2.5
P5.3.1 | wrong | recheck: 20 m, open 11 dB, wood 6, steel 8 louder; rows 2.3 and 2.8 show 3.7 and 0.8
P5.3.6 | wrong | recheck: 20 m, row 2.3 loses 3.7 dB, not 7
P4.4.19 | weaker | recheck: 20 m, my 7.4 dB there is also doubled: row 2.3 m dips 3.7 dB

## Second verdict: Fox's 12 corrected rows (9 ok, 3 weaker)
P1.1.1 | ok | recheck: 20 m, reran fox_highsums.py: 6 to 23 tile, 11 to 31 carpet hold; they are upright waves (V), H gives 14 to 36
P1.1.2 | ok | recheck: 20 m, sqrt(eps - sin^2) by hand at 20 deg: 1 to 2 percent shorter for eps 4 to 5
P1.2.1 | ok | recheck: 20 m, levels match P1.1.6
P1.2.6 | weaker | recheck: 20 m, "8 and 6 on carpet at 8 m" mixes heights: inner wall gain on carpet is 8 at 10 m and 6 at 8 m
P1.3.16 | ok | recheck: 20 m, reproduced 12.2 and 15.3 dB with sim/lab/gecko_block20.py (name it as source; fox_rows_a.py does not compute 20 deg)
P1.4.6 | ok | recheck: 20 m, gaps 2.49 and 1.82 in the view file; reran crane_far_score.one on the west pole file: median -39 dB at 2.34 to 2.49 m
P1.4.7 | weaker | recheck: 20 m, bee/far_plots.md: neighbour 0 to 3 m behind the shared side walls; behind the house also a 2.5 to 5 m lane; not "0 to 5 m"
P1.4.12 | ok | recheck: 20 m, reran fox_highsums.py: 29, 12, 40, 20 and the H gains hold (second wall on tile gains 18, not 22)
P1.6.7 | ok | recheck: 20 m, 1288 x 20/56 = 460
P1.6.9 | weaker | recheck: 20 m, the dB over noise still lack "from 10 m, V, 1 microwatt"; at 25 mW they are 44 dB higher
P1.7.9 | ok | recheck: 20 m, reran fox_highsums.py: 12, 20 and +44 dB hold (from 10 m, V)
P1.8.6 | ok | recheck: 20 m, 29 against 12 on tile, reran

## Ant's 11 solved or ruled out rows (second key, 04:16)
P7.9.1 | ok | recheck: 20 m, wrong share over crane far_c_practice and far_west_pole runs from 0.12 to 0.63
P7.10.15 | ok | recheck: 20 m, plan_tests_output.txt ranks G504 20th and G503 128th of 202
P7.10.19 | ok | recheck: 20 m, the five times in plan_tests_output.txt run 0.13 to 0.38 s
P8.1.11 | ok | recheck: 20 m, test_rows_output.txt gives -35.8 and -62.3 dB
P8.2.5 | ok | recheck: 20 m, simulation_realism line 196 has the -92 dB and the 10 to 21 dB seed spread
P8.2.19 | ok | recheck: 20 m, scan_check.py reads the repair marks, short_bounces among them (code read, not run)
P8.3.6 | ok | recheck: 20 m, wolf_people_far.py places point bodies; no mesh body in it
P8.3.15 | ok | recheck: 20 m, far codes use point bodies (wolf -11 dB mean, gecko_far -11 dB); the 27 dB figure itself not traced
P8.4.11 | ok | recheck: 20 m, test_rows_output.txt gives -1.1 to +1.1 dB
P8.4.17 | ok | recheck: 20 m, materials_output.txt single 6 mm glass 1.5 to 3.2 once, echo -2.9 to -5.6 dB; paper not reopened
P8.6.20 | ok | recheck: 20 m, real_villa_plans.csv has 13 plans, smallest depth 15.1 m, none a plain rectangle; the 1.5 density ratio not redone

## Ant's 26 test rows (second key, 04:16)
P7.9.6 | ok | recheck: 20 m, 0.12 to 0.63 as in P7.9.1
P7.9.8 | ok | recheck: 20 m, same range, reading test still missing
P7.9.9 | ok | recheck: 20 m, crane far_west_pole ground floor A gives 0.68, 0.50 and 22.1 m
P7.9.15 | ok | recheck: 20 m, 0.50 wrong matches, no hidden room tried
P8.1.4 | ok | recheck: 20 m, simulation_realism gives -1.3 dB wall end and 6 to 16 dB wood corners
P8.1.17 | ok | recheck: 20 m, reasoning only and the row says so
P8.2.1 | ok | recheck: 20 m, edge table gives 8 dB for the 0.2 m square
P8.3.1 | ok | recheck: 20 m, one-frequency table gives -20.0 against -10.2 and -8.3 against -13.8
P8.3.2 | ok | recheck: 20 m, shut door table gives 10.5 and 11.2 dB from beside
P8.3.3 | ok | recheck: 20 m, 13 dB matches line 338
P8.3.4 | ok | recheck: 20 m, 0.5 to 7.5 dB, and 14.6 to 15.6 dB for a leaf in open air
P8.3.10 | ok | recheck: 20 m, figures as quoted in hard_villa_sources question 9, report not reopened
P8.3.19 | ok | recheck: 20 m, panel section gives 10 to 19 and 7.4 to 19.0 dB
P8.6.1 | ok | recheck: 20 m, all G villas 15 m wide
P8.6.3 | ok | recheck: 20 m, widths and depths match the plan table and houses_output
P8.6.5 | ok | recheck: 20 m, 4 to 13, middle 9, matches the spread paragraph
P8.6.7 | ok | recheck: 20 m, 766 inner walls at 0.1 m in houses_output, 2 to 9 dB in the doc
P8.6.8 | ok | recheck: 20 m, far_rows_output gives 0, 6 and 36 of 40
P8.6.9 | ok | recheck: 20 m, houses_output gives 3.52 to 7.36 m and 2.25 sides
P8.6.10 | ok | recheck: 20 m, windows 7 to 19, glass 18.3 to 46.5 dB
P8.6.11 | ok | recheck: 20 m, counts match houses_output
P8.6.12 | ok | recheck: 20 m, 0 things under 0.3 m, 0 shoes
P8.6.14 | ok | recheck: 20 m, two floors on one outline, as the spread paragraph says
P8.6.18 | ok | recheck: 20 m, clutter table 45.1 and 11.1 m
P8.1.19 | weaker | recheck: 20 m, the louvre -2 and curtain +1 dB are the one-tone runs; with the wide radio fanreal.out gives -10 and -5 dB. Name the radio
P8.6.17 | weaker | recheck: 20 m, drawing 15 % of the metres shows 5.7 % of walls with 0.60 of the drawn part wrong; the row leaves out the wrong share
