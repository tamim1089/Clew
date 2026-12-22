# Brief for the 99 % run, written 2026-12-22 07:27 by the lead. It replaces the machine rules and the order of BRIEF.md; the facts there still hold.

## Goal
The user's file docs/prompt-99.md is the task. Read it in full first: what 99 % means, the fix order, how to attack a weakness, honesty.
The user's words: "all these weakneses are ... horrible they all must be fixed", "i want an accuracy of 99% and i dont give a ... what amout of search and papers and running on the gpu and expeirmneting it would take".
The definitions of 99 % stay as they are. A number under 99 % is written down as not reached.

## Facts (simulated, checked by the lead against the files)
- Ceiling, ground floor walls (results/oneside/around/ceiling/walls.py): G47 to G54 87 % drawn, 13 % missed with an echo in the soft maps, 1 % with none. G111 to G120 77 % drawn, 17 % missed with an echo, 6 % with none (nearly all in damp G112, plus blind depths in G120). So the walls are mostly a rule problem. "Echo" means above the 95 % point of places without a wall, per metre.
- Wall version 4 on G47 to G54: 0.884 shown, 34.2 of 310 m wrong. Version 3 with tidy: 0.859, 32.3 of 305 m. Practice had promised 0.913 and 0.018: too closely tuned.
- Cutting lines where they cross and asking 20 evidence per metre of each piece: practice 38.9 to 22.1 m wrong, G47 to G54 31.9 to 26.3 m.
- Clutter that stands at fixed places in the house (stress.py effect "house"), G42, version 4: 1 % 0 m wrong, 3 % 1.0 m, 10 % 11.1 m. With results/oneside/around/reality/nearside2.py: 0, 0 and 1.9 m. Version 3 with tidy: 0, 6.1 and 45.1 m.
- Garden wall at 2.5 m: 55.5 of 156.7 m wrong. Windows and neighbours: false marks 0 to 31 % in G101, 2 to 59 % in G102.
- People: docs/agents/2026-12-22/people.md. Doors and furniture: things4. Upper floor: 0.680 shown, 0.059 false on G101 to G109.

## Machines (new, use them)
The Colab machine has 12 cores, 49 GB free memory, 226 GB free disk and every raw scan of tonight in /content/clew/data/oneside. The laptop has 3 cores and 2 GB free disk.
- Maps make themselves: each finished scan gets a strict and a soft map on Colab in about 12 s, and they come home to data/colab_sides (or data/colab) and data/err/soft0. Checked: the same marks as the laptop's maps. Do not fetch raw scans and do not run err_sides.sh or surface_spray.py on the laptop.
- Your own heavy work goes there too: `tools/colab/job.sh <you>_<what>.sh <code files>` (read its head). Split big work into several scripts; 7 workers run them. Results written under /content/out/results/oneside/... come home by themselves.
- Scans: `tools/colab/queue.sh <your list> "west G501" ...`. The machine takes one job from each list in turn. Never edit tools/colab/jobs.txt or another agent's list. Delete jobs from your list that you no longer need ("replace").
- Laptop: short work only (under 2 minutes), at most one process each: `OMP_NUM_THREADS=1 taskset -c 0-2 nice -n 10`.
- Stop only programs you started, by process id.

## Villas
- G41 to G120 and G301 to G306 are used up: practice from now on. Keep a third of them out of each tuning round and report the left-out number.
- G501 to G540: practice villas with everything realistic (garden wall 1.5 to 4 m per side, windows, neighbours, walls close together, damp, ducts). The reality agent builds this generator first.
- G401 to G440: the final test, same generator. Nobody opens, maps by eye or tunes on them. The lead scores them once, with frozen rules.
- If you fit something with the simulator, test it with other settings (roughness, both wall faces, antenna errors, clutter), so that the simulator does not grade itself.

## How to work
1. Ceiling first for your part: sort the misses into "echo there, rule missed it" and "no echo". Write the share.
2. Look at the raw data of three failures before a rule.
3. Read three full papers or patents on that failure, with the link and the number you use. Ten ideas from five distant fields, test the cheapest within 20 minutes, prediction first.
4. Two failures: change the method.
5. Load a skill right before the step that needs it (list in docs/prompt-99.md) and write one line on what it changed.
6. Write to your log after each result, with the time from `date`. Notes for the others go in the log too.
Do not buy, publish, commit or push. No other agents. Tell the lead at once if something is blocked.

## Report
Hand back when your part has a frozen rule with a left-out number, or when you are stuck after two changed methods. Ten lines at most: ceiling, best left-out number, distance to 99 %, what failed, what you need, files. Say what you did not check.

## Added 07:35: the new villas (G401 and up, sim/villa_real.py by the reality agent)
- Do not queue G5xx scans until the reality agent has confirmed the first scan and map in its log (docs/agents/2026-12-22/realism.md).
- For every rule: V.GAPS[side] is the garden wall distance of that side, V.DIST the antenna distance from the house, V.OUT everything an officer can measure outside. The constants 2.0 and 1.8 are wrong for these villas. They sit in plan4.GAP, lines.TRIPS and NEAR, the learned background table, things.REVG. Your new rule must read the distances from the villa.
- Scripts that add their own garden walls must skip that when V.OUT is set (through.py, people_v3_paths.py, up4_ground.py).
- Contents: about 9 ground walls and 54 m of inner wall per villa, corridors 1.0 to 1.5 m, closets 0.6 to 0.9 m, windows on 60 % of the sides, neighbour house on 75 % of the sides, damp 0 to 6 dB, 70 % of the pieces against walls. New classes: kitchen, cabinet, chair. No scan names ending in "real": the plain scan has it all.
- ctl.sh on Colab belongs to the lead. Use tools/colab/job.sh for commands of your own.

## Added 07:43: new villas are open for scans
The reality agent confirmed the first scan (west G501) and its map. All lists now start with G501 to G510: plain and foot (reality list), low (doors list), up and upfoot (damp list), corridors G305 and G306 (walls list). I took the old upfoot scans of G111 to G120 out, because every part has to work on the new villas anyway. The old strict filter keeps almost none of the marks in the new villas, so start from the soft maps. One scan of a new villa takes about 300 s now; faster scan code is in test. sim/villa_real.py is frozen. Rules for the one-time test: docs/research/one-side/test_protocol_99.md.

## Added 07:46: the Colab machine will be replaced at 08:03
All 12 cores and the graphics memory are full, and one scan of a new villa takes 150 to 400 s. At 08:03 I stop this machine and ask for a G4 machine (about 48 cores, 176 GB memory, 96 GB graphics memory by reports of other users). If there is none, we get the same kind as now again. Everything on the old disk is gone after that, also all raw scans.
- By 08:02: put every result you need under /content/out/data or /content/out/results (it comes home by itself, keep it under 150 MB per agent). Do not start jobs that need longer than that.
- Code: only what lies in sim/, sim/lab/ and tools/colab/ on the laptop is sent to the new machine. Copy your latest versions there.
- Tell me in one line which OLDER scans you still need; they are traced again first (minutes on the bigger machine). New villas G501 to G510 come by themselves. Traces are not exactly repeatable: compare old and new results only within the new set.
- The maps already at home stay (data/colab_sides, data/err/soft0).

## Added 07:49: laptop Python
A clean-up for disk space (run by the user at 07:47) removed .venv. It is rebuilt: Python 3.12, sionna-rt 2.2.1, drjit 1.5.0, mitsuba 3.9.1, numpy 2.5.5, scipy 1.18.1, scikit-learn, matplotlib, h5py. No torch on the laptop: train on Colab. Package list and the rebuild command: tools/requirements.txt.

## Added 08:00: no Colab machine for now
The old machine is gone and Google has no L4 or G4 free (503 since 07:56). A loop keeps asking. Do not start sessions yourself. Put new jobs in tools/colab as before; you get a message when a machine is up. Until then: reading, code, small tests on the laptop (one core each).

## Added 08:13: the simulator's edge echo had the wrong sign, corrected. READ THIS
Sionna RT 2.2.1 gives the mirror part of an edge echo the wrong sign. Next to an edge the total was 1.43 where theory says 0.52, and a table edge or door edge came back about 24 dB too strong. After the correction (sim/edge_fix.py, on by default, EDGE_FIX=0 = old) the edge test agrees with theory within 0.04; door edge 0.04 x 2 m at 3 m: -15.4 dB, theory -19.4, before +5.7. Tests: results/oneside/around/facet/*.txt, sim/lab/facet_sheet.py, facet_sign.py, facet_edges.py. Faces under about 0.2 m are still 4 to 16 dB too strong (more when an edge is not hit by a ray).
- ALL scans before 08:13 used the wrong edges: old villas, tonight's tables, every learned rule. Large walls hardly change; door edges, furniture and clutter do.
- G501 is scanned again. Its first maps are in data/old_edges/ as the "before" picture. Do not mix them with new ones.
- Rescans of older villas (G41 to G306) come home to data/fix/{colab_sides,colab,err/soft0,err/real_soft}, new villas (G401 to G440, G501 on) to the usual folders.
- Do not train or pick settings on old scans and new scans together without saying so. Each result names the edge formula.
- Damp loss over frequency: law stays, slope 0.268. Moist adobe measured 0.23 (0.15 to 0.27, 9 rows, calculated from table 2 of https://www.mdpi.com/2072-4292/16/18/3445). Damp hollow block: no usable measurement found, slope and size stay estimates.

## Added 08:28: maps were late, and the edge correction is confirmed
- From 08:14 to 08:26 the Colab farm made no maps because of my mistake in tools/colab/farm.py (one name used twice). Repaired. A score of G501 from before 08:30 may rest on missing sides: count the maps first, 20 kinds per villa.
- sim/edge_fix.py agrees with the exact half plane solution (mean error 0.039 and 0.004, library 0.110 and 0.126). Details in docs/research/one-side/simulation_realism_2026-12-22.md.
- Wood and plasterboard sheets still have a wrong straight-through part. G501 west and east are traced once with the full weights. If marks at doorways or furniture change by more than 10 %, all scans switch. Until that is decided, freeze nothing for doors and furniture.

## Added 08:46: two more simulator faults and a new way of walking. ALL maps so far are out of date
- Too few rays got through walls. At each wall a ray goes through or bounces at random by power; with 200,000 rays only 18 of about 2,300 paths at G501 back touch inner walls or furniture (about 700 with 50 times the rays), and the clean echo of the hallway wall is missing. sim/ray_share.py (loaded in walk.run_window, RAY_SHARE=0 = library) gives through and back equal shares; path strengths stay the same (middle difference 0.000 dB on matched paths).
- Every seam between flat pieces of a wall echoes like a free edge (found by the reality agent, sim/lab/edge_seam.py). sim/seams.py is being written. No scan starts before it is in.
- Way of walking from now on: back to the garden wall, antennas 0.25 m in front of it, on each side its own distance: V.DISTS[side], environment SIDE=west|east|back|front. Test on G501 back (simulated, heights 2.0 to 2.3 m): strength of the first garden wall copy at 1.11 m falls from 297 to 30, the second at 2.87 m stays (277 and 293). Code that uses V.DIST for the ground line or for copies must take the distance of its side.
- A better shielded antenna (35 dB to the back in place of 20) cuts all marks from 0.3 to 5.6 m by 39 % (3342 to 2053), but the second copy stays. Final scans keep 20 dB, because that is what a cheap antenna does.
- G501 maps with few rays are in data/few_rays/ as "before". data/colab_sides, data/colab and data/err/soft0 get only new maps for G501 on. Old villas (G41 to G306) are not scanned again unless one of you gives a reason; the new villas are the test.
