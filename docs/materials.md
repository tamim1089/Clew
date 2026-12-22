**The radar can't look into a house whose outside walls are poured concrete (with or without steel bars) or are lined with metal (foil, sheet, metal cladding).**

# What the radar can and can't see through, from 20 m outside the garden wall

We have measured no UAE wall and surveyed no villa, so we don't know how many houses are of which kind.

## Loss through the wall, there and back, in dB (dry / damp)

Bigger is worse. Every 10 dB is ten times weaker. `?` means we have no number.

| material | build | 1 GHz | 2.4 GHz | 3.2 GHz | 5 GHz |
|---|---|---|---|---|---|
| Hollow block | 20 cm | 23 / 24 | 25 / 26 | 30 / 32 | 30 / 34 |
| Solid block | 20 cm concrete block | 16 / 23 | 29 / 45 | 36 / 56 | 49 / ? |
| Brick | 9 to 10 cm, one leaf | 7 / 7 | 9 / 9 | 15 to 30 / 15 to 30 | 31 / 31 |
| AAC light block | 20 cm | 9 / 14 | 22 / 32 | 29 / 43 | 45 / ? |
| Plain concrete | 20 cm | 49 / ? | 75 / ? | >100 / ? | >100 / ? |
| Concrete with steel bars | 20 cm, 1 to 2 % steel | 57 / ? | 79 / ? | >100 / ? | >100 / ? |
| Precast sandwich panel | 8 cm concrete, 10 cm foam, 6 cm concrete | 14 / 20 | 25 / 37 | 27 / 48 | 40 / ? |
| Gypsum board wall | two boards on studs | 1 / 3 | 2 / 4 | 8 / 13 | 7 / 9 |
| Wood door | 38 mm solid pine | 6 / ? | 7 / ? | 8 / 11 | 7 / 8 |
| Steel door | steel skin | 86 / 86 | 86 / 86 | 86 / 86 | 86 / 86 |
| Clear glass | 6 mm pane | 1 / 1 | 4 / 4 | 5 / 5 | 7 / 7 |
| Coated (low-e) glass | modern double glazing | 50 / 50 | 50 / 50 | ? / ? | ? / ? |
| Foil insulation | 9 um aluminium | >100 / >100 | >100 / >100 | >100 / >100 | >100 / >100 |
| Stone cladding | 3 cm stone | 7 / 9 | 5 / 10 | 6 / 6 | 7 / 9 |
| Marble | 3 cm | 7 / 9 | 5 / 10 | 5 / 6 | 6 / 8 |
| Plaster on wire mesh | 26 mm stucco on diamond mesh | ? / ? | 29 / 29 | ? / ? | 27 / 27 |

## What it means at 20 m (dry / damp): this material as the outside wall, straight on

| material | walls behind it seen | person behind it, 1 microwatt wide radio | person, 25 mW at 2.4 GHz | person, licensed 1 W |
|---|---|---|---|---|
| Hollow block | likely / likely | no / no | in reach / in reach | in reach / in reach |
| Solid block | likely / no | no / no | in reach / close | in reach / close |
| Brick | likely / likely | no / no | in reach / in reach | in reach / in reach |
| AAC light block | likely / doubtful | no / no | in reach / in reach | in reach / in reach |
| Plain concrete | no / ? | no / ? | no / ? | no / ? |
| Concrete with steel bars | no / ? | no / ? | no / ? | no / ? |
| Precast sandwich panel | likely / doubtful | no / no | in reach / close | in reach / close |
| Gypsum board wall | likely / likely | no / no | in reach / in reach | in reach / in reach |
| Wood door | likely / likely | no / no | in reach / in reach | in reach / in reach |
| Steel door | no / no | no / no | no / no | no / no |
| Clear glass | likely / likely | no / no | in reach / in reach | in reach / in reach |
| Coated (low-e) glass | no / no | no / no | close / close | close / close |
| Foil insulation | no / no | no / no | no / no | no / no |
| Stone cladding | likely / likely | no / no | in reach / in reach | in reach / in reach |
| Marble | likely / likely | no / no | in reach / in reach | in reach / in reach |
| Plaster on wire mesh | likely / likely | no / no | in reach / in reach | in reach / in reach |

## How the verdicts are made

- Set-up: radar 20 m outside a 2 m garden wall, on a 2.3 to 2.8 m pole or a drone. Doors and windows are openings in a wall: their rows say what gets through the opening.
- **Walls** (one inner wall behind): likely up to 35 dB, which is what our simulated houses bore from 1.0 m (`sim/lab/ant_recipes.py`). Doubtful up to 49 dB: from 20 m an inner wall gains about 14 dB against the outer wall on distance alone (calculated, `sim/lab/claude_far_sums.py`). No far scan has confirmed either, so nothing here says yes. Neighbours' walls can draw false lines (simulated).
- **Person** (5 m inside, 120 s of listening): the noise sums in `sim/lab/claude_far_sums.py` give 17, 63 and 77 dB over noise through a 25 dB house wall for the three radios. From a pole the line to a body also crosses the garden wall, taken as another 25 dB. In reach = 20 dB or more to spare over a 10 dB detection line; close = 0 to 20 dB; no = less than that.
- **In reach does not mean found.** The sums count noise only. Shake of the antenna, clutter and the person's pose are left out. Only a drone at about 9 m looks over the garden wall to a body (36 of 40 practice villas, `sim/lab/ant_far_rows.py`) and gets about 25 dB back.
- **A fuller sum is much less hopeful.** With body angles counted and the line going through the garden wall, 25 mW with two units on opposite sides, 8 minutes each, finds a standing person about 23 times in 100 and a sitting one 3 in 100; with 64 minutes in all, about 35 and 6 (calculated, `sim/lab/wolf_far.py`, `sim/lab/ant_person_bridge.py`; house and garden wall 25 dB each).
- **1 microwatt**: at most 17 dB over noise before the garden wall (same script), so no from a pole.
- The UAE radar rule covers about 1 m from a wall and bars aircraft (TDRA rules), so 20 m and drones need a permit for police and rescue.

## Where each number comes from

| material | dry | damp |
|---|---|---|
| Hollow block | measured, [NIST](https://nvlpubs.nist.gov/nistpubs/Legacy/IR/nistir6055.pdf) block CB1; 2.4 GHz read between 2.0 and 3.2 | NIST dry plus the wet-minus-dry of the cinder block in a [Magis report](https://www.am1.us/wp-content/uploads/Documents/E10589_Propagation_Losses_2_and_5GHz.pdf) (1 GHz value carried down from 2.3 GHz) |
| Solid block | calculated, ITU-R P.2040 concrete, ant_materials_table.py; a lab measurement of a 10 cm solid block agrees roughly ([Aalborg](https://vbn.aau.dk/ws/files/287592036/mat_attenuation_VBN.pdf)) | calculated, damp ASSUMED |
| Brick | measured, [NIST](https://nvlpubs.nist.gov/nistpubs/Legacy/IR/nistir6055.pdf) B1; 2.4 GHz from a [Magis report](https://www.am1.us/wp-content/uploads/Documents/E10589_Propagation_Losses_2_and_5GHz.pdf) at 2.3 GHz | the [Magis report](https://www.am1.us/wp-content/uploads/Documents/E10589_Propagation_Losses_2_and_5GHz.pdf) measured wet brick the same as dry |
| AAC light block | calculated, ASSUMED permittivity 2.2. One lab wall of unknown thickness gave 9 dB two-way dry and 17 wet at 2.4 GHz ([Tallinn study](https://doi.org/10.17770/etr2017vol3.2619), seen only as a search summary) | calculated, damp ASSUMED |
| Plain concrete | measured, [NIST](https://nvlpubs.nist.gov/nistpubs/Legacy/IR/nistir6055.pdf), middle of 7 mixes; 2.4 GHz read between | not measured; NIST concrete was young, so it may already be damp |
| Concrete with steel bars | measured, [NIST](https://nvlpubs.nist.gov/nistpubs/Legacy/IR/nistir6055.pdf) RC881 and RC882 | not measured |
| Precast sandwich panel | calculated, ASSUMED build, no steel; with a steel mesh in each skin it is worse | calculated, damp ASSUMED |
| Gypsum board wall | calculated, ITU-R P.2040; [NIST](https://nvlpubs.nist.gov/nistpubs/Legacy/IR/nistir6055.pdf) and a [Magis report](https://www.am1.us/wp-content/uploads/Documents/E10589_Propagation_Losses_2_and_5GHz.pdf) measure one board at about 1 dB two-way or less | calculated, damp ASSUMED |
| Wood door | measured on pine boards, [NIST](https://nvlpubs.nist.gov/nistpubs/Legacy/IR/nistir6055.pdf) L15D; a 45 mm door gave 12 dB two-way at 6.75 GHz ([New York University](https://arxiv.org/abs/2405.01362)) | measured, NIST wet pine (below 3 GHz its curve is not usable) |
| Steel door | measured 86 dB two-way at 6.75 GHz only ([New York University](https://arxiv.org/abs/2405.01362)); carried down to these tones, not measured there | water does not change it (reasoned) |
| Clear glass | calculated, ITU-R P.2040; a [Magis report](https://www.am1.us/wp-content/uploads/Documents/E10589_Propagation_Losses_2_and_5GHz.pdf) 2.5 mm pane: 1 and 3 dB two-way | a wet film not measured |
| Coated (low-e) glass | measured, mean of 10 windows 0.4 to 2.7 GHz 47 to 53 dB two-way, [Aalborg University](https://vbn.aau.dk/ws/files/287592036/mat_attenuation_VBN.pdf); single windows 30 to 100. Above 2.7 GHz not measured | same |
| Foil insulation | calculated, sheet formula; real walls leak at joints and edges, so take it as 'blind', not as the number | same |
| Stone cladding | calculated, ASSUMED permittivity 7; no air gap, no metal anchors; add it to the wall behind | calculated, damp ASSUMED |
| Marble | calculated, ITU-R P.2040; add it to the wall behind | calculated, damp ASSUMED |
| Plaster on wire mesh | measured at 2.3 and 5.25 GHz, [Magis report](https://www.am1.us/wp-content/uploads/Documents/E10589_Propagation_Losses_2_and_5GHz.pdf); add it to the wall behind. Thin square wire lath is far less, about 2 dB two-way | not measured |

Brick at 3.2 GHz is a range because the two sources disagree there: NIST reads 11 dB two-way at 2 GHz and a flat 30 dB from 3 GHz up on its brick, while the Magis brick (a different wall) rises steadily from 9 dB at 2.3 GHz to 29 dB at 5.25. The verdicts use 30. Solid block, AAC and sandwich panel are calculated only; their damp figure at 5 GHz is left as ?. 
Two-way is taken as twice the one-way figure. 'Damp ASSUMED' means permittivity times 1.3 and loss tangent plus 0.05, our guess, not a measurement. Script: `sim/lab/ant_materials_table.py`; NIST curves: `sim/lab/ant_nist.py`.
