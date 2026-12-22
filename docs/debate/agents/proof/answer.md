# Badger: which numbers survive the first real house, and how to claim 99 % honestly

## Short answer
"76 % of walls" broke on the second house. Under Crane's frozen rule G503 shows 0.00 (simulated). Its walls do echo, but the strongest part sits 0.25 m behind the plan. Drawn at the echo's front edge, a rule chosen after seeing this: 0.49 shown, 0.11 wrong.

Both houses then show 3 in 4 of the walls with nothing in front, and G503 shows 0 of 10.3 m behind another wall. Six real plans have 47 to 68 % first in line, so expect 35 to 51 % (calculated). This is the 1.0 m setup, replaced at 22:55 by 20 m (far_attack.md). With neighbours left in, the later rule fails too: G502 0.15 shown, 0.90 wrong.

## Numbers likely to survive (simulated)
- A few cm of antenna error or sway: 64 to 78 % of walls at 20 % wrong.
- Receiver noise with one 20 dB amplifier: walls stay. A bare LibreVNA shows none.
- Block loss: within 3.4 dB of NIST's measured block. No UAE block is measured.
- One fixed outer wall instead of the house file: G505's wrong share rises from 0.16 to 0.26.

## Three open faults that could change conclusions
- Walls: no scatter from rough plaster or clutter, so our wrong share is probably too low. Size unknown.
- Doors: a shut door seen from the side is about 11 dB too strong, so side door scores flatter us.
- People: smooth bodies in a still house, so subtraction is too clean. The mattress is an assumed 59 dB block.

## The proof
Freeze the rule, write the prediction, scan new houses, score once. At 95 % confidence, "at least 99 %" needs 299 independent cases with no miss, and 437 each when walls, doors, furniture and people are claimed together. The 40 sealed villas can show at most "at least 92.8 %". Open them only when practice villas reach about 99.8 %. All 40 come from our generator and say nothing about real plans.

## Cheapest real test
One block wall in a yard. LibreVNA with one amplifier, two antennas 1 m off each face at 1.2 m, 1.6 to 4.8 GHz, about 1 microwatt. Predicted beforehand from a trace of this set up: 14 to 18 dB once through with plaster; a metal plate 1.5 m behind loses twice that, within 6 dB; the echo starts within 5 cm of the taped face. The model is wrong if the loss is under 11 or over 20 dB, or the start is off.

## The officer's first five seconds
Where people are, how sure, what was not searched, and the doors. NIJ: not the only reason for entry.

## Law and price (UAE)
TDRA class authorisation, no interference. A wall radar follows EN 302 066, within 1 m of the wall. No police exemption found. 2.4 GHz radiodetermination: 25 mW. Unauthorised sending breaks Art 50. Bench kit USD 1,500 to 1,700, no field price. In 2012: Xaver 100 USD 9,000, Xaver 400 USD 47,500.

## GPU WANTED
1. G503 at 8,000,000 rays, up to 50 min. I expect the 0.25 m offset to stay.
2. The yard set up (block wall, plate), about 2 min, for the predictions.
3. G502 at 8,000,000 rays. I expect under 5 points change.

## NEEDS-HEX
1. Buy the analyser, one amplifier and two antennas?
2. May someone ask TDRA whether 1 m from a wall counts as a wall radar?
3. Whose wall may we test?
