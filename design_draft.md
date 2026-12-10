# Clew redesign: two trucks, walls imaged as mirrors, and one mission chain without ground truth

* **Author:** drafted with Claude for Abdulrahman (decisions marked "your call" are his)
* **Date:** 2026-12-10
* **Inputs:** `project-realism-review.md` (160 points), `through-wall-rescue-plan.md` section 20 (simulation log), today's E8 and E10 runs

## The problem

Every number below is simulated unless it says otherwise.

1. **No run connects the whole mission.** The planner falls back to the true map when the reconstructed map fails, flies to the person's true location, and the drone controller reads perfect position and velocity (review points 1 to 5). So the flight results measure flight on a known map, and the rescue claim has no evidence behind it.
2. **The design assumed four trucks on four sides.** Real sites often give one or two usable sides: roads, neighbouring buildings, fences, debris (review 16, 17, 146). Four trucks also means four crews, four calibrations and a shared clock across four vehicles.
3. **The wall imaging used the wrong physics.** Back-projection treats every point as a scatterer. Walls reflect like mirrors, so their echoes were smeared into curved ghosts: on noise-free data the ground floor missed 65% of wall cubes with 34% ghosts and 21.7 cm error.
4. **The people detector has no "nobody here" answer.** The current code reports the brightest point in every run, has no empty-building case, and its two noise-free errors were 1.45 m and 1.35 m (review 79 to 92).
5. **The gates measure files, not requirements.** The E4 gate ignores `meets_5_1`, the drone gate checks that files exist, the people gate passed with zero detections (review 153 to 156).
6. **Several simulator gifts are not written down anywhere:** known door openings, known wall material, deterministic noise-free ray tracing, no diffuse scattering, flat-box people, isotropic antennas, perfect antenna positions (review 6, 43 to 60).

## Overview

Clew becomes a two-truck system. Each truck carries a row of radar antennas along one side of the building and images it on its own clock. The wall map is built with a mirror model: interior walls run parallel or perpendicular to the outer walls, so each antenna pair can see a candidate wall line at exactly one point. That idea comes from the Villanova through-wall imaging work (Lagunas, Amin, Ahmad and Najar, J. Electronic Imaging 22(2), 2013). The map has three states: wall, free and unknown. The people detector compares two radar frames, sets its threshold from scans with no motion, and may report nobody. The planner flies to a region around a detection, and it may refuse. The drone flies on an estimated state with noise, drift and delay. Every result names the ground truth it consumes, and each experiment has three gates: ran, scored, passed.

Measured today on the existing simulated building (noise-free, simulated). Final method: walls as mirrors, ground-bounce echo cut, gain off, each truck on its own clock, interior walls kept only where opposite trucks agree.

| Method | Ground floor: missed / ghosts / error | First floor: missed / ghosts / error |
|---|---|---|
| Back-projection, four sides (old) | 65% / 34% / 21.7 cm | not usable (see E4) |
| Mirror model, two trucks parked south and north | 52% / 0% / 0.8 cm | 41% / 3.4% / 3.7 cm |
| Mirror model, two trucks moved round all four sides | 23% / 0% / 0.5 cm | 7.9% / 2.4% / 2.6 cm |

Speed (measured, 57,072 pairs, one CPU core): mirror model 27.9 s, back-projection 273.7 s.

Known weak spots, measured today:
- The ground-floor numbers hide the main gap: 88% of the inner-wall cubes are missed there with every layout; the outer walls make up most of what is found. On the first floor 41% of inner-wall cubes are missed with layout C. A local threshold (CFAR) found more inner wall downstairs but added 34% ghosts upstairs, so it is not used.
- Walls perpendicular to a truck's side are invisible to that truck. Two parked trucks on opposite sides miss every wall in the other direction.
- Gain compensation for the outer-wall loss helps the ground floor and breaks the first floor, so it is off.
- With edge diffraction on (door frames and wall ends echo like points), the interior fills with smeared point echoes: 23 to 51% ghosts with no scattering, 42 to 72% with scattering 0.03 to 0.3, one unexplained good run at 0.1; only the outer walls survive. This is the most serious result of the night. Next route: remove point echoes first (CLEAN, Högbom 1974), then image walls.
- The simulator's walls are perfectly flat and its people are flat-sided boxes, which flatters any mirror method. The first diffraction run was void (a Sionna switch was off); a rerun with edge diffraction and diffuse scattering is running.
- E5 (fitting walls by ray tracing) does not discover walls: started from the two-truck map it lowered the loss by 0.2% and moved two walls further off, because its loss only drops at the exact true position.

## Goals

Each goal has a number and a check. The plan's section 5.1 requirement stays as written, and each goal reports the remaining gap to it.

1. **Walls, two trucks, both floors:** wall error under 30 cm, missed under 5%, ghosts under 10% (plan 5.1). Today with layout C: error and ghosts met on both floors; missed is 23% (ground) and 7.9% (first), and inner walls alone are 88% and 41% missed. With layout A: 52% and 41% missed.
2. **People:** both people found with at most 1 false alarm per 20 empty floor scans, position error stated with its spread. Today: both people within 0.16 m in 100 of 100 noisy scans with two trucks south and north, and a false alarm in 4.3% of empty scans (simulated, box-shaped people); the ground-floor person also appears as a ghost in the first-floor scan.
3. **Mission chain:** one end-to-end run that uses no ground truth as an input (map, goal and drone state all estimated), scored over at least 50 seeds as arrival within 0.5 m of the true person with no wall contact, with refusals counted separately. Today: built and run; 0 of 1000 flights delivered, 980 hit the inner wall at x = 5 m that the radar map missed and labelled free. On a route planned on the true walls, 149 of 150 delivered at 2 m/s. An onboard depth sensor with replanning is being added.
4. **Evidence:** every experiment shows ran, scored and passed as separate gates, and every result lists the truth it consumes in one register. Today: 51 gates, 39 met; ran 16 of 16, passed 4 of 16; register of free knowledge in docs/realism-register.md.
5. **Compute:** wall imaging at least 10 times faster than back-projection on the same pairs. Today: 9.8 times (measured).

## Non-goals for this round

- Rubble piles and partly collapsed buildings (review 14, 39). Standing, damaged buildings come first.
- Claims about other buildings (review 29, 123). One simulated building plus the user's own building.
- Fire, water and wet walls (review 35).
- Hardware build and antenna design. Hardware effects enter as models with stated numbers (leakage, saturation, ADC range, phase noise) in a later step.

## Open decision (your call): where the two trucks go

The simulation already contains all four sides, so every two-truck layout was scored on the same data with the same rule. Ground floor, noise-free, mirror model (first-floor numbers follow once the ground-bounce fix finishes):

| Layout | Ground floor: missed / ghosts | First floor: missed / ghosts | What it costs |
|---|---|---|---|
| A. Two trucks parked on the two long opposite sides | 52% / 0% | 41% / 3.4% | needs two opposite sides; misses every wall perpendicular to them |
| B. Two trucks parked on two adjacent sides (L shape) | 62% / 0% | 58% / 43% (plain rule: 59% / 0%, outer walls only) | needs one corner of access; sees both wall directions, but no agreement check is possible |
| C. Two trucks scan two sides, then drive round to the other two | 23% / 0% | 7.9% / 2.4% | twice the scan time; needs a route round the building |

Evidence that points the other way: the Villanova lab test (Lagunas et al. 2013, read in full by the radar research agent, `docs/research/methods-radar.md`) found that walls perpendicular to the scanning side need a second, adjacent side, because corner echoes alone failed in their test. That favours B. Today's numbers favour A in this building because its long walls (y = 3.5 m and y = 5.0 m) are parallel to the long sides. Which layout wins depends on which wall direction dominates the building to be searched, so the answer for the user's own building needs its floor plan.

The decision is recorded in the plan's decision log (section 17) once made.

## Review coverage

Every review point maps to a work item. Status at 21:30, 10 December 2026.

| Review points | Work item | Status |
|---|---|---|
| 1 to 7, 61 to 63, 93 to 104, 109, 118, 119 | Mission chain without truth: three-state map, planner with refusal, flight on estimated state | agent running (`sim/chain.py`) |
| 8, 10, 11, 153 to 160 | Gates with ran / scored / passed, status page, caption check | agent running (`GATES.md`, `tools/`, `docs/STATUS.md`) |
| 6, 43 to 60 | Register of simulator gifts with file and line | agent running (`docs/realism-register.md`) |
| 73 to 76 | E5 started from mirror-map walls instead of near-true walls | agent running (`sim/e5_from_e10.py`) |
| 79 to 92 | People detector with false-alarm control, empty cases, two trucks | agent running (`sim/people2.py`) |
| 16, 17, 78, 146 | Two-truck layouts at matched effort | measured today (table above) |
| 58, 60 | Edge diffraction and diffuse scattering added to the scene | running on the desktop |
| 52, 53, 57 | Clock error (E8 done: per-truck imaging beats shared-clock imaging at every clock error); antenna position error and subtraction mismatch | E8 done; the other two are open |
| 9, 12 | One consistent design; next experiment chosen by the decision it changes | this document |
| 13 to 15, 18 to 28, 105 to 108, 110 to 117, 120 to 152 | Mission scoping, flight physics, human system, Monte Carlo limits | method sweep by two research agents (`docs/research/`), then work items |
