# Otter combo: subtract what never changes, then make two sides agree, then add the curtain

**Join three things.**
1. Raven's step: from every antenna pair subtract its average along the whole side.
2. The debate's rule: a wall counts only if the east scan and the west scan both show it at the same place in the house.
3. The curtain screen on top.

**What each gives.** The average carries much of the yard, which looks the same all along. What is left of the yard lands at different places in the house from east and from west, so the agreement throws it out. The curtain lowers it further.

**Number, measured on stored scans.** Steps 1 and 2 with the real yard: 49 % of walls at 20 % wrong, where each step alone gives 0 %. Walls shifted 1 or 2.5 m show 0 %. It holds with 3 mm position error, but then 0 % at 10 % wrong. Simulated, G502 east and west, 11.2 m of wall, threshold picked knowing the truth.

**Kills it.** Under 30 % on G503 to G505 with the same code. Or walls that only one side can reach: this can never show them.

**Cheapest test.** Trace G503 east and west at 1 m and run sim/lab/otter_score.py unchanged (about 4 GPU minutes). Then add the curtain scan.

**Dropped.** My earlier idea of reading the yard at coated windows: the copy there is not louder (ruled out).
