# How many rays (sim/lab/ray_seeds.py, G501 back, simulated). Written 2026-12-22 09:52 before the run
Whole path list, one sender per trace, 80 percent through. Difference between two seeds against the echo itself:
4 to 7 m deep: 4 million 3 to 16 dB under the echo (known), 8 million 6 dB lower than that, 16 million 10 dB lower.
Decision rule: take the smallest number whose seed difference is at least 10 dB under the echo from 0.5 to 7 m in every window; if none reaches it, take 8 million, because of memory and time, and write the depth where the scan stops being reliable.

## Result, written 2026-12-22 10:07 (simulated, ray_seeds.txt; test ran 09:52 to 09:55 with the 64 million slot table)
Neither 4 nor 8 million rays has the seed difference 10 dB under the echo from 0.5 to 7 m in all three windows (x 6.1 m, 0.5 to 2 m: 5 to 6 dB; x 9.1 m, 4 to 7 m: 10 to 11 dB). By the rule: 8 million, with the depth limit written down.
The gap at x 6.1 m was mostly the duplicate table, not the rays: with 134 million slots or more it is 28 dB (spec_cmp.txt). With the large table and 8 million rays the worst parts are x 9.1 m, 4 to 7 m deep: 10 dB, and 7 to 10 m: 11 dB.
The predicted extra 6 and 10 dB from more rays did mostly not come.
Not tested: other villas, other sides, the upper floor.
