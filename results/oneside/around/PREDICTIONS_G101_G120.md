# Side and back scans: what I expect, written 2026-12-22 04:10 before any side scan was scored
All simulated. Tuned on G41 to G60 (seen before). Scored once on G101 to G120 with the settings frozen first.
Note: the street scans of G81 to G120 are also scored for rule D and the fill rule, so only the side and back parts of G101 to G120 are new.
Score: metres of inner ground-floor wall shown at 2.7 m height over metres present, and the share of false marks. Outer walls are left out of both.
1. Side-running walls (axis y), west and east together: 0.15 to 0.35 shown, at most 0.18 false. Under 0.10 shown means the idea failed.
2. Street-facing walls, street plus back: at least 0.08 more shown than the street alone.
3. Shown beats the score by luck (walls moved 0.5 to 1.2 m) by at least 3 times.
Left out of the simulator: neighbours' houses, windows in the side and back walls (all blank here), objects standing in the side passage. The first two make the side view look better or worse than real life; not tested.

## Rule frozen 2026-12-22 04:26, before any side or back scan of G101 to G120 was mapped
sim/lab/house_plan.py sha 1edaec21eecbf61b, plan4.py 77305cc6d3aff130, many_looks.py 9a53b53ed37b179f. Tuned on G41 to G47 (7 villas): facing walls 0.853 shown / 0.080 false (street alone 0.563 / 0.110),
side-running walls 0.616 / 0.018, all inner walls 0.716 / 0.061, worst villa 0.44.
Sharper predictions for G101 to G120, mean over villas:
4. Facing walls, all sides: 0.65 to 0.90 shown, false under 0.15.
5. Side-running walls: 0.45 to 0.70 shown, false under 0.10.
6. No villa is left with an empty plan.
7. The street scan alone is lower than all sides in at least 18 of 20 villas.

## Doors and furniture frozen 2026-12-22 04:32, before any foot-height scan of G101 to G120 was mapped
sim/lab/doors.py sha f463f3b8acd1dc97, furniture.py 8e2b902006587e5c, depths.jsonl (G41 to G46) ae32c44dedda160a. Tuned on 6 villas, thresholds picked on the same 6, so expect lower.
Tuning: doorway marks 11, wrong 2; open doorways 4 of 9, shut doors 5 of 30 (their echo is missing at foot height). A weaker-echo test for shut doors failed (half its marks wrong) and is not used.
Tuning: furniture blocks 22, 73 percent on real furniture, 27 percent by luck (house mirrored); 16 of 53 pieces.
Predictions, all G101 to G120 villas with foot scans:
8. Doorway marks: at least 65 percent right; at least 30 percent of open doorways found.
9. Furniture blocks: 50 to 75 percent on real furniture and at least 1.8 times luck; 20 to 35 percent of the pieces found.
10. If 9 fails on its first number, blocks are not drawn on the page as furniture.

## Version 2 of the wall rule, frozen 2026-12-22 04:35; before any side, back or foot scan of G101 to G120 was opened or scored. Two maps had already arrived (spray_G101_h_east_cf0.3_rep.bin at 04:35:29,spray_G101_h_west_cf0.3_rep.bin at 04:35:41); nobody had looked at them and no setting was changed after they came
sim/lab/house_plan.py sha 3c157bcaf10708c0 (plan4.py and many_looks.py unchanged); doors.py f463f3b8acd1dc97 and furniture.py 8e2b902006587e5c unchanged.
What changed: the foot scan counts as a third height, and two fixed bounces are dropped (street scan 2.3 to 2.95 m, side and back scans at 2.0 m).
Tuning G41 to G46: all inner walls 0.859 shown, 0.035 false, worst villa 0.69. Version 1 on the same six: 0.763, 0.063, 0.51. The settings were picked on these six, so expect lower.
LIMIT: the generator never puts a wall within 3.0 m of the street or 2.5 m of the back, so the cost of dropping those depths cannot show in these villas.
11. All inner walls, version 2: mean 0.70 to 0.88 shown, false under 0.08. Below 0.70 or above 0.08 = failed.
12. Version 2 beats version 1 in at least 15 of 20 villas (metres shown).
13. Worst villa at least 0.40.

## Door rule version 2, frozen 2026-12-22 04:43, foot maps of G101 to G120 on the laptop at that moment: 0
sim/lab/doors.py 8a61d4e043a9b069, furniture.py 92d051df70ba0195 (furniture result unchanged, only two arguments added). Version 1 of the door rule: v1/doors_v1_frozen.py.
Tuning: 15 marks, 1 wrong; 5 of 9 open and 9 of 30 shut doors found. Picked on the same six villas, so expect lower.
14. Door marks, version 2: at least 75 percent right; at least 25 percent of all doors found. This replaces prediction 8 as the rule for the page; 8 is still scored on version 1.
Note 04:44: the rule's open/shut label is right for 9 of 14 doors on the tuning villas, the same as always saying shut. It carries no information and is not shown on the page.

## Shadow rule for furniture and clear floor, frozen 2026-12-22 04:50. Foot maps of G101 to G120 on the laptop at that moment: 1 (none opened or scored; villas scored so far: 0)
sim/lab/shadows.py 5b64ab74a5846bd4, run with BOTH=1. An echo block or a shadow box counts as right when its middle is within 0.4 m of a real piece.
Tuning (G41 to G46, threshold picked on them): echo alone 16 of 22 marks right, 16 of 53 pieces; shadow boxes alone 7 of 9 right (chance 0.30), 6 more pieces; together 23 of 31, 22 of 53.
Floor called clear at knee height: 55 percent of the floor; 2.7 percent of that is really under furniture, half of it dining tables, which the radar looks under (floor under furniture overall: 8.5 percent).
15. Echo and shadow together: 60 to 75 percent of marks right, at least 1.8 times chance, 30 to 45 percent of the pieces found.
16. Shadow boxes alone: at least 55 percent right. If under 45 percent, they are not drawn on the page.
17. Floor called clear: under 5 percent of it is under furniture.

## Result so far and the split for version 3, written 2026-12-22 05:05
Version 2 on the first nine test villas (G101 to G109): 0.592 shown, 0.041 false, worst 0.22 (G106). Prediction 11 (0.70 to 0.88) and prediction 13 (worst at least 0.40) are failing.
Dry outer walls (5 villas) 0.76 shown, damp outer walls (4 villas, 2.9 to 5.1 dB extra loss each way) 0.38. Only one of the six practice villas is damp, so tuning did not see this.
Check with one change only: G104 traced again with damp set to 0 shows its middle wall from the back, 6.0 m deep, with about 325 marks where the damp villa had about 12. Repeat trace pending.
Split: once G101 to G110 have their version 2 scores they become practice villas for version 3, together with G41 to G46. Version 3 is frozen before any map of G111 to G120 is opened and is scored
once on G111 to G120, next to version 2 on the same villas. Maps of G111 to G120 on the laptop now: 0.

## Scores on G101 to G110, each villa scored once with the frozen rules (written 2026-12-22 05:08)
Plan version 1: 0.504 shown, 0.031 false. Version 2: 0.561 shown, 0.040 false, worst G106 0.22, middle G101 0.54, best G102 0.92.
Prediction 11 failed (0.70 to 0.88 expected). 13 failed (worst at least 0.40 expected). False marks under 0.08 held.
Doors: version 1, 18 marks, 7 right, 7 of 69 doors. Version 2, 14 marks, 7 right, 7 of 69 doors. 8 and 14 failed. Marks with no echo at all: 3 of 4 right.
Furniture, echo blocks: 30 marks, 22 right (0.73, chance 0.17), 22 of 90 pieces. 9 held.
Shadow boxes: 7 marks, 2 right (nine villas counted). 16 failed, so they are taken off the page as written in advance. 15: together 23 of 35 right (0.66), pieces found 0.28, below the 0.30 expected.
Floor called clear: 0.26 of the floor, 0.029 of it under furniture. 17 held.
