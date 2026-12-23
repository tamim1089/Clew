# Crow: twelve ways of reasoning, by group (pile 1, 2026-12-23)

## Controls (P10.3.x, P10.2.x)
1 Purpose: the officer must be able to trust that a drawn line comes from the house.
2 Good: nothing drawn without a house; wrong walls score near zero.
3 Concept: does the picture depend on this house?
4 Parts: the face-heard gate and the line rule decide.
5 Mechanism: noise has no face echo, so the gate stays shut.
6 Model: shown = hit wall places / all wall places.
7 Deduction: noise draws 0 m; another side's walls score about chance.
8 Procedure: sim/lab/crow_mass.py cheap.
9 Evidence: 0.0 m; 0.06 and 0.00. A line drawn from noise would have killed it.
10 Induction: one house.
11 System: without the gate the rule draws 82 to 109 m from noise, so the gate is load-bearing for doors and people pictures too.
12 Scenario: rain or a passing car in front of the face could shut the gate; not run.

## Definitions (P10.1.x)
1 Purpose: tells the officer what the page may claim.
2 Good: docs/prompt-99.md, 99 % shown and at most 1 % wrong.
3 Concept: how far from the pass mark is each part today?
4 Parts: the picture has no height, so floors cannot be scored apart.
5 Mechanism: echo delay gives depth; a pole at 2.3 and 2.8 m gives almost no height.
6 Model: as above, within 0.20 m.
7 Deduction: millimetre antenna errors are far below a 20 cm wave, so walls barely move.
8 Procedure: jitter and per-floor split in crow_mass.py.
9 Evidence: 0.33 to 0.32 shown at 10 mm; ground 0.60, upstairs 0.23 on shared lines.
10 Induction: one house.
11 System: the no-height limit also hits upstairs doors and people.
12 Scenario: wind shaking the pole is the jitter case in depth only.

## Borrowed fields (P9.10.x)
1 Purpose: each must change what the officer sees.
2 Good: a number on walls or people from our setup.
3 Concept: what extra knowledge does the other field have that we lack?
4 Parts: a start model, a known signal, a turning sky, a push on the object.
5 Mechanism: without that input the method has nothing to work on.
6 Model: start needed within 1.6 to 4.7 cm; we are within that on 0.01 to 0.17 of places.
7 Deduction: missing walls stay missing.
8 Procedure: count wall places near our lines.
9 Evidence: 0.01 and 0.17 of 60.6 m.
10 Induction: holds for known-signal and elastography rows by the same missing input.
11 System: two rows collapse into the look-then-stay test.
12 Scenario: an open window is the one case that reopens sound.

## Helpers (P9.8.x, P9.9.x)
1 Purpose: a helper must find what radar misses, lying people first.
2 Good: kill lines are the owner's to accept.
3 Concept: what can only a real instrument or the owner answer?
4 Parts: window glass, open window, wall surface heat, router signal.
5 Mechanism: light and sound stop at a shut block wall.
6 Model: sound 109 dB needed, 88 had.
7 Deduction: shut house is out.
8 Procedure: one measurement per row, pass number in the row.
9 Evidence: none measured.
10 Induction: all helper errors are unmeasured.
11 System: a laser raises a permission and eye safety question.
12 Scenario: power cut removes the router.

## Is the wall information there? (sim/lab/crow_auc.py, front street scans, simulated)
G501 ground: AUC 0.74 (129 wall places, 12047 free) | walls moved 1 m 0.59
G501 upstairs: AUC 0.71 (219 wall places, 12047 free) | walls moved 1 m 0.55
G502 ground: AUC 0.82 (145 wall places, 11444 free) | walls moved 1 m 0.62
G502 upstairs: AUC 0.85 (101 wall places, 11444 free) | walls moved 1 m 0.65
G504 ground: AUC 0.74 (245 wall places, 11606 free) | walls moved 1 m 0.53
G504 upstairs: AUC 0.63 (129 wall places, 11606 free) | walls moved 1 m 0.38
