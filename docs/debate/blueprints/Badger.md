# Badger blueprint: two measurements for each claim, and an honest "unknown"

**Principle.** Draw a thing when a measurement that can physically contain it shows it, check it with a second one that fails differently, and call every place we could not have seen "unknown".

## The system

Two officers stand on opposite sides (west and east, then front and back), antennas 0.9 m from the wall and pointed at it, because the European wall radar standard is written for use "within one metre of" the wall (ETSI EN 302 066 V2.2.1 Annex B, read). An absorber or foil curtain hangs behind them to the ground. Each officer carries radio A, the stepped 1.6-4.8 GHz radar at 1 µW for walls, and radio B, 2.4 GHz at up to 25 mW radiated (TDRA Version 5.0, radiodetermination, read), for people and for signals sent through the house to the other officer. Antenna rows sit at 0.5 to 1.2 m and 2.3 m, plus 4 and 6 m on a mast (drone rules not read).

## Targets

| Target | Measurement | Idea | Expected (status) | Dies if |
|---|---|---|---|---|
| Ground walls | A, two opposite sides, curtain | Claude, Gemini | 0.76 shown at 20 % wrong (simulated, yard removed in software: a ceiling) | curtain cuts yard under 15 dB |
| Upstairs walls | A on mast | Gemini | 0.62 at 4 m, 0.72 at 6 m (guess) | under 0.45 |
| Doors | 1 m echo gone while the 2.3 m lintel echoes; low rows; B loses less through a doorway | Gemini, me | shut vs wall 0.78, open vs shut 0.85 AUC (Gemini's guess) | under 0.70 |
| Stairs | echo whose range changes with antenna height | me | no number | stair echo under inner wall floor in sim |
| Furniture | low rows | Claude | metal heard 92 % (Gemini's guess), not named; wood not claimed | metal unheard |
| Standing, sitting, lying | B, both still 2 min; curtain also hides officers and passers-by | Claude P6, me | 0.95 / 0.85 / 0.72 (Claude's guess) | sitting breather behind block is invisible |
| Cat, shoe | a still shoe makes no breathing line; cat against small child is not separable | - | "small living thing" (guess) | - |
| Officer's picture | people first, with posture, confidence, seconds seen; walls solid with two agreeing measurements, dashed with one; hatched unknown | me | "empty" only where planted targets were found | officers read hatching as empty |

## New joins

**1. Through-house loss, planted targets, screen.** B between opposite officers measures the loss along each line across the house (about -93 dBm arrives through two outer and three inner walls at 25 mW, about 35 dB over noise in 10 kHz; calculated with 12 dB per outer and 8 dB per inner wall). Planting (Claude P1) adds a fake wall or breather into the real recording and runs the reader, but alone it must guess how weak the fake should be, which flatters it. The loss gives planting an honest strength. Planting turns the loss into "would we have seen it". The screen can then tell empty from unseen, and the blind places say where to stand next.

**2. Loss counts walls.** A mirrored yard adds no loss to a line through the house. If the reflection picture draws more walls on a line than the loss allows, one is a ghost.

Claude and Gemini already proposed through signals for blind walls. Karanam and Mostofi (IPSN 2017, read in part) imaged a 3 x 3 m brick enclosure from Wi-Fi power alone, with two drones around four sides: a wall at 1.50 m against 1.48 m true. A villa is far bigger. Using loss as planting strength and as a wall count is the new part.

## Kit, time and price

Each officer: analyser kit, 2.4 GHz unit on the same pole, curtain, phone. One mast shared. Walls 4 min, through-loss 4, people 6, mast 4: about 18 min (guess). Two analyser kits about USD 2,950 minimum, USD 6,400 comfortable (buy list, 2026-12-12); radios B about USD 500, curtains and mast about USD 800 (guess). Above 2.94 GHz the analyser's floor is port leakage (50-60 dB, datasheet): test on day one.

## Three cheapest tests that can kill it

1. **Planting on stored G502 scans** (laptop, free). I predict at least 80 % of the walls the reader misses lie where planted walls are also lost (guess). Dead if they do not line up.
2. **A real house, two cheap 2.4 GHz boards:** loss through one block wall, two walls, an open doorway, a wooden door. I predict 8 to 15 dB per 20 cm block wall (NIST at 2 GHz: 8.3 to 15 dB) and a doorway 5 dB or more under the wall beside it. Dead if one wall's loss varies from spot to spot by as much as a whole wall.
3. **A sitting person behind a real block wall,** B at legal power, 2 min, then the empty room. I predict a breathing line 10 dB over the empty room (guess). Dead if not.

The curtain test is already queued (Claude Q2: 18 dB, dead under 15).

## Not answered

Not at all: P1.4-1.6, 1.8-1.10; P2.2, 2.3, 2.7, 2.8; P3.4 (where each antenna is, my biggest gap), 3.6, 3.8; P4.1-4.4, 4.9, 4.11 (no path to 99 %); P5.4, 5.5, 5.7-5.11; P6.3, 6.10-6.12; all of P7; P8.1-8.9; P9 except the curtain; P10.5-10.10; P11.1, 11.2, 11.7, 11.10, 11.11.

Only in part: P1.1-1.3, 1.7; P2.4, 2.5, 2.10; P3.3, 3.9, 3.10; P4.5, 4.7, 4.8, 4.10; P5.1-5.3, 5.6; P6.4, 6.6-6.9; P8.10; P10.1-10.4; P11.3, 11.6, 11.8.
