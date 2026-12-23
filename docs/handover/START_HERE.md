# Clew handover: read this first

Written 22 December 2026, from 16:13 on, by the AI that worked on Clew until then. The user asked to store everything, with the full trial and error record, so that another AI can take over. All paths are inside `/home/hex/Clew` unless they start with `/`.

## Paused, 23 December 2026, 20:16: start here

The owner paused Clew this evening and may continue later. No scan is running and the rented card is off. This section is newer than everything below it.

**Where it stands. All of it is simulated, for two people 20 m outside the garden wall.**
- Walls: three houses nobody had looked at were scored once. G901 passed, G902 and G903 failed. Two passes were needed, so the wall method is not good enough. Numbers in `README.md`.
- Walls upstairs are the best part: 48, 66 and 87 % shown, with 20, 37 and 45 % of the drawn line wrong (limit 30 %).
- Ground floor, doors, furniture and people do not work from 20 m.
- Checklist: 1,082 of 2,330 answers are ticked. A tick means a second reader checked the answer. It does not mean the radar works. Of the rest, about 700 need a simulation, 490 need real parts and 46 need a person's decision. To read the page: `cd docs/checklist && python3 -m http.server 8787`, then http://127.0.0.1:8787/problems.html

**What is known for sure, in simulation:** the longest false walls are the edge of the roof heard by way of the ground. The geometry gives their depth within 1.2 cm in 12 of 12 rows (`sim/lab/claude_roof_echo.py`).

**The test that was cut off: one tall pole.** Slide the antenna from 3.8 to 6.2 m and add the nine echoes. A wall stays at one distance, the roof echo moves about 46 cm, so it should smear out. The mark was written before the scans (end of `docs/debate/NIGHT.md`). The card was stopped after 14 minutes, before any scan was finished, so there is no result, good or bad.
To run it: put `c.sh` and `q2.py` from `docs/handover/restart/` in a work folder (correct the lock path inside `c.sh`), write `queue.txt` with the lines below for `G903 front`, `G903 back`, `G902 front` and `G902 back`, run `tools/colab/start_fast.sh <work folder>`, fetch with `tools/colab/fetch_new.sh`, then `python sim/lab/claude_tall_pole.py G903`. It uses paid units, so ask the owner first.
```
G903 front z38_44
G903 front z47_50
G903 front z53_56
G903 front z59_62
```
After that: compare upright and level waves (number 72 of the list). Bare ground sends level waves back 9 dB or more stronger than upright ones at this angle (calculated), and a flat wall should treat both alike.

**The biggest gap: nothing has been checked on a real wall.** The plan for that is `docs/handover/restart/plan_first_real_measurement.md`. It waits for three answers from the owner. Nobody transmits before the university and the regulator say yes.

**Also here:** `docs/handover/restart/METHODS_294.md`, the list of 294 ideas for finding walls.

**Not on GitHub:** the raw scans (`data/`, 7.4 GB, and part of `results/`) and papers by other people. They are too big or not ours to publish. Villas G401 to G440 are the final exam and stay closed. G901 to G903 have been seen now, so new unseen houses are needed for the next claim.

## 0. Newest state, 23 December 2026, 05:38: read this before the rest

The sections below were written on the afternoon of 22 December. That evening the user changed the setup: **two men or two drones about 20 m outside the garden wall**, about 22 m from the house. Every result from 1 m away is now only a test of the method.

**Nothing is finished. All numbers are simulated or calculated, and nothing has been bought.**

| Part, from 20 m | Result | Where |
|---|---|---|
| Walls, practice house G502 | west 0.35 of the walls shown, 0.21 of the lines wrong; street 0.30 and 0.23. The limit was chosen on this same house | `README.md`, `sim/lab/crane_far_v4.py` |
| Walls, second house G503, street, older scan | 0.18 shown, probably luck, and 0.73 wrong: failed | `docs/debate/claude_g503_count.txt` |
| Upstairs, G502 | 0.17 of the walls from the west, none from the street | `README.md` |
| People | from the 2.8 m pole a walking adult was noticed in 0 of 16 tries, from 6 m up in 2 of 16; a passer-by in the street sets it off too | `docs/debate/agents/ant/journey.md` |
| Furniture and doors | no; a sign that ranked 4 shut doors 0.87 on G502 gave 0.42 on 6 doors of G503, where 0.5 is chance | `docs/debate/agents/mole/items.md`, row P5.3.7 |
| Two antennas per man, walked past low and back high | works on G502, with 0.27 to 0.31 of the west lines wrong, over our limit of 0.26 | `docs/hardware.md` |

**Next step, and it needs the user's yes because it uses paid units:** start a rented Colab machine and scan G501, G504 and G505, which the wall rule has never seen, and G502 built without its inner walls. Run `tools/colab/far_restart.sh go`, then `tools/colab/claude_queue/watch.py` and `tools/autoscore_20m.sh`, then `sim/lab/claude_noin_score.py`. A new side passes with at least 30 % of its walls shown and at most 30 % of its lines wrong. Don't change the rule before that, and order no radios before a new house passes.

- What only the user can decide: `docs/debate/DECISIONS_FOR_HEX.md`.
- The raw scans are only on the user's laptop, and it is almost full. They need a USB disk.
- Before you call a problem solved, give it to a fresh checker: `docs/debate/audit/BRIEF.md`. About 3 in 10 of the old ticks failed that check.
- Villas G401 to G440 are the final exam. Don't open them.

## 1. What the user wants

Clew is a radar that maps the inside of a furnished two-floor UAE villa from outside: walls, rooms, doors, furniture and people. Police or rescue officers would use it before they go in. It should be cheap and better than the Camero Xaver 1000.

In the user's words:
- "i need by the morning a system that has the ability to picture the house from inside like it was captured fully by a 144p camera"
- "its not a priorerty for me to find if they are breathing or not, i just wanna make sure there is people there, and differeciat that it sa human not a shoe or a cat"
- "find we can have two drones or two guys walking around" (so all four sides may be scanned)

The pass mark is in `docs/prompt-99.md` and must not be softened: 99 % for walls, doors, furniture and people, on at least 40 new villas, each scored once. The user wants the picture in `app/villa.html` to look like a cutaway doll's house.

## 2. Where it stands

**Nothing is near 99 %. No radar has been built and nothing has been bought. Every number here is simulated or calculated.**

| Part | Latest number | Cases | Status |
|---|---|---|---|
| Walls, ground floor | 0.138 of the wall shown, 0.072 of the drawn metres wrong. In two of the four villas nothing was drawn | G502 to G505, 208.3 m, each villa left out in turn, no clutter, no damp | frozen rule, run once at 14:09 on 22 Dec (`results/oneside/around/v8/score_G502_G505.txt`). Practice villas, so no final test. **The low wrong share was luck:** the same rule refitted five times on random sets of walls showed 0.100 on average with 0.479 wrong (from 0 to 0.84). Quote both together |
| Walls, newest method | 0.16 shown with half of the drawn metres wrong, 0.13 with a fifth wrong | G502, four sides, the visible outside removed | failed its own mark (0.30 and 0.15), closed at 16:10 on 22 Dec |
| Walls, upper floor | no valid number | | the older 84.1 % is from the faulty simulator |
| Doors | no valid number | | test ready to start, see `parts/doors_and_furniture.md` |
| Furniture | no valid number | | the older 46.5 % is from the faulty simulator |
| People | 88 of 324 found (27 %): standing 73 of 109, sitting 12 of 107, lying 3 of 108 | 108 floors of G501 and G502 | with the measured movement model. Both were working villas, and the edges of wood in these scans were still 4 to 11 dB too strong |
| False people | 21 marks in 54 houses (0.39 per house) | same run | needed: 0.01 |
| Cat called a person | on 1 of 108 floors | same run | needed: 1 of 100 houses |

**Do not quote `results/oneside/around/table99.py` as the present state.** It prints 81.3 %, 84.1 %, 46.5 % and 78.5 %. Those scores were made before the simulator was repaired on 22 December. The repairs added real echoes that the old scans had lost, and with them many false lines.

## 3. Why the walls fail

1. The outside of the house makes many echoes that arrive as late as an inner wall would: the garden wall, the neighbour, the ground, and the outer wall bouncing twice. On G502 and G503 there are 5 to 6 metres of false line for each metre of true line.
2. To draw 30 % of the walls with half of the drawn metres wrong, everything else must fall by 30 dB. For 60 % shown with 16 % wrong it must fall by 40 dB. At 90 % shown no level is enough with the present antenna rows (`results/oneside/need_db_G502.txt`, calculated from the simulated scan with the truth known).
3. With the outside removed perfectly, 0.57 of the 27.6 m of inner wall in G502 is heard from any side at 10 dB or more. So 43 % of the metres have no clear echo in these rows. This is one villa.

This suggests that better filters on these scans will not reach the goal. The scan or the question has to change.

## 4. My mistakes, so that you don't repeat them

- I tried about ten filters on the same echoes in one day, although the user's prompt says to change the method after two failures.
- I scored rules for days on a simulator that had serious faults. Test the simulator first against cases with a known answer.
- I taught rules with labels that only said "a wall stands near this depth". In G501 to G505, 1725 pieces lie within 0.20 m of a true wall, and 1704 lie within 0.20 m of the same walls moved by 2.5 m. So most of those labels were chance hits.
- I let six agents wait for one graphics card.
- I told the user the wall scores were too kind because of the wall model. That was wrong, and I corrected it the same day.
- The first run of the house plan test dropped 200 of its 201 rivals through a bug and looked like a success. Check a surprising success first.
- The user saw many partial numbers and long messages, and hardly any pictures of the house.

The older ledger is `docs/research/audit/MISTAKES.md`.

## 5. Trial and error, part by part

| File | What it covers |
|---|---|
| `parts/history_before_2026-12-22.md` | from the start of the project to 21 December |
| `parts/simulator_and_realism.md` | how the simulator runs, every fault found, what real houses look like |
| `parts/walls_ground_floor.md` | every wall method on the ground floor |
| `parts/upper_floor_and_false_echoes.md` | upper floor, and where the false spots come from |
| `parts/doors_and_furniture.md` | doors and furniture |
| `parts/people.md` | people, cat, shoe |
| `parts/page.md` | the page the user looks at |
| `memory/` | my working notes on traps, machines and the user's preferences |

Raw logs with clock times are in `docs/agents/2026-12-22/`. Notes on each problem, with the papers read, are in `docs/research/problems/`.

## 6. Ideas still open, best first

This order is my own judgement. Nothing in this list has passed a test.

1. **Start from a known house plan.** Many UAE villas are repeated types. The radar then only picks the plan that fits and checks for changes. Code: `sim/lab/plan_library.py`. Simulated, the true plan against 201 wrong ones, raw scans: place 21 in G501, 1 in G502, 128 in G503, 20 in G504, 98 in G505. With the visible outside removed (G502, four sides, frame and blocks known) it is first by 0.1 dB, which is too little to count as a pass. Next test: remove the outside in G503, where the raw scan fails.
   Dubai Municipality lists a service for copies of the engineering drawings of a building (https://www.dm.gov.ae/?p=396430). Whether police can get them, and how fast, was not found. How often owners change inner walls was not found either (`parts/simulator_and_realism.md`, 3.8).
   **The user has to decide whether a plan may be used.** Their rule so far is to draw only what the radar found. I asked at about 16:08 on 22 December and have no answer.
2. **Use the house's own Wi-Fi router to find people.** Its signal crosses the outer wall once, while a radar's crosses it twice. My calculation gives 7 to 22 dB of gain through dry hollow block at equal power and bandwidth. Sitting people miss about 12 dB and lying people about 17 dB. Not simulated. It fails without power, and I have not calculated how well it places a person.
3. **Leave units behind.** Small units that stay for an hour raise sitting people from about 0.19 to between 0.27 and 0.42 (calculated, see `parts/people.md`).
4. **Put a sensor inside**, such as a camera or radar ball thrown through a window. Not studied. It may be the only way to a real picture.
5. **Measure one real wall.** No simulated number has been checked against hardware. The parts list is in `docs/research/one-side/G_buy_list.md`. The user decides about buying.

Each part file has its own longer list in its section 6. The one ready test that costs no new scan is the doorway test: `tools/colab/doors_frozen_test.sh`, described in `parts/doors_and_furniture.md`, section 5. Unpack the raw scans first.

## 7. How to run things

- Python: `/home/hex/Clew/.venv/bin/python -W ignore`. If `.venv` is empty, rebuild it with the line in `tools/requirements.txt`.
- One villa: `HARD=1 VILLA=G502 SIDE=west PYTHONPATH=sim:sim/lab OMP_NUM_THREADS=1 nice -n 19 taskset -c 0-2 .venv/bin/python -W ignore <script>`
- Villas G501 to G505 have been used for learning. G506 to G540 are unscanned practice villas. G901, G902 and G903 are the unseen houses for a first honest look: don't open or pool them. **G401 to G440 are the final test. They have not been scanned, no rule was tuned on them, and they may be scored only once** (`docs/research/one-side/test_protocol_99.md`).
- Raw scans of the older villas: `data/oneside` (4.9 GB). Raw scans of G501 to G505, made with the repaired simulator: `data/oneside/colab_home/raw501.tgz` to `raw505.tgz`, explained in `ARCHIVES.md`. Maps: `results/oneside/around/profile` (even wall) and `profile_hollow` (hollow block). Never mix them with scans made before the repairs. The marks to check are in `parts/simulator_and_realism.md`.
- Google Colab: `tools/colab/` with `start.sh`, `jobs.py`, `pull.sh`. The list of waiting scans is `tools/colab/queues/villas.txt`. The machine was stopped on 22 December after everything was copied home. `start.sh` opens a new one, which costs compute units. The user allowed this for the next AI on 22 December. Give it your own job list, because `tools/colab/jobs.txt` starts a long queue.
- A villa takes about 55 minutes on the Colab card (measured).
- The lab PCs are out of use. The user wants only the Colab GPU and this laptop. Older logs still mention them.

## 8. Rules the user set

- Never add an AI's name to a commit, a pull request or the list of contributors. Ask before committing. Never push without being asked.
- Don't buy, publish or send anything outside without asking.
- Never invent a result. Mark guesses as guesses.
- Use at most 3 cores on the laptop, and keep 1.2 GB of disk free.
- Short answers in plain words, result first. No long dashes and no hype.
- Figures: Times, white background, strong colours, nothing touching. Draw the real object with the data on it.
- Tell the user at once when a step is blocked. The list is `OPEN.md`.
- Don't delete `results/oneside/around/profile_own2` or `profile_own3` without the user's word.
- `docs/research/one-side/simulation_realism_2026-12-22.md` holds a link with a private person's name in it (the bill of quantities of a villa in Dubai). Remove the link before the file goes to anyone else.
- `results/figures/progress/big_plans_overlay.png` holds a developer's drawings. Own use only.
- The folder `~/clew-structural` on PC 1 belongs to another AI's work. Leave it alone.

## 9. What waits for the user

- Whether a known house plan may be used (section 6, idea 1).
- Three PDFs that block automatic readers: https://tuprints.ulb.tu-darmstadt.de/5245/ , https://hal.science/hal-03340638v1/document , https://trepo.tuni.fi/bitstream/10024/129666/1/Impact_of_Concrete_Moisture_on_Radio_Propagation_2019.pdf
- Nothing of the work since 8c91339 is committed to git. It exists only on this laptop.
