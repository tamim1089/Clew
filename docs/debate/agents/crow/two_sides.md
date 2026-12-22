# Crow: does a real person meet at one spot from two sides?

Simulated, G501 only, saved records (48 floors, 24 houses, 32 places x 120 s, old distances). Pair field deleted on load. No new filter on the sound: only which side heard what, and how far.

## Prediction, written 20:48 before any count
Rule, fixed now: a side agrees with a mark when its places that hear it (own power 12 or more) place the echo within tol of the mark's distance (weighted middle value). tol = 9 in 10 of the true marks' own position error. "Person" needs two agreeing sides, else "maybe".
I expect: about 6 of the 11 false marks lose "person" (left 5, 0.2 per house, on the line). True people kept as "person": standing 7 in 10, sitting 4 in 10, lying 3 in 10. Nothing leaves the "person or maybe" list, because the rule only renames.

## Result (20:48, `sim/lab/crow_two_sides.py`)

48 floors, 24 houses. Today: 30 true marks, 11 false (0.46 per house). Of the 144 people present, today finds standing 22 of 44, sitting 5 of 50, lying 3 of 50. True marks are placed within 0.15 m (middle) and 0.29 m (9 in 10).

| rule for "person" | false "person", per house | standing | sitting | lying | true marks that drop to "maybe" |
|---|---|---|---|---|---|
| today, every mark | 11 = 0.46 | 22 | 5 | 3 | 0 |
| two sides hear it | 10 = 0.42 | 20 | 4 | 1 | 5 of 30 |
| **two sides agree within 0.29 m (the rule fixed above)** | **10 = 0.42** | 19 | 4 | 1 | 6 of 30 |
| same, 0.20 m | 8 = 0.33 | 19 | 4 | 1 | 6 of 30 |
| two opposite sides agree (chosen after seeing the above) | 4 = 0.17 | 11 | 3 | 0 | 16 of 30 |

**The fixed rule is killed:** false "person" marks 0.42 per house, over 0.2. My prediction (5 left) was wrong: 10 left.

Why: 8 of the 11 false marks are heard by exactly two sides and 2 by three, so a second side is no proof. True marks by number of sides 1, 2, 3, 4: 5, 14, 8, 3. False: 1, 8, 2, 0.

The opposite-sides version is under 0.2 and loses nobody from "person or maybe", which still holds 0.46 false marks per house. It moves half the true people to "maybe". It was picked after looking, on a tuning villa, from 4 marks, so it is a lead only. Next: freeze it and count once on G502 marks (pair field not loaded).

Limits: the side fix is a distance shift from each place's stored profile, not a full position from each side alone. Old distances; no 1.0 m data.
