# Owl (people): working notes. All numbers simulated (saved runs) or calculated here unless marked.

## Step 1, 20:00 to about 20:35: levers and false people, from the saved runs
Scripts (run from the repo root, argument = folder with the villa walls as JSON):
`sim/lab/people_owl_budget.py` (levers), `sim/lab/people_owl_ghost.py` (false people). Both delete the pair field on load, except a G501-only pass for the pair test.

Found against summed echo, 324 bodies: 0 to 10: 0/166, 10 to 20: 0/33, 20 to 40: 1/17, 40 to 80: 7/23, 80 to 160: 8/13, over 160: 72/72. Logistic fit: half found at 82. Fit against count: standing 0.70/0.67, sitting 0.07/0.11, lying 0.03/0.03.
By floor: ground standing 40/58, sitting 10/62, lying 3/60; upper standing 33/51, sitting 2/45, lying 0/48 (upper antennas stood at 4.1 and 5.5 m).
All numbers rest on 32 body spots (8 per floor, 2 villas).

Noise model check: the people runs share one receiver over 32 pairs and 401 tones (19.5 us per tone per 0.25 s frame). The wall runs assume 16 receivers at once (`sim/oneside.py`, PAIR_S_PER_M). 4 receivers of the sending row = +6.0 dB, all 8 = +9.0 dB, at the same radiated power.

Distance, per place, R^-4 plus element pattern both ways (summed echo, median over bodies): 1.0 m gives standing +3.9, sitting +4.5, lying +2.0 dB; 0.5 m gives +6.3, +7.1, +2.9 dB.

Expected share found (same threshold, false marks not modelled): as simulated 0.70/0.07/0.03 (standing/sitting/lying); 1.0 m 0.83/0.22/0.04; 8 receivers 0.95/0.35/0.15; 1.0 m + 4 receivers 0.96/0.48/0.12; 1.0 m + 8 receivers 0.99/0.61/0.25; 1.0 m + 8 receivers + 2x2 patches + 480 s counted as x2: 1.00/0.87/0.65.
dB needed: sitting 12 (half), 22 (90 %); lying 16.5 (half), 27.5 (90 %).

False people, G501 (tuning villa): 11 false marks = 5 copies at (12.8, 8.6) of the person at (12.94, 2.7) (19 to 24 dB weaker, 6 m away), 5 satellites 1.1 to 2.2 m from the same person (25 to 33 dB weaker), 1 double mark. Merge within 1 m + drop a mark within 2.5 m of one 20 times stronger: 11 to 3, people 30 to 30. With the pair limit 0.5 to 0.8 as well: 11 to 0, people 30. This is tuning, one source spot. On the G502 `sum` runs (not tuned on) the near rule removed 0 of 2.

## Step 2 (about 20:35)

- Lying bodies: the sim moves a lying chest with br = 0.2 + 0.8 sin(elevation) (people_v4_run.py, field()). Measured supine tidal motion (Takashima 2017, Table 3): front belly AP 5.55 mm, sides ML 0.41 to 0.77 mm. Broadside to the bed the sim's moving echo is 6 to 10 dB too strong at the 2 m row (scratchpad lying.py). Kiriazi 2021 (measured from above, 20 adults): side surface echo about a quarter of the front. With an 8 dB penalty, new-design lying 0.40 falls to 0.07, with patches 0.65 to 0.25 (lying2.py). Simulated levers, measured correction, not rerun in the tracer.
- Router second route (router.py): outer wall 12.8 dB, inner 6.7 dB per pass at 2.4 GHz; gain over our radar at equal EIRP 11 to 19 dB (no inner wall), 4 to 12 (one); moving part 44 dB under the direct signal. Matches the lead's 15 to 22 and 7 to 14 within about 3 dB.
- My 4 Hz frame lets a fan fold into the breathing band. "Sweep 50 times a second" in my blueprint is wrong as stated: a blade rate near 50 Hz still folds. Needs uneven frame timing or a harmonic check.
- Wolf: the drop-near-strong rule could not be tested (closest pair 4.18 m, counted). Withdrawn.

## Step 3 (about 20:45): attack round

- Badger: asking both sides for a wall drops 0.76 to 0.57 (his run). Witness rule withdrawn for walls.
- Balcony check (sim/lab/people_owl_ledge.py, Hawk's mirror model, calculated): a 1 m balcony on the G502 east neighbour at 3.3 m reads as a ceiling corner 4.15 m inside, -15 dB against the outer wall; the real corners are -48 and -53 dB. Raw level -30 dB, near the model's mirrored neighbour (-31 dB).
- Backward antenna: from 1.0 m the balcony is hidden by the 1.96 m garden wall (line passes at 1.79 m). From 2.3 m it is seen (2.64 m).
- Plans G501 to G540 (counted): 6 % of parallel inner wall metres lie within 20 cm of a garden wall or neighbour copy in one view; 0 % in both opposite views.
- "8 receivers, +9 dB" needs 8 receive chains. Without them, 1 m and 480 s: standing 0.90, sitting 0.35, lying 0.06 (calculated).
- Hawk could not break the balcony result (his hand sum: -23 dB by the block wall, -4 dB by coated glass). His cure: a laser meter gives the ledge's distance and height, so hatch that spot. Version 2 uses it; the backward head stays for movers.

## Correction (about 20:51): listening time

The lever sums are per spot, at all 32 spots. 8 minutes a spot is over 2 hours with two radars. Recomputed with sim/lab/people_owl_budget.py (standing/sitting/lying, 1 m, one analyser each | 8 chains each): 4 spots x 8 min 0.32/0.03/0.00 | 0.52/0.10/0.04; 8 spots x 2 min 0.41/0.06/0.03 | 0.70/0.19/0.10; 16 spots x 2 min 0.69/0.14/0.03 | 0.94/0.42/0.16; 32 spots x 2 min 0.83/0.22/0.04 | 0.99/0.61/0.25; 32 spots x 8 min 0.90/0.35/0.06 | 1.00/0.72/0.40. The detection curve was fitted on 32 spots; allowing the lower noise of fewer spots raises the small plans a little (4 spots, 8 chains: 0.65/0.17/0.11). Claude's rhythm figures (claude_rhythm_key.py) use each body's best 4 spots.
