# History: from the start (10 December 2026) to the night of 21 December

Written 2026-12-22 from the project's logs and result files. Everything is **simulated** unless a line says measured, calculated or source. No real wall was ever scanned. No hardware was bought.

Short names for files, all in the project folder:
- PLAN = `through-wall-rescue-plan.md`, section 20 is the log of 10 to 14 December
- LEVERS = `docs/research/one-side/levers_2026-12-12.md`
- HARD = `docs/research/one-side/hard20_2026-12-16.md`
- LEFT = `GATES_leftbehind.md`
- V20 = `docs/research/one-side/villas20_2026-12-16.md`
- MISTAKES = `docs/research/audit/MISTAKES.md`

Words: **shown** or **found** = share of true wall length that is drawn. **False** or **ghosts** = share of what is drawn that is not there. **Missed** = share of true wall not drawn. **Seen villa** = the rule was tuned on it. **New villa** = the rule was frozen before.

## 1. Goal and pass mark

The goal changed four times:
1. **10 December.** Trucks with radar around a building, then a drone flies in on the radar map and drops a kit at a trapped person. Pass (PLAN 5.1): walls within 30 cm, under 5 % missed, under 10 % ghosts.
2. **11 December.** One officer on one side of a villa, walking along the street, picture on a tablet. Pass for walls (gate M3): at least 80 % of all wall shown and under 10 % ghosts on at least 20 new villas (`GATES_oneside.md`, `docs/structural-imaging-purchase-review.md`).
3. **16 December**, the user: "i need by the morning a system that has the ability to picture the house from inside like it was captured fully by a 144p camera." (`docs/research/audit/TONIGHT_GOAL.md`). Status in that file: not met.
4. **Night to 22 December.** Walk all four sides. Then "i want an accuracy of 99%" (`docs/agents/2026-12-22/BRIEF99.md`). That run is in the other parts of this handover.

## 2. Where it stood on 21 December

**The best honest result of this period, street side only, 20 new hard villas G61 to G80: 0.212 of the inner wall shown, 0.178 false, 2 of 20 villas at 0.50 shown with under 0.30 false** (rule D, HARD, `results/oneside/held/looks/heldout_G61_G80.txt`). 80 % shown is far away, 99 % further.

**All of it is from the old simulator. Do not quote any wall, door, people or furniture number of this file as a result of the project.** These faults were found later, in this order:

| Fault | Found | What it spoils |
|---|---|---|
| Phase counted twice when the channel is built | 12 December (LEVERS, mistake 1) | everything from `sim/e3_scene.py`: E3 to E10, people, people2, chain |
| Bending at edges was off (library default) | 13 December (LEVERS, round 7) | every walk before that day. Too good |
| Wall echo of a small flat face as strong as an endless mirror | 14 December (MISTAKES 19) | all people and pets made of meshes, small furniture. 20 to 50 dB too loud |
| Everything traced at 3.2 GHz only | 14 December (MISTAKES 23) | wall loss does not change over the band |
| Table for double paths too small, real echoes lost | 16 December (MISTAKES 25) | every scan before that day |
| Ten more rounds of repair: edge sign, rays through walls, seams, list of paths cut, and others | 22 December, 08:13 to 11:40 | **every scan in this file made with Sionna** |

Not touched by the Sionna faults: E1 and E2 (another program, gprMax), all calculations, the drone runs D0 to D3 (they use the true map).

What probably survives as a lesson, because it is geometry or a comparison: a wall echoes only straight back, side walls need a view from the side, one viewpoint is not enough, tuned rules lose on new villas, more power does not cure clutter. Each still needs a check on sound scans.

## 3. Trial and error, in order of time

### 3.1 10 December: trucks and a drone

| Step | Idea | Result | Verdict | File |
|---|---|---|---|---|
| E0 | Do the tools run on the lab PC | yes | done | PLAN 20 |
| E1 | One 20 cm wall in a full field program | shift 26.1 to 26.3 cm (formula 25.8), loss 15.9, 25.5, 34.0, 42.2, 49.7 dB at 1 to 5 GHz, formula within 0.3 dB | PASS, still good | `results/e1/summary.json` |
| E2 | Breathing person behind a wall, full field | 0.2502 Hz found, 0.25 true. Also at minus 10 dB signal to noise per sample | PASS, still good. The body is a box, the breath a clean sine | `results/e2/summary.json` |
| E3 | Two-floor building in Sionna | Sionna adds no delay inside a wall. Added by hand | failed its gate (no stored check) | `results/e3/` |
| E4 | Usual imaging, every pixel a point | 0 of 24 settings pass. Best 14.3 cm, 38 % missed, 22 % ghosts. Outer walls appear, inner walls do not | closed: a flat wall is a mirror, not a point | `results/e4/e4.json` |
| E5 | Move the inner walls until a new simulation fits the data | mean error 25 to 21 cm, a longer run 31 cm, though the score got better | closed: the tracer's own scatter was as big as the signal. The score drops only at the exact place, so there is no slope to follow | `results/e5/e5.json` |
| E6 | Plan a flight on the radar map | the path went through three true inner walls | closed: a missed wall is a crash | `results/e6/path.json` |
| E7 | How many sides | each truck sees only the wall in front of it. Pairs across trucks made it worse. Same-truck pairs, each scaled: four sides 48 % and 32 % missed | held: **a wall needs a view from its own side**. Forgotten until 22 December | `results/e7/e7.json` |
| E8 | Clock error between trucks | each truck alone, 47 % missed, beats a shared perfect clock, 69 % | held for this imager: no shared clock | `results/e8/e8.json` |
| E9 | Shadows of signals that cross the house | 48 % missed but 69 % ghosts. Added to the echoes it got worse than both | closed as built. It did show a person as a ring of shadow | `results/e9/e9.json` |
| E10 | Treat walls as mirrors along x and y | 9.8 times faster. Two trucks moved round all four sides, both must agree: 23 % missed, 0 % ghosts (ground), 7.9 % and 2.4 % (first floor). With a softer threshold 18.8 / 2.0 and 6.1 / 6.4. New inner walls, no rule changed: 22 / 2.1 and 8.9 / 2.6 | the idea that carried the project on | PLAN 20, `results/e10/e10_fused.json` |
| E10 with edges bending the wave | same rules | ghosts 23 to 72 %. First explanation (rough walls) was wrong, a sweep showed it is the edges | broken by reality, first warning | PLAN 20 |
| Six threshold rules on one building | only the first was fixed before scoring | | lesson: count the tries | PLAN 20 |

**Drone (D0 to D3), all on the true map with a perfect known position:** mission 4.4 to 5.2 s on paper (`d0.json`). 33 m/s reached and stops as predicted (`d1.json`). The path from E6 touched a wall by 1.1 cm and 0.3 cm at door speeds of 3 and 5 m/s (`d2.json`). A door drawn 30 cm wrong: at 3 m/s 0 of 300 flights touch with plain tilting. At 5 m/s 61 of 300, with canted rotors 31 of 300, with a gas jet 67 of 300 (`d3.json`). The gas result is unfair, its switch-off was crude.

**People and the whole chain:** people2 found both persons in 100 of 100 noisy scans, but the person was a flat box that echoes like a mirror, and had one clean 5 mm move (`results/people2/people2.json`). Chain with no truth as input: **0 of 1000 flights delivered**, 980 hit the wall the map had missed. With a depth sensor on the drone 1 to 3 of 50 (`results/chain/`). **A weak echo is no proof of free space.**

**Gates at the end of the day: 39 of 51 met, 4 of 16 experiments passed (E1, E2, D0, D1)** (PLAN 20, `docs/STATUS.md`). The drone and the trucks were then left for one officer on one side. I found no measurement that made the choice. It came with the new goal. Status of the drone: in reserve.

### 3.2 11 to 12 December: one side, walking, villas A and B

A furnished villa (A) and one with other inner walls (B). The walk is 3 m from the front, with a 2.5 m garden wall between.

| Idea | Result | Verdict |
|---|---|---|
| One threshold for the whole map | the wall at 5 m depth 0 % found. With a threshold per column 40 % | fixed |
| Remove the garden wall's repeat echo where the imager puts it (1.83 m) | false 26 % to 6 %, found stays 52 % (facing walls, A) | kept |
| Ruler on the garden wall echo against hand sway | 5 cm sway: 33 mm left before, 3.1 mm after. The first version had the sign wrong and doubled the error | kept |
| Add echoes along the wall | 0.25 m: 59 % found, 13 % false. 1 m: 64 %, 44 % | rejected |
| Antennas on a pole, 3.0 m and 4.6 m | first floor opens (wall at 6 m 98 % found), false 66 % and 68 % | kept, needs a cure for ghosts |
| Side walls from corners (6 dB over the wall) | 52 corners, 94 % of the drawn length false | rejected |
| The house's own router as a lamp | router placed 0.3 m off, about 10 false walls | weak, in reserve |
| Best line through each depth row (Viterbi) | false 6 % to 66 % | rejected |
| Simulate the street side and subtract it | perfect model: false on the high pole 63 % to 27 %. With 2 mm error half the gain is gone, with 1 cm most of it | rejected |
| Only hide what the street-side model predicts (ghost mask) | false 63 % to 51 %, works with a 1 cm wrong model | kept |
| Pick the plan out of 2,001 plans | true plan 2nd to 5th. Depths fixed to 0.1 to 0.2 m. Doors not seen | in reserve. Real catalogue not held |
| **Search 100,000 simple plans per floor** | error (missed plus false over true): A 0.94 to 0.117 and 1.53 to 0.071, B 1.02 to 0.217 and 1.76 to 0.071 | looked like the big step. **Only facing walls, both villas share one shell, true wall shapes were in the search family, edges were off.** Never tried on the hard villas as far as I found |
| Larger plan family | follows furniture rows, B first floor 0.071 to 0.190 | rejected |
| Two polarisations to label corners | A 28 % of side walls with 67 % false, B 0 % | failed on B |
| Doors by the brighter wall behind | 12.9 dB brighter behind doors on A | an observation from one villa, no rule |
| Dots at each height (surface spray) | doors of the 5 m wall show as gaps: 0 to 5 % dots inside, 31 to 91 % on the wall (A and B) | kept, became the map maker `sim/lab/surface_spray.py` |

All in LEVERS, rounds 1 to 6. Pictures of each step: `results/figures/progress/` (120 pictures, `INDEX.md`).

### 3.3 13 December: the first big correction

- 20 reviewers read the project: 932 points, 40 fixes in order (`docs/research/audit/PIPELINE.md`). One of them found that **bending at edges was switched off**.
- With it on, at chest height, ghosts went from 0.10 to 0.14 up to 0.59 to 0.77, and the wall at 5 m was shown over 2 to 13 % instead of 26 to 38 % (A).
- **CLEAN** (find each edge as a point and subtract it): tried twice, removed 0.0 dB. The ghosts come from long edges parallel to the walk, not from points. Closed.
- **Hide the predicted depths** of those edges: A better (0.59 to 0.40), but on B a real wall was hidden (0.30 to 0.09 shown). Off by default.
- **A wall keeps its depth at every antenna height, an edge does not.** Keep only what two heights agree on (6 cm). Pole ghosts on B, not tuned: 0.46 to 0.62 down to 0.03 to 0.08, wall shown 0.84 to 0.91 down to 0.77. **Kept. The most useful rule of the period.** It must not be used at knee height, where it deletes sofas and beds.
- **Take off the delay of each inner wall in front** (layer stripping): hits up by 0.04 to 0.05. Kept, but it uses the wall value of the simulator itself.
- **Position error:** 5 mm no loss, 1 cm small, 2 cm hits 0.56 instead of 0.77, 5 cm 0.21. This is why the position of the antenna matters more than the radio.

All in LEVERS, rounds 7 and 8.

### 3.4 14 December: knee height and people

- **Knee rows** (0.3 and 0.7 m): 4 to 6 objects per height at the assumed legal power, 7 wanted. Reached only with 17 to 20 dB more signal. Not met. At 20 dB more: 9, 7, 8 objects on A and 8, 7, 7 on B with ghosts near 0.2 (LEVERS).
- **People as meshes: void**, 20 to 50 dB too loud. Rebuilt as points with a calculated strength (`sim/lab/point_bodies.py`).
- **People, villa A only, tuned on the same scans, 12 scans:** standing person near the front 12 of 12, walking 7 of 12, lying 8 of 12, upstairs 12 of 12, cat never found. 38.2 false blobs per scan (`results/oneside/m4_hybcal_v4.json`).
- **Why so many blobs:** in a world with no house at all there were still 36.1 per scan. Each standing place gives a ring of possible places, and rings cross. So it is the layout of the antennas, not the house. Dropping weak neighbours of strong peaks: 27.5 per scan with nobody lost. Checking height against floor: 37.8, no use. Asking that three standing places hear each blob, together with the first rule: 8.25 per scan, but then the person near the front is found in only 4 of 12 scans and the lying one in 1 of 12. The goal was under 1.
- **Finding the wall's delay by the sharpest picture: failed**, there is no best value at the truth. From two antenna heights over the garden wall it worked: 0.1740 m against 0.1742 m true (`results/oneside/wall_delay_est_A.json`).
- **Cut short:** the run with three antenna heights was stopped by the system at 12 GB of memory. It has no result.
- Gates that night: G0, G1, T2 and T7 met, T1, T3, T4, T5, T6, T8 not met (LEVERS 03:50, `docs/research/audit/NIGHT_2026-12-14.md`, `GATES_tonight.md`).

### 3.5 16 December: 20 new villas, and hard villas

**Easy villas G1 to G20, rule frozen, street side, high pole** (V20, `GATES_villas20.md`; the boxes in the gate file were never ticked, the results stand in V20):

| Measure | Predicted | Result | |
|---|---|---|---|
| Facing wall shown | 0.75 to 0.82 | 0.722 | failed |
| Inner facing wall shown | none | 0.701 | |
| Ghosts under 0.10 | in 15 of 20 villas | mean 0.148, 2 of 20 | failed |
| All walls, side walls too | failure expected | 0.396 against 0.80 | failed |
| Wall values 15 % and 2 cm wrong | drop of 0.10 or more | 0.727, no drop | prediction wrong, gate passed |

- Another random seed alone moves "shown" by 0.03 to 0.05 (A and B).
- **Inside picture** at 256 by 144 pixels: 0.633 of pixels right, an empty house of the same outline 0.366. Furniture 0, people 0. Floor, ceiling and end walls were given (V20, 21:14).

**Side walls from corners, from the pole:** A 0.574 found, 0.747 false. B 0.332 and 0.889. Turning the antennas added only false corners (`docs/research/one-side/corner_pole_2026-12-16.md`). A strength rule (29.5 dB) then gave 0.19 and 0.21 false, but it was made on these two villas and never tested on others (`corner_rule_2026-12-16.md`). Closed for lack of a test.

**A transmitter left standing, officer walks on** (LEFT):
- The true side walls stood only 4.9 dB up, other places 4.4 dB. The first gate failed.
- With 21 standing places A 0.559 found, 0 false. B 0.333, 0.200.
- G1 to G20, frozen: 0.557 found, 0.098 false, pass in 8 of 20 villas, 12 were needed. FAILED, but it is the best side-wall result from the street.
- 4 standing places: 0.246 and 0.322. Doors: failed (a drop at the door, the same drop at 7 other places). Hard villa B: 0 found, the wall is 19 to 47 dB under the noise and under other echoes.
- Verdict: in reserve. Walking the side itself replaced it.

**Hard villas G1 to G20** (`sim/villa_hard.py`: beams, columns, ducts, damp walls, shut doors, coated glass, neighbours, weak antenna back). Same frozen rule (HARD):

| Antenna heights | Inner wall shown | False |
|---|---|---|
| 1.1 and 1.5 m | 0.084 | 0.855 |
| 2.6 and 2.85 m | 0.279 | 0.803 |
| 3.0 and 3.4 m | 0.080 | 0.858 |
| all ground rows | 0.391 | 0.837 |
| first floor, 4.6 and 5.0 m | 0.366 | 0.643 |

- **The rule fell apart.** By the stop rule written before, no antenna height was recommended.
- Take out one feature (G1 to G4): without the street behind the officer false falls from 0.84 to 0.67. Without beams and ducts the 3.0 m rows show 0.51 instead of 0.06.
- Garden wall under 2.53 m: 0.53 shown. Higher: 0.03. (10 villas each.)
- Walking twice at two distances with a cheap antenna (10 dB front to back): 0.98 shown, 0.75 false, then 0.52 and 0.69. Dropped. The antenna needs a shield at its back.
- **The first "hang" and "boom" results are void**: the scans were made from the street (MISTAKES 29). The user had already been told that the boom saved villa G4.

### 3.6 17 December: boom, two viewpoints, rules A to D (all HARD)

| Test, frozen before | Villas | Shown | False | At the mark (0.50 shown, under 0.30 false) |
|---|---|---|---|---|
| Pole in the street, filtered | G21 to G40, new | 0.248 | 0.739 | 1 of 20 |
| Boom over the garden wall, filtered | same | 0.275 | 0.584 | 2 |
| Both added with a jump test ("settle") | same | 0.424 | 0.620 | 1 |
| Both must agree on every dot | same | 0.132 | 0.371 | 0 |
| Rule A: lines of 2 m, a tenth confirmed by a second place | G41 to G60, new | 0.400 | 0.360 | 3 |
| Rule B: lines of 0.5 m | same | 0.473 | 0.381 | 4 |
| Rule C: confirmed by an antenna shielded by the garden wall | same | 0.395 | 0.239 | 3 |
| Rule D: C plus more known street echoes, and merge near lines | seen villas, 36 | 0.299 | 0.087 | 7 |
| **Rule D** | **G61 to G80, new** | **0.212** | **0.178** | **2 of 20** |
| Rule D, hidden depths at random places (control) | same | 0.194 | 0.430 | 1 |

What was learned:
- Two viewpoints bring the gain, not the clever part of the rule (0.005).
- A street front in the back is mirrored by the house front, and shows at the same depth from every place. Comparing places cannot remove it. Its depth can be calculated from the distance of the street fronts, and hiding that depth works.
- Each new set of villas lost part of the gain: false 0.087 on seen, 0.178 on new.
- Damp and lossy walls explain low scores (rank link minus 0.51, 36 villas).
- **More power does not help:** 10 and 100 times more gives 0.371 / 0.181 and 0.392 / 0.227 against 0.357 / 0.119 (seen villas). Other echoes set the limit.
- Tape errors up to 20 cm cost little (0.342 / 0.150).
- A lower antenna (1.5 and 1.8 m) took false from 0.126 to 0.394. Dropped, cause unknown.
- **A standing person, hard villa G41, 126 places:** 0.627 seen in 6 s, 0.738 in 20 s. Behind one inner wall 0.114 and 0.257. Perfectly steady radar, the body is one point, nothing else moves (`docs/research/one-side/people_hard_2026-12-17.md`).

### 3.7 18 to 21 December
I found no experiment and no log from these days. The last entries before are from the night of 17 December.

### 3.8 The night of 21 to 22 December, at its start
- **144p picture from the street is out of reach**, by calculation: room for one or two walls, not for three, and no maker shows such a picture (`docs/research/overnight_2026-12-22/hardware_physics.md`). It proposed walking the sides. That became the new way.
- **From seismic work** (`seismic_medical.md`): bounces between inner walls explain at most about 5 % of false dots, so the Marchenko method was not built. Short-lag coherence was worse than plain strength on 6 of 6 villas. Adding standing places in phase was better on 3 of 4, not tested further.
- **Filling the gap between outermost marks** (`imaging_priors.md`): 0.212 to 0.298 shown, 0.178 to 0.186 false. A trial on seen data only.
- **All four sides:** the street alone 0.588, four sides 0.763 shown and 0.063 false, with the foot rows 0.859 and 0.035 (6 seen villas, `docs/research/one-side/four_sides_2026-12-22.md`). On the first ten new villas version 2 gave 0.561 and 0.040, against 0.70 to 0.88 predicted, FAILED (`results/oneside/around/PREDICTIONS_G101_G120.md`, 05:08). Later versions and their fate are in the wall and simulator parts of this handover.

### 3.9 Hardware and law (source or calculated, nothing measured, nothing bought)
- Clew assumes 1 microwatt per tone. That is from version 4.0 of the UAE rules, made for a radar within 1 m of the wall. Version 5 replaced it and **was never found**. We scan from 3 m. There is no written permission (`docs/research/one-side/power_budget_2026-12-14.md`).
- One bench radio, LibreVNA, USD 650 to 700 (source, price of 12 December, in `hardware_physics.md`). Path and other parts: `docs/research/one-side/hardware_path_2026-12-16.md`, `docs/research/audit/HARDWARE_SPEC.md`.
- Advice of the purchase review: hold the full system. First borrow an instrument and find one movable wall at a surveyed place (`docs/structural-imaging-purchase-review.md`). This was never done.
- That review also gave 0 % of inner walls on A and B. Its antennas were at 1.1 to 2.2 m, under the garden wall, with an older method (V20).

## 4. Traps of this period

1. **The simulator was too kind each time we looked.** Edges off, lost echoes, bodies too loud. Before a big run, test one antenna pair by hand and run the same scan with another seed.
2. **Two villas are not a test.** A and B promised 0.80 and more, 20 new ones gave 0.72, 20 hard ones 0.28.
3. **Thresholds chosen after looking.** Mistake 8 in LEVERS, six rules on one building in PLAN 20. Write the rule and the prediction first.
4. **Dots everywhere look like a good score.** 0.98 shown came with 0.75 false. Always give both, and the score with the walls moved (luck).
5. **Read from the scan where the antennas stood** (MISTAKES 29). One old file ignored the setting.
6. **All heights in one file** made upstairs windows count for the ground floor. Ghosts 0.21 (MISTAKES 26). Split with `sim/lab/split_rows.py`.
7. **A gate whose check is softer than its words** passed at 6 of 12 where 10 were asked (MISTAKES 21).
8. **A story before a measurement.** "Sionna skips paths" (the spot stood on a door), "rough walls" (it was edges), "missed pairs make the 242 blobs" (they did not). LEVERS mistake 3, PLAN 20, MISTAKES 17.
9. **Night summary with 14 overstatements** found by a second reader (MISTAKES 24).
10. **Retracing makes false motion.** 1 mm move, up to 19 % change. Trace two looks in one batch (LEVERS).
11. **Do not import `sim/lab/surface_spray.py`**, it runs and writes files (MISTAKES 32).
12. **Machines:** one scan at a time on the 8 GB card (MISTAKES 31). The laptop sleeps on battery after 15 minutes (MISTAKES 34). A wait loop that searches for its own name never ends (LEVERS, round 5).

## 5. Unfinished from this period

- People with three antenna heights (stopped for memory, 14 December).
- People test on the hard villas G41 and on. A file `results/oneside/held/people/G60.jsonl` exists. I did not check how many villas are complete.
- Strength rule for corners on G1 to G20: planned, never run.
- Boom results of G2 of 16 December were lost when the lab PC went offline.
- Wall values over frequency (tracing at several frequencies).
- The bench test with one movable wall.
- Steps waiting for the user (install on PC 2, papers, disk space): `OPEN.md`.
- Nothing is running from this period, as far as the logs show. The two lab PCs were not contacted for this report.

To repeat the last frozen street test, on scans that pass `sim/lab/scan_check.py` (the old ones do not): `sim/lab/many_looks.py`, looks pole 2.6, boom 2.0 and boom 2.55, `BANDS=3 SEED=shield THIN=deep`, key `1.5,s0.2`, file checksum starts `9a53b53ed37b179f` (HARD, 17 December 19:29). **The file of today has another checksum, `08ac9ef3567e2cb0`**, because it was changed later. I found no copy of the frozen text in this folder, and the file was never committed. So rule D of 17 December cannot be repeated exactly until the change is found. Check first that the present file gives the old scores on the old maps.

## 6. Not tried yet, best first

1. **One real wall.** A bench radio, one movable wall, distance by tape. Every number here rests on a simulator that had to be repaired many times (section 2). Cheapest honest test there is.
2. **Repeat the comparison of street only, sides, and pole against boom on sound scans.** Five villas are enough to see if the order holds.
3. **The plan search (3.2) on sound scans of hard villas, four sides.** It had the largest gain of the first week and was dropped from view, not disproved. Risk: a plan family that fits our generator proves nothing about real houses.
4. **Left-standing transmitter together with side walks.** Its paths cross the house differently. Guess: helps where walls are damp.
5. **Shield or second antenna behind the first** to stop the street in the back. Calculated or bench.
6. **A shadow map with known outer walls** (E9). Guess: weak for walls, perhaps good for people.
7. **The drone looks for itself inside**, the radar gives only the goal. The chain test says the radar map alone is not safe to fly on.

## 7. Files

| What | Where |
|---|---|
| Plan and log to 14 December | PLAN section 20, `GATES.md`, `docs/STATUS.md`, `docs/realism-register.md` |
| Levers, rounds 1 to 11 | LEVERS |
| Mistakes 1 to 16 | LEVERS section 1 |
| Mistakes 17 to 35 | MISTAKES. LEVERS uses some of the numbers 17 to 22 for other mistakes |
| Gates | `GATES_oneside.md`, `GATES_tonight.md`, `GATES_villas20.md`, `GATES_leftbehind.md` |
| Recipe of that time | `RECIPE.md` |
| Audit of 13 December | `docs/research/audit/` |
| Tests of 16 and 17 December | V20, HARD, LEFT, `docs/research/one-side/{corner_pole,corner_rule,left_behind,effect_sizes,hardware_path,codex_handoff_review}_2026-12-16.md`, `people_hard_2026-12-17.md` |
| Research per problem (clutter, weak signal, doors, furniture, people, damp) | `docs/research/problems/` |
| Results | `results/e1` to `e10`, `results/drone`, `results/people2`, `results/chain`, `results/oneside/`, `results/structural/2026-12-16/` |
| Code | `sim/e1_wall.py` to `sim/e10_specular.py`, `sim/chain.py`, `drone/`, `sim/{villa,villa_gen,villa_hard,walk,oneside}.py`, `sim/lab/{surface_spray,pauli,many_looks,two_mounts,outside_filter,ghost_who,duplex_map,few_spots,point_bodies,people_fast,people_points}.py` |
| Pictures and captions | `results/figures/progress/INDEX.md`, `results/figures/captions_*.md` |
| Only on the lab PC, not checked now | raw data of E3 to E10 (`~/clew/e3`, `e4D`, `e4DF`), about 1.5 GB (PLAN 20) |
