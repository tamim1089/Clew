# Movers and poses card run (tests 1 and 7 of bee/ten_tests.md). Prediction written 21:03, before any run.

Kill line: a thing that is not a person gives more than 0.39 marks called "person" per run (one house floor, that one thing, 32 places x 120 s), frozen rule. Simulated, G502 ground floor, 1.0 m from the wall.

| Mover | Predicted "person" marks per run | Kills? |
|---|---|---|
| empty house | 0.0 | no |
| ceiling fan | 0.1 | no (it spins far above breathing; folded lines are sharp) |
| swinging fan | 0.8 | yes |
| curtain | 0.7 | yes |
| plant | 0.1 | no |
| cat asleep | 0.4 | about on the line (it breathes; height rule drops some) |
| cat walking | 0.3 | no |
| dog asleep | 0.8 | yes |
| dog walking | 0.5 | yes |
| car passing | 0.2 | no |
| walker in the street | 0.3 | no |
| officer in the garden, behind the antennas | 0.8 | yes |
| washer drum | 0.1 | no |
| antenna shaking 1 mm | 0.5 | yes |

| Pose (one person alone) | Predicted share found within 1 m |
|---|---|
| standing 0.8, against wall 0.5, corner 0.5, on stairs 0.4, kneeling 0.4, sitting 0.3, sitting with moving arm 0.6, child sitting 0.15, on bed 0.15, on side 0.15, curled 0.1, face down 0.05, under table 0.1 | |

My weakest claims, worst first: the echo strength of every mover (guess); paths to a few fixed points stand in for a moving body; the shaking antenna is only an outer wall and ground echo made by formula. One question whose answer changes what we build: do the fan, curtain or dog cross 0.39? If yes the people rule needs a "this is a machine or an animal" answer before anything is drawn.

## How to run it
`bash bat_movers_card.sh <folder with p4r_small.tgz, bat_movers_card.py, claude_people_near.py, people_v4_run.py, people_v4_sum.py> /content/bat_movers` (files are in sim/lab). It can be started again. `LIMIT_MIN` (90) and `DRAWS` (8) set the length of the second part.
Laptop check (passes): body 0.6 dB and swinging fan 0.0 dB off the hand sum, free space. The fan figure shares the model's formula, so it checks the state tables, not the physics.
Not checked: the trace of the new points and the detector part need the card, neither has run.
Against my own run: each mover is one or a few point echoes of guessed strength on paths to fixed points, so a "does not cross 0.39" is weaker than a "crosses". Stairs and table are only heights, no stair or table is drawn. 8 runs give a rate to about plus or minus 0.3, so a row near 0.39 needs more draws. Check that would settle it: one real fan and curtain behind a wall with the radar.
