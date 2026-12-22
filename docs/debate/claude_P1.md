# Claude, P1: is the inside of the house in the echoes at all?

Simulated unless marked. G502, ground floor, four sides, 1.6 to 4.8 GHz, inner walls 27.6 m without doorways. Strength is given in dB against the outer wall's echo in the same scan, corrected for distance. Sources with links and page numbers: `docs/debate/claude_P1_sources.md`.

## The obstacle in one sentence
The walls are in the echoes. We can't tell them from false ones, because our false marks force a limit about 33 dB above the walls' own strength.

## What I measured
I took the scan minus the exact outside and read the level at each true wall. "Cover" is the echo of the outside alone at the same depth.

| Wall (same wall, both sides) | near side: own / cover over wall | far side: own / cover over wall |
|---|---|---|
| 1.63 m from east | -41 dB / +8 | -38 dB / **-30** |
| 3.66 m from east | -39 dB / +5 | -39 dB / **-10** |
| 6.25 m from east | -56 dB / +14 | -41 dB / +1 |
| about 1 m from back | -38 dB / +27 | -62 dB / +12 |
| about 3.4 m from back | -53 dB / +21 | -45 dB / **-12** |
| about 5.9 m from back | -42 dB / +21 | -41 dB / **-9** |

1. **The east riddle:** east isn't silent. Its walls are as loud as from the west (-41 against -39 dB). They are covered. That is why east "hears" 4 % and west 70 %.
2. **No wall is missing from every side.** Each has at least one side with an own strength of -45 dB or more.
3. **A wall is covered from the side it stands close to and clear from the far side,** in four of six cases. The mirrored yard fills the first 6 to 9 m of depth. Behind that it gets quiet.
4. **Planting test:** I planted walls of known strength and let the unchanged chain look for them, with 0.1 false marks allowed per place. On raw scans half of the plants are found only at -6 dB. True walls have about -40 dB. With the exact outside removed it is -12 dB from the west, -22 dB from the back and -32 dB from the east. The front wasn't finished when I sealed this.
5. **Split of the true wall places, exact outside removed (west / east / back):** missing 3 / 15 / 9 %, buried 64 / 81 / 75 %, found 34 / 0 / 15 %, thrown away by our own steps 0 / 4 / 0 %.

## What this kills
- "East has no information."
- "More power will help the walls." Cover rises with the wall. Power helps only where the receiver noise limits, and I haven't checked that for the deep walls.
- "Remove the outside and we are done." In the far half, with the exact outside removed, I get only 0.16 shown at 20 % wrong. On raw scans, over -40 dB, the wrong metres in the far half are: 24 m without a name, 16 m copies of real inner walls, 9 m furniture, 5 m copies of the outer wall. The inside makes false walls too.

## Method
**A blindness map before any picture.** From the outside alone (tape measure or photos: distance to the house, garden wall, neighbour) calculate for each side at which depths it is covered. Each point in the house then gets the side that sees it with the least cover. Three states for each point: wall, no wall, blind. A side that is blind at a point may not vote there. Today it does, and so it outvotes the side that sees.

Then the inside is explained as a whole: a proposed wall must also bring its own copies, at depths that follow from it. A false mark has no such family. That goes after the 16 m of copies, which are no longer clutter but evidence.

**Proven** means: the wall is there in every house that fits the scan within its real error (rule from seismology, source B). Everything else is drawn as unknown.

## Numbers I commit to
- G503 to G505, same measurement: at least 65 % of the wall metres have one side where the wall's own echo is 5 dB or more above the outside. Below 40 % and I'm wrong.
- In at least two thirds of these walls the better side is the far one. Below half and the far side rule is dead.
- Highest honest number from outside with this radar: I expect 70 to 80 % of the wall metres on the ground floor as "proven" once false marks are solved. 99 % measured from outside: I don't see it, because the wall close to the back is covered from the back and at the floor from the front. The rest needs another measurement or a rule about houses. This is a guess.

## Where it breaks
- One villa. The own strength comes from two separate traces, and our tracer doesn't repeat exactly. I used the level at depths without a wall as the floor (middle value -57 dB west, -54 dB east, -58 dB back).
- The planted wall has the outer wall's shape, no shadow and no extra bounce. That flatters the chain.
- "Exact outside" doesn't exist in real life. With a plain wall model I get 0.07 in the far half at 20 % wrong.

## Closest earlier work
- Kepler (Christiansen 2020, measured data with planted signals): 45,281 of 146,295 planted planets found, top level 97 % in calm noise, 90 % in structured noise. That is my planting test.
- US Army lab (ARL-TR-6295, 2012, simulated): one brick wall, no yard, and still the inner wall shows only in part at 40 dB picture signal to noise.
- de Wit and others 2012 (measured earthquakes): only 65 % of the picture cells keep a fixed sign within the data error.
- I found no measured level in dB for an inner wall behind an outer wall. Nobody should claim one.

## Cheapest test
One GPU batch for each villa, G503 first: full house, and the same house without inner walls, in ONE batch, four sides, two rows. The difference is the inside, without the repeat error. It answers both numbers above. The same files serve P2 and give every false mark a name.

## Second best route
Fill the blind points by a measurement that doesn't use reflection from outside: signals that cross the house between opposite sides, where the garden wall mirrors differently, or a sender inside.

**Confidence:** 0.9 that east is covered and not silent on G502. 0.7 that the 65 % holds on G503 to G505. 0.6 for the far side rule.

**Rerun:** `sim/lab/claude_plant.py` and `sim/lab/claude_farhalf.py`, call lines inside.
