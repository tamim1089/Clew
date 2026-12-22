# Lynx: can walls be drawn from echo strength alone with wrong antenna positions?

## Prediction, written before the run (2026-12-22 20:39)
Strength only, position wrong by 1 and 3 cm rms: shown share within 0.05 of the zero error case. At 5 cm: within 0.10.
At 10 cm: falls by half, because the score allows only 0.2 m in depth. With phase (as today): under 0.3 shown at 3 cm.

## Result: yes for position errors, on this one wall scan (all simulated, G502 east and west, 1.0 m, garden echo removed)
The limit was picked WITH the true plan, at zero error, at most 20 % of drawn metres wrong. Then held. 5 error draws each (3 with phase).
"Own": every antenna position wrong on its own, each of the three directions, rms. "Slow": a drift that changes over about 1 m of walk.

| position error rms | strength, own | strength, slow | with phase, own | with phase, slow |
|---|---|---|---|---|
| 0 cm | 0.78 | 0.78 | 0.76 | 0.76 |
| 1 cm | 0.78 | 0.74 | 0.67 | 0.74 |
| 3 cm | 0.78 | 0.77 | 0.11 | 0.71 |
| 5 cm | 0.76 | 0.74 | 0.04 | 0.62 |
| 10 cm | 0.70 | 0.64 | not run | not run |

Numbers are the share of 11.2 m of inner wall drawn. Strength only, share of drawn metres wrong: 0.14 to 0.26. Same marks against walls moved 2.5 m: 0.00.
At 30 cm: 0.35. At 100 cm: 0.00.
Prediction: held for strength only up to 5 cm. Wrong for 10 cm (I said half, it was 0.70). With phase it held for own errors, not for slow drift.
Full output: results_hand.txt. Script: sim/lab/lynx_handheld.py.

## The strongest case against this
1. The score barely uses the position along the walk. With the distance to the wall right and 100 cm error along the walk it still shows 0.79 (wrong 0.38). Shuffling places at random gives 0.38. So "survives 5 cm" mostly says the distance to the house must be right to about 10 to 20 cm, and that the radar measures from the echo of the outer wall itself (not tested).
2. A fixed random phase error on each tone breaks the held limit: with 23.5 dB, 0.3 degree still shows 0.68, 1 and 5 degrees show nothing. With a new limit per scan: 1 degree 0.64; 5 degrees no limit at 20 % wrong or less. With phase the same kind of error still gave 0.72 at 5 degrees with its own limit (other random draw).
3. One villa, three walls, one of them 6.2 m long. The garden echo was removed by a trick no real scan has.
4. Sampling is not the weak point: keeping 25 % or 6 % of the antenna pairs still shows 0.76.

## The check that would settle it
Freeze 23.5 dB and the script. Run it once on three villas not used here, traced the same way, with 5 cm own error. Pass: at least 0.5 shown at 0.20 wrong or less on two of three. Then the same with one hand-carried radio beside a real block wall with a second wall behind it.

## Seven skills, what is on paper
- step-back, three weakest claims, worst first: (1) every wall number uses a limit picked with the true plan on the same villa; (2) "people pairs add under 1.1 %" rests on two villas and random movement; (3) the 19 of 44 dB overload figure assumes a converter and isolation nobody measured.
- question: how well must the officer's unit know its distance to the outer wall for inner walls to stay drawn? The answer decides hand-held or rail.
- climb-and-branch: a case of imaging with badly known sensor positions. Relative already in use: radar and sonar motion correction, and reading strength only when phase is lost (from memory, not checked).
- think-on-paper (done after the first run, so it explains and does not predict): a 9 cm wide depth peak smeared by error s drops by 10 log10 sqrt(1+(s/4 cm)^2): 2 dB at 5 cm, 4.5 dB at 10 cm, against about 10 dB of margin.
- adversarial-truth-debate: the section above.
- beyond-the-hint, the class of the failure: a fixed limit in dB above the floor, while the floor moves with any radio fault. It also sits under my hole and tone tests and under today's 33 dB wall figure.
- distill-frameworks, three rules: (1) with phase added, own position errors of 3 cm lose the walls (0.11 shown); strength only keeps them at 10 cm (0.70). (2) Set the limit from each scan: 0.3 degree of tone error raised the floor 14 dB. (3) Get the distance to the house right; position along the walk is loose (1 m: 0.79).
