# Attack on the 20 m plan (Badger, 23:02). Calculated; sim/lab/proof_far_checks.py

## The "14 dB easier" sum (claude_far_sums.py)
The arithmetic holds for endless flat mirrors: -15.6 to -1.8 dB against the outer wall. It does not make walls easier:
- Copies and clutter at the same depth gain just as much, and against noise the wall is 13 dB weaker.
- At 27 m the first Fresnel zone is 2.25 m across (1.06 m from 1 m). A 0.9 m doorway dips 7.6 dB (12.0). A 0.5 m
  piece of wall loses 10.1 dB (3.7), a 1 m piece 4.2 dB (0.7).
- "6 cm along the wall" holds for point things (poles, corners, edges). A flat wall face blurs over about that zone.
- A mirror echo from a standing wall comes from the antenna's own height. From drones at 4.5 and 6.0 m, ground floor
  walls give none. Only wall and floor corners return, behind furniture. "Down at a slant to 1 m height" is line of
  sight, not an echo.
- Our tracer makes each facet a mirror and softens edges with first-order diffraction only; diffuse scatter is off.
- Slant and garden wall: at 2.3 to 2.8 m the mirror paths are level and pass 0.3 to 0.8 m over a 2 m wall, inside the
  Fresnel zone there (0.7 m). The low rows go through the wall and will see copies at 1 and 2 garden depths.
- Better than feared: houses behind the radar now mirror to 22 m or deeper, behind the far wall of the house.

## People
The 1 microwatt budget counts noise only. Behind the same block wall a breathing person is 34.8 dB under a still inner
wall in the same range cell. The radar's own motion must be repaired to 0.14 mm just to draw level, 0.04 mm for 10 dB.
A walking man or a drone moves centimetres. Picking the breathing rhythm out of the motion may buy this back; untested.

## Is the tracer right at 22 m?
8e6 rays put 1,315 rays on each m2 of house face, 121 times fewer than the 1 m scans. The path list is retried when
full. The duplicate table is 2^27 in this script, 2^28 in the villa scans. The check: one window with seed 42 and 43,
and table 2^27 and 2^28; outer wall echo against the mirror formula.

## Five likeliest false claims tomorrow
| claim | why it would be false | who closes it |
|---|---|---|
| "It works from the street" | clean yard, neighbours and car removed, a straight exactly known line, G502 is practice | Crane (unseen), Raven (yard) |
| "It finds people from 20 m" | noise budget only; the radar's own motion and tracer noise left out | Owl |
| "Drones see inside" | no mirror echo from ground floor walls above 3.5 m | Hawk |
| "6 cm sharp", or a 144p picture | 6 cm is for points; walls and doors blur over 2 m | Heron, Gecko |
| "We know the exact hardware, it is legal" | UAE wall radar rule ends about 1 m from the wall and bars aircraft; no bench test yet | Seal, Lynx |

No part is near 99 %. Any sentence saying so is a sixth false claim.
