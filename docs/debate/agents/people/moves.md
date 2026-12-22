# Waiting for a person to move (Owl, 2026-12-22)

**Correction (22:47, do not quote the shift rows).** The detector weighs a posture shift at only 0.43 of breathing (calculated
from its weights), so the shift gains below are too high. The rerun with the right weight was not finished: work moved to
20 m. All shares here are for units 1 m out, not the 20 m setup. For 20 m see `far.md`.

## Written before any run or paper (20:58)

**Weakest claims, worst first.** 1. The 16-minute shares use a detection curve fitted on 32 spots and not yet run on fewer. 2. "8 receive chains give 9 dB" is an ideal noise sum with no hardware behind it. 3. The back-sleeper penalty rests on one study of 15 men lying on their back.

**The class this problem belongs to.** A weak steady signal against a rare strong event in a short listen. Burglar alarms already wait for the event (microwave and infrared motion sensors), and their known troubles are pets and curtains.

**The one question that changes what we build.** In the 2 minutes a spot is heard, does a person who wants to stay still move the trunk at least once? Yes for most: park the radars and watch for moves. No: keep averaging breaths.

**By hand.** A 2 s trunk shift is 8 frames that change by about 0.8 of the body echo. A sitting chest changes the echo by about 0.004 of it, over 480 frames. So one shift carries 8 x 0.8 / (480 x 0.004) = 3 times the evidence of 2 minutes of breathing at the same spot. It only counts if it happens while a good spot is listening.

**Prediction.** 16 minutes, two radars, 16 spots, moves only: sitting awake 0.25, lying asleep 0.05 (breath averaging: 0.14 and 0.03). Both together: sitting 0.30.

**Kill line.** Dead as a replacement if sitting stays under 0.14 at the measured awake rate. Dead as an add-on if it lifts neither sitting nor lying by 0.05. Dead if curtains or cats add more than 0.4 false people a house (today 0.39) with no rule to tell them apart.

## How often people move (measured by others)

| Who | Rate | Source and how much I read |
|---|---|---|
| 10 adults, one hour of desk work, no backrest | 62 trunk shifts an hour (18 to 167), 2 to 7 s each | Marenzi, Bertolotti, Danese, PhyCS 2014, partly |
| 23 adults typing, told not to cross legs | 9.6 shifts an hour (SD 8.3) | PMC5447416, taken from handover 3.18, not reread |
| 50 adults asleep, video | 11 movements an hour, 4 s; about a third move the whole body | Sleep 2024, doi 10.1093/sleep/zsae138, partly |
| 664 working adults asleep, body sensors | 1.6 position changes an hour | Skarpsno 2017, partly |
| Sleepers aged 18 to 80, camera | 3.6 falling to 2.1 position changes an hour with age | De Koninck 1992, abstract |
| 59 adults under a public-speaking stress test | stillness lasts longer and comes more often; no shares printed | Abel 2024, Sci Rep 14:8251, partly |

Handover 3.18 had already run this with the strength of a shift assumed (10 dB over breathing). Here it comes from each body's facing and the new posture staying. I found no rate for a frightened person. Cough and scratch rates I did not look up, because they leave the body where it was.

## Result

The saved score already sums all movement from 0 to 0.4 Hz, so a posture shift that stays is scored by today's detector. I added shifts to the 324 simulated bodies (their facing rebuilt from the run's seeds, all postures and positions match). Two radars, 16 places for 2 minutes each, 16 minutes, 1 m out, one receiver each. Shares found, standing / sitting / lying, **calculated from simulated scores**:

| Counted | No drift, one place | No drift, two places | Drift, one place | Drift, two places |
|---|---|---|---|---|
| breathing and sway | 0.69/0.14/0.03 | 0.58/0.10/0.02 | 0.58/0.11/0.03 | 0.44/0.07/0.02 |
| plus sleeper shifts (3 big, 8 small an hour) | 0.71/0.22/0.07 | 0.60/0.14/0.03 | 0.60/0.17/0.05 | 0.47/0.10/0.02 |
| plus seated-still shifts (9.6 an hour) | 0.72/0.26/0.10 | 0.62/0.16/0.04 | 0.59/0.16/0.05 | 0.46/0.10/0.02 |
| plus desk shifts (62 an hour) | 0.80/0.56/0.30 | 0.73/0.40/0.18 | 0.65/0.32/0.11 | 0.53/0.21/0.05 |
| desk shifts alone, no breathing | 0.69/0.55/0.29 | 0.56/0.36/0.17 | 0.44/0.29/0.09 | 0.28/0.17/0.04 |
| sleeper shifts alone | 0.20/0.12/0.04 | 0.06/0.03/0.01 | 0.16/0.09/0.03 | 0.05/0.02/0.00 |

"Two places" asks that two places each see the person, which a position fix needs; it is my rule. "Drift" cuts the record under 0.05 Hz and finds shifts by comparing 10 s before with 10 s after.

Parking instead fails: 2 places for 16 minutes find 0.00 to 0.17 even with desk shifts. In 16 minutes only 35 % of sleepers moving 1.6 times an hour shift at all (55 % at 3 an hour).

## Against the prediction and the kill line

Predicted sitting awake 0.25 alone and 0.30 together: got 0.29 and 0.32 with drift, 0.55 and 0.56 without. My hand sum counted only the 2 s the move lasts (8 frames); the new posture stays different for the rest of the window, 80 frames on average. Lying asleep alone: predicted 0.05, got 0.03 to 0.04.

- Replacement: dead for a person sitting still. At 9.6 an hour, shifts alone find 0.18 sitting without drift and 0.08 with it (kill line 0.14). Keep breathing and add shifts.
- Add-on: passes at desk rate (sitting +0.14 to +0.42). Seated still: +0.03 to +0.12. Sleepers: passes on one place (+0.06 to +0.08), fails on two (+0.03 to +0.04).
- False people: at an assumed 62 cat shifts an hour, one cat adds 0.07 to 0.33 a house. Curtains and fans are not simulated, so this line is not tested.

## Fans, curtains, cats

A thin 2 m2 curtain square-on echoes about +2 dBsm, 13 dB over a person (calculated; cloth 0.5 mm, permittivity 2 assumed): mask windows from the house plan. A fan changes in all windows from the first second, so drop such cells (not simulated). Pet cats indoors were active 2 % of the day (Sensors 2024, partly). No height or size rule against cats was tested.

## Strongest case against, and the check

Both rates come from people who were not hiding. At 6 shifts an hour the sitting gain is 0.08 without drift and 0.03 with it. The check: record through one block wall, 16 minutes of an empty room and 16 minutes of one person sitting, then count jumps in both.

## Three rules

1. Keep the slow part or test for jumps: 5 % of a shift's energy lies above 0.05 Hz, a 10 s jump test keeps 21 %.
2. Cover many places; 2 parked places find 0.00 to 0.17.
3. Count shifts on top of breathing: sitting awake goes 0.11 to 0.32 with drift.

Run: `python sim/lab/people_owl_moves.py <folder with G501.json and G502.json>` (about 20 s, one core). Not checked: a real radar, the classifier's reaction to a jump, rates for frightened people, fans, curtains.
