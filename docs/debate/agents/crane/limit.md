# Wall drawing limit from the scan alone (Crane)

G502, east and west, 1.0 m, yard removed (d100_noext_fb40). All numbers simulated. Same villa as tuned on.

## Written before the first run (2026-12-22 20:37:22)

Each side's map is made as before, but over depths -0.75 to 17.45 m. Places with no inner wall: front = -0.75 to -0.20 m (in front of the house), deep = 15.10 to 17.40 m (past the house). The strip 0 to 0.30 m is left out: the outer wall's own echo fills it. One limit T in dB over the side's middle level.

- R1 quiet: the lowest T at which the deep strip has no mark at all.
- R2 count the false ones: the lowest T at which (marks per metre of depth in front and deep strips) x 13.8 m searched is at most 0.2 of the marks drawn inside.
- R3 two groups: Otsu's split of the heights of all depth peaks inside the house. Uses no empty strip.

No fitted constant beyond the 0.2 target. No fourth rule.

Pieces: first half of the walk, second half, west alone, east alone. I also score the four side-by-half pieces.

Prediction: none survives. (1) East alone reached only 0.56 at 0.20 wrong with the best limit picked by the truth (earlier run), so no rule can give 0.60 there. (2) The empty strips hold noise, but wrong marks inside come from the walls and doorways themselves, so R1 and R2 will set T too low and draw more than 0.20 wrong. (3) R3 will land anywhere.

## Result (2026-12-22 20:38:45), sim/lab/crane_limit.py, sha256 0d3187901118340e

Shown share / wrong share. Pass needs 0.60 shown at 0.20 wrong or less.

| piece | R1 quiet | R2 count | R3 two groups | best limit picked with truth |
|---|---|---|---|---|
| whole walk, both sides | 0.80/0.40 | 0.80/0.40 | 0.85/0.88 | 0.76/0.12 |
| first half | 0.98/0.52 | 0.98/0.52 | 1.00/0.91 | 0.98/0.15 |
| second half | 0.71/0.41 | 0.71/0.41 | 0.76/0.84 | 0.71/0.11 |
| west alone | 0.78/0.35 | 0.78/0.60 | 0.89/0.82 | 0.76/0.14 |
| east alone | 0.60/0.39 | 0.60/0.39 | 0.60/0.85 | 0.56/0.19 |

**None of the three survives. Nothing is frozen and nothing goes to G503.**

- R1 and R2 draw two to three times the allowed wrong share: the empty strips are quieter than the wrong marks inside the house.
- R3 draws almost everything (0.76 to 0.91 wrong).
- No rule of any kind can pass east alone on this data: the best limit, picked with the truth, shows 0.56. East second half: 0.39. So the four-piece bar needs better east data (low rows), not only a better limit.
- The prediction held on all three points.

## Second try: the far outer wall as yardstick (prediction written 2026-12-22 20:40:14, before the run)

One version. For each side and column along the walk, F = the strongest echo at 14.5 to 15.4 m (the far outer wall, known from the house outline). A wall anywhere in that column must reach T = F + (two-way loss of one inner block wall) + (inner face minus outer face reflection), both from the simulator's block model, mean over the band. No other constant. No spreading term, the map already removes it. Columns with no far wall value draw nothing. Sides joined by the larger excess over T.

Prediction: DEAD. Guess: more than 0.20 wrong on both halves. The far wall echo is weak and patchy after several walls and openings, and the wrong marks come from inside the house.

### Result of the far-wall limit (20:42:16), sim/lab/crane_farwall.py, sha256 72f2144ff0d1a774

One inner block wall costs 18.8 dB there and back; reflection term 0.8 dB. No constant fitted.

| piece | shown | wrong | verdict |
|---|---|---|---|
| whole walk | 0.76 | 0.19 | passes |
| first half | 0.93 | 0.00 | passes |
| second half | 0.67 | 0.29 | FAILS (0.24 with doorways forgiven) |

**DEAD** by the bar set (each half). Not tuned further, nothing frozen. It is much closer than the quiet-place rules (0.35 to 0.60 wrong there). My prediction had the verdict right but was wrong that both halves would fail: the first half passes with no wrong mark.

## Low rows: scorer ready for the east

Run when the file lands: slot.sh .venv/bin/python sim/lab/crane_low.py east results/neon/raw_hollow_G502_east_low_v1_base.npz
The number to beat is east alone 0.56 at 0.20 wrong. The limit there is picked with the truth (best case). The low traces have no yard, so they are set against the yard-free 2.3 m files.

Proof on the west low file (simulated):

| marks, west side alone | shown at 0.20 wrong | shown at 0.01 wrong |
|---|---|---|
| 2.0 + 2.3 m rows | 0.76 | 0.19 |
| 2.3 m row | 0.77 | 0.32 |
| low rows 0.5 to 1.5 m | 0.77 | 0.68 |
| low + 2.3 m, stronger of the two | 0.77 | 0.32 |

On the west the low rows show all 8.6 m that the 2.3 m row shows and add none. They remove most of the doorway mistakes (0.01 column). Joining the two by the stronger echo brings the mistakes back, so read the low rows on their own.

## Shades: would sure / likely / unknown be honest today?

No. At 1 % wrong the marks are 2.1 of 11.2 m, all on g_y_street0 (nothing on g_y_step or g_y_back0), and that limit is picked with the true plan (8.5 m if doorway lines are forgiven).

## Third run: the same far-wall rule on low rows (prediction written 2026-12-22 20:44:28, before the run)

crane_farwall.py unchanged (sha256 72f2144ff0d1a774). A small runner, crane_farwall_run.py, only hands it other input files; a side with no file draws nothing. Bar: 0.60 shown at 0.20 wrong or less on each half.

Prediction, west low rows alone: FAIL on the second half, wrong above 0.20. Low rows see the far wall through furniture, so the yardstick is weaker and the limit lower.

### Result (20:47:44), sim/lab/crane_farwall_run.py (simulated)

| marks, west alone, far-wall rule | whole walk shown/wrong | first half | second half | verdict |
|---|---|---|---|---|
| low rows 0.5 to 1.5 m | 0.67 / 0.21 | 0.93 / 0.00 | 0.53 / 0.34 | FAIL |
| 2.0 + 2.3 m rows | 0.78 / 0.19 | 0.97 / 0.00 | 0.67 / 0.29 | FAIL |

The prediction held. Low rows do not rescue the second half: with this rule they are worse than the high rows. Their gain at 1 % wrong was with a limit picked by the truth; the far-wall limit is lower on low rows (median 34.6 against 37.9 dB) and lets more in.

Since the west fails, the rule cannot pass on west and east. Nothing is frozen and there is no G503 scan request. The east low file had not landed at this time. To run it anyway:
slot.sh .venv/bin/python -W ignore sim/lab/crane_farwall_run.py east=results/neon/raw_hollow_G502_east_low_v1_base.npz
slot.sh .venv/bin/python -W ignore sim/lab/crane_farwall_run.py west=results/neon/raw_hollow_G502_west_low_v1_base.npz east=results/neon/raw_hollow_G502_east_low_v1_base.npz

## East low file (landed 20:58, run 21:00:25, simulated)

| east side alone, limit picked with the truth | shown at 0.20 wrong | at 0.01 wrong |
|---|---|---|
| 2.0 + 2.3 m rows | 0.56 | 0.35 |
| 2.3 m row | 0.38 | 0.25 |
| low rows 0.5 to 1.5 m | 0.46 | 0.43 |

Low rows do NOT lift the east above 0.56. They show all 4.2 m the 2.3 m row shows and add 1.0 m. g_y_step stays unseen from the east (0.0 of 2.5 m).

Far-wall rule, unchanged, on low rows: east alone 0.09 shown; west and east joined 0.58 shown, 0.24 wrong (halves 0.68/0.00 and 0.53/0.34). Fails.
