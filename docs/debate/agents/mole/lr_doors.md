# Doorways in left-to-right walls (Mole, written 2026-12-22 21:28, before any front or back file of G503/G504 landed)

**A correction first.** These doors were not invisible to the earlier frozen test: it used front and back walks at low rows. Recounted from its stored results: 12 of 19 left-to-right doorways marked against 6 of 13 up-and-down ones, with 14 and 22 false marks (simulated, old scans at 1.8 m, true wall lines given). What is new tonight is the 1.0 m walk at rows 2.0 and 2.3 m.

**Table and dip per doorway** (calculated from the plan, straight knife edge at the 2.1 m door top, shut leaf taken as wood; no clutter, so the dips are a best case):

```
G502 wall y= 8.03 door at x=10.03 width 1.85 shut | first: back   3.4 m deep, 0 wall(s) before it | dip at 2.0 m  4.5 dB, at 2.3 m  0.9 dB | predict: mark
G502 wall y= 8.03 door at x=14.08 width 0.86 shut | first: front  8.0 m deep, 0 wall(s) before it | dip at 2.0 m  4.5 dB, at 2.3 m  2.1 dB | predict: mark
G503 wall y= 4.99 door at x= 4.50 width 1.30 shut | first: front  5.0 m deep, 0 wall(s) before it | dip at 2.0 m  4.5 dB, at 2.3 m  1.5 dB | predict: mark
G503 wall y= 4.99 door at x= 6.58 width 0.80 shut | first: front  5.0 m deep, 0 wall(s) before it | dip at 2.0 m  4.5 dB, at 2.3 m  1.5 dB | predict: mark
G503 wall y= 4.99 door at x= 7.82 width 0.70 shut | first: front  5.0 m deep, 0 wall(s) before it | dip at 2.0 m  4.5 dB, at 2.3 m  1.5 dB | predict: mark
G503 wall y= 4.99 door at x= 9.18 width 0.92 open | first: front  5.0 m deep, 0 wall(s) before it | dip at 2.0 m  8.3 dB, at 2.3 m  1.6 dB | predict: mark
G503 wall y= 4.99 door at x=13.94 width 0.96 open | first: front  5.0 m deep, 0 wall(s) before it | dip at 2.0 m  8.3 dB, at 2.3 m  1.6 dB | predict: mark
G503 wall y= 6.53 door at x= 2.94 width 1.98 shut | first: back   4.3 m deep, 0 wall(s) before it | dip at 2.0 m  4.5 dB, at 2.3 m  1.3 dB | predict: mark
G504 wall y= 7.99 door at x= 3.76 width 0.86 shut | first: back   4.1 m deep, 1 wall(s) before it | dip at 2.0 m  4.5 dB, at 2.3 m  1.2 dB | predict: no mark
G504 wall y= 7.99 door at x= 5.93 width 0.87 shut | first: back   4.1 m deep, 0 wall(s) before it | dip at 2.0 m  4.5 dB, at 2.3 m  1.2 dB | predict: mark
G504 wall y= 7.99 door at x=12.34 width 0.94 shut | first: front  8.0 m deep, 0 wall(s) before it | dip at 2.0 m  4.5 dB, at 2.3 m  2.1 dB | predict: mark
G504 wall y= 9.42 door at x=11.69 width 0.97 open | first: back   2.6 m deep, 0 wall(s) before it | dip at 2.0 m  8.9 dB, at 2.3 m  0.6 dB | predict: mark
G504 wall y= 9.42 door at x=13.97 width 0.94 open | first: back   2.6 m deep, 0 wall(s) before it | dip at 2.0 m  8.9 dB, at 2.3 m  0.6 dB | predict: mark
G504 wall y=11.11 door at x= 2.57 width 0.77 shut | first: back   0.9 m deep, 0 wall(s) before it | dip at 2.0 m  4.5 dB, at 2.3 m -0.8 dB | predict: mark
G505 wall y= 4.99 door at x= 2.58 width 0.81 shut | first: front  5.0 m deep, 0 wall(s) before it | dip at 2.0 m  4.5 dB, at 2.3 m  1.5 dB | predict: mark
G505 wall y= 4.99 door at x= 6.74 width 0.91 shut | first: front  5.0 m deep, 0 wall(s) before it | dip at 2.0 m  4.5 dB, at 2.3 m  1.5 dB | predict: mark
G505 wall y= 4.99 door at x= 9.99 width 0.82 shut | first: front  5.0 m deep, 0 wall(s) before it | dip at 2.0 m  4.5 dB, at 2.3 m  1.5 dB | predict: mark
G505 wall y= 4.99 door at x=13.38 width 0.84 shut | first: front  5.0 m deep, 0 wall(s) before it | dip at 2.0 m  4.5 dB, at 2.3 m  1.5 dB | predict: mark
G505 wall y= 6.58 door at x= 3.10 width 0.91 shut | first: back   4.5 m deep, 0 wall(s) before it | dip at 2.0 m  4.5 dB, at 2.3 m  1.4 dB | predict: mark
G502 left-to-right doorways 2 predicted marked 2
G503 left-to-right doorways 6 predicted marked 6
G504 left-to-right doorways 6 predicted marked 5
G505 left-to-right doorways 5 predicted marked 5
```

**What I expect the frozen script to find**, below the table's best case because row 2.0 m is only 10 cm under the door top: of the 12 doorways of G503 and G504, the open ones 3 of 4 and the shut ones 2 of 8, so 5 of 12. G502 front at low rows: 1 of 2. G505 has no front or back scan queued.
**Kill line.** The rule is dead at rows 2.0/2.3 if it names fewer than 3 of the 12, or if false marks are more than twice the doorways named.
**Limits, as before.** Front-only solver, 3 dB mark line, widths 0.9 to 1.5 m, true wall lines given, yard echo left out of the new scans.
