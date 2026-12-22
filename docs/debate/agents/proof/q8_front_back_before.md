# Front and back faces: lines written before the scans

Written 21:22:29 on 2026-12-22. Files raw_hollow_G50[234]_{front,back}_d100 at that moment: 0.
Script sim/lab/proof_front_back.py, sha256 starts ef07ac19391fa8cd. Simulated.

## What is scored
Left-to-right walls, houses G502, G503, G504, both front and back together, rows 2.0 and 2.3 m, -32.5 dB.
Primary: the edge rule with one fixed outer wall for all houses (0.20 m, permittivity 5.07, the middle of 24 drawn
blocks). Beside it, for comparison only: Crane's peak rule with each house's own value.
None of these three houses' front or back data has been seen, so all three are tests for this direction.

## Line per house
Pass: 0.50 or more shown and 0.30 or less wrong.

## What a failure would mean
- Dead, the picture: walls moved 2.5 m get half the score or more, or no limit from -60 to -5 dB passes.
- Dead, the fixed limit: every house passes at some limit, but no one limit passes all three.
- Only needs more practice houses: one limit passes all three, but it is not -32.5.

## Prediction (from "3 of 4 first walls, none behind", seen west and east on G502 and G503)
| house | first walls among left-to-right walls | I expect shown |
|---|---|---|
| G502 | 14.5 of 14.5 m | 0.75 (0.60 to 0.90) |
| G503 | 14.4 of 14.4 m | 0.65 (0.50 to 0.80); its blocks answered 6 dB weaker |
| G504 | 22.1 of 24.5 m | 0.60 (0.45 to 0.75) |
Wrong share 0.30 or less on each. Walls with another wall in front: under 0.10 of their metres.
If two houses fall outside these ranges, "3 of 4 first walls" is not a rule and I withdraw it.

Risk I cannot price: the front has the door and large windows, and each spot is measured against its own outer echo,
which at a window is glass.
