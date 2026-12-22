# Leading edge rule, written before G504 was scanned

Written 21:16:58 on 2026-12-22. Files named raw_hollow_G504_* in results/neon at that moment: 0.
Script sim/lab/proof_edge_rule.py, sha256 starts 3e6058f04537e10d. Simulated.

This does not change the Q8 verdict. Crane's frozen rule failed on G503 and that stands (q8_before.md).

## The rule
Detection is Crane's, unchanged: same level image, same run rule, same -32.5 dB.
Only the drawn depth changes: the first sample within 10 dB of each peak, looking 0.45 m back toward the face it was
seen from, plus 0.08 m (half an inner wall). Why: a hollow block wall answers as a smear 0.5 m wide, and which part is
strongest changes with the block drawn (+0.11 m on G502, +0.25 m on G503).

## Practice (G503 was opened before the rule was chosen, so neither is a test)
| house | peak rule (Crane) | leading edge |
|---|---|---|
| G502 | 0.75 shown, 0.19 wrong | 0.75 shown, 0.19 wrong |
| G503 | 0.00 shown, 0.11 wrong | 0.49 shown, 0.11 wrong |
Walls moved 2.5 m: 0.00 in all four. A first form (stop at the first dip) gave 0.03 on G503 and was dropped.

## The one test: G504, both rules, once
Line, as for Crane: 0.50 shown or more and 0.30 wrong or less.
My prediction for the leading edge: 0.60 shown (0.45 to 0.70), 0.15 wrong (under 0.30). For the peak rule: under 0.50.
- Edge rule passes G504: the drawn depth was the fault. Freeze it and test one more unseen house before quoting it.
- Fails on shown only: the edge is right but the limit is too high or walls are hidden. More practice houses.
- Fails on wrong: the edge rule is not the fix. Drop it.
- Walls moved 2.5 m reach half the score: the score is chance. Drop it.

Still not real: the focusing takes the outer wall's permittivity and thickness from the house file
(neon_hood_reconstruct.py). A real house gives neither. Between G502 and G503 that is worth about 4 cm (calculated).

---

## Verdict, added after the run (lines above unchanged; their sha256 before this addition starts 53ea655ea228d178)

G504 run once at 21:25, script unchanged (sha256 starts 3e6058f04537e10d). Simulated.

| rule | shown | wrong | drawn |
|---|---|---|---|
| peak (Crane) | 0.00 | 0.00 | 0.0 m |
| leading edge | 0.00 | 0.00 | 0.0 m |

**The edge rule failed its one test.** I predicted 0.60 shown (0.45 to 0.70); it showed nothing.
By the lines above it is "fails on shown only: the limit is too high or walls are hidden". It is the limit: Crane's rule
passes G504 at -41 to -36 dB, where G502 never passes. The other half of that line, "the edge is right", was too
generous: nothing was drawn, so G504 says nothing about the edge.
With a limit taken from each house afterwards (not a test), the edge rule gave G504 0.65 shown but 0.43 wrong, the peak
rule 0.81 and 0.28: the leading edge lands about 0.45 m in front of one wall seen from the east. **Drop the edge rule.**
