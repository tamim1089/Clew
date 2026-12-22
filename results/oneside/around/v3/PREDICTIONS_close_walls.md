# Villas with inner walls close to the outer walls (simulated). Written 2026-12-22 06:03:37, before any scan of them
Why: an outside review pointed out that sim/villa_gen.py never puts an inner wall within 3.0 m of the street wall, 2.5 m of the back wall or 2.2 m of a side wall, exactly where our filters delete echoes. So no score so far shows that cost.
New villas G301 to G306 (same generator, seed over 300): on the ground floor also one wall 1.0 to 2.4 m from the back, one 1.0 to 2.4 m from the street and one 1.0 to 2.1 m from a side wall. G1 to G120 are unchanged (hash of all 120 checked before and after).
Rule: version 3 as frozen (lines.py db3f5264d74e972f), no change, scored once.
Predictions: 1. of the close walls (nearer than 2.5 m) less than 0.35 of the length is drawn. 2. the other walls of the same villas are found at 0.65 or more.
If 1 holds, every wall score so far has to carry the words "for walls at least 2.2 to 3 m from the outer walls".

# Corridors (simulated). Written 06:04:47, before any scan of them
Asked for by the realism agent: 0 of 440 parallel wall pairs in 200 generated villas are closer than 2.21 m, while lines.py deletes a wall 1.82 to 2.18 m behind a stronger one and tidy.py at 1.75 to 2.05 m.
New villas G311 to G316: one corridor each on the ground floor, two parallel walls about 1.2 to 1.8 m apart (counted from the drawn villas). Version 3 frozen, scored once.
Prediction: 3. of the shared length of the corridors, both walls are drawn on 0.50 or more.

# Corridors, changed 06:07:34, still before any scan of them
The realism agent read the drawn villas: only G314 has the spacing at which lines.py deletes (1.82 to 2.18 m). So G315 and G316 are dropped unscanned, and G325 to G328 are added, the first four seeds from 321 on with a single corridor 1.85 to 2.15 m wide (2.15, 1.87, 2.12, 1.92 m).
Prediction 3 now covers G311 to G313 (outside the range of lines.py): both walls on 0.50 or more of the shared length. Prediction 4: G314 and G325 to G328 (inside it): both walls on less than 0.35.
