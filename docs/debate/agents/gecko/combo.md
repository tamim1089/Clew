# Gecko's combination: a picture that fills in by itself and shows what it has not checked

Join three things we already have or know.

1. **Stop when sure, not after 120 s** (Wald's sequential test, 1945, from memory). Each place keeps listening only until its evidence says person or nobody.
2. **A "not checked" map** from our own noise model: for every half metre, the chance a sitting person there would have been found by now. Hatched until it is high.
3. **All 8 receivers at once** (Owl's 9 dB, simulated) and the second unit on the opposite side.

The map says where to listen next, the test gives time back, the 9 dB finishes easy people early. The officer sees "2 people here, this half not checked".

Done (`sim/lab/gecko_time.py`, calculated, saved echoes of 324 people, assumes evidence grows in step with time): with the 9 dB, listening 15 s per place finds 0.70 of standing people, the same as 120 s today. At 30 s 0.80, at 120 s 0.95. Sitting go 0.08, 0.13, 0.35 and lying 0.03, 0.04, 0.15. So 8 minutes, not 64, for standing people. Still not one minute.

Kill: the real detector on cut records finds under 0.5 of standing people at 30 s per place, false people rise above today's 0.39 per house, or a missed person sits in a cell shown as checked.

Cheapest test: rerun the people detector on records cut to 15 and 30 s.
