# Old count against strict count, 23 December

Simulated, stored scans, seen houses. Shown / wrong. Strict: the two men's lines are joined at their middle without the truth, and one line explains one wall only. Script: sim/lab/otter_recount.py (output recount_out.txt).

| What | G501 | G502 | G503 | G504 | All four | Pass 0.30/0.30 |
|---|---|---|---|---|---|---|
| Two men, rule C, old | 0.32/0.38 | 0.57/0.18 | 0.36/0.52 | 0.26/0.23 | 0.356/0.377 | 1 of 4 |
| Two men, rule C, strict | 0.25/0.38 | 0.55/0.21 | 0.45/0.47 | 0.26/0.32 | 0.356/0.382 | 1 of 4 |
| Street man, old | 0.15/0.48 | 0.32/0.16 | 0.04/0.69 | 0.00/0.00 | 0.110/0.495 | 1 of 4 |
| Street man, strict | 0.14/0.48 | 0.32/0.16 | 0.04/0.69 | 0.00/0.00 | 0.109/0.495 | 1 of 4 |
| Back man, old | 0.21/0.24 | 0.43/0.13 | 0.32/0.45 | 0.26/0.23 | 0.290/0.302 | 1 of 4 |
| Back man, strict | 0.17/0.24 | 0.41/0.13 | 0.32/0.45 | 0.26/0.32 | 0.274/0.324 | 1 of 4 |
| Front-back depth shift, old | 0.32/0.38 | 0.51/0.18 | 0.58/0.46 | 0.26/0.23 | 0.404/0.351 | 1 of 4 |
| Front-back depth shift, strict | 0.25/0.38 | 0.51/0.21 | 0.68/0.46 | 0.26/0.32 | 0.408/0.377 | 1 of 4 |

Raven's reader, two men (claude_honest_lines.py): old 0.410/0.285, 2 of 4; strict 0.363/0.393, 0 of 4.

README table, G502 street, west and both (aimed scans): same under both counts, 0.33/0.21 for both sides.
G503 from 4.1 m, street alone: 0.36/0.25 under both (5.9 m: 0.40/0.69 under both).

## One-man scorers
- crane_far_v4 (and crane_floors, which uses the same union): no peek for one man. One line can explain two wall places (each wall needs any line within 0.2 m) and two lines can both be right on one wall. In 8 files of 1,058 lines: 23 lines explain two places, 13 are a second line on a wall.
- neon_uhf_score: same matching rule by reading the code; no peek; not recounted.

## Claims that change side
- Raven's reader: 2 of 4 becomes 0 of 4.
- "Shown 0.30 or more on G501 and G502" (shut-door label, 12:07): G501 falls to 0.25, so G502 only of those two. G503 rises above 0.30.
- G504, two men and back man: wrong rises from 0.23 to 0.32, over the 0.30 line (it already missed on shown).
- Rule C pass count: unchanged, 1 of 4.

## Not recounted
Openings-known test (11:10), shut-door split of wrong lines (12:07), strip test (12:27), the 29 % / 26 % figure beside the truth (its own scorer), README's older G503 street numbers (another rule).

## Still carrying old numbers
done.txt ticks P4.5.1, P4.5.2 and P10.5.12 and NIGHT.md entries (log, left as written).
