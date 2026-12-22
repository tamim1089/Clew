# Claude, first check: what makes the 77 %

**Claim.** Both walls that the 0.769 "finds" are the outside, mirrored in the house wall. The score says nothing about the inside. All numbers are simulated or calculated.

**Mechanism.** The house wall is a mirror. The foot of the garden wall is 2.08 m in front of it, so it has an image 2.08 m behind it. The neighbour's foot is 2.08 + 4.15 = 6.23 m in front, so it has an image at 6.23 m. Real inner walls stand at 1.63 and 6.25 m. The scorer accepts 0.35 m of error. It also takes off about 0.2 m for the outer wall, which these echoes never cross, so 2.08 is drawn at 1.80 and counts as the wall at 1.63.

**Evidence, no free number:** range = sqrt((a + X)^2 + z^2), with a and z from the scan file and X from the plan.

| Scan | garden wall foot: predicted / found (m) |
|---|---|
| S1, z 2.0 | 4.39 / 4.39 |
| S4, z 4.2 | 5.74 / 5.74 |
| S5, separated | 5.63 / 5.63 |
| S6b, z 7.6 | 8.63 / 8.62 |
| S6a, z 8.2 | 9.39 / 9.39 |
| S6c, z 8.5 | 9.04 / 9.04 |

Neighbour foot in S4: predicted 9.09, found 9.08.

**Where the echoes stop decides it** (S4, HH, dB for each metre of facade):
- The 5.74 m echo is -90 to -95 dB on every metre from 0 to 12. The inner wall at 1.63 ends at y 8.0. The garden wall doesn't end.
- The 9.09 m echo is -85 to -107 dB from y 0 to 10 and falls to -146 dB after that. The neighbour ends at 9.7. The inner wall at 6.25 runs only from 5.5 to 8.0.
- The third wall, at 3.66 m, has no outside image near it and gets no mark at all.

**The assumption it stands on:** at these two ranges the inner walls add little. I haven't shown how strong they are. They may be there, underneath.

**Test that can prove me wrong,** same scan S4, same scorer, two traces of about one minute:
1. Inner walls removed, yard kept. I predict 0.70 or more at 50 % wrong. Below 0.40 and I'm wrong.
2. Garden walls and neighbour removed, inner walls kept. I predict 0.20 or less. Above 0.50 and I'm wrong.

**What follows if I'm right.** The image stays at the same depth when we step back or go higher, so a second distance or height won't expose it. Four things can: the echo runs past the wall's end, the same wall seen from the opposite side, the missing delay of the outer wall, and a change made outside (a plate or absorber at the foot of the garden wall). The good news: the yard's echoes can be predicted to about 1 cm from a tape measure, so we can name them before we look.

**Not explained:** why VV is about 29 dB weaker than HH at 5.74 m in S4. The neighbour's echo shows in S1, S4 and partly S6a. It is missing in S5, S6b and S6c, and I haven't explained that either.

**Confidence:** 0.95 that these two echoes come from outside, 0.85 that both traces go my way.

**Rerun:** `HARD=1 VILLA=G502 SIDE=east PYTHONPATH=sim:sim/lab .venv/bin/python sim/lab/claude_check77.py`
