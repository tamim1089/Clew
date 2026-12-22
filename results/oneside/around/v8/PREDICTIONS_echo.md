# Raw echo rule, predictions before any villa with final settings was home
Written 2026-12-22 09:20:04. Code: lines4_echo.py, lines4_plan.py, sha256 starts cbe7b1007a4d398a 1920bf0903f19d49 
Only G501 (old ray setting, debugging) was seen. Everything simulated.
Separation = how often a true place scores above an empty place at the same depth, 0.5 is chance.

1. Two villas, each learned on the other only (places): learned score 0.88 for all true places (range 0.80 to 0.94), against empty places at known copy depths 0.75 (0.65 to 0.85).
2. With one wall in front: 0.78 (0.65 to 0.90).
3. Four villas, each left out in turn (score), limit chosen on the other three for 5 percent wrong: 0.35 of metres shown (0.10 to 0.60), 0.20 of drawn metres wrong (0.08 to 0.45). Three villas are few to learn from, I expect more wrong than aimed for.
4. Agreement with phase over 2 m does not help by itself: 0.40 to 0.60.
5. The target of 0.99 shown and 0.01 wrong is not reached with four villas.
Main reported number: pass 2, aim 0.05. The others are listed beside it, none is picked afterwards.

## Added 2026-12-22 09:22:44, still no new villa home
Code changed, new sha256 starts f2160a1aa216e42e 1920bf0903f19d49  (replaces the ones above). Changes: band shape measured against the outer wall's echo squared at the same place; agreement along the wall (point 4 above) dropped as an input, so point 4 is no longer tested; every score given twice, with and without the band inputs (tilt, bend, shape distance, agreement over the band).
Reason: the simulator's block reflects all four band parts within 0.4 dB, a calculated hollow block differs by 3 to 10 dB. The numbers above (0.88, 0.75, 0.78, 0.35 shown, 0.20 wrong) now stand for the score WITH band inputs.

WITHOUT band inputs, the score that counts:
1. Two villas, places: all true places 0.85 (0.75 to 0.92), against empty places at known copy depths 0.68 (0.55 to 0.80).
2. One wall in front: 0.72 (0.55 to 0.87).
3. Four villas, pass 2, aim 0.05: 0.25 shown (0.05 to 0.50), 0.30 of drawn metres wrong (0.10 to 0.60).
Main reported number is this one.

## Added 2026-12-22 09:25:41, new villa files home at this moment: 0, none opened
Code changed again, new sha256 starts e093f0eb9d603559 1920bf0903f19d49  (replaces all above).
Tilt, bend and agreement over the band dropped. The only band input left is the shape distance over all four parts, against outer wall echo squared times garden wall. The garden wall's shape has a random error of 1 dB per part and metre of wall, in learning AND in the scored villas. The band version takes the lower of two chances (one learned without the shape distance, one with it), so it can take a wall away and never add one.
WITHOUT band inputs (main number): predictions unchanged, 0.25 shown, 0.30 wrong with four villas; places 0.85, against copy depths 0.68, one wall in front 0.72.
WITH the shape distance, replacing the older with numbers: four villas 0.23 shown (0.05 to 0.48), 0.25 wrong (0.08 to 0.55); places 0.86 (0.76 to 0.93), against copy depths 0.73 (0.60 to 0.85).

## Added 2026-12-22 09:36:11, cleaning step for the neighbour's copies
Six scans of G502 are home (front, low and three foot scans missing). I read only their ray settings, and the upper floor agent's SUBTRACT_G502.txt, which names three inner walls of G502 and their depths. No rule was run on G502.
Code changed, new sha256 (lines4_echo, lines4_plan, up_subtract) starts c9a2cb5c0d510eb5 1920bf0903f19d49 003eaa09f22fa0b5  (replaces all above).
Cleaning: up_subtract.py version 1, frozen, called as in up_subtract_score.py, high row only, at d-a, d and 2d-a. Copy at 2d-a added to the known copy depths. No wall is drawn within 10 cm of a neighbour copy of the nearer side, cleaned or not; real metres in that zone count as not shown and are also listed by themselves.
Four scores at once: as scanned or cleaned, without or with the shape distance. Main number: CLEANED, WITHOUT band inputs, pass 2, aim 0.05.

Two villas, places, without band inputs: high row level against empty places at neighbour copy depths as scanned 0.45 (0.30 to 0.60), cleaned 0.65 (0.50 to 0.80). Learned score, all true places: 0.85 as scanned, 0.86 cleaned.
Four villas, shown and wrong, as scanned 0.24 and 0.30, cleaned 0.26 (0.05 to 0.50) and 0.27 (0.08 to 0.55); with shape distance 0.22 and 0.25, cleaned 0.24 and 0.23.
So I expect the cleaning to be worth about 2 in 100 of the real metres, because the garden wall's copies stay.
Real metres in the cannot tell zone: 5 in 100 (0 to 15).

## Note 2026-12-22 09:44:34, predictions above unchanged, rule still frozen (v8/frozen.txt)
All G501 and G502 scans this rule was built on were cut: the simulator kept only 1,000,000 paths per sender (found by the lead). Copies from antennas at 1.5 m height and above were too weak in them (garden wall echo, G502 back: -66 dB cut, -29 dB with all paths, simulated). So more false lines than predicted are likely. Nothing had been scored on a villa left out.
Next: places on G503 and G502 with new scans that pass scan_check.py. If the rule changes after that, it becomes a new version with a new prediction, before G504 and G505 are opened.

## New prediction 2026-12-22 11:41:24, before any scan with short_bounces = 1 was home. Older ones stay above, rule still frozen
Reason: every pair of equal antenna heights had lost the echo that touches wall and ground, or wall and ceiling (found by the lead). With it, the outer wall and each inner wall get partners behind them. From geometry the ground partner of a wall 4 m deep is read 0.39 m behind it in the low row and 0.75 m in the high row (walk 1.8 m off); of the outer wall 1.00 and 1.74 m.
Against the rule: more loud lines where no wall is, and it has no input that knows these depths. For it: it learns on villas that have the partners too, and a partner stands at different depths in the two rows, a wall at the same depth. Deep partners in the low row fall within the 0.3 m the score allows, so they may count as the wall or draw it twice.
Rule cleaned, without band inputs, pass 2, aim 0.05, four villas (main number): 0.20 shown (0.03 to 0.45), 0.35 wrong (0.12 to 0.65). Before: 0.26 and 0.27.
As scanned, without band inputs: 0.18 and 0.38. Cleaned with shape distance: 0.18 and 0.31.
Two villas, places, learned score, cleaned: all true places 0.82 (0.72 to 0.90), before 0.86; one wall in front 0.68 (0.50 to 0.85), before 0.72.
