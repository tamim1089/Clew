# Clew recipe: what to buy, what to build, what to test, and the math

12 December 2026. One officer walks along one side of a furnished UAE villa with a radar panel on the chest (a pole or car mount is allowed). An iPad shows a 3D model of the inside: walls, doors, furniture and people, with each person marked human, animal or object.

Status of everything below: no hardware exists and nothing has been bought. Every result is from the simulator (Sionna RT 2.2.1 on this laptop) unless it says otherwise. Each number carries its label: simulated, measured (on this laptop), modelled (arithmetic), source (a paper or datasheet), or assumed. Villa A was used to set every rule. Villa B was held out and scored once.

## 1. The chain, step by step

| # | Step | What happens | Main formula | Result so far | Code |
| --- | --- | --- | --- | --- | --- |
| 1 | Sweep | Each transmitter sends 401 tones from 1.6 to 4.8 GHz; 16 receivers listen in turn | range cell c/2B = 4.7 cm; unambiguous range c/(2 x 8 MHz) = 18.7 m | modelled | `sim/walk.py` |
| 2 | Walk | Officer walks the street side at 1.2 m/s, 3 m from the facade, behind the 2.5 m boundary wall | 7,512 transmitter-receiver pairs per 21 m walk | simulated | `sim/walk.py` |
| 3 | Position | The facade echo is the ruler: its phase moves 7.69 degrees per mm at 3.2 GHz | phase = 4 pi d / lambda | 5 cm gait sway costs 1.15 dB of image peak (simulated) | `sim/oneside.py m1b` |
| 4 | Wall delay | Each crossing of a 0.20 m block adds t(sqrt(eps) - 1) = 0.17 m of path | eps 3.5, sigma = 0.0543 f^0.268 S/m | one-way loss 12.2 / 13.6 / 15.5 dB at 2 / 3 / 5 GHz against NIST 11.3 / 15.0 / 14.9 (simulated vs source) | `sim/villa.py` |
| 5 | Image | Back-projection, coherent over each 2.5 m stretch, power summed across stretches | I(p) = sum over pairs of P(d_tx(p) + d_rx(p)) | 12.1 s for a whole walk on this laptop's CPU (measured) | `sim/oneside.py` |
| 6 | Ghost mask | Simulate the street side alone (facade, boundary wall, ground); drop a detection that also appears there within 0.10 m and is less than 6 dB stronger in the full map | mast ghost depth = sqrt((y+3)^2 + (z-h)^2) - 3 | predicted 1.71 / 2.49 / 0.84 m, seen 1.70 / 2.50 / 0.90 m (simulated) | `sim/lab/plan_map.py` |
| 7 | Multiple filter | A run at depth 2y that is at least 20 dB weaker than a run at y is the facade echo bouncing twice | two reflections with Gamma about 0.3 cost about 20 dB | removes the phantom wall at y = 10 (simulated) | `sim/lab/plan_map.py` |
| 8 | Plan search | Score about 100,000 whole plans per floor against the detections and keep the best | log-odds per 5 cm cell, pd 0.5, pf 0.05 | error 0.117 / 0.071 (A) and 0.217 / 0.071 (B, held out) against 0.94 to 1.76 for the pixel map; 0.5 s per floor (measured) | `sim/lab/plan_map.py` |
| 9 | Side walls | Corners where a side wall meets a facing wall bounce twice; a two-bounce echo flips HH against VV | Pauli: corner power abs(HH - VV)^2 / 2, face power abs(HH + VV)^2 / 2 | nearest corner found on both villas at 13 to 14 dB over noise (B 0.3 m off); side walls 28% (A), 0% (B, held out); not yet usable (simulated) | `sim/lab/pauli.py` |
| 10 | People | Subtract two frames 10 s apart; what moved is a person, a pet or a fan; size and height sort them | differential RCS; human if at least -14 dBsm, animal if under that and below 1 m | running tonight, section 6 | `sim/oneside.py m4` |
| 11 | Inside Wi-Fi | The house's own router is a second transmitter inside | time difference of arrival | router placed within 0.3 m (simulated) | `sim/wifi_inside.py` |
| 12 | 3D view | Walls as boxes (measured solid, inferred outlined), people as markers with class and age | none | not built | to build |

Error in step 8 is (missed + false facing-wall length) / true facing-wall length, on the floor plan at 1.5 m (ground) or 4.8 m (first floor).

## 2. Hardware to buy

### Kit 1: bench radar (decided; about USD 1,707 with the amplifier; not ordered)

Details, sellers and evidence are in `docs/research/one-side/G_buy_list.md` (prices checked 12 Dec 2026).

| Part | Model | Price | Why |
| --- | --- | --- | --- |
| Radio | LibreVNA (plain unit) | USD 650 to 700 | 100 kHz to 6 GHz, Python over TCP, already used as a stepped-frequency radar (Van Mulders et al. 2026, source) |
| Antennas | 2 x Ettus LP0965 log-periodic, 0.85 to 6.5 GHz | USD 111 each | used by Wi-Vi through concrete (Adib and Katabi 2013, source) |
| Amplifier | Mini-Circuits ZX60-83LN-S+, about 20 dB | about USD 236 | lifts the echo above the LibreVNA's leakage floor above 2.94 GHz |
| Cables | 4 x Mini-Circuits FL141-24SM+ | about USD 31 each | the cable used with the LibreVNA in the paper above |
| Stage | VEVOR 1 m ball-screw stage with stepper | USD 270 to 337 | millimetre steps for the phase test, 1 m synthetic aperture |
| Small parts | tripods, SMA adapters | about USD 100 (assumed) | |

Polarization needs no extra part at this stage: the LP0965 is linearly polarized, so turning both antennas 90 degrees gives HH after a VV sweep.

### Kit 2: walking prototype (after Kit 1 passes; prices are search snapshots)

| Part | Candidate | Price | Note |
| --- | --- | --- | --- |
| Dual-polarized antennas, 8 transmit + 16 receive | Sevskiy AN220203-02A dual-polarized Vivaldi, 650 MHz to 9 GHz, 2 SMA | USD 199.99 each (Digi-Key US, search summary) | 24 units cost about USD 4,800; a printed Vivaldi panel of our own would cost far less but must be designed |
| Ramp synthesiser | TI LMX2595EVM | about USD 452 | |
| Mixer | ADI ADL5802-EVALZ | about USD 147 | |
| IF range gate | a high-pass or band-pass filter after the mixer that rejects echoes nearer than the facade's inner face | part not chosen | MIT Lincoln Lab removes the wall echo with a high-Q IF filter before the ADC, so the ADC's range goes to what is behind the wall (Ralston, Charvat, Peabody 2010); needs a ramp (FMCW) sweep, where range maps to IF frequency |
| Calibration target | copper pipe about 1.5 m long, 25 mm across, on a stand 3 m from the panel | about USD 10 to 20, assumed | the same target MIT Lincoln Lab used to build its calibration matrix |
| ADC | TI ADC3660EVM with a capture board | not priced | |
| Timing and switching | Digilent Arty A7-100T | USD 299 | drives the switch matrix and the sweep |
| RF switches | 8-way and 16-way, 6 GHz | not priced | SP4T board EV1HMC7992LP3D is EUR 247 |
| Compute | NVIDIA Jetson Orin Nano Super | USD 249 list | runs steps 5 to 10 |
| Display | iPad Pro 11 inch M5, Wi-Fi, 256 GB (has LiDAR) | AED 4,199 (Jumbo, search summary) | runs the 3D view and the walker's own position tracking |

Product target: under USD 20,000 per kit. This is our design target, not a quote; no public Xaver 1000 price exists (`F_product.md`).

Before any transmission through a real wall: a written question to TDRA about test use (`G_buy_list.md`, UAE section).

## 3. Software to build

| Module | Input | Output | Exists now | To do |
| --- | --- | --- | --- | --- |
| Radio driver | sweep settings | complex S21 per pair per tone | no (model in `sim/bench_librevna.py`) | SCPI over TCP for the LibreVNA; FPGA firmware for Kit 2 |
| Calibration | 100 sweeps facing open air, a metal plate at known range | leakage term, antenna delay | no | subtract the mean leakage; fix delay on the plate |
| Pose | iPad ARKit track, facade echo phase | antenna position per sweep, mm level along the wall normal | simulated ruler | join ARKit (cm) with the wall-echo phase (sub-mm) |
| Imager | channels, poses | 3D image per 2.5 m stretch | Python, 12.1 s per walk on CPU | port to CUDA on the Jetson |
| Street-side model | facade and boundary-wall positions from the first echoes | expected street-side detections | Sionna run, offline | needs the facade and boundary wall within a few cm; the radar measures both |
| Ghost mask and multiple filter | detections, street-side model | kept detections | yes | |
| Plan search | kept detections from chest and pole heights | best plan per floor and its margin over the next different plan | yes, 0.5 s per floor | add doors; add catalogue plans (section 7) |
| Corners | dual-pol images on the plan walls | side walls | Python, fails the held-out test | dwell at predicted corners; doors by layer stripping |
| People | frames 10 s apart | position, class, floor | simulated | |
| Scene server | plan, people | JSON over a WebSocket, one message per stretch | no | |
| iPad app | JSON | 3D view in RealityKit: floors, rooms, people | no | measured walls solid, inferred walls outlined, each person with class and seconds since last seen |
| Recorder | raw sweeps, poses | files that replay into the same chain | no | every field run must replay bit for bit |

## 4. Experiments, in the order that removes the biggest doubt first

| # | Test | Cost | Pass mark | Doubt it removes |
| --- | --- | --- | --- | --- |
| X1 | LibreVNA floor and sweep time, ports terminated, 201 points at 10 Hz, 1 kHz, 10 kHz IF bandwidth | Kit 1, 1 hour | floor within 5 dB of the datasheet | is the radio as good as its sheet |
| X2 | 100 sweeps at an empty room, subtract the mean | 1 hour | leftover above 2.94 GHz at least 13 dB under the predicted person echo (with the amplifier) | can the leakage be subtracted |
| X3 | Antennas on the stage in front of a block wall, 1 mm steps | 1 hour | wall-echo phase 7.69 degrees per mm at 3.2 GHz, within 10% | the wall-ruler idea |
| X4 | Wall coupons: 200 mm hollow block, 100 mm partition, glass, 1 to 5 GHz | about 2 days of building | loss within 2 dB of NIST at 2, 3 and 5 GHz | the wall model under every simulation |
| X5 | One real inside corner of two block walls, VV then HH (antennas turned 90 degrees), seen at 45 degrees | 1 hour | HH against VV phase near 180 degrees at the corner and near 0 on a flat wall | the side-wall method |
| X6 | A person 2 m behind 200 mm block, breathing, 10 s | 1 hour | 13 dB over the empty-room leftover | people behind one wall |
| X7 | Stage scan along a real villa side, 1 m at a time, chest and 3 m pole | 1 day | facing walls within 5 cm of a laser-measured plan | the whole chain on one real house |
| X9 | Panel braced on a monopod in front of a block wall, 2 sweeps 5 s apart, repeated 20 times; undo the rigid shift with `oneside.shake_fix` | 1 hour | leftover after the fix at least 10 dB under the predicted moving-person echo (simulated: -44.7 dB of the static echo for the stop at x 3 m, so leftover -55 dB or lower) | can a hand-braced panel see people; in simulation 0.3 mm of shake hid every person until the fix (`results/oneside/m4_noshakefix.json`) |
| X8 | Kit 2 walking pass on 3 villas, 2 of them unseen by any tuning | 1 week | gates M3 and M4 in `GATES_oneside.md` | the product claim |

## 5. The math in one place

- Range cell: c / 2B = 3e8 / (2 x 3.2e9) = 4.7 cm in air (modelled).
- Unambiguous range: c / (2 df); 401 tones over 3.2 GHz gives df = 8 MHz and 18.7 m (modelled).
- Wall delay per crossing: t (sqrt(eps) - 1) = 0.20 x (1.87 - 1) = 0.17 m (modelled).
- Echo phase per mm of movement along the beam: 4 pi / lambda; 3.84, 7.69, 11.53 degrees at 1.6, 3.2, 4.8 GHz (modelled).
- Noise per tone: sigma^2 = k T F / (t P G), with F 6 dB, P 1 uW EIRP, G 6 dBi (assumed in the simulator).
- Mast ghost of a street-side corner line at height z seen from height h: apparent depth sqrt((y + 3)^2 + (z - h)^2) - 3 (modelled; matched to 6 cm, simulated).
- Antenna height: keep the mean height of sender and receiver 0.4 m or more from the ceiling. An inner wall and its double bounce over a flat ceiling cancel close to it: -27 dB at 0.1 m from a gypsum ceiling, -5 dB at 0.3 m, +4 dB at 0.65 m (calculated, 22 Dec 2026). 1.5 to 2.3 m is safe for ceilings of 2.7 to 2.9 m.
- Before the walk, measure from outside with a tape or laser: the height of the garden wall's top, the distance from the house to the garden wall, and the distance to the neighbour's wall. Note every metal thing in front of the house, such as an air-conditioner on the ground, with its place and width. The wall method needs these numbers; so far (22 December 2026) it takes them from the simulated plans, so the error of a real measurement is not in the scores yet.
- Multiple: the facade echo bouncing twice lands at 2y and is at least 20 dB weaker, because two block reflections with Gamma about 0.3 cost 2 x 10.5 dB; a real wall behind costs about 14 dB (modelled).
- Plan score: sum over 5 cm cells of log(pd / pf) where the plan has a wall and a detection, and log((1 - pd) / (1 - pf)) where it has a wall and no detection; the plan with the highest score wins (pd 0.5, pf 0.05, assumed).
- Pauli split: corner power abs(HH - VV)^2 / 2, face power abs(HH + VV)^2 / 2 (Cloude and Pottier 1996, source). The flip holds only while both bounces stay under the Brewster angle, atan(sqrt(3.5)) = 61.9 degrees, so a corner shows best when seen 28 to 62 degrees off the wall normal (modelled).
- Breathing: 5 mm of chest motion is 4 pi x 5 mm / lambda = 1.3 rad at 3.2 GHz, about 77 degrees (modelled).

## 6. Tonight's tests (12 Dec 2026)

All simulated; villa B held out and scored once per rule. Full table: `docs/research/one-side/levers_2026-12-12.md`, round 5.

| Test | Result | Verdict |
| --- | --- | --- |
| Bigger plan grammar: any number of depth steps | worse on 3 of 4 floors (A ground 0.261 against 0.117) | rejected |
| Same, with the 2.134 m room minimum of IRC R304.2 | still worse (A ground 0.285, B first 0.214 against 0.071) | rejected; it follows furniture rows |
| Side walls from a dual-pol walk (Pauli corners, noise-set threshold) | corners flip HH against VV by 153 to 165 degrees; nearest corner 13 to 14 dB over noise on both villas; side walls found 28% on A, 0% on B | fails held-out; corners are 23 to 70 dB under the facade echo |
| Doors from the wall behind | back wall 12.9 dB brighter behind doors (13 dB modelled), villa A only | next lever, needs the facade's share removed first |
| Timing | imaging 12.1 s per walk, plan search 0.5 s per floor, this laptop's CPU | measured |

What this changes in the recipe: the panel should be dual-polarized from Kit 2 on (one Sevskiy AN220203-02A has both ports), because the corner signal is real; and the next test is a 10 s stop at each spot where the plan search expects a corner, because the walking pass leaves the deeper corners under the noise (not yet simulated).

## 7. Open doubts, largest first

1. No simulated number has been checked against a real wall yet. X1 to X4 decide whether the 13 dB and 7.69 degree numbers hold.
2. The ghost mask needs the facade and boundary wall within a few cm. With a 1 cm or 10% error most of the gain of model subtraction was lost (simulated); the mask was built to survive that, but it has not met a real wall.
3. Doors are not resolved by the plan search: the error left on villa A is mostly doors.
4. Two villas are not a population. Gate M3 asks for 20 held-out villas.
5. Many UAE villas follow published standard designs (ADHA lists 108 pre-approved designs, source). A catalogue match would let the radar confirm a known plan instead of building one; this has not been tested on real catalogue plans.
