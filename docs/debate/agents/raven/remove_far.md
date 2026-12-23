# Taking the outside out of stored 20 m files (group OUTREMOVE, Raven)

All numbers simulated. Scorer: Crane's rule C, unchanged, depth under 6 m only, walls of both floors. "true" = true wall places with a mark within 0.20 m; "false" = marks with no wall within 0.30 m.
Limit -32 dB is Crane's frozen one. The lower limits show what is under it; none was picked.

## The two near lines (Ant)
Hollow block echoing in itself (0.3 to 1.0 m) and roof edge with one leg over the ground (1.12 to 1.26 m).
Removal: for each pulse, its own face echo times a template of what follows the face by 0.25 to 1.5 m. Script sim/lab/raven_remove.py.
Depth span taken from Ant's numbers. Built on G502 west, then run unchanged on G502 front, G503 front, G502 west drone.

Template from the same file (middle value over places, per antenna heights and spacing):

| file | limit dB | true m before / after | false m before / after |
|---|---|---|---|
| G502 west pole | -32 | 0.0 / 0.0 of 3.5 | 0.0 / 0.0 |
| G502 west pole | -40 | 0.0 / 0.0 of 3.5 | 19.8 / 1.5 |
| G502 front pole | -32 | 4.2 / 4.2 of 17.5 | 0.0 / 0.0 |
| G502 front pole | -40 | 5.0 / 5.0 of 17.5 | 9.7 / 1.8 |
| G503 front pole | -32 | 6.4 / 6.4 of 19.0 | 13.7 / 5.3 |
| G503 front pole | -36 | 7.6 / 7.6 of 19.0 | 23.0 / 20.4 |
| G503 front pole | -40 | 7.6 / 7.6 of 19.0 | 25.0 / 29.9 |
| G502 west drone | -32 | 3.4 / 3.4 of 3.5 | 1.3 / 1.3 |
| G502 west drone | -40 | 3.5 / 3.5 of 3.5 | 21.2 / 9.5 |

- True metres never changed. The G503 front row at -40 got worse, so it is not a free gain below the frozen limit.
- G502 west pole shows 0 of 3.5 m at every limit, before and after, so that side says nothing about true walls.
- G502 front high (8 and 10 m) not usable: the face echo is too weak for the template.

Other templates, G502 west pole at -40 dB, false metres (19.8 before):
- outer block alone from the block solver (knows the block exactly, never looks at other places): 11.5
- median from G502 front file: 12.0. From the G503 front file (another block) the echo gets louder, not weaker (-23 against -33 dB at 0.6 m).
So the line can be predicted from the face echo and the heights only in part. A template from the same file is what removes it.

## Does it eat a real wall?
A made-up flat echo at -35 dB added to part of G502 west, then removed (sim/lab/raven_remove_plant.py). Echo left, dB against what was added:

| share of the side covered | 0.45 m | 0.9 m | 1.15 m | 2 m and 4 m |
|---|---|---|---|---|
| 20 % | -1.6 | -1.6 | -1.6 | 0.0 |
| 40 % | -4.1 | -4.2 | -4.1 | 0.0 |
| 60 % | -6.5 | -6.6 | -6.5 | 0.0 |
| 80 % | -13.4 | -13.9 | -13.7 | 0.0 |
| 100 % | -22.4 | -25.3 | -24.8 | 0.0 |

So yes, within 1.5 m: a wall or corridor wall running along more than about half the side is lost. Nothing deeper than 1.5 m is touched.
Use it as a second picture beside the untouched one, never in place of it.

## Garden-wall copy
Unaimed west scan: middle lane -39 dB. Aimed scans (copy_check_aim.txt): middle lane -28 dB west, -22 dB front, over -32 dB in 100 % of wall-free lanes (simulated). Rule C draws none of it only because it drops the garden depth +- 0.25 m.
Agreed with Otter and Ibis: not drawn, and that strip is shown as not looked at.

## Other methods, depth 0.25 to 6 m
mean6 = plain average over places taken off; rank3 = the 3 strongest patterns over places taken off (per antenna heights and spacing).
heights = draw a mark only if the 2.3 m pole and the 2.8 m pole both give it.

False metres at -40 dB (true metres at -40 dB are unchanged except where noted):

| method | G502 west pole | G502 front pole | G503 front pole | G502 west drone |
|---|---|---|---|---|
| nothing | 19.8 | 9.7 | 25.0 | 21.2 |
| near-lines template | 1.5 | 1.8 | 29.9 | 9.5 |
| mean6 | 1.6 | 0.5 | 25.4 | 2.6 |
| median6 | - | 0.7 | 26.0 (true 7.5) | - |
| rank1 | - | 0.5 | 15.9 | - |
| rank3 | 1.6 | 0.5 | 6.8 | 2.5 |
| heights | - | 14.2 (true 4.8) | 1.2 (true 1.1) | - |
| true m, nothing -> rank3 | 0.0 -> 0.0 of 3.5 | 5.0 -> 5.0 of 17.5 | 7.6 -> 7.6 of 19.0 | 3.5 -> 3.5 of 3.5 |

- rank3 passes the group's mark (false halves at the same true metres) on G502 and G503 at -40 dB.
- At the frozen -32 dB only G503 had false marks: 13.7 -> 4.2 m with rank3, true 6.4 m both times. The others stay as they were.
- heights: ruled out. It throws away true walls with the false ones (G503 6.4 -> 0.6 m at -32).
- G503 with rank3 at -36 dB: true 7.6, false 5.4 m, against 6.4 and 13.7 with nothing at -32. The limit must not be picked from this; test -36 on a far file nobody has scored.
- Not run: rear antenna (no data), bright points, seismic multiple removal, sharpness and mirror pairs.

## What rank3 and mean6 do to a made-up wall (G502 west pole, -35 dB, dB against what was added)

| share of side | rank3, any depth 0.45 to 4 m | mean6, any depth |
|---|---|---|
| 20 % | -2 to -3 | -2 |
| 50 % | -7 | -5 to -6 |
| 80 % | -10 to -12 | -14 to -15 |
| 100 % | -12 to -16 | -23 to -39 |

A wall along the whole side is weakened, not only near the face. So these go beside the untouched picture, not in place of it.
Numbers: remove_far.txt, remove_far2.txt. Scripts: sim/lab/raven_remove.py, raven_remove_plant.py, raven_remove_run.sh, raven_remove_run2.sh. Scan copies are deleted after scoring.

## Frozen rank3 rule (12-23 00:16, before any G501, G504 or G505 far scan existed here)
sim/lab/raven_rank3.py, sha256 ba7657923861104da8267b1ad99e48a09602ea3375ab1d01cb8b297bb69d2b75 (read only). Scorer crane_far_v3.py, sha256 1023978666c31ec9...
Main limit -32 dB, second -40 dB. Pass line, at -32, faces of a house summed, whole picture: false metres at most half AND true metres at least 95 %; 2 of 3 of G501, G504, G505. Under 0.5 m false before = not passed.

Practice (whole picture, simulated, true / false m, before -> rank3):

| scan | -32 dB | -40 dB |
|---|---|---|
| G502 west pole | 13.5 / 1.9 -> 13.5 / 1.9 | 16.5 / 24.0 -> 16.5 / 5.8 |
| G502 front pole | 9.1 / 2.1 -> 9.1 / 2.1 | 13.9 / 14.7 -> 13.9 / 5.5 |
| G502 west drone | 8.3 / 2.2 -> 8.3 / 2.2 | 9.6 / 24.6 -> 9.6 / 5.9 |
| G503 front pole | 0.0 / 24.0 -> 0.0 / 14.5 | 0.0 / 40.8 -> 0.0 / 22.7 |

On G502 at -32 the false marks are all deeper than the rule reaches, so it changes nothing. G503 front shows 0 m true here because its only heard wall lies in the unseen garden strip.

Prediction:

| house | false after / before, -32 | true kept, -32 | passes? | false after / before, -40 |
|---|---|---|---|---|
| G501 | 0.6 to 1.0 | 95 to 100 % | no | 0.2 to 0.6 |
| G504 | 0.6 to 1.0 | 95 to 100 % | no | 0.2 to 0.6 |
| G505 | 0.6 to 1.0 | 95 to 100 % | no | 0.2 to 0.6 |

So I expect the pass line to FAIL at -32, and the gain to show at -40 with the same true metres.
The script prints grey strips per scan (0.25 to 1.5 m plus any depth where it took off -40 dB or more) and writes lines and strips to raven/rank3_<house>_<side>_<kind>.json.

## Rear antenna (calculated, not traced)
Antenna in docs/hardware.md: Sevskiy AN220207-001. Front to back from the maker's plot (straight back only): about 13 to 28 dB over 1.6 to 4.8 GHz, middle about 17 dB.
A second one, facing the street, with r = front to back, levels compared at the same delay (rear minus front):
- echo from a real wall inside: the rear antenna hears it r weaker: -r.
- copy of a thing behind us, by way of our wall: the front antenna gets it over two paths, each r weaker (+6 dB together); the rear one gets one path in its main beam: r - 6.
- difference between the two cases: 2r - 6 dB = 28 dB at r 17 (20 dB at r 13, 50 dB at r 28).
So yes: "rear stronger than front minus 3 dB" would mark a copy from behind, with 14 dB to spare each way at r 17 and 10 dB at r 13.
Not in the sum: angles off straight back, coupling between the two antennas, a face that is not flat, a wall and a copy at the same depth (the stronger one wins).
Needs one more antenna (USD 48.99 plus cable, price in hardware.md) and a receive port or switch (not priced).

## The two aimed G502 scans (04:00, rule unchanged; practice house only, simulated)
| side | -32 without | -40 without | -40 with rank3 |
|---|---|---|---|
| front: true / false / drawn m | 7.0 / 2.1 / 9.1 | 13.6 / 13.7 / 27.8 | 13.6 / 4.6 / 18.7 |
| front: share of drawn that is wrong | 0.23 | 0.49 | 0.25 |
| west: true / false / drawn m | 12.9 / 3.8 / 18.4 | 16.1 / 31.0 / 50.2 | 16.1 / 10.0 / 29.2 |
| west: share of drawn that is wrong | 0.21 | 0.62 | 0.34 |

- -40 with the rule against -32 without: on the front yes, 13.6 against 7.0 m true at about the same wrong share (0.25, 0.23).
- On the west no: 3.2 m more true wall costs 6.2 m more false, and the wrong share rises from 0.21 to 0.34. So it is not shown to be better on both sides.
- Against my prediction: at -40 false after / before is 0.34 (front) and 0.32 (west), inside the 0.2 to 0.6 I gave; true metres unchanged. At -32 nothing changes, as practice showed before.
- The pass line is not tested: it was set on G501, G504 and G505, and those were not scanned. G502 is the house the rule was made on, so this is not evidence for unseen houses.
- Grey strips grew: front 0.25 to 1.5 and 1.75 to 2.0 m; west 0.25 to 1.5, 2.45 to 2.7, 2.9 to 2.95 m.
