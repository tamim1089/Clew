# Bee combo: walking paths judge the house (hex decides if plans may be used)

Join: people tracker (P6) + candidate plans (hex's plan, sister plans or generated) + indoor-navigation map matching. No new parts.

The tracker gives where a moving person went. Nobody crosses a wall except at a door, so each plan is asked for its best legal path near the track, and the cheapest plans win. The winner flags impossible marks and gives wall places to test with echoes. Tracks also show doors without any plan.

Calculated (geometry only, no radar, G501 to G505, 201 plans, 12 walks, 0.6 m error): true plan ranks 1, 1, 3, 2, 1. Echo fit, same villas and rivals: 21, 1, 128, 19, 98. At 1.0 m error: 2, 1, 5, 2, 8. With 3 walks: 2, 20, 6, 2, 4.

Limits. A removed wall is never noticed. A made-up wall is rejected in about half of 40 tries. Sitting people give no path. False marks and missed points are not tested.

CLOSED 20:49: tracks as radar hears them fail with 8 radars (Ant, walkers.md); a night gives 0 or 1 walks in 20 minutes (estimate).

Kill it: run the detector on simulated walks. Drop it if the true plan misses the first 10 in 3 of 5 villas, or echo fit does better.

Cheapest test: feed stored or new detector tracks to sim/lab/bee_mapmatch.py in place of its noisy tracks.

Nearest work: RISE (77 GHz, radar indoors).
