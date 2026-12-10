# Drone track log (D0 to D3), 10 December 2026

The drone-track agent wrote this log, with these status labels: **measured** = output of my simulation; **modelled** = formula result; **source** = plan section; **guess** = my choice. All runs used the laptop CPU (Intel i5-1135G7), Python 3.12 and numpy 2.5. ArduPilot SITL was not installed because it needs sudo and a long build; it stays an open item.

Files: `drone/common.py` (vehicles, building, A*, speed profile), `drone/sixdof.py` (6-DoF model, controller, path follower), `drone/d0.py` to `drone/d3.py`. Results in `results/drone/`.

## D0. Paper numbers

**Command:** `cd drone && python3 d0.py`
**Output:** `results/drone/d0.json`, printed table.

**Settings**
- Vehicle A, plan 8.6 baseline: 0.85 kg with 100 g payload (source 8.6), 38 N maximum thrust (Agilicious, source 21.2), drag area 0.02 m² (source 8.4).
- Vehicle B, 21.00 recommended: 0.75 kg with 80 g kit, TWR 4.8 loaded (source 21.00), drag area 0.015 m² (guess: front bumper, no cage).
- Reaction before braking: 0.17 s from 10 m/s and 0.20 s from 33 m/s (source 21.1: 88° swing 173 ms, 157° swing 207 ms).
- Corner radius 0.5 m, corner and braking acceleration 30 m/s² for the "plan rule" (source 7). Indoor cap 12 m/s (choice inside 21.00's 10 to 15).
- Building mission: 40 m outside dash from (2.5, -43) to (2.5, -3), then an A* path on the true map (10 cm grid, walls grown by 0.25 m) to a point 1.2 m from P1. Path length 54.5 m. Choice: this path is planned on the true map, not the E6 map.

**Results** (all modelled)

| | 8.6 baseline | 21.00 recommended |
|---|---|---|
| Mass | 0.85 kg | 0.75 kg |
| TWR loaded / empty | 4.56 / 5.16 | 4.80 / 5.37 |
| Push up / sideways / down | 3.56 g / 4.45 g / 1.0 g | 3.80 g / 4.69 g / 1.0 g |
| Push down-and-sideways 45° (plain quad) | 1.41 g | 1.41 g |
| Level top speed, no prop loss | 55.6 m/s | 62.0 m/s |
| Tilt at 33 m/s; share of thrust used | 57.5°; 41% | 53.1°; 35% |
| 0 to 33 m/s | 0.87 s, 15.4 m | 0.80 s, 13.9 m |
| 0 to 100 km/h (Agilicious measured 1.01 s) | 0.70 s | 0.65 s |
| Stop from 10 m/s (model / plain 3 g rule) | 2.83 m / 1.67 m | 2.77 m / 1.67 m |
| Stop from 33 m/s (model / plain 3 g rule) | 17.3 m / 18.1 m | 17.0 m / 18.1 m |
| Plan 8.2 worked example (plan rule / vehicle physics) | 7.01 s / 6.35 s | 7.01 s / 6.27 s |
| Fake building, doors at 3 m/s (plan rule / physics) | 5.71 s / 5.17 s | 5.71 s / 5.10 s |
| Fake building, doors at 8 m/s (plan rule / physics) | 5.04 s / 4.50 s | 5.04 s / 4.44 s |

Building mission times include 0.20 s for the outside pitch reversal and 0.06 s for each of the 5 indoor speed-up-to-brake switches (guess from 21.1). The outside leg takes about 2.2 s of the total.

**What this means**
- The plan's 8.2 worked example checks out: my recomputation with its own rule gives 7.01 s against the plan's "about 7 s".
- On paper the fake-building mission takes 4.4 to 5.7 s, well under the 10 s target.
- The 3 g rule underestimates stopping from 10 m/s by about 1.1 m, because it leaves out the 170 ms needed to swing the thrust before braking. From 33 m/s the two methods agree within 1 m, because drag helps the braking.
- The paper dash is optimistic: it reaches 100 km/h in 0.65 to 0.70 s, while Agilicious measured 1.01 s. The formula ignores tilt-up time and propeller thrust loss at speed. D1 measures how much this matters.

## D1. 6-DoF dash and stops

**Command:** `cd drone && python3 d1.py`
**Output:** `results/drone/d1.json`, `results/drone/d1.png`.

**Model** (`drone/sixdof.py`, modelled): rigid body, 4 motors in an X, thrust per motor with a 39 ms lag (source 21.1) after a 10 ms delay (guess), isotropic quadratic drag, inertia 1.3 to 1.5 × 10⁻³ kg m² (guess between the 21.2 and 21.3 values). Controller at 2 kHz: position PD (5 rad/s, damping 0.9) with acceleration feed-forward and drag compensation, a tilt-first attitude PD (18 rad/s) that turns the thrust axis by the shortest rotation and only damps yaw rate, and an allocation that keeps attitude torque first. Not modelled: INDI, propeller thrust loss at speed, wall and ground effects, battery sag, sensor noise.

**Model check.** Sideways force (measured on the model): half of 1 g after 106 ms, 90% after 144 ms; for 30 m/s², half after 117 ms and 90% after 164 ms. A 1 m step settles with no overshoot, 90% reached in 0.59 s, the same along an axis and along a diagonal. This sits between the 21.3 simulation (75 ms to half of 1 g) and the Agilicious-class swing in 21.1 (173 ms for 88°). Faster attitude gains (30 and 45 rad/s) oscillated, because of the 39 ms motor lag. Real drones fix this with INDI (21.7).

**Settings**
- 60 m dash: reference from a point-mass profile using a share of the ideal level-flight acceleration, re-timed with a 0.15 s moving average so acceleration is continuous.
- Stops: steady cruise at 10 or 33 m/s for 0.6 s, then a stop command.
- Choice: reference margin 0.60, which is about 28 m/s², the plan's 3 g. Tested margins (measured, vehicle B, with the first attitude controller; the final controller gives 3.69 s at 0.60):

| Margin | Flown time to stop at 60 m | Peak speed | Overshoot | Worst tracking error |
|---|---|---|---|---|
| 0.85 | 3.81 s | 36.1 m/s | 2.27 m | 2.32 m |
| 0.70 | 3.63 s | 33.7 m/s | 0.19 m | 1.00 m |
| 0.60 | 3.74 s | 33.6 m/s | 0.01 m | 0.72 m |
| 0.50 | 3.96 s | 33.5 m/s | 0.00 m | 0.46 m |

**Results** (measured, margin 0.60)

| | 8.6 baseline | 21.00 recommended |
|---|---|---|
| 60 m dash, flown time to settle at the end | 3.76 s | 3.69 s |
| Same dash, point mass at full limits (D0 method) | 2.58 s | 2.54 s |
| Peak speed; overshoot | 33.5 m/s; 0.00 m | 33.6 m/s; 0.01 m |
| Largest tracking error in the dash | 0.48 m | 0.53 m |
| Largest tilt; largest height error | 90.4°; 0.10 m | 92.2°; 0.11 m |
| Stop from 10 m/s (6-DoF / D0 model) | 2.50 m / 2.83 m | 2.42 m / 2.77 m |
| Stop from 33 m/s (6-DoF / D0 model) | 17.9 m / 17.3 m | 17.4 m / 17.0 m |
| Time to slow below 0.2 m/s from 10 / 33 m/s | 0.38 s / 1.12 s | 0.37 s / 1.07 s |

**Picture:** `results/drone/d1.png`: dash speed and tilt against time, tracking error, and speed against distance for both stops, with the D0 stop distances as dashed lines.

**What this means**
- Stopping distances from the 6-DoF model agree with D0 within 13%. The D0 stop formula can be trusted for planning; it is slightly long from 10 m/s and slightly short from 33 m/s.
- The dash takes about 1.2 s longer flown (3.69 s) than on paper (2.54 s). The time goes into tilting up from hover, the slower reference, and settling at the end. Section 8.2's outdoor estimate of 2.7 s for 60 m is about right only if the vehicle may pass the opening at 5 m/s instead of stopping.
- The largest tilt, 90 to 92°, happens when the thrust flips from speeding up to braking: the attitude overshoots the 80° command limit for a moment. This is a weakness of the simple attitude PD, and a real controller would limit it.
- Pushing the reference above 70% of the ideal acceleration makes the vehicle fall behind and then over-speed (36 m/s, 2.3 m overshoot at 85%). A real vehicle needs a smooth, jerk-limited reference, or MPC, to use its full thrust.

## D2. Fly the path through the fake building

**Command:** `cd drone && python3 d2.py`
**Output:** `results/drone/d2.json` (summary, flown x, y, speed and wall gap every 10 ms, planned path and speed, true wall boxes), `results/drone/d2.png`. Tuning runs: `results/drone/d2_sweep*.txt`.

**Settings**
- Paths. (a) The E6 file `results/e6/path.json`, variant `true_map_r0.3`: 30 cm inflation, 14.6 m indoors. Its own note says every path on the rebuilt E4 map crosses a true wall because inner walls are missing, so E6 planned it on the true map. This path is therefore also "planned on true map, not the E6 map". (b) For comparison, my own A* path on the true map with walls grown by 0.33 m. Both start with a 40 m dash from (2.5, -43) and end at (9.6, 6.8), 1.2 m from P1.
- Vehicle B (21.00 recommended), same 6-DoF model as D1.
- Path following (choice, the contouring idea of 21.7): the drone is projected onto the path; planned speed and acceleration are read 0.15 s ahead; the corner push is read 0.08 s ahead and uses the larger of actual and planned speed.
- Speed plan: corners at 15 m/s² on a 0.5 m radius (choice after the sweep below; plan section 7 says 30 m/s²); 3, 5 or 8 m/s within 0.5 m of each door centre (3 from 21.10, 8 from 21.7, 5 between); indoor cap 12 m/s; acceleration 60% of the vehicle limit and at most 12 m/s² below 12 m/s (guess, see below).
- Mission time: until the drone is within 0.3 m of the goal and under 2 m/s. Contact: the 0.15 m drone sphere touches a true wall box.

**Results** (measured; D0's paper time for the same mission is 4.4 to 5.1 s with vehicle physics and 5.0 to 5.7 s with the plan rule)

| Path, door speed | Flown mission time | Planned time | Reaches front door | Smallest wall gap flown (planned) | Worst path error |
|---|---|---|---|---|---|
| E6 path, 3 m/s | 7.01 s | 6.43 s | 3.61 s | -0.011 m, contact (0.065 m) | 0.17 m |
| E6 path, 5 m/s | 6.33 s | 5.77 s | 3.29 s | -0.003 m, contact (0.065 m) | 0.20 m |
| E6 path, 8 m/s | 5.96 s | 5.43 s | 3.01 s | +0.009 m (0.065 m) | 0.21 m |
| Own path, 3 m/s | 6.74 s | 6.39 s | 3.61 s | +0.147 m (0.156 m) | 0.13 m |
| Own path, 5 m/s | 6.11 s | 5.73 s | 3.28 s | +0.126 m (0.156 m) | 0.21 m |
| Own path, 8 m/s | 5.98 s | 5.59 s | 3.16 s | +0.117 m (0.156 m) | 0.21 m |

Peak speed outside 32 m/s; peak speed indoors 7 to 9 m/s. The E6 path touches at (5.7, 4.8), next to the wall at y = 5.0, at 3.7 m/s: the planned line there leaves only 6.5 cm beyond the drone radius, and the drone drifts 8 cm toward the wall after the corner at (5.1, 4.7).

**Picture:** `results/drone/d2.png`: top view with true walls and the flown tracks, speed against time, and wall gap against time.

**How the numbers got here** (measured, kept because the failures are findings)
1. First runs touched walls in every case, with path errors of 0.7 to 3.6 m. A straight diagonal leg alone gave 1.4 m error: the yaw loop fought the tilt. A tilt-first attitude controller with yaw-rate damping fixed it (1.3 cm on the same leg).
2. The speed plan then switched between full speed-up and full braking every 1 to 2 m between doors. The force takes about 150 ms to swing, so the drone entered a corner at 3.5 m/s where the plan said 2.0 m/s and swung 0.2 to 0.3 m wide. Capping indoor acceleration at 12 m/s² and sizing the corner push to the actual speed cut the worst path error to 0.13 to 0.21 m.
3. Corners at the plan's 30 m/s² (section 7) on a 0.5 m radius gave 0.35 m path error and wall contact (`d2_sweep3.txt`). 15 m/s² is used.

**What this means**
- The flown mission takes 6.0 to 7.0 s, under the 10 s target and 1.2 to 1.9 s slower than D0's physics estimate.
- The flown line wanders up to about 0.2 m from the plan. A path needs at least drone radius plus this error, about 0.35 m, between its centre line and any wall. The E6 path (0.215 m at its tightest) is too tight for this controller; my 0.33 m path clears by 12 to 15 cm. Suggestion for E6: inflate by 0.35 m where the corridor allows it.
- Doors at 8 m/s save only 0.8 to 1.0 s over 3 m/s, because the 12 m/s² indoor cap sets the speed between doors.
- The plan's corner rule (30 m/s² at 0.5 m radius, section 7) does not hold on this model; 15 m/s², a larger radius or a better inner loop (INDI or MPC, 21.7) is needed.

## D3. Map error Monte Carlo: tilt only, canted rotors, CO2 gas

**Command:** `cd drone && python3 d3.py` (about 2 minutes on 4 processes)
**Output:** `results/drone/d3.json` (counts, rates and 95% intervals per vehicle, plus every run: contact, smallest gap, warning time, detection range, door, side, first contact place), `results/drone/d3.png`. The first, faulty run is kept in `results/drone/d3_first_run_stdout.txt`.

**Settings**
- Course: the indoor part of my own D2 path (true map, 0.33 m inflation), from 3 m outside the front door, at rest. Choice: not the E6 path, because it grazes a wall in D2 even with no map error.
- Map error (choice for "one wall 30 cm off the map"): in each run one of the two inner walls the path crosses (y = 3.5 or y = 5.0) is really 0.30 m off along its length, so its door is 0.30 m off. Random wall, random side.
- Detection: the drone sees the true door when it comes within R of it, R random 1.5 to 4.0 m, then acts after a random 20 to 60 ms (guesses within 21.3 and 21.6). It then shifts its path by the error near the door (full shift within 0.6 m of the door, ramped over 1 m) and brakes to 3 m/s through the door (21.10) at 12 m/s². Planned speeds are scaled by a random 0.8 to 1.0.
- Vehicles, all on the D1 model with 0.75 kg base: tilt only; canted rotors 15° (0.15 g sideways at once, 39 ms lag, lift times cos 15°, plus 70 g; 21.00, 21.3); CO2 gas (9 N, 1 ms valve delay plus 1.5 ms rise, 7 N s per cartridge, plus 55 g; 8.5, 21.3). Choice: the side force fills only the part of the demand the tilted rotors cannot give yet, and the gas fires only while a dodge is on.
- 300 runs per vehicle and door speed. The same seed gives every vehicle the same 300 scenarios. Two controls: no map error, and map error with no reaction. Planned door speeds 3 m/s (21.10) and 5 m/s.

**Results** (measured; 95% Wilson intervals; "harmful" = the 152 or 153 runs where trusting the map touches a wall)

| Vehicle | Contact, doors 3 m/s | Contact, doors 5 m/s | Deepest contact at 5 m/s |
|---|---|---|---|
| No map error (control) | 0/300 (0 to 1.3%) | 0/300 (0 to 1.3%) | none, smallest gap 0.15 m |
| Map error, no reaction | 152/300, 51% (45 to 56%) | 153/300, 51% (45 to 57%) | 0.11 m into the wall |
| Tilt only | 0/300 (0 to 1.3%) | 61/300, 20% (16 to 25%) | 0.02 m |
| Canted rotors 15° | 0/300 (0 to 1.3%) | 31/300, 10% (7 to 14%) | 0.01 m |
| CO2 gas | 7/300, 2.3% (1.1 to 4.7%) | 67/300, 22% (18 to 27%) | 0.07 m |

Warning time from reaction to door crossing: 0.25 to 1.3 s; under 250 ms in 0.7% of runs. Gas used: 3.4 to 3.5 N s of the 7 N s cartridge on average.

All contacts at 5 m/s happen at the first door, at (3.95, 3.55), 0.1 to 0.3 m past the door line, when the door is off to the outside of the right turn the path makes there. In those runs the gap does not improve with longer warning (flat from 0.3 to 0.75 s in the right panel of `d3.png`).

**Picture:** `results/drone/d3.png`: contact share per vehicle with 95% intervals for both door speeds, and smallest gap against warning time for the harmful runs at 5 m/s.

**First run, kept as a finding:** the first version had two faults. The path follower measured progress on the unshifted path, so it chased its own offset (tilt only touched walls in 99% of runs, worse than not reacting). The gas command froze the tilt while the gas was on, so the drone swung when the gas stopped (98% contact). Both are fixed above.

**What this means**
- A 30 cm map error at a door, trusted blindly, touches a wall in half the runs, the half where the door moved toward the path.
- With 3 m/s doors (21.10), seeing the true door 1.5 to 4 m ahead is enough for a plain tilt-only drone: 0 of 152 harmful runs touched. Canted rotors and gas add nothing here.
- With 5 m/s doors the contacts are grazes of 1 to 7 cm at one door. Canted rotors halve them (31 against 61 runs). Because the gap does not grow with warning time, the cause looks like my dodge scheme (a fixed path shift laid over a corner, not a re-planned path) rather than reaction speed. A re-planned path should be tested before reading much into the 5 m/s rates.
- CO2 gas did worse than tilt only in this model, and kept less clearance even in runs that passed. The likely reason is my gas logic: a 9 N push that switches off at once when the drone leaves the door zone. Do not use this result to reject gas; a gas command that fades out is needed first.

## Open items
- ArduPilot SITL is not installed: it needs sudo and a long build. No D-step was checked against it.
- Not modelled: INDI (21.7), propeller thrust loss at speed, wall and ground effect, battery sag, sensor noise, the second floor.
- The simple attitude PD overshoots to 90 to 92° of tilt for a moment when speeding up turns into braking (D1).
- Plan section 7's corner rule (30 m/s² on a 0.5 m radius) did not fly on this model; D2 used 15 m/s² and capped indoor acceleration at 12 m/s². Both are my choices and should go back into the plan only after a better controller is tried.
- The E6 path leaves 0.215 m between its centre line and a wall; this controller needs about 0.35 m. Re-plan E6 with 0.35 m inflation where the corridor allows.
- D3: test a re-planned dodge instead of a shifted path, a fading gas command, and a sensor model in place of the simple range trigger.
