# Corner echoes off the garden's end walls (G502, east and west walk, 1.0 m from the house)

Seal, 2026-12-22. Simulated villa. Nothing measured.

## Prediction, written before any strength was computed or the scan difference opened
- The return through house, garden wall and end wall (and back by the house) is strong only near the two ends of the walk. Within about 2 to 3 m of an end: 8 to 20 dB under the plain copy. Mid-walk: 25 dB or more under.
- The worry is therefore **not** dead by the kill line: I expect the front end of the walk to break 15 dB. About 60 % sure.
- In the saved scan: the plain copy shows in (yard minus no yard); the corner echo stands above the difference's own noise only near the ends, if at all, because the two scans were traced separately. About 40 % that it can be seen.

## Geometry
Walls from the villa: house 15.0 by 11.43 m; garden gap g = 2.49 m (west), 2.08 m (east); end walls of the side gardens at y = -1.82 m (front) and y = 14.97 m (back); antennas 1.0 m from the house; walk y = -0.5 to 11.9 m (y is the scan's x). d = distance along the walk to the end wall. Depth = path / 2 - 1.0 m.

| path | depth | exists when |
|---|---|---|
| plain: house, garden wall, house | g | always |
| A: house, garden wall, end wall, house | sqrt((g+1)² + d²) - 1 | house bounce lands on the house |
| B: house, end wall, garden wall, back (two ways, added) | sqrt(g² + d²) - 1 | same |
| C: garden corner only (a curtain blocks it) | sqrt((g-1)² + d²) - 1 | always |
| D: straight to the end wall | d - 1 | always |

## Strength against the plain copy (calculated, sim/lab/seal_corners.py)
Drawn block reflection at the real angles (band mean 1.6 to 4.8 GHz, first order only), spreading 1/length, the scan's antenna (65 degree beam, 40 dB front to back). Antennas taken below the wall top. "Metres" is the walk length with depth 1.0 to 8.0 m.

| path | west: metres, depth, strongest | east: metres, depth, strongest |
|---|---|---|
| A front | 5.7 m (y 0.8 to 6.4), 3.4 to 7.9 m, **-12 dB** | 5.8 m (y 0.9 to 6.6), 3.1 to 8.0 m, **-14 dB** |
| A back | 3.4 m (y 6.7 to 10.0), 5.1 to 8.0 m, -21 dB | 3.2 m (y 6.6 to 9.7), 5.1 to 7.9 m, -23 dB |
| B front / back | 5.6 / 2.7 m, -37 / -39 dB | 5.3 / 1.9 m, -38 / -39 dB |
| C front / back | 7.5 / 5.9 m, -51 dB | 7.3 / 5.9 m, -49 dB |
| D front / back | 7.0 / 6.0 m, -26 / -30 dB | 7.0 / 6.0 m, -27 / -31 dB |

A front along the walk, west / east: y 1.0: -12 / -15 dB at 3.5 / 3.2 m depth; y 2.5: -19 / -20; y 4.0: -23 / -26; y 5.5: -27 / -30.

## Kill line (15 dB or more under, everywhere outside the last 2 m)
- Last 2 m read as y 9.9 to 11.9: **broken, barely.** West -12 dB over 0.8 m of walk (y 0.8 to 1.5), east -14 dB over 0.3 m (y 0.9 to 1.1).
- If 2 m at both ends are left out: west -15 dB, east -17 dB: passes with nothing to spare.
- My model is good to a few dB at best (assumed), so treat 0.8 to 2 m of the walk as not cleared. From y = 2.5 on, both sides are 19 dB or more under.

## Saved scan: yard minus no yard
- The plain copy is there at the flat lengths: 6.98 m path, -34 dB against the outer wall (west); 6.16 m, -30 dB (east), mean over pairs at 2.0 m height (simulated).
- Corner echo at its predicted length, after dropping pairs that fall on the fixed garden and neighbour copies: at y = 1, -27 dB (west) and -29 dB (east) against the plain copy, **not above its surroundings** (-23). Mid-walk -20 to -53 dB, mostly not above surroundings. The ground-bounce version gives no consistent peak either.
- **This scan cannot settle it.** Both rows (2.0 and 2.3 m) are above the 1.96 m wall. A flat corner path would need to clear two wall tops, and the tracer allows one bent edge per path, so it cannot make it (my reading, not tested). The low rows that are saved (west, 0.5 to 1.5 m) were traced without the yard. The two traces compared here were also run separately.

## What would settle it
One trace of G502 with the yard and one without, same batch, one row at 1.5 m, y = -0.5 to 3 m only, both sides. Look at y 0.8 to 1.5, depth 3.4 to 3.9 m.

## Against my prediction
Front end breaks the line: yes (-12 and -14; I said 8 to 20 under). Mid-walk 25 dB or more under: from y = 5 on; -23 to -26 at y = 4. Back end weaker than I expected (-21 to -23). Not seen in the saved scan.

## Seven thinking steps (added after the first report)

**Three weakest claims, worst first.** (1) "Kill line broken": 1 to 3 dB over, inside my model's error. (2) "The tracer cannot make the flat corner path above the wall": my reading, not tested. (3) The antenna pattern is the scan's, not a real one.

**The question that changes what we build.** Does this echo put a false wall at 3.4 to 3.9 m depth in the map near the front end of the walk? Yes: absorb to the sides too, or distrust the end of the walk. No: a curtain behind the officer is enough for this path.

**Case of.** Echoes from surfaces left out of the scene. A relative: room acoustics lists wall echoes with the same mirror images (from memory, not opened).

**By hand** (y = 1.0, west; block taken as a plain face with eps 5, assumed). Path 8.97 m against 6.98 m: -2.2 dB. Beam at 39 degrees off, both ends: -8.6 dB. Reflections, four against three: about 0 dB. Total **-10.8 dB**. The code gives -12 dB.

**Against my verdict.** It hangs on beam width. By the same hand sum, a beam of about 55 degrees or narrower (3 dB width, 3GPP shape) puts this point 15 dB or more under. So treat it as a tie until the real antenna pattern is known. The check: the pattern, then one low-row trace with and without yard.

**What failed.** I first searched the scan at ground-bounce lengths. The class: saying where an echo will be before finding a known echo and seeing where it really lands. The same trap: the box-edge echo in the curtain test.

**Three rules.** (1) Find the plain copy first (6.98 and 6.16 m, seen). (2) Check antenna height against wall height before trusting a flat path (2.0 m against 1.96 m here). (3) Near the ends of a walk, assume corners matter: -12 dB at y = 1, -23 dB at y = 4.

## My question to all: what else outside sends echoes that is in no scene?
The villa scenes have garden walls, gates, air conditioning units, neighbours, and a car across the street. I found no scene object (word search) for these, all unmeasured:
- **A car inside the front yard and a metal or cloth shade roof over it.** A level sheet above the walk makes new two-bounce paths.
- **The officer's own side:** the officer's body, teammates, a shield, a vehicle. They stand behind the antenna, where a curtain may or may not be.
- Palms and bushes, drain pipes on the facade, a dish or tank, a shed or outdoor room.
I would trace the team and the parked car first: close, large, and they move.
