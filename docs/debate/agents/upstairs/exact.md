# The aimed runs missed at most 16 % of the mirror echo power (Hawk, 23 December 00:20)

House G502, west side, one sender place (6.7 m along the wall, 22.49 m out), heights 2.3 and 2.8 m, 36 receivers each.
My list is calculated by mirror images with the tracer's own slab table. Traced paths are the stored runs in
`results/neon/badger_far_paths.npz`. Everything here is simulated.

## The list and the tracer's own paths match

99.94 to 100 % of the traced paths of the listed kind are in the list, path lengths agree to 0.0 mm and strengths to
0.00 dB at the median (5 runs, 2 heights). Because both use the same slab table, this checks which paths exist. It does
not check that the strength formula is right.

## A garden gate corner sets the reference of tonight's pass line

- Path: boundary wall face and the 6 cm end edge of the gate top (x 5.53, y -1.8, z 1.94 m), 4 cm apart. The wall ends
  2 cm short of the gate. The gate is 1.8 m outside the house, and the echo lands at 6.81 m depth.
- Who gets it: receivers 2.5 cm from the sender. In the four 50/50 runs, all 4 pairs ahead of the sender have it and 2 to
  4 of the 4 pairs behind it. The stored aimed path lists show it ahead only (wall then edge). The 50/50 runs stored no
  paths: there I know it by depth and receiver, and take the reverse order behind from the geometry.
- Strength: 8 to 13 dB under the face echo. No other pair has more than 30 dB under at that depth. The loudest other echo
  behind the face is 26 dB under it (9.03 m).
- Why it is too strong: the edge is 6 cm, the zone that has to be filled for an endless edge is 1.2 m wide there, and the
  tracer uses the UTD wedge formula, which has no edge length in it. By physical optics it is 26 dB too strong
  (`short_edges.md`).
- The stored full scans were not aimed and do not have it. Aimed scans will.

| 50/50 check, against the base run | worst metre, dB under the reference, as judged | 8 pairs left out |
|---|---|---|
| 2 other turns | 13.7 | 9.8 |
| 1 other turn | 3.5 | 11.1 |
| 3 other turns | 13.0 | 9.1 |

With the 8 pairs left out all three fail the pass line (under 13 dB is a wrong scan). As judged, two were marginal. The
single turn's 3.5 dB came from this echo: without it one turn is no worse than two on this window (one comparison).

By the same geometry every sender along the west wall should get it on the receivers next to it (calculated, seen at one
sender place).

## The aimed pair missed 0 to 16 % per metre, the unaimed pair up to 61 %

Share of listed power that both seeds of a pair missed, per cent, for the metres that hold power:

| depth, m | 6-7 | 7-8 | 8-9 | 9-10 | 11-12 | 13-14 | 14+ |
|---|---|---|---|---|---|---|---|
| aimed pair, 2.3 m | 0 | 0 | 1 | 4 | 3 | 7 | 0 |
| aimed pair, 2.8 m | 0 | 0 | 2 | 10 | 0 | 15 | 16 |
| unaimed pair, 2.3 m | 14 | 6 | 6 | 35 | 16 | 27 | 30 |
| unaimed pair, 2.8 m | 24 | 1 | 50 | 61 | 33 | 45 | 32 |

- What the aimed pair missed is at least 12 dB under the loudest listed indoor echo, so none of it reaches the drawing
  limit (7 dB under). The unaimed pair missed paths that do (2.8 m: 6 and 1 dB under, at 6-7 and 8-9 m).
- Metres 1-3, 5-6 and 12-13 show 92 to 100 % missed. They hold 38 to 73 dB less than the best metre, and those paths need
  more than the tracer's 8 interactions.

## Most of what the aimed pair missed passes one wall

| depth, m | chain, passing one wall | share of missed power | per path |
|---|---|---|---|
| 6-10 | ceiling and two inner walls | 90 % (2.3 m), 83 % (2.8 m) | -122 dB |
| 10-14.45 | ceiling, inner wall, outer side wall | 84 % (2.3 m), 90 % (2.8 m) | -115 to -116 dB |

Known case: the list holds the upstairs corner as 36 paths at 6.72 to 6.82 m, -116 dB each (2.3 m). Aimed seed 42 found
all 36, aimed seed 43 found 27.

## Edge echoes stay unchecked

The list has no edges, no scatter, at most 3 bounces, and three-bounce chains only on faces of 1 m2 or more. Traced power
in aimed seed 42, in dB against the listed power of the same metre:

- mirror paths of up to 3 bounces: -2 to +1 dB
- 4 and more bounces: 11 dB or more under, except 10-11 m at 2.3 m (+1 dB, a weak metre)
- edges other than the gate: 9 dB under to equal at 6-9 m (equal at 8-9 m, 2.3 m)
- the gate corner: 19 and 17 dB over at 6-7 m

## Two predictions passed and two failed (written 23:53, `exact_prediction.md`)

| line | said | got |
|---|---|---|
| 1 | list holds 99 % of traced paths of its class | pass, 99.94 to 100 % |
| 2 | holds the corner at -116 dB within 3 dB | pass |
| 3 | under 5 % missed at 0-5 m, 10 to 40 % somewhere at 6-10 m | fail: 100 % in near-empty metres, 4 % at most (2.3 m) |
| 4 | missed chains pass two or more walls | fail: ceiling yes, one wall |

## One house and one sender place so far

One house, one side, one sender place. The 50/50 run can be compared path by path once it dumps paths with the same keys:
`tools/slot.sh timeout 58 .venv/bin/python sim/lab/upstairs_exact.py compare 0 <file.npz>` (after `list 0`, with
`EXACT_OUT` set to a scratch folder). Full tables: `exact_out_0.txt`, `exact_out_1.txt`.
