# Taking the platform's own shake out (radar 20 m outside the garden wall)

All numbers are calculated or from made-up data (sim/lab/bat_shake.py; one range cell, 3.2 GHz, 20 looks a second, 120 s). Nothing traced, nothing measured by us.

## How much things move (measured or stated by others)
- Standing body sway 2.5 to 8 mm front to back (Santos and Duarte 2016, as already in our people code). A man's hand adds to it; I found no measured radar-in-hand number.
- Hovering drone with RTK: stated hover accuracy 10 cm horizontal and vertical (DJI Matrice 350 RTK, https://enterprise.dji.com/matrice-350-rtk/specs; maker's figure, seen through search, page not opened). Used here: 4 cm rms.
- UAV radar work reports platform motion over 100 mm and still recovers breathing with a second radar (search summary of a dual 24 GHz paper, not opened).
- Propeller lines sit at blades x turns per second, about 50 to 200 Hz (https://arxiv.org/abs/2401.14287). They are at zero range, so the range window removes them; vibration they give the frame was not modelled.
- Breathing: 5 mm peak to peak.

## Method
1. Ruler echoes, each cut out in range from the same sweep as the person: the outer wall face (towards the house), a house corner or window reveal at about 19 degrees (along the house), and a level edge such as the roof line or the ground (up and down).
2. From each ruler's phase against its own average, read the antenna's motion along that line at every look. Track look to look; steps must stay under 2.3 cm.
3. Person's range cell: for a set of directions, write down what a still thing there would look like under that motion. Fit all of them and subtract.
4. Turn what is left back by the person's own direction and look for a line at 0.15 to 0.5 Hz.

One wall gives only the direction towards it. Moving each look back by the wall reading alone found nothing.

## Result (made-up data; 60 runs a cell, 5 % false alarms; shake_attack*.out, shake_three.out)
- 1 microwatt: no breathing even on a tripod.
- 25 mW and 1 W, hand or drone moving level: found 90 to 100 % with two rulers and the fit; 0 to 10 % without the fit.
- Drone moving up and down too: two rulers fail (0 to 55 %); three rulers 100 % (only 16 runs for the drone).
- Ruler error: 0.1 and 0.5 mm rms still found (98 to 100 %); 2 mm gives 8 to 40 %. Corner angle wrong by 2 degrees: 65 to 100 %. Clock drift 0.1 rad: 88 to 95 %. Some drone 1 W cells were cut by the 90 s limit.
- Shake left after the rulers at 25 mW: 0.003 mm in the model. That is the noise floor of the ruler, not a real figure.

## What this has not tested
Real walls (rough, many echoes in one range cell), the antenna turning as well as moving, the person's direction unknown (used here as known per pixel), walking between stops, two units on two clocks beyond a simple phase drift, and any traced scene. Settling test: one radio, a block wall, a corner, a plate moved 5 mm behind, the radio held by a man 5 m away. Dead if the plate's line is not found in 7 of 10 records of 120 s.
