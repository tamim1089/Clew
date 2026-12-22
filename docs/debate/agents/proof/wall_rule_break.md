# Trying to break Claude's wall pass (G501 and G505, west and east). Simulated.

## Lines written 22:47:44, before any run
Rule under test: sim/lab/claude_wall_rule.py (sha256 93b795336bb97c44): limit 7 dB under the house's loudest inner
echoes, lines 15 cm nearer. Its claim: G501 0.52 shown, 0.09 wrong; G505 0.55, 0.16.
Test: the same 7 dB and 15 cm, but every house focused with one outer wall (0.20 m, permittivity 5.07, the middle of my
24 drawn blocks) instead of each house's own value from the house file. My own scorer, not Claude's or mine from before.

- **Borrowed:** with the fixed wall, G501 or G505 shows under 0.50 or is over 0.30 wrong.
- **Partly borrowed:** both still pass, but one loses more than 0.05 shown or gains more than 0.05 wrong.
- **Not borrowed:** both pass and neither moves by more than 0.05.

My guess: not borrowed, 65 %. G501 sits 0.02 above the line, so a small loss kills it. G504 is the house I expect to
suffer: its file value is 3.15, so the fixed wall pulls its lines about 9 cm nearer, on top of the 15 cm (calculated).

## Second set of lines, 22:52:48, after the first results and before these runs
First results (same 7 dB and 15 cm): fixed wall G501 0.52/0.09, G505 0.55/0.26 (was 0.16). Standoff taken 10 cm too
short: both dead (0.58 wrong). G502 with the garden left in: dead (0.15 shown, 0.90 wrong).
Guesses: the standoff read from the data is within 3 cm of 1.00 m and scores move under 0.03. A 3 cm short standoff
passes, 5 cm fails on one house. A house width wrong by 10 cm costs under 0.10 shown. Receiver noise 10 dB worse
passes, 20 dB worse kills G505.

## Results (run 22:47 to 22:57). All simulated
Own drawing and scoring code in sim/lab/proof_break.py (sha256 starts b49337a03d9cabf2 for the first set,
f7a8bb28d34b5cf8 after adding the second; the as-frozen G505 row came out identical again). The focusing is shared.

| what the focusing was told | G501 shown / wrong | G505 shown / wrong |
|---|---|---|
| as frozen (outer wall from the house file) | 0.52 / 0.09 | 0.55 / 0.16 |
| one wall for all houses (0.20 m, permittivity 5.07) | 0.52 / 0.09 | 0.55 / 0.26 |
| standoff read from the scan (0.997 to 1.002 m) | 0.52 / 0.09 | 0.55 / 0.21 |
| standoff believed 3 cm short | 0.52 / 0.09 | 0.55 / 0.32 dead |
| 5 cm short | 0.52 / 0.09 | 0.54 / 0.33 dead |
| 10 cm short | 0.52 / 0.58 dead | 0.63 / 0.58 dead |
| 10 cm long | 0.52 / 0.09 | 0.54 / 0.27 |
| house width 10 cm short | 0.49 / 0.46 dead | 0.55 / 0.42 dead |
| 10 cm long | 0.52 / 0.09 | 0.55 / 0.16 |
| no outer windows or doors told | 0.52 / 0.09 | 0.55 / 0.16 |
| receiver noise 10 dB worse than the 1 microwatt budget | 0.51 / 0.09 | 0.55 / 0.16 |
| 20 dB worse | 0.44 / 0.12 dead | 0.62 / 0.76 dead |

Practice houses with the fixed wall: G502 0.74 / 0.14, G503 0.50 / 0.11, G504 0.71 / 0.28 (was 0.80 / 0.28).
With the standoff read from the scan G503 drops from 0.502 to 0.498 shown, a hair under the line.

**Garden left in (only G502 has such a trace, same day, same rays): 0.15 shown, 0.90 wrong. Dead.**

By my lines: partly borrowed from the house file (G505 wrong share up 0.10). Guesses that missed: 3 cm short does kill,
and a short width does far more than cost shown walls.

## The neighbours are mirrored into the house
The plot walls are 1.96 m high and the antennas at 2.0 and 2.3 m look over them at the neighbours' 7 m walls, 5.65 m
west and 4.15 m east. Sound goes to our own face, back to the neighbour, to our face again and home. My first
line positions from that path, 5.50 and 11.00 m, missed by 16 cm. Adding the focusing's own through-wall term (after
seeing the miss, so not a test) gives 5.35 and 11.15 m. The lines are at 5.34 and 11.16 m and nowhere else
(sim/lab/proof_yard_ghost.py).
Blanking both depths brings the limit back to -28.6 dB and shown to 0.68, but 27 m of other false lines stay.

## The search window starts inside the wall's ringing
The search starts 0.6 m behind each face. 10 cm less puts it in the outer wall's own ringing, and a line appears along
the whole east face (85 marks on G501, 80 on G505). Asking for a true peak repairs G501. G505 stays dead. A laser gives the
width to 1 cm, so the risk is a real outer wall that rings longer than ours.

## Still taken from the house file, not varied
House depth (lane grid), exact antenna positions along the track, a track exactly parallel to the face, and rows at
2.0 and 2.3 m.

## Rules so far (each can be proved wrong)
1. A flat wall behind the antennas, taller than them, is drawn inside the house at its own distance. Wrong if a trace
   with such a wall shows no line there.
2. A limit taken from the house's own echoes holds only while its loudest inner echoes are walls. One ghost lifts it and
   the walls drop out. Wrong if a house's limit jumps and its walls stay.
3. The search must start beyond the outer wall's ringing. Wrong if starting at 0.5 m is harmless on a new block recipe.
