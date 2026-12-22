# Crow: the near-scan test for the two-round search. Sealed 2026-12-22 20:41, before any people_near result

All simulated. Ground floor of G501 and G502 only, 32 places 1.0 m from the house wall, 27 draws a villa: 54 floors, 162 people, about 54 of each posture. Both are working villas, so passing is not a final test.

## Runs
From the queued job: near_120, near_b10_120, near_480, empty_120. Extra, after it, same traced paths (`sim/lab/crow_near_extra.sh`): near_r1_60, near_b10_r1_60 (LOW=2), near_b10_480, empty_60, moving_120 (no person; curtain and fan moving).
Without the extra runs the two-round search is NOT tested. The queued job alone has no 60 s run and no fan or curtain.
"+10 dB" adds 10 dB to every person. It stands in for 8 receivers at once (+9 dB). It is not a receiver model.

## What is scored (`sim/lab/crow_near_score.py near <out folder>`)
Sitting, standing and lying separately. A person counts when a mark that the detector calls a person lies within 1 m, one mark per person. Ranges by drawing the 32 spots again, 3000 times.
False people: marks matching no person and no cat, per ground floor, times 2 to give "per house".

## How round 2 picks (no truth used)
Round 1: 60 s at all 32 places. Suspects: the 2 strongest marks with total evidence 30 or less (stronger ones are already certain). Each gets its 2 places with the most evidence. Empty slots go to the next best places of suspects, then of other marks.
Round 2: 480 s at those 4 places. Total time 32 x 60 + 4 x 480 = 64 minutes, as today.
A round-1 mark scores its own evidence plus, at the 4 places, the evidence of the round-2 mark within 1 m. Person if over 6.0 (today's limit) and the same height rule. Round 2 adds no new marks.

## Steady and not steady
The simulator holds one breathing rate for the whole 480 s. Real breathing drifts, so the 480 s result is the hopeful one.
Not-steady version: the 480 s at a place counts as 4 unrelated 120 s listens (4 x the 120 s evidence). Evidence still adds; no narrow rate line builds up.
What breaks if breathing is not steady: the long listen spreads over several rate patterns, noise enters with each, and the gain over 120 s falls toward plain adding. Pauses, talking and position changes are in neither version.

## Predictions (from the budget on ground floors, fitted at the old distance; ranges are my judgment)
| arm | sitting | standing | lying |
|---|---|---|---|
| equal time, no extra | 0.25 (0.15 to 0.40) | 0.80 | 0.06 |
| two rounds steady, no extra | 0.37 (0.20 to 0.50) | 0.90 | 0.13 |
| equal time, +10 dB | 0.63 (0.45 to 0.75) | 0.99 | 0.32 |
| **two rounds steady, +10 dB (main)** | **0.75 (0.55 to 0.85)** | 0.98 | 0.48 (0.25 to 0.60) |
| two rounds not steady, +10 dB | 0.66 (0.48 to 0.78) | 0.98 | 0.38 |

The budget itself says 0.80, 0.70 for the last two; I lowered the main one because matching marks between runs loses some.
False people, main arm: 0.7 per house (0.3 to 1.3). **I expect the false-people kill line to be crossed.** The reason: the old saved runs already give 18 of their 21 false marks on the ground floor, 0.67 per house counted this way.

## Kill line (set by Claude)
Main arm: sitting under 0.50, or more than 0.39 false people per house, and the road is dead as built. Moving-curtain and fan marks are added to the false count as their own line; either line over 0.39 kills. If the moving runs are missing, false people cannot pass.
The not-steady arm is reported beside the main one. If only the steady arm passes, the claim stays "needs steady breathing".

## Proof of the scorer
`crow_near_score.py prove` on the saved old-distance detector records gives standing 73/109, sitting 12/107, lying 3/108, false 21 on 108 floors, cat 1. The detector was not rerun from the path files (no torch here). The two-round code has run only as a smoke test.

## Second rule, reported separately. Frozen 2026-12-22 20:49, before any near result was fetched

The first rule and prediction above are unchanged: the first 3840 bytes of this file still have sha256 e7b2dab48c2c2f26705a09225796e3ede3c2e0e5d61bdfb5896c3c27ca4f12c8.

**The rule, word for word.** A mark that the detector calls a person is shown as "person" only if two opposite sides of the house (front and back, or west and east) each place the echo within 0.29 m of the mark's distance. Otherwise it is shown as "maybe a person". A side's distance is the middle value, weighted by each place's own power (cut at 100), of the strongest peak in the stored distance profiles of its places (only places with a stored profile). Nothing leaves the list.
In the two-round arms the places bring round-1 data, except the 4 parked places, which bring round-2 data. Code: `opposite()` in `sim/lab/crow_near_score.py`, sha256 1c8be923f7311929e5606175d91ec6dc34e22cbe9b09fae09bb4a30eebb2f63c. One run prints both rules; the first rule's code and numbers did not change.

**Where the rule came from.** I picked it after looking at G501 saved records at the old distance. So G501 in the near test is only half a fair check. G502 is the fair one.
While proving the new code the scorer also printed G502 at the old distance, before this freeze: 7 false "person" on 60 floors (0.23 per house), "person" standing 31 of 65, sitting 4 of 57, lying 0 of 58. Nothing was changed after seeing it. It is already over 0.2.

**Prediction, G502, main arm (two rounds, steady, +10 dB).** False "person" 0.35 per house (0.10 to 0.70). True found people who drop to "maybe": 0.35 (0.20 to 0.55). Sitting people shown as "person": 0.40 of all sitting (0.20 to 0.60). Lying: 0.15 (0.05 to 0.35).

**Kill line, G502 main arm.** False "person" over 0.2 per house (on 27 floors that means 3 marks or more), or more than half of the true found people drop to "maybe". Curtain and fan "person" marks are counted on their own line with the same 0.2. G501 is printed beside it and does not decide.
I expect the false line to be crossed.
