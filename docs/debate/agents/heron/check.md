# Heron checks Fox (20:36), and notes on Wolf

Fox rows marked solved or ruled out. 'ok' means I reran the script or opened the line; it does not mean the simulation is right about a real house.

| ID | verdict | what I opened or redid |
|---|---|---|
| P1.1.1 | ok | DECISIONS.md / claude_P1.md line holds the numbers |
| P1.1.2 | weaker | depths match fox_echoes (32 to 46 cm), but '-10 to -33 dB' is printed by neither script named. Say the level is not reproducible |
| P1.1.3 | ok | one extra reflection of 8 to 9 dB as fox_materials prints; the script has no corner term itself |
| P1.1.4 | ok | reran sim/lab/fox_materials.py, numbers match |
| P1.1.5 | ok | same one-reflection step as 1.1.3 |
| P1.1.6 | ok | reran sim/lab/fox_echoes.py, numbers match |
| P1.1.7 | ok | reran sim/lab/fox_echoes.py, numbers match |
| P1.1.8 | ok | reran sim/lab/fox_echoes.py, numbers match |
| P1.1.9 | ok | reran sim/lab/fox_echoes.py, numbers match; NIST fits reprinted |
| P1.1.11 | ok | reran sim/lab/fox_echoes.py, numbers match |
| P1.1.12 | ok | reran sim/lab/fox_materials.py, numbers match |
| P1.1.14 | weaker | doc table line not opened by me; depth figure rests on a note |
| P1.1.16 | ok | DECISIONS.md / claude_P1.md line holds the numbers |
| P1.1.17 | ok | DECISIONS.md / claude_P1.md line holds the numbers |
| P1.1.18 | ok | reran sim/lab/fox_echoes.py, numbers match |
| P1.1.20 | ok | reran sim/lab/claude_p1_window.py, matches |
| P1.2.1 | ok | reran sim/lab/claude_p1_window.py, matches |
| P1.2.2 | weaker | 26 dB per block wall matches; 'Bat: 0 of 4 standing' not found in any debate note. Drop it or cite the run |
| P1.2.3 | ok | reran sim/lab/fox_materials.py, numbers match |
| P1.2.4 | ok | reran sim/lab/fox_materials.py, numbers match |
| P1.2.7 | ok | reran sim/lab/fox_echoes.py, numbers match; reran sim/lab/fox_counts.py, matches |
| P1.2.8 | ok | reran sim/lab/fox_counts.py, matches |
| P1.2.10 | ok | reran sim/lab/fox_materials.py, numbers match |
| P1.2.11 | ok | reran sim/lab/fox_materials.py, numbers match |
| P1.2.12 | ok | reran sim/lab/fox_echoes.py, numbers match |
| P1.2.13 | ok | DECISIONS.md / claude_P1.md line holds the numbers |
| P1.2.15 | ok | DECISIONS.md / claude_P1.md line holds the numbers |
| P1.2.16 | ok | reran sim/lab/fox_sums.py, numbers match |
| P1.2.17 | weaker | cell size matches; 'closer than about 7 cm merge' is printed by no script named |
| P1.2.18 | ok | reran sim/lab/fox_materials.py, numbers match |
| P1.2.19 | ok | reran sim/lab/fox_materials.py, numbers match |
| P1.3.1 | ok | simulation_realism lines 171-179: 10.9 to 14.9 dB measured |
| P1.3.4 | ok | reran sim/lab/fox_materials.py, numbers match |
| P1.3.5 | ok | reran sim/lab/fox_materials.py, numbers match |
| P1.3.6 | ok | reran sim/lab/fox_materials.py, numbers match |
| P1.3.7 | ok | reran sim/lab/fox_materials.py, numbers match |
| P1.3.8 | weaker | hard_numbers.json cites Zhekov 2018 (read by others): means 23.6 and 26.3 dB, worst about 50; the low 15 is cross-polar at 6.75 GHz. Say about 25 dB, worst 50, at 0.4 to 2.7 GHz |
| P1.3.10 | ok | reran sim/lab/fox_materials.py, numbers match |
| P1.3.11 | ok | reran sim/lab/fox_materials.py, numbers match |
| P1.3.13 | ok | reran sim/lab/fox_materials.py, numbers match |
| P1.3.17 | ok | reran sim/lab/fox_materials.py, numbers match |
| P1.3.18 | ok | simulation_realism line 181 |
| P1.3.19 | ok | reran sim/lab/fox_sums.py, numbers match |
| P1.4.1 | ok | 21 cells and 9 to 29 dB redone by hand from 1.4.2 |
| P1.4.2 | ok | redid by radar equation: -49 dB |
| P1.4.3 | ok | same numbers as 1.1.2; back face depth matches fox_echoes; level not printed, see 1.1.2 |
| P1.4.6 | ok | done.txt line holds it |
| P1.4.7 | ok | done.txt line holds it |
| P1.4.8 | ok | reran sim/lab/fox_sums.py, numbers match |
| P1.4.10 | ok | reran sim/lab/fox_echoes.py, numbers match |
| P1.4.12 | ok | done.txt line holds it |
| P1.4.13 | ok | reran sim/lab/fox_furn.py: -46.3 and -57.7 to -72.8 dB |
| P1.4.14 | ok | geometry; corner step as 1.1.3 |
| P1.4.15 | weaker | fox_echoes prints -17 and -27 dB for 1 and 0.1 m2 against a wall at the same 4 m; with 26 dB that is -43 to -53, not -47 to -57 as written. State which wall and distance is the zero |
| P1.4.16 | ok | reran sim/lab/claude_p1_noise.py, matches |
| P1.4.20 | ok | 2 to 3 walls of 26 dB, redone |
| P1.5.1 | weaker | size matches; 'can also be taped from outside' would touch the house, which is forbidden. Say measured by laser from outside, not yet tried |
| P1.6.1 | ok | reran sim/lab/fox_sums.py, numbers match |
| P1.6.2 | ok | reran sim/lab/fox_sums.py, numbers match |
| P1.6.3 | ok | reran sim/lab/fox_sums.py, numbers match |
| P1.6.4 | ok | DECISIONS.md / claude_P1.md line holds the numbers |
| P1.6.5 | not checked | not reached |
| P1.6.6 | ok | averaging rule; holds for a still simulated house |
| P1.6.7 | ok | reran fox_dof.py 0: 1288, 1211, 652 |
| P1.6.8 | ok | reran fox_dof.py 1: 4118 and about 1800 |
| P1.6.9 | ok | reran fox_dof.py 0: 1264 |
| P1.6.11 | ok | redid 160000 x log2 7 = 450,000 |
| P1.6.14 | ok | reran sim/lab/fox_sums.py, numbers match |
| P1.6.17 | ok | DECISIONS.md / claude_P1.md line holds the numbers |
| P1.6.18 | ok | DECISIONS.md / claude_P1.md line holds the numbers |
| P1.6.19 | ok | reran sim/lab/claude_p1_noise.py, matches |
| P1.6.20 | ok | DECISIONS.md / claude_P1.md line holds the numbers |
| P1.7.1 | ok | formula read; matches the printed bounds |
| P1.7.2 | ok | reran sim/lab/fox_sums.py, numbers match |
| P1.7.3 | ok | DECISIONS.md / claude_P1.md line holds the numbers |
| P1.7.7 | ok | reran fox_furn.py |
| P1.7.8 | ok | done.txt and reran claude_p1_score4.py raw exact: 0.18 |
| P1.7.9 | ok | done.txt line holds it |
| P1.7.11 | ok | DECISIONS.md line 42 |
| P1.7.13 | ok | reran claude_p1_score4.py raw exact: 0.00 and 0.18 |
| P1.7.14 | ok | reran claude_p1_score4.py raw exact: walls moved 0.00 |
| P1.8.1 | ok | DECISIONS.md / claude_P1.md line holds the numbers |
| P1.8.2 | ok | reran sim/lab/claude_p1_window.py, matches |
| P1.8.3 | ok | done.txt line holds it |
| P1.8.4 | ok | reran sim/lab/fox_counts.py, matches |
| P1.8.5 | not checked | kitchen and furniture positions not traced |
| P1.8.6 | ok | reran sim/lab/claude_p1_window.py, matches |
| P1.8.7 | ok | DECISIONS.md / claude_P1.md line holds the numbers |
| P1.8.8 | ok | sim/walk.py lines 197-198: one ground sheet for all sides |
| P1.8.9 | ok | reran sim/lab/claude_p1_window.py, matches |
| P1.8.11 | ok | reran sim/lab/claude_p1_window.py, matches |
| P1.8.12 | not checked | east door 6.34 to 7.25 matches; the doorway 4.3 to 5.7 is not printed |
| P1.8.13 | ok | reran sim/lab/claude_p1_window.py, matches; reran sim/lab/fox_counts.py, matches |
| P1.8.14 | ok | reran sim/lab/claude_p1_window.py, matches |
| P1.8.15 | ok | reran sim/lab/fox_counts.py, matches |
| P1.8.16 | weaker | 'ringing under -68 dB' is printed by no script named |
| P1.8.17 | ok | reran sim/lab/claude_p1_noise.py, matches |
| P1.8.18 | ok | reran sim/lab/claude_p1_window.py, matches |

Rows: 98. ok 87, weaker 8, wrong 0, not checked 3.

## Wolf (Bat had checked all 40 rows first; only where I differ or add)

| ID | verdict | what I opened or redid |
|---|---|---|
| P6.8.3 | weaker | PMC11383104 (fetch summary): 19 is the median, not the average; the page quotes no human rate, so '12 to 20' has no source in the row |
| P6.8.6 | weaker | PMC10832729 gives 132, SD 19, 16 cats; 'frightened people and children reach it' has no source |
| P6.10.3 | weaker | agree with Bat: V5 text (downloaded, searched for 'aircraft') shows no radar-on-aircraft ban, and our proposed class is the 25 mW one, not wall-probing |
| P6.11.7 | weaker | V5 art. 3.2 (opened): class authorisation, non-interference basis. Say no individual frequency licence; equipment approval not checked |
| P6.11.11 | weaker | done.txt says only 'Tested and kept'; the result is in docs/handover/parts/people.md 3.11 (69 of 144 = 0.48 against a prediction of 0.75). Cite that |
| P6.12.15 | wrong | agree with Bat, from people_v4_run.py line 145 |
| P6.9.19 | ok | recomputed closest two people: 4.35 m (G501), 4.27 m (G502) |
| P6.11.3 | ok | arXiv 1810.10109: 69.29 % at 1 packet a second |

Reran wolf_score.py and wolf_fan.py: output identical. wolf_budget.py: identical apart from two warnings on empty postures.

## Second readings of Bat's repaired rows (22:52)
Bat's items.md was saved at 22:51. The three rows called weak read as before, so there is no repair to pass yet. Ask me again after it.
P5.8.19 | weaker | recheck: opened sim/lab/things4_house.py: a box keeps sides=[f["side"]], no antenna rows; the row still says rows.
P6.1.19 | weaker | recheck: searched docs/agents/2026-12-22/people.md for rifle, weapon, gun, armed: no hit; the row still says ruled out on it.
P6.2.11 | weaker | recheck: row unchanged; it still gives 9 and 13 dB without the mean figures (5 to 9 dB) Mole named. I did not reopen the paper.

## Ant's 20 m rows (23:05)
ant/items.md holds no row rewritten with "20 m:" yet (33 rows in Ant's part of far_sort.csv are marked R, B or C). No second reading to give; ask me again after the rewrite.
