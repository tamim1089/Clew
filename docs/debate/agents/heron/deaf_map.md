# Deaf map: no spot can yet be marked "would have heard"

All numbers are calculated from simulated runs. Script: `sim/lab/heron_deaf.py`. Pictures: `deaf_map_G501.png`, `deaf_map_G502.png`.

## Result

- On a 0.5 m grid, both floors, both villas, no spot reaches a 0.9 chance of hearing a standing, sitting or lying person. So the maps show only "heard someone" and "can't tell".
- Best standing spot: 0.77 (G501), 0.81 (G502). Floor at 0.5 or better: 37 to 46 % (G501), 53 % (G502), from the curve on today's body model.
- The honesty test at 0.9 could not be run: no saved person falls in that range.
- The chance does not carry from one villa to another, so it should not go on the officer's screen. The officer sees "heard someone" and "can't tell", nothing else.

## How the chance is worked out

1. Echo from each of the 32 places: distance, antenna pattern, and a fixed loss per wall and door leaf crossed. Fitted on the G501 echo records (pair fields not read). A place that stored 0 heard under 0.05, so the fit uses it only as "below 0.05" (censored fit).
2. Echo to chance of being heard: a smooth curve. Curve A is fitted on G501 runs with standing, sitting and lying people. Curve B is fitted on the G501 runs with upright people only, so G502 can test it.
3. The noise level and listening time are those of the saved runs (120 s). They are inside the fitted curves, not separate inputs.

## Against the saved people runs

| Test | Predicted, mean | Counted | People with 0.5 to 0.9 chance who were heard |
|---|---|---|---|
| G501, three postures, curve A (fitted on) | 0.21 | 0.21 | 20 of 25 (8 spots) |
| G501, upright, curve B (fitted on) | 0.29 | 0.29 | 7 of 16 (4 spots) |
| G502, upright, curve B (not fitted on) | 0.30 | 0.67 | 9 of 11 (2 spots) |
| G501, upright, curve fitted on G502 (the other way round) | 0.65 | 0.29 | 21 of 55 (13 spots) |

- The last row is the dangerous one. A curve from one villa promised about twice what the other villa delivered.
- The fitted echo model reads 3.9 dB high on the G501 upright runs and 2.4 dB low on G502 (median of summed echo).
- Each villa has only 16 distinct body spots, repeated over draws, so the counts are thinner than they look.
- G502 has no posture test: its runs with postures are the sealed echo records, which I did not open.

## True walls against the radar's own walls

- Walls do weaken people in these runs: 15.4 dB of echo per solid wall crossed and 4.9 dB per door leaf (fitted on G501, one place scatters 11 dB round the model).
- Share of places that hear anything of the body, 2 to 5 m: 0.84 with no wall, 0.19 with one. At 8 to 12 m: 0.22, 0.05, 0.02 with 0, 1 and 2 walls.
- My first version of this file said there was no loss per wall. That was wrong. The fit treated a stored 0 as an exact value of 0.01, which flattened the far and walled places. The coordinator caught it.
- The radar has saved wall drawings only for the G501 ground floor (13 pieces drawn, 8 true inner walls).
- On that floor the standing chance with the radar's walls differs from the true plan by 0.02 in the middle spot, and by more than 0.2 on 3 % of spots. In 0.3 % the radar's walls say 0.5 or more where the true plan says under 0.2.
- On the saved people the drawn walls sort worse: of those given 0.5 to 0.9, 15 of 24 were heard, against 20 of 25 with the true plan (both floors, the upper one with no inner walls).
- For G502 there is no drawing, so this is not measured there.

## Reading the pictures: one draw, and G502 marks are from an older body model

- One 120 s draw per floor. "Heard someone" is every square within 1 m of a mark. A mark can be false.
- G501 uses a run with today's body model. G502 marks come from the older upright-body run, so it finds more than today's model would.
- The labels "standing, missed" are the true positions, for checking only. An officer would not have them.

## Next: more villas and a better wall model

- Fit and test on many villas, one held out at a time. Two are too few.
- Model the wall loss and its scatter better than one number per wall.
- Until then the screen says "can't tell" for every spot with no mark.
