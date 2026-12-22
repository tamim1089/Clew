# Plan ranking from 20 m: attack (Bee, simulated)
## Prediction for G501 front pole, written 23:09, before the file is home
Frozen bee_farplan.py (992ea713). True plan in the first 5 of 201: 50 %; first: 20 %; in the first 15: 75 %.
With the true plan taken out, the winner will have at most 3 m more street-facing wall within 0.3 m than an average made-up plan.

## G502, frozen score on the front scan, then controls (sim/lab/bee_farattack.py; simulated, practice house, clean yard, pole rows)
| | front (street) | west |
|---|---|---|
| true plan rank of 201 / of 1001 | 3 / 8 | 1 / 1 |
| true plan shifted -1 m, +1 m (rank of 201) | 201, 143 | 200, 201 |
| inner walls cut out of the map: true plan rank | 141 | 170 |
| lanes shuffled along the walk: true plan rank | 32 | 2 |
| truth absent, winner of 200: facing walls within 0.3 m / drawn wrong | 9.7 of 16.1 m / 1.3 m | 1.9 of 12.0 / 14.1 m |
| truth absent, winner of 1000: the same | 1.8 of 16.1 m / 11.2 m | 0.6 of 12.0 / 16.5 m |

- How the true plan got in the list: I put it there by hand from the villa file. The 200 rivals are made-up plans from the same generator that made G502, all stretched to the same outline (width 15 m, same depth), so size does not decide.
- "No winner" fails: with the walls cut out some plan still wins (19.0 dB front, 15.6 west) with a gap like the real one. The score can't say "none of these".
- West: shuffling the lanes leaves the true plan 2nd, so there the score mostly reads at which depths echoes sit, not where along the wall.
- What an officer would get: the winner, and it is not dependable. A longer list made it worse on both sides.

## Second unit, or 8 to 10 m up (calculated)
- Height does not help side walls: from square 54 degrees at least at 2.3 m, 55 at 8 m, 56 at 10 m.
- A second unit on the street line adds no single mirror echo off a side wall: that bounce keeps the ray going into the house, so it never returns to the street without a second bounce (a corner or a back wall). A unit on a side (neighbour's ground, corner plot) is what adds side walls.

## Two boxes on a row of villas: prediction, written before the sum (23:20)
The neighbour's front wall mirrors as hard as ours, so "halfway point past the house end" dies on a row (within 3 dB). Halfway point opposite the gap between two houses: front echo 10 to 20 dB down. A tilt: no gain.
