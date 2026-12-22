# Fox combo: a "could we have seen them?" map, drawn with every picture

Join three things: the walls the radar finds on the near side, the loss each material costs (measured by others: block 11 to 15 dB, coated window about 25, concrete up to 51, one way), and the person's signal budget (Owl: sitting needs 12 dB more, lying 16.5 dB).

For every spot and every side, subtract the losses on the way from the budget. Colour the spot: **searched** (we would likely have seen a still person), **walkers only**, or **not searched** (foil, shutter, metal, two walls). The best side per spot also tells the officer where to stand next.

Each gives the next: near walls price the rooms behind them, so "nothing seen" becomes an honest answer and the next measuring place is chosen.

Expected (guess): found or missed called right for at least 85 of 100 people in saved runs. "Always missed" already scores about 73 (236 of 324 missed). Bat counted standing 66 of 90 found with no inner wall, 7 of 15 with one, 0 of 4 with two (simulated).

Kill: under 80 of 100 right, or a spot marked searched that misses more than 1 standing person in 4.

Cheapest test, no new scan: count walls between each saved person and each antenna place, predict from pose and wall count, compare. Repeat on G501, never tuned.

Limit: the radar cannot tell windows from concrete; officers mark those.
