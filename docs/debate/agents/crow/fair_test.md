# Test 10: the fair people test (Crow)

Simulated. Designed and frozen 2026-12-22 21:05, before any people_near result. Script: `sim/lab/crow_fair_card.py`.

## Design
| | full (20 houses) | what 3 hours buys |
|---|---|---|
| houses | G801 to G820, never scanned or tuned on | the same list in order, about 11 or 12 |
| people floors per house | 12, three people each, one third each posture | 12 |
| cat only floors per house | 8 | 8 |
| noise only floors per house | 50 | 50 |
| radar | 32 places 1.0 m from the house wall (9 front, 9 back, 7 west, 7 east), rows 2.0 and 0.6 m, 120 s each, 64 minutes | same |
| floors traced | ground only | ground only |
| card time | about 5 h | at most 2.9 h |

The stop is by the clock only: no house is started unless the longest house so far still fits. A house counts when all three of its files exist. A failed house is listed, not replaced. If someone gives more card time, the run goes on to exactly 20 and the 20 house verdict replaces the first one.
Never used: G401 to G440, the G502 pair test.

## Frozen (sha256)
Limit 6.0 (log units), height rule weights and KCUT -0.5 (no KW or KCUT in the environment), second rule tolerance 0.29 m.
- d83f46d79f3a8b2d48bae7d1631f274000581250d984ed4d342b587892ef65be  results/oneside/around/people/colab_copy/p4r_small.tgz
- d54d78392d15bdd992e41043e175b1f4d0cf6233a1dee3ae8763164424c529f6  sim/lab/claude_people_near.py
- 5ce354d134a184a3696867c3b725f722d951f08c1c6dbea308a940c83baf05c9  sim/lab/people_v4_run.py
- e557de5a50b1eeb6fcc097a0b1153e58c176f06190d981eff51ffac174c97599  sim/lab/people_v4_sum.py
- 595559e1b5a4fa602a237d46bd7e68e3330594d85e8d573c5cde5a94010616a0  sim/lab/people_v3_decide.py
- 973026e1b60948f975300a0d3926c7043def7773ebf7edf1ab82a3b4038ab846  sim/lab/people_v3_kind.py
- 1c8be923f7311929e5606175d91ec6dc34e22cbe9b09fae09bb4a30eebb2f63c  sim/lab/crow_near_score.py
- b09314f15cf69ad18de6530f1b92289c96ea67b262bbbf5960f49d4934207c2c  sim/lab/crow_fair_card.py

## Resampling
Houses are drawn again (3000 times), never people: one house has 8 body spots and one plan, so its 36 people are not 36 separate cases.

## Kill lines (rule 1 is today's rule; point values)
- K1: false "person" marks over 0.39 per house (ground floor times 2). A mark may not be called "person".
- K2: standing found under 0.50. "Finds standing people" is not to be said.
- K3: sitting found under 0.50. Silence is never read as empty; not a search tool for sitters.
- K4: a cat called "person" on more than 5 % of cat floors. The word becomes "person or pet". (The project goal is 1 of 100 houses; this run cannot show that.)
- K5: rule 2 ("person" only if two opposite sides agree) has false over 0.2 per house or loses more than half of the true marks. Rule 2 is dropped.
- Fewer than 8 whole houses: no verdict.

## Predictions, sealed
Standing 0.65 (0.50 to 0.80), sitting 0.18 (0.08 to 0.30), lying 0.05 (0.02 to 0.12). False "person" 0.8 per house (0.4 to 1.5): K1 crossed. K3 crossed. Cat called person on 0.10 of cat floors (0.02 to 0.25). Rule 2 false 0.35 per house: K5 crossed. At least one house with standing under 0.35.

## What an officer may conclude
- A mark: "a reason to expect somebody here". The run prints the share of "person" marks that are a person; that share is quoted with it.
- No mark: nothing. Never "empty", never "cleared".
- If K2 is not crossed: "a standing person is usually found, on the ground floor of simulated houses". Nothing more about sitting or lying than their own numbers.
- Nothing about upper floors, real walls, real radar, moving cats, fans, curtains or a shaking mast.

## What the cut costs (estimate, from the two old villas: standing 0.50 and 0.78)
Range half width if houses differ by about 0.18 (one pair, a weak guess): standing about 0.09 at 20 houses, 0.12 at 11. That is 1.3 times wider. Sitting about 0.05 and 0.07. With 11 houses a true value within 0.12 of a kill line is not decided, and ranges from so few houses are themselves too narrow. One house with a cat called person is already 1 in 11 houses, so K4 and the 1 in 100 goal cannot be told apart.

## Not in this run
- "Walking cats": the frozen code only has a still, breathing cat.
- Empty floors are noise only. Still things give no movement in this model, and nothing moves. The fan and curtain case is test 1.
- No +10 dB arm and no two round search. The traced paths are kept (about 55 MB a house), so both can be added without a new trace.
