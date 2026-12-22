# People: find them, and do not call a cat or a shoe a person

Written 2026-12-22, about 16:20, from the log `docs/agents/2026-12-22/people.md` and the result files. Everything here is SIMULATED unless a line says calculated or source. No radar has been built or measured for this part.

Short names used below:
- P = `results/oneside/around/people`
- C = `P/colab_copy` (what was on the Colab machine and in temporary folders, copied home at 16:14 to 16:20)
- "floor" = one drawn placement of 3 people (often plus a cat) on one floor of a villa. "House" = two floors.
- "Echo" = energy of a body's moving echo over the noise, summed over all standing places.

## 1. Goal and pass mark

The user's words, as passed on by the lead: "make sure there is people there, and differenciate that it is a human not a shoe or a cat". The lead added that seeing the breathing itself is not needed.

Pass mark set by the lead:
- 99 % of people found.
- At most 1 false person in 100 houses.
- A cat or a shoe called a person in at most 1 of 100 houses.

A person counts as found when a mark that is called "person" lies within 1 m of them. One mark per person: a second mark on the same person counts as false.

## 2. Where it stands

**The goal is far away. Best number that is honest today: 27 % of people found.**

Main version: measured body movement, body echo -11 dBsm with 3 dB spread, 32 places around the house, 120 s at each (64 minutes), radar perfectly still, villas G501 and G502, both floors. These two villas were also the working villas, so this is not a left-out number.

| | 96 floors (as reported at 15:14) | 108 floors (12 more on G502 ground) |
|---|---|---|
| all people | 77 of 288 = 27 % | 88 of 324 = 27 % |
| standing | 63 of 97 = 65 % | 73 of 109 = 67 % |
| sitting | 11 of 97 = 11 % | 12 of 107 = 11 % |
| lying | 3 of 94 = 3 % | 3 of 108 = 3 % |
| false people per house of two floors | 19 marks in 48 houses = 0.40 | 21 marks in 54 houses = 0.39 |
| floors with a mark at the cat | 7 | 7 |
| floors where the cat was called a person | 1 | 1 |

Files: `P/v4/s3/echo/own_*.jsonl`, counts in `C/scores/postures_and_marks.txt`, `pair_G501.txt`, `pair_n_G502.txt`, `cat.txt`.

Distance to the goal: found 27 against 99. False people about 40 in 100 houses against 1. Cat 1 in 96 floors, which is about 2 in 100 houses, with a wide range (0.2 to 6 % of floors).

Labels that belong to these numbers:
- Before the repair of free wood edges (such edges were 4 to 11 dB too strong). Corners of edges are missing in the tracer. About 1 image peak in 8 depends on such an edge (21 of 164, one scan counted).
- Sitting and lying bodies used paths traced to 1.2 m and 0.2 m. Paths to 0.8 m (sitting) and 0.55 m (lying) are missing in these path files.
- -11 dBsm rests mostly on one measured person. That is thin.
- A shoe with a moving radar was never tested in this version.
- The limit was set on 300 empty houses that contain receiver noise only.

**Do not quote any more:**

| Number | Why |
|---|---|
| 0.79 found in houses of three, 0.82 lone (version 3, G101 to G109) | Old edge formula, edges about 24 dB too strong, point bodies, assumed movement of 2.5 mm rms, lost paths behind walls |
| Ceiling 92.2 % | Same path files |
| Coverage 0.8 to 1.00 on G41, 0.90 to 0.98 on G501 from the morning | Same, and too few rays |
| 48 % found (69 of 144) | Real result of its run, but with -8 dBsm bodies and an assumed movement. Quote only as "with a stronger body and the old movement" |
| Cat 0 of 48 alone | Only 48 floors, breathing cat, old movement. Says nothing about a cat that walks |

**The one finding that holds across all runs:** signal decides, not the decision rule. From `C/scores/missing_db.txt` (108 floors):

| Summed echo | Found |
|---|---|
| 0 to 20 | 0 of 199 |
| 20 to 40 | 1 of 17 |
| 40 to 80 | 7 of 23 |
| 80 to 160 | 8 of 13 |
| 160 or more | 72 of 72 |

A better rule on the same signal can win only the people in the middle rows. Most sitting and lying people are in the first row.

## 3. Trial and error, in order of time

All on 2026-12-22 unless a date is given.

### 3.1 Ten places, one detector that trusts the strongest place (04:46)
- Idea: stand at 10 places on four sides, look for a slowly moving point.
- Prediction: 0.80 to 0.95 seen, 0.65 to 0.90 within 1 m (`P/PREDICTIONS.md`).
- Before this, street side only, 5 stops, G41: seen 0.63, right place 0.55.
- Problem: a wall bounce seen from the strongest place wins over the real spot.
- Verdict: closed, replaced. Files: `sim/lab/people_around.py`, `people_house.py`, `P/G*.score`, `P/G*.house`.

### 3.2 Fusing all places, separating bodies by their own timing, weighted patterns (05:00 to 06:10)
- Idea: every bounce of one body moves in the same rhythm as the body, so make a picture per slow pattern.
- Practice on G42 and G43, one lone person, 60 s: G42 5 of 12 to 7 of 12, G43 9 of 12 to 10 of 12 with weights.
- Verdict: the idea held and went into version 3. Files: `people_fuse.py`, `people_sep.py`, `people_wsep.py`, `P/G*.fuse*`, `P/G*.sep60`, `P/G*.w10`.

### 3.3 Version 3: likelihood per place, on the GPU (06:05 to 06:37)
Each step on practice villas G41 to G43:
1. Likelihood per stop: lone people seen 61 of 75 instead of 57, but false people 12 instead of 7. More seen, more ghosts.
2. Pooling over 3 cells: false people in threes 7 instead of 19, seen 110 instead of 114 of 144.
3. Moving the mark to the earliest echo with the same movement: fired 4 times, changed nothing. Failed.
4. Refitting the movement over all spots that move the same way: false people for lone persons 5 instead of 11. Held.
5. Capping how much one stop can say: false 3. Held.
6. 120 s instead of 60 s brought nothing at first (61 of 75). Cause: taking the HIGHEST of 9 cells in 10 stops lifted the empty-house level from about 13 to 25. Fix: AVERAGE the likelihood over cells and breathing rates. Empty level fell to 9.4, seen 65 of 75.
7. Height from the first echo at each antenna row (2.0 m and 0.6 m): people read 1.19 m in the middle, cats 0.16 m (true 1.2 and 0.2). The older high-against-low number called fewer people a person. Held.
8. Two grades: marks heard from two stops or more were 147 real and 4 false; from one stop 126 real and 61 false.
- Files: `people_v3.py`, `people_v3_decide.py`, `people_v3_kind.py`, `P/v3/b1, b6, b7, b8`.

### 3.4 Frozen test of version 3, G101 to G109, each scored once (06:48 to 07:10)
- Predictions P1 to P8: `P/v3/PREDICTIONS.md`.
- Result, 120 s at 10 places: houses of three 424 of 540 = 0.79, false people 57 in 180 houses = 0.32 per house, cat called person 15 of 180 = 0.08. Lone person 291 of 356 = 0.82.
- Sure marks only: 297 of 540 = 0.55, false 0.08 per house, cat 0.03.
- Old detector at 120 s: 319 of 540 = 0.59. It had a different cat (awake), so the cat numbers do not compare.
- P4 missed: 0.32 false was lower than the range given (0.35 to 0.80).
- By the stricter rule (one mark per person) the false count was 64 instead of 57.
- Verdict: closed. The numbers fell with the edge fault (section 4). The rule itself is still the decision half of version 4.
- Files: `P/v3/test1, test2`, `P/v3/G101.people` to `G109.people`.

### 3.5 Cat strength without retuning (06:55)
- Lone cat called a person: 17 of 316 at -20 dBsm, 20 of 316 at -15, 22 of 316 at -10.
- Height decides, so strength changes little. A strong cat also makes false marks elsewhere: 15 in 316 against 2.
- Verdict: held for a breathing cat on the floor. A cat on a table, sofa or stairs was never tested. Files: `P/v3/extra` (c10 and c20 cat alone, h10 and h20 with three people), `P/v3/test2`.

### 3.6 Radar that moves: handheld, mast, hovering drone (06:55 to 08:10)
- Version 3 on G41 and G42, 5 houses each, movement in mm rms:

| Movement | Nothing done: false people per house | Outer wall as reference, sure marks: found, false per house |
|---|---|---|
| 0 | 0.4 | 16 of 30, 0.1 |
| 0.02 | 3.6 | not run |
| 0.1 | 9.2 | 16 of 30, 0.1 |
| 0.5 | 10.4 | 15 of 30, 0.0 |
| 1 | 11.2 | 17 of 30, 0.9 |
| 2 | 9.9 | 14 of 30, 2.2 |
| 5 | 8.5 | 4 of 30, 6.0 |

- Second try, better correction on a made-up house: up to about 1 mm the movement can be taken out from the echoes alone, at the cost of about a third of the person's power. From 2 mm on it cannot (3.4 dB left at 2 mm, 9.6 dB at 5 mm).
- Sources: a quadcopter holds its place to about 5 to 50 mm, more without help (read mostly as search summaries; arXiv 2011.13982 read in full).
- Verdict: a drone that HOVERS is closed for this method. A drone that lands or a unit that stands is open. The still-house files used the old edges, the made-up house used none.
- The shoe was in these runs and did not make the false marks (at most 3 of up to 112 were near it). In all other version 3 houses the shoe lay still under a still radar, so it could not give a signal. This is the only test in which the shoe could have been mistaken.
- Files: `people_v3_shake.py`, `people_v3_paths.py`, `P/v3/extra` and `P/v3/test2` (names that start with j and the movement in mm).

### 3.7 More places, and sender and receiver at two places (08:04)
- On G41, 34 spots: people heard from two places or more: 0.74 with 10 places, 0.82 with 16, 0.97 with 24, 1.00 with 28. More places beat longer listening. Old edges, so the levels no longer hold.
- Sender at one place and receiver at another: stronger than the better of the two alone in only 1.4 % of spot and pair combinations.
- Verdict: more places held and led to 32. Sender and receiver at two places: tested and dropped. Files: `people_v4_cover.py`, `people_pairs.py`, `P/v4/cover_G41_0.npz`, `P/v4/a`.

### 3.8 Version 4 bodies (from 07:37)
- Idea: a body is trunk (60 % of the echo, breathes), legs (30 %) and head (10 %), each moves, and people shade each other. Paths are traced once per villa and kept, so bodies can be placed later without a new trace.
- Checks that held: placements can share one trace (nobody within 0.5 m of the line: 0.0 dB in the middle; a person on the line: -8.6 dB). Echo from person to person is about -15 dB and left out.
- Tracing 2 of 8 antennas per row and working out the rest: echo of a body -0.3 to -0.5 dB in the middle, 5 to 95 % about -4.7 to +1.4 dB. It makes a body a little easier to place. The final rule was to be checked once with all 8 traced. NOT done.
- Files: `people_v4.py`, `people_v4_paths.py`, `people_v4_bodies.py`, `people_v4_shift.py`, `people_v4_focus.py`.

### 3.9 The morning lost to simulator faults (08:08 to 12:52)
- Predictions P9 to P15 in `P/v4/PREDICTIONS.md`. The faults are in section 4.
- Settings that came out: 8 million rays, share 0.8, depth 8, 1 sender and at most 16 receivers a call.
- Behind 3 or more inner walls the level is still 2 to 4 dB too low against the best known answer, and that answer can itself miss paths.
- Files: `people_v4_rays.py`, `P/v4/rays`, `C/p4r_small.tgz`.

### 3.10 Coverage with all repairs (12:52)
- G501 and G502, both floors, 32 spots, -7 dBsm, 2.5 mm rms movement, 120 s.
- Prediction P14: heard from two places 0.85, 0.92, 0.95, 0.97 at 10, 16, 24, 32 places. Result: 0.19, 0.31, 0.63, 0.72. Wrong.
- Summed echo 60 or more: 0.56, 0.78, 0.81, 0.84 (predicted 0.93, 0.96, 0.97, 0.98). Wrong.
- With 32 places, 240 s: 0.88 from two places; 480 s: 0.97.
- Verdict: 16 places are not enough. 32 are not enough at 120 s.
- Files: `P/v4/s3/cover_*.npz`, `C/scores/coverage.txt`.

### 3.11 Adding up all places before deciding (13:52)
- Idea: decide on the total evidence of all places.
- Prediction P16: 0.75 found at 120 s. Result with -8 dBsm and the old movement: 69 of 144 = 0.48. Wrong.
- 300 empty houses: highest total 4.8, limit 6.0. That shows at most 1 false in 100 empty houses (95 % sure), for receiver noise only.
- 8 false marks on 48 floors = 0.33 per house. They come from real people, which empty houses cannot show. Raising the limit to 60 leaves 2 false marks but only 51 of 144 found.
- Cat called a person 1 of 48 floors beside people, 0 of 48 alone.
- Verdict: adding up is kept. The limit cannot fix the false people. Files: `people_v4_sum.py`, `people_v4_sumscore.py`, `P/v4/s3/sum`, `C/scores/sum_120_32_minus8.txt`.

### 3.12 Body strength -8 or -11 dBsm (12:58)
- Source: one standing person measured at seven tones (Piuzzi, in Cavagnaro and others, ACES Journal 2015): average about -10.9 dBsm, 3 of 7 tones at -15 or lower. Other sources in the same table give -3 to -6 dBsm.
- So -11 with 3 dB spread became the main row and -8 the second row.
- Coverage by strength, 32 places, 120 s, summed echo 60 or more: -7 dBsm 0.84, -9 0.75, -11 0.72, -13 0.69, -15 0.53.
- Open: the -8 run with 240 s and the -11 runs with 240 s never came. Prediction P17 (0.62 at -11) was made for the old movement and never tested.

### 3.13 A 2 by 2 patch panel instead of one patch (13:52)
- Extra gain by tone: +2.1, +4.2, +5.7, +6.1, +6.0 dB at 1.6, 2.4, 3.2, 4.0, 4.8 GHz (calculated).
- Coverage, 32 places, 120 s, sum rule / two places: single 0.84 / 0.72, panel at the receiver only 0.94 / 0.81, panel at both ends 0.97 / 0.88. With the old movement and -7 dBsm.
- Verdict: in reserve. It is the best tested gain. The detector was never run with it. With a legal limit on radiated power, a panel at the sender does not add power in the beam; the receiver-only row is then the fair one.
- Files: `people_panel.py`, `P/v4/s3/panel_rx`, `panel_both`, `panel_one`.

### 3.14 Measured movement of real bodies (13:59 to 15:14)
- Why: the old movement was our assumption.
- Standing: 48 recordings (Santos and Duarte 2016, PhysioNet hbedb): front-back rms 2.5, 3.8, 8 mm (low, middle, high), sideways 1, 2.3, 5 mm. Above 0.05 Hz only 2.3 and 1.4 mm remain.
- Sitting: 0.7 and 0.6 mm rms, from seat pressure (PMC4641430). Weak source.
- Breathing, lying: belly 9.0 +- 2.5 mm, chest 3.1 +- 1.1 mm end to end (Kaneko 2013).
- Prediction P18: standing 0.55, sitting 0.30, lying 0.25, all 0.37, false 0.3 per house. Result: 0.65, 0.11, 0.03, 0.27, 0.40. Wrong for sitting and lying.
- Verdict: this is the main version. It is frozen whatever it does to the score.
- Files: `people_v4_run.py` (class SimM), `people_v4_echo.py`, `C/laptop_scripts/sway.npy`, `sway_code/`.

### 3.15 Where the false people come from: the mark at (12.8, 8.6) (15:14)
- On G501 ground floor the same false mark came up in 5 of 24 draws (1, 12, 13, 16, 23).
- In all five a standing person was at (12.94, 2.7). Front place 3 sees the false mark most strongly, with about 1 % of the strength that place 6 sees at the real person.
- So it is an echo of a real, strong person by another way, seen from another side of the house. It is not noise.
- With a cat at the same spot (draw 19) no false mark came.
- Files: `C/scores/postures_and_marks.txt`, `cat.txt`, script `C/laptop_scripts/look.py`.

### 3.16 Pair test: does a weaker mark move in step with a stronger one? (from 14:01)
- Idea: an echo of a person moves exactly like that person. Compare the movement of each weaker mark with each stronger one, at the place where the weaker mark is strongest.
- Prediction P19: match 0.8 or more in 6 of 10 false marks. Rules fixed before: choose the limit on G501, count once on G502, keep only if at least half of the false marks go and at most 1 in 100 found people is lost.
- G501, people with different rates, 11 false marks: limit 0.5 leaves 4, limits 0.6 to 0.8 leave 5, limit 0.9 leaves 11. People found stay 30 of 30. That is 0.21 false per house instead of 0.46 at limits 0.6 to 0.8.
- An error of ours: we first said it may miss half of the false marks. Counted mark by mark that was wrong.
- G502: 10 false marks on 60 floors, so the number that the rule asked for is reached. **The match on G502 has NOT been looked at.** The run in which all people breathe at the SAME rate has 7 of 12 draws on G501 ground (started by itself at 16:15 while we were stopping jobs, stopped at 16:17, file `C/partial/part_line_unfinished.jsonl`, not scored). The limit was to be chosen from both runs.
- Verdict: open, the best lead against false people. It cannot bring the number to 1 in 100 alone: 5 of 11 marks stay.
- Files: `people_v4_echo.py`, `people_v4_echoscore.py`, `C/scores/pair_G501.txt`, `pair_n_G502.txt`.

### 3.17 How many dB are missing (15:19)
- Calculated from the saved echoes and the table in section 2, not a detector run. Expected share found (108 floors, `C/scores/missing_db.txt`):

| | +0 dB | +5 | +10 | +15 | +20 | +25 | +30 |
|---|---|---|---|---|---|---|---|
| standing | 0.70 | 0.86 | 0.96 | 1.00 | 1.00 | 1.00 | 1.00 |
| sitting | 0.08 | 0.20 | 0.40 | 0.66 | 0.86 | 0.96 | 0.98 |
| lying | 0.03 | 0.06 | 0.18 | 0.43 | 0.68 | 0.84 | 0.94 |

- For one in two: about 12 dB for sitting, about 17 dB for lying. The lead had predicted 8 and 14.
- For 99 %, more than 30 dB for sitting and lying. No tested lever gives that.
- The detector runs that should confirm this never started (section 5).

### 3.18 Units that stay for an hour, and large movements as evidence (15:20)
- Idea: people shift on a chair and turn in bed. Leave 8 units standing and wait.
- Calculated from saved echoes (`people_v4_stay.py`, `C/scores/stay.txt`). The size of a movement is ASSUMED (10 dB over 2 minutes of breathing in this table):

| | 32 places x 2 min | 8 units, 20 min | 8 units, 60 min |
|---|---|---|---|
| sitting, 9.6 movements an hour | 0.19 | 0.20 to 0.25 | 0.27 to 0.42 |
| sitting, 62.4 an hour | 0.47 | 0.43 to 0.50 | 0.52 to 0.67 |
| sitting, breathing only | 0.08 | 0.10 to 0.12 | 0.14 to 0.24 |
| sitting, keeps still on purpose (half the movement, assumed) | 0.04 | 0.05 to 0.06 | 0.06 to 0.10 |
| lying asleep, 6.8 an hour | 0.07 | 0.11 to 0.14 | 0.15 to 0.24 |
| lying, breathing only | 0.04 | 0.06 to 0.08 | 0.08 to 0.14 |

- Prediction P23 (0.30 and 0.55 for sitting) and the lead's (0.35 and 0.70) were both too high.
- Sources for the rates, read on the page: 9.6 an hour, SD 8.3, 23 healthy people typing, crossing legs not allowed (PMC5447416). 18 to 167 an hour, mean 62.4, 10 people at a computer (scitepress 47231). Asleep 6.8 an hour (PMC10424171) and 11 an hour (PMC11381566). Turning over 1.6 an hour (PMC5677378).
- No source found for: lying awake, cats, size of a shift in cm. Office workers who type are not hostages.
- Never counted: false marks of this second kind of evidence, and a cat that moves as often as a person.
- Verdict: open. A gain, far from 99 %.

### 3.19 Slow movement cut away (never ran)
- A real radar drifts below 0.05 Hz. Prediction P20: standing falls from 0.55 to 0.45, all from 0.37 to 0.33. Switch `LOWCUT=0.05` is built. The run never started. Until it is done, the standing number may be too good for a real radar.

### 3.20 The house's own Wi-Fi router as the sender (idea of 16:05, NOT TESTED)
- Idea: the signal crosses the outer wall once instead of twice if the sender is already inside. We only listen from outside.
- The lead's rough gain over our radar at equal power and band, dry hollow block: 15 to 22 dB with no inner wall between, 7 to 14 dB with one (calculated by hand by the lead). This compares with the 12 and 17 dB that are missing for one in two.
- Two predictions exist, no result: lead sitting 0.45, lying 0.25, place known to about 3 m. Mine (P24): standing 0.85, sitting 0.40, lying 0.25 with 100 packets a second, sitting 0.20 with beacons only.
- The calculation script `sim/lab/people_v4_router.py` is written but has NEVER RUN. Treat it as an unchecked draft. It needs `P/v4/s3/oneway/*.npz`, which was never made (stopped 3 seconds after its start).
- What we read (texts in `C/paper_texts`):
  - Power allowed in the UAE (TDRA rules for UWB and short range devices, V4.0): 100 mW at 2400 to 2483.5 MHz; 100 mW, or 200 mW with power control, at 5150 to 5350 MHz; 250 mW indoors at 5925 to 6425 MHz (`tdra.txt`).
  - "Et Tu Alexa" (arXiv 1810.10109): senders inside, one phone outside within 2 m of the wall, 11 buildings, MEASURED. Finds people who MOVE: 86.8 % with one sender in a room, 99.988 % with four. It does not find still people. The authors write that cats and dogs can be hard to tell from people. An idle router sent 28.6 packets a second, a busy one 257.
  - Chen 2016 and Chetty and Chen 2020 (UCL): router inside, antennas outside a 33 cm brick and block cavity wall, breathing of one person seen at 61 and 101 cm from the wall, MEASURED, no share of found people given.
  - Li 2020 (UCL): router in the room, receiver behind a 16 cm wall, breathing at 1, 2 and 4 m with full traffic; with beacons only it fails beyond 2 m, MEASURED.
- Not known: the error of a cheap receiver's channel data against the direct signal. I found no source in dB. This is likely what decides (my guess).
- It fails with a power cut or a router switched off. A router on another floor was not looked at.

### 3.21 Transmit power
- Our radar is held to 1 microwatt by the UWB limit (`sim/oneside.py`, `P_INST`). A 100 mW sender would have 50 dB more (calculated). That needs a permit. Nobody has simulated it, and with more power the strong still echoes, not the receiver noise, may set the limit.

## 4. Traps

In the simulator (each one made earlier people results wrong):

| Fault | Effect | How to notice |
|---|---|---|
| Sign of the mirror part at edges, fixed 08:13 | Edges about 24 dB too strong. All people results before are void | Path file must record `edge_fix` |
| Too few rays (200 thousand) | Echo behind 2 inner walls 5 dB, behind 3 or more 10 dB too weak, one way | Record `RAYS`, `ray_share` |
| At most 1 million paths per sender kept, rest dropped without a word | Deep runs wrong | Compare wanted and kept paths |
| Table of double paths too small (64 million slots) | Some real echoes dropped at random | Two seeds |
| Edge followed by another touch: distance wrong | About 6 dB too weak | `s_fix` = 1 |
| Edges of thin sheets treated as solid, joints, rims | Half of the edge paths change by over 0.5 dB | `edge_mix` = 2, `joints`, `rim_pairs`, `edge_tones` = 1 |
| Bounces shorter than 1 cm dropped | Corner echoes missing | `short_bounces` = 1 |
| Free wood edges 4 to 11 dB too strong | NOT repaired in the people path files | See the realism part |
| No path for the corner of an edge | A jump when a body moves 2 cm past a window sill | Not repaired |

The detector refuses path files without these records. Keep that check.

In our code and our way of working:
- A limit set on empty houses says nothing about false marks made by real people. Always count both.
- Taking the highest of many cells raises the empty level with every added place. Average instead.
- Never let the detector use breathing rate to tell a cat from a person: sleeping cats 0.15 to 0.47 Hz (range given by the lead), people 0.20 to 0.33 Hz in our search.
- The true signal (`own`, `level`, `info.from`) is stored beside the marks. It is for checks. Never draw it as if the radar had found it.
- Marks with evidence under 6.0 are not stored by `people_v4_sum.py`. A lower limit cannot be tried on saved files.
- In `people_v4_echo.py` files, a person who has two marks 1 m apart: remove weaker marks first, then score again. Otherwise one person looks lost.
- The noise level at set-up has no seed. Repeats differ by up to 0.6 % in evidence.
- A file that falls back to old settings without a word cost us a ray test at the wrong distance (1.76 m instead of 2.79 m).
- Two copies of one job deleted each other's folder. Use a lock per job.
- A job that waits for 6 GB while it holds 3 GB itself waits forever.
- Waiting in line for the card lock blocked another agent's scan. `people_card.sh` does not stand in line.
- When the runner stops a job after 90 minutes, its child process can live on. `people_line.sh` died at about 15:51 and its waiting child still sat there at 16:14, and it started a run when the others were stopped. That run was stopped at 16:17. Check with `pgrep`.
- The Colab clock is UTC, local time is 4 hours later.
- Predictions were too optimistic in P14, P16, P18 and P23. Assume the next one is too.

## 5. Unfinished

All jobs of mine were stopped by process id between 16:14 and 16:17. What they would have answered:

| Job | Would have answered | How far |
|---|---|---|
| `people_line.sh` | Pair test with same rate on both villas; -11 dBsm at 120 s; cut at 0.05 Hz; 240 s; 16 places with 240 s; -8 at 240 s | Checks and the pair test with different rates done. The same-rate run has 7 of 12 draws on one floor (see 3.16). The rest has no result, except 150 empty floors at 240 s on G501 ground from an earlier job (`P/v4/s3/sum/empty_240_G501_0.jsonl`) |
| `people_more.sh` | 24 more floors on G502 for the pair test | 12 of 24 done (ground, `own_G502_0b.jsonl`). Upper floor not started |
| `people_miss.sh` | Detector with +5, +10, +15, +20 dB for sitting and lying; 600 s on G502 ground | Only its check ran (`results/cpu_logs/people_miss.log`). NO dB or 600 s result exists |
| `people_oneway.sh` | One-way strength for the router calculation | Stopped 3 seconds after its start. No result |

To resume, on a machine with a GPU, torch and the path files:
1. Put `C/p4r_small.tgz` back under `/content` (it holds `p4r/frozen_step2b`, the code state of the runs) and the four path files under `/content/p4s3`.
2. The job scripts are in `C/laptop_scripts`. They skip parts that are already there. Send them with `tools/colab/job.sh C/laptop_scripts/people_miss.sh` and so on. Run one at a time: they share the card.
   Before resuming, copy `C/partial/part_line_unfinished.jsonl` aside. The job starts that floor from draw 0 again.
3. Counting on the laptop, no GPU:
```
export PYTHONPATH=sim:sim/lab HARD=1 VILLA=G501 OMP_NUM_THREADS=1
.venv/bin/python -W ignore sim/lab/people_v4_echoscore.py show G501
.venv/bin/python -W ignore sim/lab/people_v4_echoscore.py n G502
.venv/bin/python -W ignore sim/lab/people_v4_sumscore.py 120 32
```
4. The single count on G502 is `people_v4_echoscore.py count G502 <limit>`. Do it ONCE, after the limit is fixed on G501 (with the same-rate run, or say that it is missing).

If the Colab machine is gone, the path files must be traced again with `people_v4_paths.py` (job `people_step2b.sh`). It took 539, 543, 1445 and 656 s of card time for the four floors. If the edge repair for wood is in by then, trace again anyway and do not mix old and new files.

Never used: villas G401 to G440. They are the final test. Nobody opens, maps or tunes on them. G503 was planned as the left-out villa for people.

## 6. Not tried yet, best first

The order is my judgement (a guess), the reasons are from the numbers above.

1. **Finish the pair test.** It removes about half of the false people on G501 and loses nobody. Cheapest test: the same-rate run on G501 (2 floors), fix the limit, one count on G502.
2. **Router or any sender inside.** It is the only idea with a rough gain near the missing 12 to 17 dB. Cheapest test: on paper first. Find the error of a cheap receiver's channel data against the direct signal, then compare with the strength of a moving chest. If the numbers allow it, one real measurement: a router in a room, a receiver outside one hollow block wall, one person sitting still, then an empty room. That beats more simulation.
3. **Measure one real wall and one real person** with the radar outside. All people numbers rest on simulated walls and one measured body strength. One person sitting 3 m behind a hollow block wall for 2 minutes would test the 11 % directly.
4. **More power with a permit.** Up to 50 dB on paper. Cheapest test: set the power in `sim/oneside.py`, keep the still echoes and a realistic receiver range in, and see when noise stops being the limit. Ask the regulator first whether it is possible.
5. **2 by 2 panel at the receiver in the detector.** Coverage rose from 0.84 to 0.94 at -7 dBsm. Test: the main run with the receiver-only panel (`people_panel.py`, environment variable `PANEL`; check its value in the job `C/laptop_scripts/people_panel1.sh`), G501 and G502, 32 places, 120 s.
6. **Units that stay, with large movements as second evidence.** Test: put movements of a stated size in the detector, count false marks, and add a cat that moves as often as the person. Without a source for the size it stays an assumption.
7. **Paths to 0.8 m and 0.55 m** for sitting and lying. It can change the posture rows in either direction. One floor first.
8. **Cut at 0.05 Hz** (P20). It does not raise the score. It shows whether the standing number survives a real radar.
9. **A cat on a sofa, table or stairs, and a walking cat.** Height is the only thing that separates a cat from a person now, so this is where the rule should fail (guess). Cheap: change the cat's height in the saved floors once the paths of item 7 exist.
10. **Shoe with a radar that moves a little**, version 4, new edges.
11. **Say "somebody is in this part of the house"** instead of a point within 1 m. Any mark near a person counted only 1 more person than marks called person (78 against 77 on 96 floors), so the loss is not in the naming. Whether a coarse answer helps was not tested.

What I would tell the user plainly: for people who sit or lie still behind these walls, nothing we simulated comes near 99 %, and no tested change closes the gap.

## 7. Files

Code in `sim/lab/`: `people_v4_paths.py` (trace), `people_v4.py` (bodies and paths), `people_v4_run.py` (detector, movement), `people_v4_sum.py` (all places added up), `people_v4_echo.py` and `people_v4_echoscore.py` (pair test), `people_v4_sumscore.py`, `people_v4_ceiling.py`, `people_v4_cover.py`, `people_v4_stay.py`, `people_v4_oneway.py`, `people_v4_router.py` (draft, never run), `people_panel.py`, `people_v4_same.py`, `people_v4_movetest.py`, `people_card.sh`. Each file says in its first lines what it does. The rest of `people_v4_*.py` are single checks named in section 3.

Frozen, do not change: `people_v3.py`, `people_v3_decide.py`, `people_v3_kind.py`, `people_v3_old.py`. The first 16 digits of their checksums are in `P/v3/PREDICTIONS.md`.

Checksums: `C/SHA256_repo_code.txt` (code in the repo now), `C/SHA256.txt` (copied files).

Results: `P/v4/s3/echo` (main version), `P/v4/s3/sum` (-8 dBsm, old movement), `P/v4/s3/cover_*.npz`, `panel_*`, `P/v4/edge_check`, `P/v4/rays`, `P/v3` (old test). Counts as text: `C/scores`.

Predictions: `P/PREDICTIONS.md`, `P/v3/PREDICTIONS.md`, `P/v4/PREDICTIONS.md` (P1 to P24). Log: `docs/agents/2026-12-22/people.md`. Job logs: `results/cpu_logs/people_*.log`.

Copied from Colab and temporary folders: `C/p4r_small.tgz` (all files under 3 MB of `/content/p4r`, with every frozen code state), `C/p4r` (the useful part unpacked; `line/` is the code of the pair test, `miss/` is the same as the repo), `C/people_jobs.tgz` and `C/jobs` (job scripts and logs as run), `C/laptop_scripts`, `C/paper_texts`.

**Only on Colab, lost when the machine stops** (list with sizes: `C/inventory.txt`):
- `/content/p4s3/paths_G501_0.npz`, `paths_G501_1.npz`, `paths_G502_0.npz`, `paths_G502_1.npz`, 54 MB each. These are the input of every current people number. They are the only ones worth saving.
- `/content/p4/few_rays/` (old, too few rays, old edges) and the ray test files over 3 MB in `/content/p4r/{cost,cap2,d,e,f,g,time,step1a,step1b,step1c,tones}`. Their findings are in the log. They can go.
