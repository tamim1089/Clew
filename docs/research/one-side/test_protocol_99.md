# One-time test on 40 new villas (G401 to G440). Written 2026-12-22 07:38, before any of them was scanned

All simulated. Nobody opens, draws or tunes on G401 to G440 before the score. Practice: G501 to G540 and all older villas.

**What counts as one case.** The villa. Pieces of one villa share its walls, damp and neighbours, so 720 doorways are far fewer than 720 independent cases (Hurlbert 1984, pseudoreplication). Every number gets a 95 % range from drawing villas again with replacement (10,000 times).

**What is scored, and how**
| Part | Number | Reached when |
|---|---|---|
| Walls, each floor | metres of real inner wall shown, metres drawn wrong (within 0.25 m, today's scorer) | 99 % shown, 1 % wrong |
| Doorways | open and shut separately: found, right state; marks without a doorway | 99 % |
| Furniture | found with right place, size and type; boxes without a piece | 99 % |
| People | found and called a person; false people per house; cat or shoe called a person | 99 %; 1 in 100; 1 in 100 |

**What 40 villas can prove.** The practice set has 2,261 m of wall on the ground floor, 2,181 m upstairs and 720 doorways, so walls and doorways can show a gap of a few percent. False people cannot be settled by 40 houses: with 0 false in 40 houses the true rate can still be 7.2 %, with 0 in 300 houses 1.0 % (exact binomial, 95 %). So the people test needs at least 300 houses. Several placements of people in one villa help less than new villas, because the walls stay the same: use 40 villas with 8 placements and report both the count per house and the range over villas.

**Order**
1. Rules, thresholds and code are frozen and hashed (sha256) in results/oneside/around/final99/FROZEN.txt, with a prediction for every number.
2. Scans of G401 to G440 go into the list "test". Maps only, no pictures.
3. One script scores all parts once and writes the table. Failed scans are traced again before the score.
4. A number under 99 % is written as not reached. A second try needs 40 more new villas (G441 on).

**Same conditions for all.** The generator already draws damp, windows, neighbours, ducts, close walls and garden walls of 1.5 to 4 m. Added on the raw scans before mapping, with fixed seeds per villa: clutter at fixed places in the house, antenna pair errors, noise, the three blocked bands with the repair, and position errors of a moving radar. The levels are fixed in FROZEN.txt before the scans.

**Named limit (2026-12-22, decision of the lead).** G401 to G440 can only support "new villas of this one 15 m wide type".

**Named limit (2026-12-22, decision of the lead).** Inner walls are 10 cm, real ones probably mostly 20 cm; second wall then about 5.5 dB weaker (calculated).

**Named limit (2026-12-22, decision of the lead).** Scores before 15:00 on 2026-12-22 use even slabs, not hollow blocks.

**Named limit (2026-12-22, decision of the lead; numbers corrected after recalculation).** The reader takes 8.7 cm of extra depth for each inner wall passed. That fits an even 10 cm slab. Calculated, straight on: behind each inner wall passed, walls appear about 9 cm too deep if the inner wall is an even 20 cm slab, about 11 cm too deep if it is 10 cm hollow block with plaster, and about 16 cm too deep if it is 20 cm hollow block with plaster. The thickness is not known on site, so the rule has to treat it as an unknown later.
