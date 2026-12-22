# Badger v2: hear it, or say it was not searched

Status of numbers: S simulated, C calculated, G guess, M measured by others. We have measured nothing.

**Principle.** Draw a thing when a measurement that can physically contain it shows it. Use a second look to throw out junk that one side owns. Don't demand two witnesses before drawing a wall. Call every place we could not have heard "not searched".

## Targets

| Target | How, and whose part | Expected today | Dies if |
|---|---|---|---|
| Ground walls | 1 m out, four sides; screen to the ground with no slit (Claude); two or more antenna heights against the wall foot (Claude) | 46 % of wall metres at 20 % wrong with today's 12 dB screen (S, Raven's curve); 76 % with the yard fully gone (S) | under 50 % on a new villa with a frozen threshold |
| Upstairs walls | Same from a 4.0 to 4.3 m mast. Second method: the wall and ceiling corner seen from below (Hawk) | 0.45 to 0.75 (C, Hawk) | corner under 6 dB in a full-wave run |
| Doors | Rows counted from the indoor floor, read at the door step (Beaver, Mole); wall line from a high row or the corner (Crane, Hawk) | open beats solid wall 71 times in 100, shut 72 (S, true walls used; Mole) | floor 0.9 m up puts the rows out of reach |
| Furniture | Low rows; list "object" or "metal" only (Bat) | 2 of 18 pieces, 16 false, by a blind rule (S, Fox and Beaver) | no better rule in two tries |
| People | Each officer listens alone, two sides, radio on the ground, random look times (Wolf), 8 receivers | standing 0.92 to 0.95 (G, Claude); sitting 0.61 to 0.73, lying 0.25 to 0.46 (C, Crow); behind one inner wall mostly standing only (Bat) | sitting under 0.40 in Claude's 30 dB run |
| Screen for the officer | "sure" from echo strength on the side that hears it; "not searched" hatched dark (Heron); scan time and north (Heron) | none | officers read hatching as empty |

## Dropped, and what killed it

1. Loss through the house to count walls and veto ghosts. Beaver: spread per wall, a 0.7 m Fresnel zone and doorways (C).
2. One officer sending, the other receiving, for breathing. Lynx: helps in about 1 case in 100 (S). Wolf: a chest does not change the straight-through phase (C).
3. The opposite side as a condition for a wall. My run: 0.76 falls to 0.56, and marks heard by one side are wrong less often (S, one villa).
4. A bare two-port analyser as the radar. Its floor is 53 dB over the simulator's (datasheet and C); walls then score 0.00 (S). With one 20 dB amplifier it is inside the 33 dB that still gave 0.75 (S).
5. Quoting the 10 % and 1 % wrong numbers. A few millimetres of antenna error swing them between 0.00 and 0.76 (S).

## New joins

1. **One junk, one cure.** The screen removes the flat garden-wall mirror. Antenna height moves the wall-foot echo (0.35 m at 1.5 m height, Claude), and a real wall stays put. The ceiling corner (Hawk) comes from above, where yard copies don't. Test them one at a time, then together.
2. **Frozen threshold plus "not searched".** What we draw must survive a threshold picked without the truth. On G502, picking it on one half of each wall gave 0.08 wrong on the other half one way and 0.51 the other (S). Crane got the same.

## Position is the easy part for walls

Sway of 5 cm, even during a 0.4 s sweep, keeps 0.74 at 20 % wrong (S, yard removed). Offsets of 2 cm between places keep 0.77. Breathing is different: it needs millimetres (Raven).

## Kit and time

The field radar needs 8 receivers. Hawk guesses 1,000 to 2,000 EUR a set (G). A LibreVNA is a bench tool: one receive port, 40 ms a sweep at its fastest. About 20 minutes a house (G).

## Three tests that could kill it

1. **Frozen threshold.** Pick it on G502, score G503 and G504 from 1 m once (GPU). My guess: the wrong share lands outside 0.10 to 0.30 on at least one of them.
2. **Closed screen plus heights 0.8, 1.2, 1.5 m** (Claude, running). My guess: yard down 15 dB or more, walls 0.6 or more.
3. **One real block wall** with a LibreVNA and one amplifier, predictions written first. Through loss, mean of 1.6, 2.0, 3.2 and 4.8 GHz: our drawn hollow blocks give 13.3 to 16.3 dB without plaster (C, 10th to 90th of 24), US block measured 13.0 (M, NIST). With plaster I expect 14 to 18. The simulator's wall is wrong if we read under 11 or over 20 dB.

## Vote

**Build first:** test 3. Every number above comes from a simulator we have not yet checked against a real wall.

**Trust least, of my own:** "planted targets" to call a room empty. It still leans on a loss taken along a straight line, and Beaver is right that energy goes round.
