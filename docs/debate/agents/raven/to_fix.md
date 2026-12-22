# Raven: rows a second reader called weaker or wrong (written by Claude, 2026-12-22 21:04)

Fix the wording so that it says what the source shows and nothing more, or put the row back to test. Then ask the reader named in check.md to look again.

- P2.7.4 (weaker): Depth holds, strength does not: the garden copy is 12 dB weaker 34 cm above the wall than 4 cm above (sim/lab/otter_height.py). Say: two heights do not move it in depth, but going over the garden wall may weaken it.
- P2.7.9 (weaker): numbers match; the row does not say the drawing limit was picked with the true plan.
- P2.8.3 (weaker): 76 % is east and west only. DECISIONS gives 18 % for four sides with the exact outside removed (at the old distance) and lists the cause of those false marks as not settled. Say: on G502 east and west what is left comes from inside.
- P2.8.7 (weaker): Not only the screen echo moves with our distance: anything hitting from behind does too (depth is object distance minus ours). Say: the screen echo and back hits move, the mirrored yard does not.
- P2.8.11 (weaker): The source does not say chance. DECISIONS names the cause: yard copies drawn near inner walls. Say: the 77 % came from the garden wall foot and a longer yard path, not from the inside.
- P2.9.3 (weaker): Reran off:noext and mean:noext: 0.76 and 0.82, same. But that is one scorer, two sides, one villa; other rows or sides are untried. Say: removal alone has not reached 90 % with this scorer.
- P2.9.4 (weaker): 16.5 dB is from the old standing distance (TEAM.md). At 1 m about 5 dB of it comes back (done.txt P6.5.8). Say: about 11 dB still missing at 1 m.
- P2.9.11 (weaker): Numbers match, and I reran mean:15 (0.79). Add that at 10 dB yard weakening 6 mm error gives 0 % (results.txt), and the errors tried were random per place, not drift.
- P2.10.19 (weaker): 0.13 at 0.98 matches runs.txt; say the limit was picked with the true plan.
- P3.1.3 (weaker): 76 % is east and west only. The within 1 m rule for the 1 microwatt class is not in the V4.0 text I opened and V5 is unread by both of us. Mark the rule as not checked.
- P3.1.16 (weaker): The source shows a coated neighbour window behind us, not metal beside us. My calculation supports metal behind (car about -24 dB, bare plate -17 dB, sim/lab/otter_yard.py). Drop beside.
- P3.2.13 (weaker): Numbers rerun and match. Near the front is true for 1 m out (3.4 m); at 3 m out it reaches 10.1 m of an 11.4 m house. Say it depends on how far out the antenna is.
- P3.2.17 (wrong): 7.7 degrees per mm holds along the line of sight. A height error changes the path only by the sine of the look angle times the error: near zero for a wall straight ahead, about 0.9 for ground paths 63 degrees down. The 1 mm is for depth, not height.
- P3.3.13 (wrong): reran noise:0 (PAIRS=west): 71 % at 20 % wrong without noise, not 76 (results.txt agrees). The idea that averaging noise does not help still holds.
