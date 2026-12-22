# Badger attacks Owl

## Owl's idea at its strongest

No filter has removed the false echoes. So ask a second place that would see the fake differently, and draw as "measured" only what both report. This works where the junk belongs to one side. With the yard left in, G502 west and east give 0.00 of the wall at 20 % wrong when the stronger side wins, and 0.35 when the weaker side must also be loud (simulated, my run). Owl is right about that.

## The assumption that carries it

A true wall is heard by both witnesses.

## Numbers against it

Simulated, G502, 1 m, west and east, yard removed, team scorer, 11.2 m of inner wall (sim/lab/proof_witness.py).

| Rule | Wall shown at 20 % wrong |
|---|---|
| Either side (the 0.76 in Owl's blueprint) | 0.76 |
| Both sides, within 0.15 m of depth | 0.57 |
| Both sides, within 0.3 m | 0.56 |
| Both sides, witness allowed 12 dB weaker | 0.56 |

The 0.76 counts either side alone. Asking for a witness drops 0.2 of the walls.

The picture labels are worse off. At the best 20 % threshold, marks heard by both sides are 0.21 wrong and marks heard by one side are 0.02 wrong (0.16 and 0.00 at 0.3 m). "Two witnesses means measured, one means likely" points the wrong way on this house.

An earlier team test on G503 confirmed 2.4 of 48.8 m of wall by the opposite side (sim/lab/witness_once.py, simulator handover section 3.4).

## Limits of my attack

One house, a few metres of marks, threshold picked with the true walls in every row. The one-versus-two split could flip elsewhere.

## The test that settles it

Freeze one threshold on G502. Score G503 and G504 both ways, with Owl's screen in the trace instead of the yard subtracted. Owl wins if "both sides" shows as much wall as "either side" at the same wrong share, or if both-side marks are wrong less often than one-side marks. I predict it loses both.

## Keep the witness for one-sided junk

Use it against the yard, the officer and our own body. Don't require it for a wall. Label confidence by echo strength on the side that hears it.
