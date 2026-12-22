# Version 4 of the ground floor wall rule (simulated). Written 2026-12-22 06:33:26, before any score of G47 to G60 or G301 to G328 was made
Frozen: sim/lab/lines4.py 0ae3d89456a0fa00, sim/lab/lines4_run.py 64204c6978de0795, sim/lab/lines4_cache.py 379172e079b6571d, sim/lab/tidy.py 59f9efe08b154cf3, results/oneside/around/v4/settings.json 0773343817e5e88c, background4.npz 62a2fe5c6c41e4f6.
What is new against version 3: foot heights and a soft street map (to 7 m deep) add evidence; a line whose depth moves with antenna height is dropped; every group of antenna heights must hear a line; the depth bands need evidence 500, no longer 1600 and 800; a side further than 8.5 m does not vote against; the other side's vote is capped at the line's own evidence; a line only one side hears needs 400, others 200; parallel lines closer than 0.9 m: the stronger stays; tidy.py on top.
Practice (G41 to G46, G101 to G120, 26 villas, background always from the other villas): 0.913 shown, 15.9 of 864 m drawn wrong (0.018), worst villa 5.9 m wrong, lowest shown 0.21 (G112, 6.0 dB of damp). Version 3 with tidy on the same villas: 0.840 shown, 39.1 of 811 m wrong; its table had seen 16 of them.
These 26 villas were looked at many times while tuning, so the test should come out worse than 0.913 and 0.018.
Known before the test: strict maps of G47 to G50 were made earlier tonight, and G47 was one of the villas an earlier rule (version 1) was tuned on. G48 to G54 were not used for tuning by me.
Each villa is scored once, version 3 (frozen, with and without tidy) and version 4 on the same villa. Score: tidy.score, metres. The unit is the villa.
Predictions for G47 to G54:
1. Shown, mean over villas: 0.80 to 0.96.
2. Wrong wall: under 0.06 of the drawn metres.
3. No villa over 10 m wrong.
4. Lowest villa shows at least 0.40.
5. Version 4 shows more than version 3 with tidy on average, and draws no more metres wrong in all.

## Results so far, written 2026-12-22 06:47:57 (six of eight villas, G53 and G54 still open)
Version 4: 0.858 shown, 20.7 of 228.1 m wrong (0.091), lowest villa 0.74 shown, most wrong in one villa 10.9 m (G52).
Prediction 2 (under 0.06 wrong): BROKEN so far, 0.091. Prediction 3 (no villa over 10 m wrong): BROKEN, G52 has 10.9 m.

## Final results (simulated), written 2026-12-22 07:16:11
G47 to G54 without G53 (seven villas, once each). G53 not tested: its scans were done, but its processing did not get a turn on the laptop before the stop time.
Version 4: 0.867 shown, 33.9 of 283.9 m wrong (0.119), lowest 0.74. Version 3 with tidy: 0.838, 32.3 of 279.8 m (0.115), lowest 0.70. Version 3 alone: 0.866, 42.7 of 302.2 m (0.141).
1. Shown 0.80 to 0.96: held (0.867). 2. Under 0.06 wrong: BROKEN (0.119). 3. No villa over 10 m wrong: BROKEN (G52 10.9 m, G54 13.2 m). 4. Lowest villa at least 0.40: held (0.74).
5. More shown than version 3 with tidy, and no more metres wrong: BROKEN on the second half (33.9 against 32.3 m).
G302 (close walls, 2.0 dB damp, first of that set): version 4 0.64 shown, 15.6 m wrong; version 3 with tidy 0.64 shown, 1.6 m wrong. One 15 m false line at about 6.8 m from the street, cause not looked at.
Reading: practice said 0.018 wrong, the test says 0.119. The rules were fitted too closely to the 26 practice villas. Version 4 is not a clear step up and should not replace version 3 with tidy.

## Final results with G53 (simulated), written 2026-12-22 07:19:01. This replaces the seven-villa numbers above
G47 to G54, eight villas, once each. Version 4: 0.884 shown, 34.2 of 309.8 m wrong (0.111), lowest 0.74. Version 3 with tidy: 0.859, 32.3 of 305.1 m (0.106), lowest 0.70. Version 3 alone: 0.883, 58.8 of 345.0 m (0.171).
Version 4 shows more than version 3 with tidy in 6 of 8 villas and draws more wrong in 5 of 8.
Predictions: 1 held, 2 BROKEN (0.111), 3 BROKEN (G52 10.9 m, G54 13.2 m), 4 held, 5 BROKEN on wrong metres (34.2 against 32.3).
Verdict: version 4 fails the acceptance rule. The page stays on version 3 with tidy.
