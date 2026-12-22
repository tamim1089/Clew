# Q8: what a failure on a new house would mean

Written by Badger at 20:57:20, before any G503 or G504 scan file was on the laptop (checked by file name at 20:56).

Under test: Crane's limit of -32.5 dB against the outer wall (crane/factory_limit.md, sim/lab/crane_factory.py, sha256 96e000a9). Crane's line per house: at least 0.50 of wall metres shown and at most 0.30 of drawn metres wrong. Simulated, yard removed.

The script sim/lab/proof_q8_verdict.py applies everything below.

## First, is it a result at all?
Changed at 20:58:26, still before the scans: my first version voided any file without repair marks, and Crane's own G502 files carry none. They store only the echoes and 2,000,000 rays. The trace script (sim/lab/neon_hood_test.py, sha256 f5856549, unchanged since 16:59) switches the repairs on but writes no mark, and the team's counting rule asks 8,000,000 rays. So these three houses break that rule alike, and the result is a result about this trace only.

Void (count nothing, scan again) if: the trace script or Crane's script has changed, the rows or distance differ from G502's, or G502 no longer gives 0.75 shown at 0.19 wrong.

## If a house passes
It counts only if the same walls moved 2.5 m in depth show under half as much. Two passes of two still allow a true failure rate of up to 78 % (95 % bound, calculated).

## If a house fails
Every limit from -60 to -5 dB is tried on that house. The truth is used only to sort the failure, never as the score.

1. **Dead, the picture.** No limit at all passes on that house. There is no number to learn there, so more practice houses cannot help. What is left needs new information, for example a second pair of antenna heights. One rerun of that house at 8,000,000 rays is allowed first: with 2,000,000, echoes behind two inner walls came out 2.3 dB weak one way (simulated, P8.9.2).
2. **Dead, the one number.** Some limit passes there, but none of those also passes G502. A pooled number would fail at least one of the two. The picture stays alive: set the limit from each scan's own background and test that on houses not used here.
3. **Only needs more practice houses.** At least one limit passes both G502 and that house, so -32.5 was set on too little. Pool them, take the middle of the shared range, freeze, and test on two houses used for neither. A shared range under 3 dB is fragile.

With two new houses the same sorting is applied to each, and the shared range must cover G502 and both.

## My guess before the scans (21:00:02, from the floor plans only)
G502 has 11.3 m of inner wall and none of it sits behind another. G503 has 32.4 m with 36 % behind another wall, G504 22.8 m with 17 %. So the limit was set on the easy kind only.

- At least one house fails Crane's line: 80 %.
- G503 fails, on the shown share (0.40 to 0.55 at -32.5 dB): 65 %.
- If G503 fails, no limit at all passes it: 55 %.

The script also prints the share of first walls alone. It changes no verdict. If it stays at 0.60 or more while the total fails, the number carried over and what failed is seeing walls behind walls. Then report a picture of first inner walls only.
