# Simulator and realism

Written 22 December 2026, 16:15 to 16:45, from the log docs/agents/2026-12-22/realism.md, the write-up docs/research/one-side/simulation_realism_2026-12-22.md, docs/research/problems/8_wall_behind_wall.md, the result files named below, and the private notes of the old AI, which you cannot open and which are therefore copied in here.

Words used:
- **a** = distance from the antenna to the house's own outer wall. **g** = gap from the house to its garden wall. **n** = distance to the neighbour's house.
- **Copy** = a false echo: the wave goes to something outside (garden wall, neighbour, ground) and comes back by way of the outer wall. On the map it looks like a wall inside.
- **Shown** = share of the real wall metres that are drawn. **Wrong** = share of the drawn metres that are not a wall.
- **H** = the ordinary scan with even slabs as walls. **H_hollow** = the same rays, with hollow concrete block. Both lie in the same scan file.
- **npz mark** = a field in the raw scan file that says how it was made.
- Status words: simulated = ray tracer or full field solver. Calculated = formula. Measured = by the source named. Nothing here was measured by us on a real wall.
- "Lead" is the main AI session. "Walls agent", "people agent" and "upper floor agent" are helpers with a handover part of their own.

## 1. Goal and pass mark

The whole project: 99 % of the real wall metres shown and at most 1 % of the drawn metres wrong, on at least 40 new villas that nobody tuned on. The final set is G401 to G440 (docs/research/one-side/test_protocol_99.md). Do not open, map or tune on G401 to G440 or H401 to H440.

The user on this handover: "STORE EVERYTHING AND GET FINALLY NOTES AND TRIAL AND ERROR PROCESS FULLY SO THAT WE MOVE TO ANOTHER ai".

This part has no pass mark in the user's words. Its work was:
1. The simulator must not lie. Each scan has to be right before a score from it counts.
2. The made-up villas must be hard enough to say something about a real UAE villa.
3. Ideas that promise 99 % are tested against that.

## 2. Where it stands

**The simulator.** Twelve faults were found, all repaired in scans started after **22 December 2026, 11:40:40**. A thirteenth problem, flat pieces that echo like mirrors, is avoided for people by another model and stays an upper limit for small furniture. Remaining errors at edges are known and listed in section 4.

**No result here reaches 99 %.** The nearest numbers that hold:

| What | Number | Status |
|---|---|---|
| Wall rule of the walls agent, frozen, G502 to G505 | 0.138 shown (28.7 of 208.3 m), 0.072 wrong | simulated, no clutter, copies cleaned, each villa left out in turn (results/oneside/around/v8/score_G502_G505.txt); see the walls part |
| All copies on the list removed by hand, G502 | still 0.78 wrong at 0.30 shown | simulated, best case, truth used |
| Everything that is not a true wall made 40 dB weaker, G502 | 0.00 wrong at 0.30 shown, 0.16 wrong at 0.60 shown, 0.90 shown not reached | simulated, truth used on purpose: a target, no result |
| A guess with no radar at all, 100 made-up houses | 0.0003 shown at 1 % wrong | calculated on plans |

So the gap is about 30 to 40 dB of unwanted echo. In file results/oneside/need_db_G502.txt, at 40 dB lower, only 0.44 is shown at 1 % wrong.

**Do not quote any more, and why**
- Every score from scans before 22 December 11:40:40. This includes 0.803 shown with version 3 on ten test villas, 0.866 and 0.770 of the ceiling count, 32.7 of 36.5 m on G42, the band repair results on G42 and G43, and all scores of the repair for copies on G101 to G103 and on the first G501 scans. They come from scans with wrong edges, too few rays, false seams and a cut path list.
- Echo strength of people, cats or shoes built from mesh pieces.
- "Lines through the house: 0.016 false per true metre." That was a calculated case. In the full field test on G502 it is about 0.07, about 35 times too many.
- Shielding numbers 23 / 19 / 18 dB at 0.2 m from the house. The panel in that sum stood off centre. Use 10 / 12 / 13 dB (calculated).
- "Two witnesses work." It passed on G502 and failed on G503.
- "The inner wall 20 cm thick reads 9 cm too deep." Right: 16 cm (calculated).
- "0.57 of inner walls are first in line" as a fact about real villas. The honest sentence: 0.57 lies between the two counts on six real plans (0.47 and 0.68).
- "Ordinary scans are milder than hollow block." On G502, 6 of 8 inner walls come back 4 to 10 dB louder with hollow block.
- Real outer or inner walls "too harsh" or "too kind" in one word. In sum about level, with a wide range.

### 2.1 How to run the simulator

Sionna RT 2.2.1. One scan is one side of one villa. Two ways of driving it:
- `sim/walk.py run`: the street side (front), rows on a pole.
- `sim/lab/around_hollow.py trace <side>`: west, east or back. It loads `sim/walk_hollow.py`, which is written from `sim/walk.py` by `sim/lab/make_hollow.py`. Change walk.py, then run make_hollow.py. Never edit the copy by hand.
- Suffixes of a side: `foot` rows 0.35/0.65 m, `low` 1.5/1.8 m, `up` upper floor, `upfoot` 3.85/4.15 m. The ordinary rows are 2.0/2.3 and 2.9/3.2 m.

Settings that count. The defaults in the code are not all the same as these, so set them every time:

```
export HARD=1 FB_DB=20 ELEMENT=tr38901 DIFFRACTION=1 \
  RAYS=8000000 RAY_PASS=0.8 TX_PER_TRACE=1 DEPTH=8 \
  SPEC_TABLE=268435456 MAX_PATHS=8388608 \
  S_FIX=1 EDGE_MIX=2 HOLLOW=1
VILLA=G502 SIDE=west python3 -W ignore sim/lab/around_hollow.py trace west
```

| Setting | Meaning | Default if you forget it |
|---|---|---|
| RAYS=8000000 | rays per sender | 20,000 in walk.py run, 200,000 in around_hollow.py |
| RAY_PASS=0.8 | share of rays that go through a wall, the rest bounces. Strength is corrected for it | equal shares |
| TX_PER_TRACE=1 | one sender at a time, so the path list fits | 1 |
| DEPTH=8 | largest number of touches. 8 against 12 differs by 22 dB or more under the echo at every depth (simulated, G501 back, 2 places) | 8 |
| SPEC_TABLE=268435456 | slots of the duplicate table | 134217728 |
| MAX_PATHS=8388608 | room for paths; a full list is traced again with more | rays + 1 million |
| HARD=1 | villa with the hard features (damp, coated glass, ceilings, ducts, shut doors) | off |
| FB_DB=20 | antenna is 20 dB weaker to the back | 30 |
| ELEMENT=tr38901 | standard antenna pattern | iso, sends equally everywhere |
| HOLLOW=1 | also saves H_hollow | off |

EDGE_FIX, SEAMS, SEAM_RAYS, RAY_SHARE, JOINTS, RIM_PAIRS, EDGE_TONES, HOLLOW_RIMS and SHORT_BOUNCES are on by default. Setting one to 0 brings the fault back, for tests only.

Only `run_split` (walk.py and walk_hollow.py) switches edge_tones and hollow_rims on. A script that calls `run_window` or Sionna's PathSolver directly does not have all repairs.

**Which scans count.** Started after 2026-12-22 11:40:40, and with all these marks in the npz:

`diffraction` 1, `spec_table` at least 268435456, `paths_wanted` present and below the room in every window, `edge_fix` 1, `ray_share`, `seams`, `rays` 8000000, `s_fix` 1, `edge_mix` 2, `joints` 1, `rim_pairs` 1, `edge_tones` 1, `hollow_rims` 1, `short_bounces` 1.

The small copies at home do not carry `diffraction` and `edge_fix`, so look in the raw file. Raw side scans (around_hollow.py) have `edge_fix` but no `diffraction` mark at all; only scans by walk.py have it. For a side scan check that the start script set DIFFRACTION=1 (the default is 1 now).

`python3 sim/lab/scan_check.py G502` reads the small copies at home and says OK, FAULTY or NOT TESTABLE. OK means only that the outside echoes that follow from geometry are all there and the marks are right.

**Which scans may be mixed.** Only scans that all pass this list. Never put a map from before 11:40:40 beside a newer one. If two scans are to be subtracted, they must be traced in one batch (fault 0c below).

**Where things lie**
- Valid small copies: `results/oneside/around/profile/G501..G505_<side>.npz` (four band parts, even slabs), plus the same with hollow block in results/oneside/around/profile_hollow. Raw scans are large and stay on Colab.
- Void, kept for comparison: data/old_edges (before 08:13), data/few_rays, data/cut_list, data/old_sheet_edges (G503 of 10:24 to 10:31), data/old_no_corner (G503 of 11:28 to 11:35). data/fix holds rescans of older villas with the first edge repair only, so void too.
- results/oneside/around/profile/SCAN_CHECK_VERDICTS.txt lists every checked scan. Lines "OLD FORM" are void.

**Machines**
- Colab, session name `clew`, card L4 with 22.5 GB, 12 cores. `tools/colab/jobs.py` works through /content/jobs.txt and reads it again before each job. `bash tools/colab/job.sh <script>` puts a processor job in a second queue (`farm.py`); logs come to results/cpu_logs. A job ends after 90 minutes. A job that only waits still takes a place in the queue.
- Memory: front scan 12.5 GB, side scan 5.2 GB, people test 2.6 GB. "OPTIX_ERROR_UNKNOWN" and "CUDA_ERROR_LAUNCH_FAILED" usually mean the card is full.
- `colab exec` blocks while the runner is busy. `colab download` turns a .py file into a notebook file, so compare code by sha256 on the machine. Its clock is UTC, 4 hours behind the laptop. It costs units by the hour: `colab stop -s clew` when all is fetched.
- Laptop: at most 3 cores (`taskset -c 0-2 nice -n 19`, OMP_NUM_THREADS=1). A trace of 2,838 positions took 12 GB and was killed; split runs of more than 2,000 positions and call drjit.flush_malloc_cache(). A disk clean-up empties .venv; the first line of tools/requirements.txt rebuilds it (22 s then). Disk is nearly full: 4.4 GB free at 16:12.
- A lab PC with an RTX 5060 (8 GB) did one chest scan in 16 s against 291 s on the laptop (measured 16 December). Reached by tools/pc1.sh, one scan at a time, the connection must stay open. It was not used on 22 December.

## 3. Trial and error, in order of time

Times are of 22 December 2026 unless a date is given. "Predicted" was written in the log before the run.

### 3.1 Faults of the simulator

| No. | Found | Fault | Size | How it was noticed | Repair and npz mark |
|---|---|---|---|---|---|
| 0a | 13 Dec | Sionna leaves diffraction (edge echoes) off by default. `edge_diffraction=True` alone does nothing | false dots in the simulated chest scan rose from 0.10 to 0.14 up to 0.59 to 0.77 once it was on | reading the call with inspect.signature | DIFFRACTION=1, mark `diffraction` |
| 0b | 14 Dec | A flat piece of any size echoes like an endless mirror (pi d squared) | 0.1 m and 1 m metal plates at 3 m both +14.5 dBsm, truth for 0.1 m is -8.4. Mesh bodies 20 to 50 dB too strong | plate test | bodies as ellipsoid scatterers, sim/lab/point_bodies.py. No mark. With the edge repair of 08:13 a face of 0.45 m or more is within about 3 dB, a 0.2 m square still 8 dB too strong |
| 0c | 22 Dec | Two runs with the same scene and seed find other paths | up to 100 % change on single antennas | two looks at a person from two batches looked like motion | trace both looks in one batch. No repair |
| 1 | 08:13 | Edge echoes had the wrong sign at the mirror boundary | door edges and table boards about 24 dB too strong; field beside an edge 1.43, theory 0.52, repaired 0.56 | furniture agent calculated that a table board is 22 to 30 dB weaker than a wall and did not believe the scan | sim/edge_fix.py, mark `edge_fix` 1 |
| 2 | 08:39 | Too few rays behind walls: a ray is sent through or back at random | 200,000 rays: 18 of about 2,300 paths touched the inside. One way behind two inner walls 4.9 dB lost at 200,000, 2.3 at 2 million, 0.5 at 8 million; behind three or more still 3.0 dB at 8 million (against 16 million) | the clean echo of the hallway wall at 7.14 m was missing | sim/ray_share.py and more rays, marks `ray_share`, `rays` |
| 3 | 08:41, repaired 08:50 | Every seam between flat wall pieces echoed like a free edge | 10,338 of 14,597 paths at G501 back; -17 dB of the mirror echo at 0.5 m from the seam | the same wall in one piece and in two pieces | sim/seam_rays.py, sim/seams.py, mark `seams` |
| 4 | 09:30 | Reflection is computed at 3.2 GHz only | whole band: outer block 0.4 dB, inner block 2.0, door leaf 1.9; door leaf in single band parts up to 10 dB | upper floor agent, in the code | not repaired in H. H_hollow has every tone |
| 5 | 09:36, proven 09:41 | At most 1,000,000 paths per sender, the rest dropped with no message | garden wall echo -39 dB with the limit, -17 dB without. Real windows want 2.8 to 4.6 million, 7.0 million at 8 million rays | an echo whose strength follows from geometry was missing | MAX_PATHS and trace again when full, mark `paths_wanted` |
| 6 | 16 Dec, again 09:58 | Duplicate table too small, real paths dropped at random | 16 Dec: 48 and 37 of 360 pairs lost over 1 dB with 1 million slots at 200,000 rays (villa A). 22 Dec: with 64 million slots two seeds differ by -45 dB at an echo of -39 dB, with 134 million or more by -67 | two seeds. The same seed twice gives the same loss and hides it | SPEC_TABLE=268435456, mark `spec_table` |
| 7 | 10:05 | Wrong distance from an edge to the target when the path touches something after the edge | about 6 dB too weak, a quarter to a third of all edge paths with 3 to 7 touches. In a scan 9 dB under the echo at 4 to 7 m deep, 20 dB or more elsewhere | people agent; then a metal rim behind 1 and 2 empty sheets: 2.77 and 4.21 dB lost, by hand 2.78 and 4.22 | sim/s_fix.py, mark `s_fix` 1, from 10:13:46 |
| 8 | 10:15 | Edges of sheets that let waves through were counted as opaque | jump of the field at the shadow edge: 4 cm wood 0.92, 6 mm glass 0.71 to 0.78, 20 cm block 0.07 of the free field; 0.01 after. In a scan 14 to 17 dB under the echo | test whether the total field is smooth across the edge | sim/edge_mix.py, mark `edge_mix` 2, from 10:33:50 |
| 9 | 10:36 | Pane in a wall and box corner: two rims on one line, one was dropped | glass in block 0.48 to 0.53 jump, 0.005 after. Metal corner -93.9 dB against textbook -80.8 | metal corner against the textbook | sim/joints.py, sim/rim_pairs.py, marks `joints` 1, `rim_pairs` 1, from 10:45:57 |
| 10 | 10:54 | Edge echoes of block kept the passage of 3.2 GHz at all tones | jump up to 0.96 at a 10 cm wall, 0.013 after. In a scan 20 to 44 dB under the echo | test at 5 tones. At 3.2 GHz it is invisible | sim/hollow_rims.py switch_H, mark `edge_tones` 1, from 11:18:01 |
| 11 | 10:48 | H_hollow treated an edge as a reflection | 4 to 16 dB under the echo at 0.5 to 2 m | same smoothness test on the hollow field | sim/hollow_rims.py, mark `hollow_rims` 1, from 11:18:01 |
| 12 | 11:36 | A path is dropped when one piece is under 1 cm. With equal antenna heights the bounce wall plus ground hits the corner exactly and vanished | G503 west: -62 dB at equal heights, -27 at mixed, -25 after repair | equal and mixed height pairs disagreed by 30 dB | limit 0.1 mm, senders 2 mm lower and receivers 2 mm higher in the trace, mark `short_bounces` 1, from 11:40:40 |

All sizes are simulated. Details, tables and how each was proven: simulation_realism_2026-12-22.md under the heading of each fault.

Checks of the repaired simulator:
- **Exact half plane, 08:18.** Macdonald's solution, metal, 282 places a case. Mean error of the field: library 0.110 and 0.126, edges off 0.099 and 0.090, repaired 0.039 and 0.004. The library's edges were worse than none. File sim/lab/edge_exact.py.
- **All edge kinds, 11:17.** sim/lab/edge_all.py: 118 of 123 rows pass at a jump under 0.05. Two of the five were corrected, three are corners. Damp block 22 of 22. After the last correction only parts of the plain table were run again. Files edge_all_plain_1.txt, edge_all_damp.txt in results/oneside/around/profile.
- **Jiggle test, 12:06.** Antennas moved by 3 and 15 mm, 3 windows, 2,304 comparisons. 4 over the limit, all in one height pair. Predicted: the old fault fails, all else passes. Held. It found one weakness that is not repaired: a path that touches an edge and then bounces several times is not found (G503 west, 2.9/3.2 m, only from 4 m deep). Folder profile/jiggle.
- **Separate full field solver, 12:16.** sim/lab/fdtd2.c, no shared code. Plain wall 0.1 dB, wall and ground corner 0.3 to 0.8, end of a 10 cm wall 1.0. Window front 4.7 dB too strong, wooden box corner 10 dB too strong. Predicted that the wall seen end on fails and that the box and window front pass: all three wrong.

### 3.2 Repairs that failed

| Time | Idea | Predicted | Result | Verdict and files |
|---|---|---|---|---|
| 08:27 | Full edge weights (T minus 1, R) in the whole scan, closed boxes taken as opaque | change -20 to -24 dB | -7.8 dB inside the house; new strong echoes from 3.5 m deep | dropped. The better form came at 10:33 as edge_mix. sim/lab/edge_full.py |
| 10:39 | At a pane in a wall add both rims (lead's proposal) | none | one sheet cut in two would echo at -11.6 dB, exact -62.8 | closed. One rim with the differences is right |
| 12:25 to 12:50 | WEDGE and THIN: repair corners and thin edges by formula. Judged on 12 cases never seen | metal and ends along the edge pass, ends across within 5 dB, wood corners fail | 3 of 12 fail, all with the field across the edge (-8.1, -5.1, -4.9 dB). WEDGE alone fails too (+8.1 dB on wood, limit 6) | closed. No third formula (lead's rule) |
| 12:52 to 13:36 | Table of edge strength from the full field solver, for a door leaf | shut door from the side within 3 dB | shut door +10.5 becomes +0.3 dB. 17 of 18 cases pass; a leaf in open air misses by 0.05 dB. In 7 real windows 0 of 42 values change by more than a second seed | closed, known limit. sim/edge_tab.py, off |
| 12:52 to 14:12 | The same for free ends of walls | check angles within 1 dB | first set failed: two cases got 2.1 and 2.2 dB worse, 2 allowed. Second set with new cases passed: 14 of 14 angles, 8 of 8 doorways | in reserve, not used in any scan |
| 14:14 to 14:31 | Does the wall table change the scans enough to redo them? Limit: 10 dB under the first inner wall | peaks move with the antenna | 9 of 10 values are 10.3 dB or more under. G501 back is 7.2 dB under and stays at 3.06 m over 1 m of wall. That is the garden wall copy (g 3.04 m) | limit exceeded, accepted by the lead after the result. G501 is in no score. sim/lab/wall_table_peaks.py |
| 12:12 to 12:39 | Joint of block and concrete beam in the full field | missing echo 10 dB under the block side | the control itself is 8.7 dB off | stopped, nothing concluded |

### 3.3 Hollow block, damp, glass, thickness

| Time | Question and prediction | Result | Verdict and files |
|---|---|---|---|
| 09:17 | Can the shape over frequency tell a copy from a wall on real hollow block? Predicted: "outer wall squared" survives any ripple of the outer wall | wrong. With 1 dB ripple a true wall beats a copy 0.73 to 0.75 of the time, at 2 dB 0.64 to 0.67. Hollow block ripples by 3.0 to 10.6 dB (calculated) | closed as a filter for real block. sim/lab/colour_real.py |
| 09:23 | The same with the garden wall measured on site | 0.94 or more with ripple up to 5 dB, 0.93 with 1 dB measuring error, 0.79 with 2 dB, 0.72 if the garden wall changes by 2 dB per metre and is measured at one place | in reserve at best; the copy law was assumed. sim/lab/colour_third.py |
| 09:25 to 09:57 | H_hollow from the same rays. Predicted 10 dB louder inner walls, 7 dB against the outer wall | a short run with a cut path list gave +21.4 and +19.1 dB: far more. Later predictions were not blind | built: sim/hollow.py, checked bit for bit against H (hollow_check.py) |
| 09:57 | Block was drawn too light | 60 to 65 % concrete now, was 40 to 56 %. Source: a UAE maker's 1,375 kg per m3 and an assumed concrete weight | changed before any full scan |
| 15:12 | Are even slabs too kind? G502, 2.0/2.3 and 2.9/3.2 m | hollow block: 6 of 8 inner walls 4 to 10 dB louder, 2 about the same, 4 not judged (copy depth). One villa | my first note said "harsher"; wrong, corrected at 15:12 |
| 09:55 | Dry block once through | measured: 10.9 dB at 1.6 GHz, 14.9 at 3.2, 14.8 at 4.8 (Stone 1997, NISTIR 6055, 194 mm US block, no plaster, nothing from 2 to 3 GHz); mean 13.2 dB over 0.4 to 2.7 GHz (Zhekov 2018, Danish block, 212 mm). Plaster adds 0.5 to 2 dB (calculated) | expect 13 to 15 dB. H of G501 has 22 dB where 18 was asked for: reflection is counted twice. H stays |
| 09:55 | Damp | no source gives the extra loss of a damp hollow block at our tones. Our 1 to 8 dB is an estimate. Even slab with damp costs 35.9 dB in and out (G501 to G540), of which about 6 dB is damp; dry hollow block 26.1 dB (calculated) | open. Needs one real wall, dry and wet, with antennas on both sides |
| 14:54 | Real inner walls are 20 cm, not 10. Predicted first wall within 2 dB, second 6 to 10 dB weaker | first +0.3 dB, second -5.5 dB (range -9.4 to -1.9), calculated | right and slightly too strong. sim/lab/wall_thick.py, results/oneside/wall_thick.txt |
| 15:09 | Outer wall as 25 cm thermal block with 60 mm foam. Predicted 0 to 6 dB weaker behind it | -2.0 dB with solid leaves, -6.5 dB with slits. 20 cm block with 50 mm foam outside: -2.2 dB (calculated) | about right. sim/lab/wall_outer.py, results/oneside/wall_outer.txt |

**Depth offset.** The wave is slower in a wall, so what stands behind looks deeper. The wall reader takes off 0.087 m for an inner wall. That number belongs to a 10 cm wall. A 20 cm hollow inner wall reads about 16 cm too deep. Walls behind a 20 cm hollow outer wall appear 25 cm deeper than through air, behind 25 cm thermal block 34 cm (solid leaves) or 28 cm (slits). All calculated. Hollow walls appear 0 to 9 cm deeper than slab walls (simulated, G502).

**Which thickness.** One bill of quantities of a two-storey villa in Dubai: inner walls 723 m2 of 200 mm hollow block and 296 m2 of 100 mm, so 71 % is 20 cm; outer walls 612 m2 of 250 mm thermal block; plaster 15 mm inside, 20 mm outside. Our own rule in villa_wide.py makes 89 % of the metres 20 cm. Always name both numbers. A second source (Rauf, Attoye, Crawford 2022, https://www.mdpi.com/2075-5309/12/9/1469) has 620 m2 of 20 cm against 150 m2 of 10 cm in one villa, without saying which stand indoors.

### 3.4 Copies: what was tried to remove or recognise them

These early runs used scans that are void today. The numbers show why each idea was left, they are not scores.

| Time | Idea | Predicted | Result | Verdict and files |
|---|---|---|---|---|
| 06:03 | Does the villa generator avoid what our filter deletes? | none | yes: 0 of 440 parallel wall pairs stood closer than 2.21 m, and the copy rule deletes at 1.82 to 2.18 m | the old good scores were partly a gift of the generator. sim/lab/audit4_gen.py |
| 06:21 | Garden wall at 2.5 m, not 2.0 m | none | rule unchanged: 55.5 of 156.7 m drawn are false on 3 villas, at 2.0 m it was 2.2 m | the rule had 2.0 m built in |
| 06:46 | The same, distance given by tape | none | 0.595 shown, 10.2 of 89.1 m wrong. Real walls at 2.46 to 2.54 m are lost | the blind band moves with the garden wall |
| 07:38 | echo5: predict the copy from the data and subtract | false share 0.307 and 0.587 fall under 0.10 | 0.209 and 0.551. G103 got worse, 0.592 to 0.657. Copies fell 5 to 9 dB, not 10 or more | failed. Windows between the antenna rows change the copy but not the first echo |
| 08:07 | Drop a line when a nearer wall explains it | none | G102: 33.0 to 20.9 m shown, 28.5 to 14.8 m wrong. A real wall stood on a copy depth | not usable |
| 08:09 | echo5b: products of all height pairs, ground paths too | loses to the simple mask | G101 won, G501 lost: together 40.4 against 32.9 m shown, 46.9 against 50.4 m wrong. G102 was never finished | no decision, scans became void |
| 08:54 | echo5c: three passes, after sea bed multiples | 12 dB off the copy | 8.9 dB (600,000 rays) and 1.8 dB (2 million rays). Needed: 25 to 30 | failed. sim/lab/echo5c.py |
| 15:19 | Do false lines stop at window edges? | at most 0.3 beyond chance | G502 0.34 against 0.21 by chance at -50 dB, G503 0.18 against 0.11 | closed. sim/lab/edge_count.py |
| 15:26 | **Foam panel** 1.2 by 1.2 m behind the antennas, best case: true walls left alone, copies lowered by 5 / 9 / 14 / 19 dB in the four band parts | 0.65 wrong at 0.30 shown | **0.84**; 0.88 with no panel | closed |
| 15:26 | All garden wall and neighbour copies gone, by hand | 0.60 | **0.78** | closed |
| 15:26 | Ground copies gone too | 0.50 | **0.73**. Left: 49 m unnamed, 22 m furniture, 3 m copies of inner walls | closed |
| 15:26 | **Loudness slope:** a copy grows about 2 dB per dB of the outer wall, a true wall does not | true kept 0.60, false 0.30 | 0.50 and 0.37; only 6 m of true wall could be judged | closed |
| 15:28 | **Two witnesses:** a true wall is heard from the opposite side at the matching depth | true 0.45, false 0.25 | G502 0.57 and 0.07, passed. Moved control 0.07 to 0.11 | see next row |
| 15:29 | Same, frozen, once on G503 | 0.45 and 0.10 | **0.17 and 0.03, failed.** 2.4 of 48.8 m of wall confirmed. No wall between west and east confirmed | closed |
| 15:32 | Lines through the house as judge | I had called it open with 0.016 | it had failed at 14:10 in the full field: G502 true kept 0.15 (limit 0.50), false 0.01. A true piece beats a false one 0.57 of the time, chance is 0.5 | closed. results/oneside/around/v10/judge.txt |

Files of the three tests: sim/lab/three_tests.py, witness_once.py, need_db.py, results/oneside/three_tests_G502.txt, witness_G502.txt, witness_G503.txt. All simulated, even slabs, rows 2.0/2.3 m.

**Needed.** There are 5 to 6 false metres for each true one on G502. For 1 % wrong, a second measurement that is independent may keep at most 0.002 false metres for each true metre. Two witnesses gave 0.12 (0.07/0.57) on G502 and 0.18 on G503, both as shares and before counting the metres.

**Shielding, calculated.** One crossing of a 1.2 m panel right behind the antennas, garden wall at 2.2 m, tones 1.6 to 2.4 / 3.2 / 4.0 GHz: 10 / 12 / 13 dB with the antenna 0.2 m from the house wall, 4 / 7 / 8 dB at 1.95 m. A panel 3 to 5 cm off centre changes this by up to 14 dB. Use these low numbers.

Copy depths behind the outer wall, for any filter: g, 2g, g-a, 2g-a, n, n+g, n-a, 2n-a, n-2a, n+g-a, 2n-g-2a. By the ground, with antenna height h: sqrt((a+g)^2 + h^2) - a and sqrt(a^2 + h^2) - a.

### 3.5 The radar's own body

Not in any scan. The echo of the outer wall hits the antenna panel and goes round once more. The copy lies at depth a. All calculated on simulated profiles; the panel size of 45 by 40 cm is assumed, no drawing exists.

| Time | Attempt | Predicted | Result |
|---|---|---|---|
| 13:54 | Size of the copy, full metal plate | 5 to 10 dB less after taking off the walk mean | 10 to 17 dB under the outer wall on the sides of G501 and G502; walk mean takes only 2.5 to 3.7 dB. True inner walls stand within 0.2 m of depth a: G501 west 9.6 m, G502 back 7.8 m |
| 14:00 | Tilt the panel up by 5, 10, 15 degrees. Limit 15 dB less at under 1 dB gain loss | 15 degrees misses the gain narrowly | failed. 10 degrees: 11.8 to 15.2 dB at 0.57 dB loss. 13 degrees misses by 0.1 dB on one side |
| 14:00 | Fit one filter for each pair and band part, frozen on G501, once on G502 | 17 to 25 dB, wall loss under 1 dB | 23.7 / 19.5 / 19.8 / 15.8 dB, wall loss under 0.5 dB. Passed on G502, but tilt and fit together still leave 3 of 7 sides closer than 5 dB to the scan |
| 14:03 | One filter for all sides of a house, tilt 10 degrees, noise at -70 dB | even odds | G502 12.2 / 11.7 / 7.4 / 8.2 dB under the scan (west, east, back, front), wall loss 0.1 dB. Passed |

Best case in every row: the copy is built and fitted from the same outer wall echo. In practice the filter would be measured once in front of a plain wall. Files own_body.py, own_body_size.py, own_body_tilt.py, own_body_fit.py, own_body_four.py, own_body_rows.py in sim/lab. The row scans for G503 to G505 were left to the walls agent.

### 3.6 How real are the villas

| Time | Attempt | Predicted | Result | Files |
|---|---|---|---|---|
| 07:28 | sim/villa_real.py for G401 up: garden walls at other distances, neighbours, windows on all sides | none | built; G1 to G340 unchanged by hash. Frozen | sim/villa_real.py |
| 14:31 | **Guess without radar.** Learn on G600 to G699, score on G700 to G799 | walls 0.03 shown at 5 % wrong, 0.01 at 1 % | 0.0003 at both. Drawing 15 % of the metres: 0.057 shown, 0.598 wrong. As many marks as real pieces: doors 0.113 found, furniture place 0.136, people 0.062. "Shut" is right for 0.732 of the doors without looking | sim/lab/guess_walls.py, guess_things.py |
| 14:43 | Spread of the generator | none | every G villa is 15.00 m wide, 10.5 to 12.3 m deep, a plain rectangle. 13 real plans: 11.8 to 33.7 m wide, 15.1 to 34 m deep, none a plain rectangle | docs/research/one-side/real_villa_plans.csv |
| 14:44 | **H villas:** 11 to 28 by 10 to 24 m, still rectangles | first in line 0.60, at most one wall in front 0.90 | 0.564 and 0.899 (H600 to H799). G villas 0.82 and 0.99. First version had 97 of 127 voids above a ground floor wall; seen in the picture, repaired | sim/villa_wide.py, sim/lab/wide_check.py |
| 15:04 | Switch for 20 cm inner walls | thick share 0.80 to 0.90; first in line within 0.02; at least 80 % of villas keep their walls | 0.888 right; 0.567 right; only 106 of 200 keep their walls, wrong. So the two settings are not pairs | INNER_WALL=20 or 10 |
| 15:13 | Three large real plans | 0.25 to 0.33 m of inner wall per m2; first in line 0.55 to 0.70 | 0.212, lower than predicted; 0.680 with the outline straightened, 0.506 with steps in front. Generator 0.353 | results/oneside/big_plans.txt |
| 15:18 | ROOMS=grow, sparser. Chosen from 16 settings on 5 plans, checked once | within 0.04 on 3 of 4 plans | 2 of 3 (the fourth had the same ground floor and was left out) | big_plans_check_fixed.txt, big_plans_check_grow.txt |

Check of the density, metres of inner wall per m2, real / fixed / grow: Nawayef Heights 01 0.233 / 0.371 / 0.234; Heights 05 0.174 / 0.358 / 0.238; Al Naseem 4 bed 0.221 / 0.353 / 0.235. Plans read by eye, about 0.1 m.

All six large plans: first in line 0.676 and at most one in front 0.932 if the officer walks into every notch; 0.471 and 0.850 along the straight outer line. Generator: 0.567 and 0.901 with fixed, 0.728 and 0.968 with grow. ROOMS=fixed is the normal setting.

The plans are recent designs of two developers near Abu Dhabi. Older and smaller villas are missing. The overlay picture big_plans_overlay.png shows developers' drawings: do not publish or commit it.

**H villas in practice.** Loading one needs WIDE=plans; otherwise villa.py refuses. The scan, focus and scoring code had 15 m in many places, so there are copies for any width in sim/wide, built by sim/wide/build.py. For G502 to G504 they give the same focus, scene, tables, features and scores as the originals. **No H villa was ever traced**, and the trace check of the copies did not run (section 5).

**A stepped house, on paper only.** Idea of the lead: every straight piece of outer wall is a side of its own, with its own start, direction, length, distance, garden wall and neighbour. The six plans have 10 to 21 such sides in place of 4. Of the 20 places in the code that assume a rectangle, 13 are solved by a list of sides, 7 only partly. Not solved: copies inside a notch, the learned rule (trained on two opposite sides), and upper floors with another outline. Full list in simulation_realism, "A stepped house on paper". No code.

**What else is missing.** docs/realism-master-list.md (16 December) has 104 differences between a real villa and the simulator: 12 were in it, 36 partly, 56 not. Some have been added since (windows on side walls, neighbours, hollow block, other garden wall distances), and the list was not brought up to date. The largest that are still open for the wall task:
- Receiver limits: outer wall echo 60 to 80 dB over inner walls (simulated); the LibreVNA noise is 53 dB over what the simulator used.
- Rough walls and clutter: scattering is off. In a measured street 16 to 21 % of the energy came in late echoes, in the ray traced one 0 to 11 % (measured by others, source in the write-up).
- Metal window frames, lamps, pipes, metal mesh in plaster and slabs, foil.
- A measured antenna pattern. The simulated spacing of 5 cm does not fit 18 cm wide antennas.
- Concrete loss 18 to 52.8 dB one way over 200 mm (source). One value for all is a guess.
- Radio bands that may not be used. With phone, Wi-Fi and satellite bands off, 118 of 401 tones fail. An old test on G42 lost more than half of the walls and got them back by rebuilding the tones (results/oneside/around/reality/fill.py). Void scans: repeat before use.

### 3.7 How well can officers measure the outside (15:33)

All measured by others; no source gives a 95 % value. The plan to trace the visible shell and use it as zero level assumes 3 cm on outer and garden walls, 5 cm on window edges, 10 cm on neighbours.

| Tool | Error | Against the assumption |
|---|---|---|
| Tablet with depth sensor, best apps ([Treccani 2024](https://doi.org/10.5194/isprs-archives-XLVIII-2-W8-2024-431-2024)) | 4 to 7 cm mean, corners up to 4 times that | assumption too kind |
| Professional hand-held scanner ([Teppati Losè 2025](https://doi.org/10.3390/s25082488)) | wall lines 2 to 4 cm, points about 5 cm, walk about 15 min. Cheaper one 3 to 7 and 8 cm | fair |
| Laser distance meter in the field ([US Forest Service 2010](https://www.govinfo.gov/content/pkg/GOVPUB-A13-PURL-gpo237254/pdf/GOVPUB-A13-PURL-gpo237254.pdf), trees, against a tape) | RMS of the means about 6 cm. The maker says 5 mm at 5 m | open |
| Drone photos ([Alkan 2026](https://doi.org/10.52939/ijg.v22i7.5078)) | window corners 2.9 cm, wall panels 5.4 cm | too kind on walls. A drone is heard and seen |

A subtraction with phase needs far more: at 2.8 GHz 1 mm of depth error leaves -18.6 dB, 5 mm -4.8 dB, 10 mm gains nothing (calculated). With 3 cm only levels can be compared.

### 3.8 Can police get the approved plan? INCOMPLETE, search stopped for this handover

If an approved plan can be had, much of the task changes. This is what was found in a short search. "Summary" means seen only in search results, page not read.

- **Dubai Municipality** lists a service "Request a copy of the engineering drawings" (https://www.dm.gov.ae/?p=396430). Fee, time and who may ask were not on the page. A private blog says AED 100 and 3 working days for a private villa (summary, page now gone).
- **Dubai Development Authority**, for its own zones: copy of a drawing, about 2 working days (https://dda.gov.ae/planning-development/additional-services/duplicate-drawing-document, summary).
- **Abu Dhabi, Sharjah:** no page for copies found.
- **Police access:** not found. Civil Defence Dubai, 2008: plans of new buildings are stored and can be sent to command vehicles; villas are not named (https://www.thenationalnews.com/uae/links-to-fire-centre-for-dubai-buildings-1.518455). Dubai data laws 26/2015 and 24/2023 on sharing between authorities were not read.
- **Repeated types:** the housing establishment of Dubai reported four projects with 1,749 homes (mediaoffice.ae, October 2025). That plans repeat is likely but not stated. Dubai had about 72,000 investment villas and 40,600 private villas in 2019 (Statista, summary). Number of villas in the whole country and share of repeated types: not found.
- **Rebuilt inside:** no UAE share found. Dubai Municipality, 2026: over 16,000 visits, 2,395 violations, among them building or altering without a permit; no number for villas (https://www.khaleejtimes.com/uae/dubai-municipality-inspects-residential-areas-violations). A Bahrain study with 12 experts says most residents alter their homes, no percentage (https://www.frontiersin.org/articles/10.3389/fbuil.2023.1154546, summary).

## 4. Traps

**In the simulator, still there (known limits, simulated)**
- Doors from the side: a shut door is about 11 dB too strong. In the full field a shut and an open door look alike from there (within 2 dB). Do not trust any door score from the side.
- Real open doors have a leaf standing in the room. Our villas leave it out: 0.2 dB or less from the front, up to 3.3 dB from the side.
- Free ends of thin sheets 0.5 to 7.5 dB too strong. Wooden box corners 6 to 16 dB too strong. Faces and strips under 0.2 m 4 to 17 dB, worst 35 dB (5 cm square at 6 m).
- Inner wall ending on an outer wall has no edge echo: at most 14 dB under the echo.
- Behind three or more inner walls 8 million rays are still too few. From 4 m deep on, rays alone bring errors of 10 to 11 dB in the worst window.
- Inner walls fade when the mean antenna height is near a hung ceiling: -26.6 dB at 2.70 m under a ceiling at 2.80 m (calculated), seen in the path list of G503 back. Keep 0.4 m away. Rows with a mean of 1.5 to 2.3 m work for all practice villas.
- Frequency shape of doors, glass and furniture in H is wrong, because reflection is that of 3.2 GHz.

**How to find such faults**
- Calculate one echo whose strength follows from geometry and look for it in the scan. This found faults 1, 2 and 5.
- Use a full window of receivers. One pair never fills the path list.
- Use two seeds and five tones, never one. Compare equal and mixed height pairs. Move the antennas by a few mm.
- After any change run edge_all.py, jiggle.py, scan_check.py and, after an update of Sionna, facet_sheet.py.
- An empty slot in `paths.vertices` can hold an edge point. Look at the kind of touch first.

**In our own code and scoring**
- Standing distance is read once per process from SIDE. Several sides in one process take the first one's distance. All west and east rows of a window test were void for that (12:55). One process per side.
- `edge_mix.switch(0)` once kept a formula from before edge_fix was loaded, and a table was void (10:28).
- A fixed depth window cut off part of an echo for senders 1 m aside (12:49).
- An entry for 0 degrees lay on the wrong side of the mirror direction (13:26).
- A made-up test wall without phase over depth showed "0.0 dB loss", which meant nothing (13:59).
- The plan draws wall across doorways. Counting at 1.0 m height, where doors are holes, gave 0.271 false marks and not 0.105 on ten old villas.
- Maps moved while being scored gave "0.0 m shown" for G501 (08:14). A new file that arrived between two runs made a copy look different (15:07). Work on a frozen folder.
- Two of my extra traces filled the card and broke a scan of the lead (06:05).
- walk.py takes the last few settings from the environment. A missing one is silent. Read the marks in the npz.

**In judging**
- I called lines through the house open although the log of 14:10 the same day said it had failed. Search the log before calling an option open.
- A test on one villa is not a result: two witnesses passed on G502 and failed on G503.
- Prefer a number per villa. G501 is in no score; it was used to choose forms.
- After two failed filters on the same data, use other information. Do not build a third filter.
- Do not cite Burnside and Burgener 1983 for the edge formula; the full text was not read. The same holds for Hashimoto 2021. The thesis of Leigsnering (TU Darmstadt, tuprints 5245), the closest work to our case, could not be fetched; the user can download it by hand.
- The bill of quantities is cited in simulation_realism_2026-12-22.md by a link that contains a private person's name. Take that link out before anyone publishes the file.

## 5. Unfinished

**Trace check of the copies in sim/wide.** Job reality_widetrace2 on Colab. Stopped at 16:14 on 22 December by process id (190242 and its waiting child 219393); nothing of it is left running (results/cpu_logs/reality_listwide.log).
- It would have answered: do the copies for wide villas trace the same as the originals? G502 west at three places (0.4 to 0.6, 4.8 to 5.0, 8.8 to 9.0 m along the wall): original, copy, original again. Passed if the copy differs from the original by no more than the original from itself. Predicted: within 1 dB.
- Done: only the block tables were compared, largest difference 0.0 in 24 tables (results/cpu_logs/reality_widetrace2.log). It then waited for the shell traces and never used the card.
- To resume: `bash tools/colab/job.sh tools/colab/reality_widetrace2.sh`. The script holds all it needs. Three things to know: it waits until no process with walls_shell or bare_house runs; the queue stops any job after 90 minutes; and build.py's own check for changed originals fails there because lines4_stand.py is missing on Colab, so compare by md5 (tools/colab/reality_md5.sh). At 15:18 only sim/villa.py was older on Colab. It has no H block, so no H villa can be traced there until it is updated.

**Never run**
- Any trace of an H villa.
- echo5b on G102, and any echo5 on valid scans.
- edge_all.py in full after its last correction.
- Trace with 20 cm inner walls or thermal block. The effects are calculated only.
- The shell test of the walls agent is not part of this file.

**Only on Colab, not copied**
- The raw scans /content/clew/data/oneside/walk_A_bnd_h_*_vG501 to G505*.npz. The small copies at home cannot give back the single tones or height pairs.
- /content/wide_trace (16 MB): a copy of sim and two block tables that build.py's setup makes again. No trace, no result. Nothing is lost if it goes.
- My scripts and results are all in this folder.

## 6. Not tried yet, best first

These are my judgement. Items marked G are guesses.

1. **One real wall.** Two antennas, one LibreVNA, a block wall with plaster, once through and reflected, dry and wet, with the garden wall behind. All walls here rest on one US and one Danish block. It settles damp, ripple and the loss. Cheapest test: one afternoon on one wall. No radar purchase needed beyond the bench unit.
2. **Ask for the plan.** Finish 3.8 with one call by the user to a municipality and to the police partner: can an approved plan be had within an hour, and how often is it wrong? If yes, the radar only has to check a known plan, which needs far less than finding all walls. G: this may bring more than any filter. Cheapest test on simulated data: take the true plan, move or remove 1 of 10 walls, and see whether the scan finds which.
3. **Report only what is certain.** 99 % shown is out of reach with these scans by 30 to 40 dB. A tool that draws few walls at 1 % wrong and marks the rest "not known" is honest. The walls part has the best rule.
4. **Trace one H villa with 20 cm inner walls** after the check in section 5. It tells how much of any score depends on small, thin-walled houses. G: shown falls clearly.
5. **Change one outside thing between two walks** (gate open, foil on a window, foil on the garden wall) and keep what stays. The antenna would have to come back within about 0.3 mm for 29 dB, or stand still while the thing is switched (calculated). Cheapest test: two traces in one batch, antennas standing still.
6. **Decoy depths.** Run any detector at depths where no wall can stand and read the false share from there. This gives an honest limit for each house without the truth. Needs no new scan.
7. **Garden wall measured on site as third yardstick** (colour_third.py): 0.93 or better with 1 dB measuring error, but only with an assumed law, and it does not touch the 49 m of false lines that are not on the copy list.
8. **What are the 49 m of unnamed false lines on G502?** Trace their paths one by one as was done for 20 places of G501. Until they are named, every filter for known copies stops at 0.73 wrong.

Closed, do not repeat without new information: foam panel at 2 m, loudness slope, window edges, two witnesses, lines through the house, subtraction with predicted copies, frequency shape on hollow block, radio under 1.6 GHz, filters on line length.

## 7. Files

**Write-ups**
- docs/research/one-side/simulation_realism_2026-12-22.md: every fault, table and source in full.
- docs/research/problems/8_wall_behind_wall.md: tests on copies. Read the dated corrections at the end.
- docs/research/one-side/audit_v3.md: why the old version 3 scores were too kind.
- docs/research/one-side/real_villa_plans.csv: 13 real plans with links.
- docs/realism-master-list.md: 104 differences. docs/agents/2026-12-22/realism.md: my log.

**Simulator, first 12 characters of the sha256 at 16:14**

| File | sha256 |
|---|---|
| sim/walk.py | 3695db756221 |
| sim/walk_hollow.py | f1f09e8b065d |
| sim/edge_fix.py | 2095177fd3b2 |
| sim/ray_share.py | 58a9c6c460fd |
| sim/seam_rays.py | f1e20d22b4d1 |
| sim/seams.py | 3fb9111c7359 |
| sim/s_fix.py | 03fb5e1bd573 |
| sim/edge_mix.py | dfb3c68f8361 |
| sim/joints.py | 9550e0e02092 |
| sim/rim_pairs.py | 67fcaa771c19 |
| sim/hollow.py | 8084ff0a8c50 |
| sim/hollow_rims.py | 6268a1c52919 |
| sim/villa_wide.py | f301dd0cb34c |

Keep these as they are. A changed repair makes old and new scans unlike. sim/edge_tab.py is off and in reserve.

**Checks:** in sim/lab: scan_check.py, edge_all.py, edge_exact.py, edge_smooth.py, jiggle.py, field_cases.py, fdtd2.c, corner_table.py, ray_seeds.py, spec_cmp.py, depth_need.py, hollow_check.py, facet_sheet.py.

**Tests of this part:** in sim/lab: echo5.py, echo5b.py, echo5c.py, colour_real.py, colour_third.py, block_shape.py, block_nist.py, block_plaster.py, block_weight.py, wall_thick.py, wall_outer.py, own_body*.py, guess_walls.py, guess_things.py, big_plans.py, wide_check.py, edge_count.py, three_tests.py, witness_once.py, need_db.py, wall_table_ten.py, wall_table_peaks.py.

**Results:** results/oneside/{big_plans, big_plans_check_fixed, big_plans_check_grow, wall_thick, wall_outer, edge_count, three_tests_G502, witness_G502, witness_G503, need_db_G502}.txt; results/oneside/around/profile (small scans and edge tables); results/oneside/around/facet (edge tests); results/oneside/around/reality (stress tests of old scans); results/oneside/around/real4 (audit of version 3).

**Logs:** results/cpu_logs/reality_*.log and realism_*.log.

**Frozen by checksum:** results/oneside/around/profile/SUBTRACT_FROZEN.sha256, GARDEN_FROZEN.sha256, rule/PIECES_FROZEN.sha256, results/oneside/around/v11/shell_FROZEN.sha256, v8/small_foot_FROZEN.sha256, sim/lab/wall_foot_FROZEN.sha256. They belong to the walls and upper floor parts. own_body_rows.py was frozen by md5 b015f72fd75eb79e8d6c44e0329bdc80 and still matches.
