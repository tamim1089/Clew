# Duplicate-path table (SPEC_TABLE), G501 back, 8 million rays, one sender per trace, simulated. Written 2026-12-22 09:56 before the run
Ray result just before: 4 to 7 m deep the seed difference is 10 to 19 dB under the echo with 4 and with 8 million rays; 16 million is no clear gain. At x 6.1 m, 0.5 to 2 m deep, it stays at -45 dB with an echo of -39.
Idea: 2 to 4.6 million paths fall into 64 million slots, in two tables, and a path is dropped if either slot is taken: about 4 to 7 percent of the real paths are lost at random.
Prediction: with 268 million slots the seed difference at x 6.1 m, 0.5 to 2 m, falls from -45 to -60 dB or lower, and 268 against 536 million slots with the same seed differ by less than -60 dB.
If not, the table is not the cause.

## Result, 2026-12-22 09:58 (simulated, spec_cmp.txt)
Held at x 6.1 m: seed difference -45 to -67 dB with 134 or 268 million slots. 268 against 536 million slots, same seed: -92 to -170 dB. 64 against 536 million: up to -48 dB at an echo of -42 (x 9.1 m, 0.5 to 2 m).
Real windows have 72 receivers, three times this test, so scans use 268 million slots, 8 million rays, one sender per trace. What remains at 2 to 7 m is ray error, 10 to 21 dB under the echo at x 9.1 m and more at 6.1 m.
