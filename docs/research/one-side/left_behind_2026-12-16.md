# Left-behind transmitter: drawing side walls from one side

Written 2026-12-16, 20:19. Status of every number is given. Gates: `GATES_leftbehind.md`. Code: `sim/lab/left_behind.py`, `sim/lab/duplex_map.py`.

## The problem

A side wall runs straight away from the officer. A smooth wall reflects like a mirror, so its echo goes deeper into the house and never comes straight back. With transmitter and receiver on one panel, only the corner where it meets a facing wall returns an echo, and that gives one point per wall.

## The idea

Leave one small transmitter standing on the walk line and walk on with the receivers. The wave goes: transmitter, facing wall, side wall, receiver (or the other order).

With the side wall at x = c, the facing wall at depth h from the walk line, the two units D apart and m halfway between them:

- path length L = 2 sqrt((c - m)^2 + h^2)
- angle off the wall normal: tan(theta) = (c - m) / h
- the bounce on the side wall is s = (D / 2) / tan(theta) in front of the corner

With one panel D = 0, so s = 0: only the corner. As D grows, the bounce point slides along the side wall toward the officer. At 45 degrees every 2 m of separation covers 1 m of wall.

Two consequences:

1. Walking away from the standing unit, dL/dx = -sin(theta): the side wall's path gets shorter. A facing wall's path, the front wall's path and the direct path all get longer (dL/dx = +D/L). A filter on the sign of this slope separates them. In the self-test it keeps the side wall at -0.1 dB and the front wall at -26.2 dB (modelled).
2. If both people walk apart at the same speed, m stays fixed, so L and theta stay fixed while s slides. The side wall then sits at one constant path length. Not tested yet.

## First result, villa A, one standing unit at each end (simulated, 20:17)

Antenna heights 3.0 and 3.4 m, 1 uW per tone, 1 m/s, noise included. Facing wall at y = 5 m taken from the villa file (gate L8 still open). Best dB over noise along the wall:

| Side wall | Depth from the front wall | Villa A | Same villa, inner side walls removed |
|---|---|---|---|
| x = 6 | 2.5 to 5.0 m | 29 to 30 | 5 to 14 |
| x = 6 | 0.5 to 2.0 m | 14 to 17 | 14 to 17 (so not from the side wall) |
| x = 10 | 3.5 to 5.0 m | 24 to 27 | 5 to 7 |
| x = 10 | 0.5 to 1.0 m | 17 to 20 | 5 to 8 |
| x = 10 | 1.5 to 3.0 m | 7 to 10 | 7 to 10 (nothing seen) |

- Gate L1 as written FAILED: over all true places the median was 4.9 dB against 4.4 dB elsewhere, because two standing units light only part of each wall.
- Where the wall is lit, the control drops by 12 to 24 dB, so the echo does come from the side wall.
- Doors do not show at these heights, because the wall continues above a 2.1 m door. Doors need lower antennas.
- Strong false places at x = 2.2, 6.8, 8.2 and 12.8 (38 to 44 dB) also appear without side walls. x = 6.8 and 12.8 fit the outside columns at x = 9.85 and 14.85 m (computed: equal path length near m = -0.7 and 0.4 m). They agree from one standing place only, so voting between standing places should remove them.

## Closest published work

| Work | What it does | What is different here |
|---|---|---|
| Single-side two-location imaging, Sensors 2016 (PMC5038719, text searched) | A 2 by 8 array at two spots on one side; images the building corners and guesses the walls between them | The two units are apart, and the echo draws the wall along its length |
| Double-reflection dictionary, EURASIP 2019 (s13638-019-1530-1, text searched) | Uses the double bounce to sharpen corner points | Same difference |
| Duplex or prism waves in oil exploration (Marmalyevskyy 2005, Malcolm, Dai and Schuster 2013; search summaries only) | Image steep salt flanks from the surface with the same double bounce | Same physics, another field. This is the source to credit. To read in full |
| 3-D building structure from two moving platforms (IEEE 10475432; search summary only) | Transmitter and receiver move in step outside the building, transmission mode | To read in full: are both units on the same side? |

Claim allowed today: "We have not found one-side through-wall work that draws side walls along their length with separated units." It is not proven new until those papers and a patent search are read.

## What could kill it

1. The two units need a shared phase. The direct path between them can carry it, but a car or a body in between breaks it.
2. Furniture or cupboards against the side wall.
3. Rough or damp walls: the path crosses the front wall at a slant.
4. Position errors of both units.
5. The ray tracer treats walls as ideal flat mirrors.

## Update 20:31: control, held-out villa, doors, prior art

All simulated. One standing spot every metre from -3 to 17 m, antennas 3.0 and 3.4 m.

| House | Drawn | Found | False share |
|---|---|---|---|
| Villa A (rule set here) | x 5.95 and 9.95, 4.75 m each | 0.559 | 0 |
| Villa A without inner side walls | nothing | | 0 |
| Villa B (rule unchanged, first look) | x 8.00, 4.0 m, plus a false 1.0 m at x 8.75 | 0.333 | 0.200 |

- Back rooms are missed on both. On A the wall shows when noise is left out, so it needs more signal or a longer coherent sum.
- Doors: with one unit at 2.6 to 2.85 m and the other at 0.7 to 1.1 m the bounce falls under the 2.1 m door top. Without noise the echo drops by about 30 dB at the door edge (spot at -1 m). With noise it is too weak, because the low leg crosses the garden wall. A unit hung over the garden wall is being tested.
- The path formula is now the general one (mirror image of the transmitter in both walls), checked against the old one: no difference when both units are on the walk line.

Prior art, read further:

- Dai and Schuster 2013 (SEG, key parts read: introduction, method idea, conclusion): image the flat reflectors first, then image the double bounce for the vertical ones, and use dip filtering. Our two steps are the same two steps. The physics and the recipe are theirs and older; what may be ours is using them through a house wall with a standing unit and a walker.
- Setlur, Amin and Ahmad 2011 (search summary only): uses echoes of a target bounced off side walls to find the side walls. Must be read in full.
- "Building layout reconstruction with transmissive and reflective signals" (search summary only). Must be read in full.
- CN118393502A (search summary only): one station with both antennas moving along the wall. Not the split we use.
- One patent search in English found no match. Chinese and Google Patents still to be searched by hand.
