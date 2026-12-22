# Fourth held-out test, villas G81 to G120 (written 2026-12-22 03:39:57, before any score was read)

Rule D frozen: BANDS=3 SEED=shield THIN=deep, "1.5,s0.2", looks pole:2.6,boom:2.0,boom:2.55, many_looks.py sha 9a53b53ed37b179f.
Scans: Colab L4 (sionna-rt 2.2.1, drjit 1.5.0, mitsuba 3.9.1, numpy 2.4.6, scipy 1.16.3), same settings as PC 1 night.sh. Maps on this laptop.

Predictions (from G61 to G80: rule D 0.212 shown / 0.178 false; all dots 0.345 / 0.761):
1. Rule D shows between 0.15 and 0.30 of the inner wall facing the radar.
2. Rule D false share under 0.25.
3. Rule D false share lower than all dots in at least 35 of 40 villas.
4. All dots false share above 0.6.
5. At most 6 villas (15%) at the mark (shown >= 0.50 and false < 0.30).

## Added 2026-12-22 03:57:54, before any G81 to G120 score was read: fill rule (from the priors agent)
Fill between the outermost rule D marks on each depth line (key gapfill_99, depth tolerance 0.08 m). Script sim/lab/fill_rule.py sha 9bbbcf750f20e8df, frozen. Pilot on G61 to G80 (not clean held-out): shown 0.212 -> 0.298, false 0.178 -> 0.186.
6. Fill rule raises mean shown by at least 4 points over rule D.
7. Fill rule false share rises by at most 3 points over rule D.
8. Fill rule shown rises in more villas than it falls.
Killed if 6 or 7 fails.

## Result, read 2026-12-22 04:16 (simulated, 40 villas, street scan only)
All dots 0.345 shown / 0.666 false. Rule D 0.189 shown / 0.083 false. At the mark: 2 of 40. Empty (rule D draws nothing): 14 of 40.
1 pass (0.189). 2 pass (0.083). 3 pass (38 of 40). 4 pass (0.666). 5 pass (2). Predictions 6 to 8 (fill rule): not scored yet.
Fill rule, read 04:18: shown 0.189 -> 0.277, false 0.083 -> 0.089, up in 25 villas and down in 0. 6 pass, 7 pass, 8 pass. 4301 of 4820 filled cells lie on a real wall (some of these are doorways).
