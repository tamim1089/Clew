# Hawk blueprint, version 2

None of these numbers is measured; S means simulated, C calculated and G guessed.

**Principle:** draw a wall from the level look, except at depths where something outside mirrors in; there a second look must speak, or the spot is drawn as not searched.

## Targets

| Target | How, and whose part | Expected | Dies if |
|---|---|---|---|
| Ground walls | 1 m out, four sides, stick 0.7 to 1.3 m on a timed tripod, officers round the corner (Owl). Level look; at copy depths the ceiling corner (mine), after a head at 2.3 m places the copies (Owl) | 0.76 with the yard gone, 0.46 behind today's 12 dB screen (S, Raven) | under 0.50 on a new villa, limit frozen |
| Upstairs walls | Same from a 4.0 to 4.3 m pole (height Gemini). No drone (rules, Owl) | 0.55 at 20 % wrong, yard gone, low rows; 0.20 high rows (C); Crane's ground limit fails upstairs | low rows under 0.35 |
| Doors | Wall line from a high row (Crane), rows counted from the indoor floor (Beaver) | shut door beats 0.87 of solid places (C, one route) | east scan shows no gap |
| Stairs | Step corners climbing with depth (Beaver) | no number | no comb with real risers |
| Furniture | Low rows; say "object" or "metal", no names (Bat) | 2 of 18 pieces, 16 false (S, Fox) | |
| People | 2.4 GHz at 25 mW hears the rhythm (Claude), 8-receiver radar places it (Owl), random look times (Wolf) | sitting 0.86 with 8 receivers and the rhythm, 0.45 with one (S, C) | sitting under 0.40 with 8 |
| Cat, shoe | A shoe does not move; a low small mover is "small living thing" (Owl, Badger) | no number | a cat on a bed |
| Officer's picture | Walls sure, likely, unknown; "not searched" hatched (Heron); "empty" only where a planted breather is still found (Badger) | | officers read hatching as empty |

## Full wave check of my corner (the kill line was 6 dB)

Ground wall at 1.63 m, 2D full wave (S, not a real wall): the level look beats what is there without the wall by 41.6 dB, the corner by 9.3 dB (roof slab) and 12.3 dB (hung ceiling). The corner passes its line but is the weaker look at this depth. The level look also shows a copy of the garden wall at 0.94 m, which a 40 dB back lobe would keep 5 dB under our wall (C).

Same wall moved to 2.08 m, where the garden wall mirrors: the level look loses (-16.6 dB) and the corner keeps 11.5 to 12.7 dB.

The metal frame alone leaves the corner as it was. With an air duct beside the wall, a pipe, a cable tray and the balcony slab it dies (-28 dB slab, -18.5 dB hung ceiling) and false peaks stand 24 to 34 dB above the wall, while the level look keeps 35 dB (12 dB with only 7 of the 13 sending heights). Even clean, the strongest false peak matches the wall. So the corner cannot search; it only confirms a known depth.

## The new join

**Laser metre, then pick the look** (my geometry, Owl's copies). A laser metre from the antenna to each outside wall gives both copy depths before the scan, each less 0.15 m: the reading plus the standoff (mirror copy), and the reading itself (40 dB weaker, through the back lobe; 0.93 m by hand, 0.94 m in full wave). There, check with the corner if no duct or pipe runs along that wall; else hatch as not searched.

## Kit, walking plan, price

Per side: analyser, switch, stick, tripod, second radio; one shared 4 m pole. Walls need 2 to 5 cm position (Badger: 5 cm sway keeps 0.74, S); people need millimetres, so a still tripod (Raven). Walls 4 min, upstairs 4, people 8: about 20 minutes a house (G). Shop prices without tax: LibreVNA EUR 380, Vivaldi 1.2 to 9 GHz GBP 38, amplifier GBP 202 (none in stock).

## Dropped, and what killed it

- "The yard buries the level look": full wave; my model's 15 cm cell let outside echoes in.
- "A level echo with no corner is furniture" and officers standing by the sticks: Owl, both show up inside.
- Drone: the wall radar class bans aircraft (Owl).
- "The yard hides the doorway": my own 25 cm gate.
- "Nothing outside echoes from above": Owl's neighbour balcony reads as a ceiling corner 4.15 m inside (C).
- "The corner is new": TNO patent US 9851439 (2009, fees paid 2025) puts a tilted antenna mast on a van and finds wall and ceiling corners on both floors, and says to use horizontal polarisation. Check before selling in the US.

## Cheapest tests that could kill it

1. The upstairs traces from about 21:40 (predictions posted).
2. If hex allows a purchase: a room with a metal-framed ceiling and a duct along the inner wall 2 to 2.5 m away, 0.6 m stick; the corner must stand 6 dB over the same focus where there is no wall.
3. GPU: G502 east with the inner wall at 2.08 m (2D: level fails, corner +12 dB). Script not written, so not queued.

## Not answered

P1, P2, P3.4, P3.8, P3.10, P4.2, P4.3, P4.8 to P4.11, P5.4 to P5.11, the rest of P6, P7 to P11.

## Vote

**Build first:** Badger's real block wall with a LibreVNA and one amplifier, predictions written first: our simulators have not met a real wall.

**Trust least, of mine:** the ceiling corner, because it works at known depths only, dies beside ducts and pipes, rests on 2D and image models and is already patented.
