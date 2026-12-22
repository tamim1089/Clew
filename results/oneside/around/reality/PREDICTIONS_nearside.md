# The near side check (simulated). Written 2026-12-22 07:02:51, before it was run on G43 with effects or on any of G47 to G54
Frozen: nearside.py f76559480e5d4fd9, fullness.py 6663993d3c4cdbd6, fill.py ed3e76a28e43a94d, stress.py 855bf60502669faa, on top of the frozen version 4.
Rule: a wall 2.3 to 7 m from one side is dropped when that side hears it at less than 10 per metre.
Chosen on: G42 with effects, and the bins of the 26 clean practice villas (0 of 534 m of real strict wall under 10 per metre, 8 m of wrong wall). G42: wrong 24.95 to 10.7 m (all bands), 18.45 to 9.6 m (bands blocked and repaired), shown 32.8 of 36.5 m in all of them.
Predictions
1. G43 with clutter, channel errors, noise and blocked bands, repaired: version 4 draws more than 8 m wrong; the check takes away at least a third of it and at most 1 m of real wall. At least 28 of 35.8 m shown.
2. G47 to G52, clean (version 4: 20.7 m wrong of 228 m): at most 1 % of the shown metres lost, and no more than 5 m of the wrong wall removed, because the wrong lines there are copies that the near side does hear.

# Result of the first version, read 07:03
Prediction 2 FAILED: on G47 to G52 the check lost 0.060 of the shown walls (0.858 to 0.798, 13.2 m) for 0.85 m of wrong wall removed. In all three long losses the near side heard the wall, at a depth where the learned background is too full to judge, and the check read that as not heard. On the 26 practice villas it cost 0.005 and removed nothing.

# Second version. Written 2026-12-22 07:05:00, before any score of G43 with effects, G53, G54 or G301 to G306
Frozen: nearside2.py 1e1d43bd52b512b2. Only change: a side that cannot judge at that depth has no vote.
G47 to G52 are used up for this version (0.858 to 0.855 shown, wrong wall unchanged at 20.7 m). G42 with effects, also used up: 24.95 to 10.7 m wrong, repaired bands 18.45 to 9.6 m, shown unchanged.
So on clean scans it does nothing useful. It is there for noisy ones.
Predictions
3. G43 with clutter, channel errors, noise and blocked bands, repaired: version 4 draws more than 8 m wrong; the check takes away at least a third of it and at most 1 m of real wall; at least 28 of 35.8 m shown.
4. G53 and G54, clean: at most 1 m of real wall lost over both.

# Clutter corrected. Written 2026-12-22 07:07:15
All runs with clutter up to now drew new clutter places for every side of the house. A real house shows the same small objects to every side, so those runs flatter the near side check: a false line from one side could not be heard by the other. The G43 run was stopped before any score. New effect "house" in stress.py (a29fa45655a45823): 1200 scatterers at fixed places in the house, same total level.
Prediction 3 now stands for this clutter. 5. On G42 the check takes away less than it did before (it was 57 % of the wrong wall with all bands, 48 % with repaired bands).

# Results of the corrected clutter runs, read 2026-12-22 07:32
G42 at 10, 3 and 1 % clutter: version 4 11.1, 1.0, 0 m wrong; with near side check 1.9, 0, 0 m; shown unchanged. G43 with everything and the repair: 4.25 m wrong with and without the check.
Prediction 5 (the check takes away less than before) FAILED: at 10 % it takes away 9.2 of 11.1 m (83 %), before 57 %.
