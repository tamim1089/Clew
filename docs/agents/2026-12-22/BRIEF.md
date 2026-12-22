# Clew, night of 2026-12-22: shared brief for the six agents. Read all of it before you act.

## The goal, in the owner's words
"i need by the morning a system that has the ability to picture the house from inside like it was captured fully by a 144p camera."
"pick the best, its not a priorerty for me to find if they are breathing or not, i just wanna make sure there is people there, and differeciate that it sa human not a shoe or a cat"
Police officers map a furnished UAE villa from outside with cheap radar before they go in: walls, rooms, doors, furniture, people, two floors. Two people or drones can walk around all four sides.
app/villa.html must look as close as possible to a furnished cutaway villa, using only what the radar really found. The night ends at 08:00.

## Where things stand (all simulated, 05:58)
- Method: Sionna RT traces of generated hard villas (sim/villa_hard.py), radar 1.6 to 4.8 GHz walked 1.8 m from each wall, antennas at several heights. Each scan becomes a "strict" map (all filters on, data/colab_sides)
  and a "soft" map (filters off, data/err/soft0). Version 3 (sim/lab/lines.py) adds evidence along whole wall lines on the soft maps against a learned background.
- Walls, ground floor, ten new villas G111 to G120, scored once: 0.803 shown (version 2: 0.485), false marks 0.105 (predicted under 0.08, failed). Worst G112 0.41 (6.0 dB damp walls). Damp villas 0.72, dry 0.86.
- Wrong long lines: G114's is a real metal air duct above the ceiling, removed by floor_check.py (a wall reaches the floor). G119's (own depth 4.29 m from the back, real wall at 3.30 m) is not explained.
- tidy.py: good on 21 villas, failed its predictions on G116 to G120.
- Upper floor (lines_up.py): practice 0.842 shown, 0.034 false. First tests G101 0.09 (5.1 dB damp), G102 0.90. The rest arrives through tools/after_maps.sh into results/oneside/around/v3/<villa>.up3 (old rule: .up2).
- Open doorways (open_doors.py): practice 9 of 21 found, 10 of 13 marks right. Shut wooden doors echo within a few dB of wall and are not looked for. Test on G111 to G120 waits for their door-height scans.
- Furniture (things.py, things_fit.py): left-out practice villas 56 of 143 pieces, 0.68 of the blocks right, chance 0.16. Test on G111 to G120 is running.
- People (people_wsep.py, weighted by breathing rate): three people, a cat and a shoe in the house, 60 s per place, old detector 23 of 54 people found, 2 false people in 18 houses, cat called a person 1 of 18.
  Missed people are 2 to 3 dB short. Motion model is our assumption; the shoe is silent by construction.
- Notes with every result and dead end: docs/research/one-side/four_sides_2026-12-22.md. Predictions: results/oneside/around/**/PREDICTIONS*.md. Read the ones that touch your job.

## How to think
Measure the real thing first, one step at a time. Look at the raw data of a few failures before you write a rule (that is how the filters, the duct and the open doors were found tonight).
At each wall you hit, find 3 ways around it from 3 different fields and test the cheapest within 20 minutes. Keep it only if the numbers improve. If something fails twice, change the method.
Load the skills named in your job with the Skill tool when that step starts. Load no others for show.

## Honesty
- Never invent a result, and never draw something the radar did not find. Every number carries its status (simulated) and its count.
- Tune on practice villas only. Freeze (sha256), write predictions with the time into a PREDICTIONS file, THEN open new villas, and score each once. Report failed predictions as failed.
- Practice for ground walls: G41 to G46, G101 to G120 (all opened now). Fresh: G47 to G60. An idea that fails is a result: write it down.

## Shared machine rules
- Laptop: 3 cores in all for everybody. Every heavy command goes through `tools/slot.sh <command>`, one process per call; run independent ones side by side and they queue by themselves. No other cores, no servers left running.
  No foreground command over about 10 s: use background runs. Make each script finish in about a minute. Memory is tight: no process over 2 GB. Disk has 2.3 GB free: delete your own scratch, and only your own.
- Python: `.venv/bin/python -W ignore`, with `HARD=1 VILLA=Gxx PYTHONPATH=sim:sim/lab`. Street maps are in data/pc1 for G41 to G60 and data/colab for G101 on. The shell is zsh: no word splitting of variables.
- GPU: one Colab session `clew` (L4), queue in tools/colab/jobs.txt (`<side><kind> <villa>`, kinds: none, foot, low, up, real). Move jobs up with `tools/colab/add_jobs.sh "west G47" ...`, only what your next test needs. Never start, stop or restart the session or
  the runner. To run your own GPU script on the machine: hold `flock /tmp/clew_ctl.lock` while you upload it to /content/ctl.sh and read /content/logs/ctl.log. Scans are fetched, mapped and scored by the lead's background scripts.
- The lead's running jobs, do not duplicate or stop: tools/colab/supervise.sh, tools/colab_maps_sides.sh, tools/score_sides.sh, tools/people_sides.sh, tools/after_maps.sh, tools/people_w.sh, tools/export_all.sh.
- Frozen, read only: sim/lab/{lines,house_plan,house_plan2,house_plan3,lines_up,tidy,open_doors,things,things_fit,floor_check}.py, results/oneside/around/v2, v3. To change a rule, copy it to a new file. Write only the files your job names. Others work next to you.
- Do not commit, push, publish, buy, or send project files to any service other than the Colab session. Do not contact the two lab PCs. Stop only programs you started, by id. Never put the owner's name or email in a web request.
- Do not start other agents.

## Writing
Plain short words. No em or en dashes, no emoji, no slogans. Log as you go in docs/agents/2026-12-22/<your job>.md: time from `date`, what you tried, the number, keep or drop. Write each result down before you start the next step.
Stop at 07:20 at the latest. Your last message to the lead: at most 15 lines, with the best result, test or practice, how many villas, files to use, what failed, and what is still open.
2026-12-22 07:03 deleted 40 raw street scans of G81 to G100 (walk_A_bnd_h_boom/pole), their maps stay in data/colab; scans can be traced again
