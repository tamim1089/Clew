# People detector version 3, frozen 2026-12-22 06:37, before any G101+ people trace was opened with it. All simulated
Code (sha256, first 16): people_v3.py b412b37d44a5e5b9, people_v3_decide.py 595559e1b5a4fa60, people_v3_kind.py 973026e1b60948f9. Old weighted detector for comparison: people_v3_old.py df72e0f2f34e2b42 (MODE=lin, equal to people_wsep.py with WG=10 on two checked draws).
Fixed settings: 120 s at each of 10 standing places, evidence limit 10 log units, 11 breathing rates from 0.20 to 0.33 Hz, height rule weights -3.32, 1.77, 2.85, 0.63, cut -0.5. Tuned on G41, G42, G43 only.
Test villas: G101 to G110, each scored once, as their traces arrive. The unit is the villa; intervals draw whole villas again. The old detector and the lead's first scores have already been run on G101 to G105; I have not looked at which spots were missed there.
Per villa: every spot once with one person alone (about 40), 20 houses with 3 people + 1 cat + 1 shoe, every spot once with one cat alone. The cat breathes at 0.15 to 0.47 Hz (asleep, measured range given by the lead), so rate cannot separate it; the rule does not use rate or strength.
Person found = a mark called person within 1 m. False person = a mark called person more than 1 m from every person and from the cat. Grades: sure (two places hear it, or one with 1000 log units), possible (the rest).

| Count | Practice (3 villas) | Prediction for the test |
|---|---|---|
| P1 lone person called person | 0.82 | 0.72 to 0.86 |
| P2 lone person, sure marks only | 0.69 | 0.57 to 0.75 |
| P3 people in threes called person | 0.78 | 0.68 to 0.82 |
| P4 false people per house of three, all marks | 0.57 | 0.35 to 0.80 |
| P5 false people per house of three, sure marks | 0.08 | under 0.15 |
| P6 cat called person, houses of three | 0.07 | under 0.15 |
| P7 lone cat called person | 0.03 | under 0.08 |
| P8 old detector at 120 s, people in threes called person | not run | at least 0.10 lower than P3 on the same draws |

Weak points: bodies are points (1.2 m, -7 dBsm; cat 0.2 m, -15 dBsm), no shading between bodies, the outer wall is known, movement is our assumption (2.5 mm rms, half breathing, half sway), the radar stands perfectly still. The practice weights and grades were fitted on the same 3 villas they are shown for.
Afterwards, no retuning: cat at -20 and -10 dBsm; radar movement 0, 0.5, 1, 2, 5 mm rms with the still house (G41, G42 only), with and without the outer wall as reference.
