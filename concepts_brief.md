# One-side Clew: a live 3D view of a villa from one officer walking outside

* **Author:** Abdulrahman Tamim
* **Date:** 2026-12-11
* **Status:** plan, before any build. Goldfish review not run yet. Research files: `docs/research/one-side/` (A to F, levers, decomposition). First draft kept as `docs/research/one-side/concepts_brief_v1.md`.

## Overview

One police officer walks along one side of a villa with a radar panel on the chest. An iPad shows a live 3D model of the inside, floor by floor: the walls the radar measured, the walls it inferred (drawn dashed, with the reason), doors and windows, large furniture and metal appliances, and the people inside, moving or still, with a rough posture. The entry team uses it to plan its route before going in.

Situation (from Abdulrahman, 2026-12-11): a normal, undamaged, furnished UAE villa. Typical cases are a drug raid or hostages inside. The team needs to know where people are and how the inside is laid out. A car-mounted panel is acceptable; a carried one is preferred.

Every number below is labelled: measured (by us), simulated (our Sionna runs), modelled (arithmetic from formulas), source (a published paper, datasheet or law), assumed.

## Items the iPad can and cannot show

| Item | From one side, through a villa wall | Why |
|---|---|---|
| Facing walls (parallel to the walk) | outer wall yes (0.3 cm error); inner facing walls weak | simulated, one truck on the south side, smooth walls: ground floor 0.3 cm error, 77% of wall missed, 0% ghosts (the outer wall only); first floor 37 cm, 74% missed, 46% ghosts (plan section 20). The 3 cm figure needs four sides |
| Walls running away from the walker | only their far-end corners, plus inference | modelled: a flat wall at right angles gives no single-bounce echo to any antenna on the walking side, for any squint or walk length (C_layout, finding 1) |
| Doors and windows | door frames as points; clear-glass windows as gaps | modelled; low-e glass blocks more than the wall (26 to 56 dB, source) |
| Floors and stairs | coarse, needs passes at two heights | modelled: a 45 cm tall panel gives 0.5 to 1 m vertical cells at 5 to 8 m |
| People moving | expected, live at about 10 updates per second; not yet simulated from one side | source: WiTrack line of work. Our people runs so far used two or more parked sides and a breathing box; the LAYOUTS table in people2.py lists S+N, S+E and all4 |
| People still | expected after a 10 s braced stop, from any small body motion; untested past about 3.3 m | source: WiTrack 2.0 stop length; published through-concrete breathing detection found so far stops near 3.3 m (E_people) |
| Human, animal or object | expected, from size, height and motion pattern | source: through-wall UWB, stationary humans against dogs, human recognition 0.983 (search summary, small sets: 8 people, 5 dogs); FMCW humans against animals 97.7% in open air (UCT thesis 2025, search summary) |
| Posture | standing, sitting or lying, coarse | needs height; Camero claims the same for the Xaver 1000 with no published accuracy |
| Large furniture (bed, sofa, wardrobe) | as blobs, class guessed from size and room | modelled RCS; foam and fabric return little |
| Metal appliances (fridge, oven, TV) | yes, flagged as metal; fridge is the brightest object | modelled: a fridge front is about +24 to +33 dBsm |
| Table, chair | legs and front edge; metal legs stand out | modelled |
| Spoon, phone, toy, food | no | modelled: a spoon returns about -18 dBsm and shares its 7.5 cm by 12 cm by 1 m cell with a table edge of the same strength. Noise is 30 dB below it, so the limit is resolution and clutter |
| Anything behind a fridge or metal cabinet | no | metal blocks the wave |

## Baseline today (simulated, one side, smooth walls, building 1)

One truck row on the south side finds 23% of wall cubes on the ground floor (0% ghosts; it finds the outer wall only) and 26% on the first floor (46% ghosts). With edge diffraction on, the four-side runs already show 22 to 72% ghosts, so one side will do worse until the point echoes are removed. No people run from one side exists yet in results/people or results/people2.

## Five findings that set the design

1. **One side cannot see a wall at right angles by its own echo.** This is geometry (modelled, C_layout). Such a wall shows only through the corner at its far end, where it meets a facing wall (a double bounce that images exactly at the corner), through the mirror ghosts of people and objects next to it, or through a floor-plan prior. The far end is bright and the near end is dark, so the near end has to be inferred.
2. **Walking is the hardest part.** At 3 GHz the panel's random position error toward the wall must stay under about 6 mm (modelled, Ruze rule). Walking sways the chest about 5 cm at 1.4 m/s and 10 cm at 0.3 m/s (source: Tesio and Rota 2019). A phone tracker (ARKit) drifts 0.2 to 0.5% of distance (source: Kim et al. 2022), which is fine for the long axis and too coarse for the sway. The fix is to read the sway from the phase of the front-wall echo at every frame (about 0.3 mm noise, modelled). Raytheon patented that method (US 7,978,124, estimated expiry 2029; claims not read).
3. **Villa hollow block passes more signal at high frequency than our solid-concrete simulation assumed.** NIST measured a 203 mm hollow block wall at 11.5 dB (1 GHz), 11.3 dB (2 GHz), 15.0 dB (3 GHz) and 14.9 dB (5 GHz) one way (source; I recomputed the 1 and 2 GHz values from the report's fit, 2026-12-11). Our solid slab gives about 8, 13, 17 and 25 dB. A band up to 4.8 GHz is therefore worth testing.
4. **The officer usually stands outside a boundary wall.** Villa plots have block boundary walls (Abu Dhabi allows up to 4 m), with the house 1.5 m or more behind (source, search summary). So the radar crosses two walls before the first room. Real outer walls are 280 to 315 mm (render, 200 mm hollow block, 50 to 75 mm insulation, plaster), partitions about 130 mm, and the concrete frame can be up to 53% of the outer wall area (source: Friess 2017, one modelled Dubai villa).
5. **Fine detail is limited by height and clutter, not by power.** Horizontal detail comes from walking (about 4 to 15 cm). Vertical detail comes only from the panel's height, so it stays near 1 m on a chest panel (modelled). Every detail goal depends on height passes or a taller panel.

## Design

**Radio (A_hardware).**
- Band 1.6 to 4.8 GHz in one sweep, fallback 1.6 to 3.4 GHz. That gives 4.7 cm or 8.3 cm depth cells (modelled).
- The UAE TDRA V4.0 table allows only -65 dBm/MHz below 1.6 GHz for wall-probing radar (source). V4.0 has been replaced by V5 (Decision 35/2023), which we have not read.
- Waveform: TDM-MIMO FMCW, 100 µs chirps, at least 45 to 64 frames per second at 1 m/s (modelled). Stepped frequency on a software radio reaches about 8 frames per second, which is too slow for walking (modelled).
- Panel 45 by 40 cm: 8 transmit and 16 receive Vivaldi antennas on the edges, 16-bit ADCs, a Jetson Orin Nano. Parts about $800 to $1,300 and 2 to 3 kg (assumed); the Xaver 1000 weighs 16.5 kg (source).

**Position (B_motion).**
- An ARKit pose from a phone fixed to the panel, at 60 Hz, gives the long axis.
- The phase of the nearest wall's echo gives the axis toward the wall. Outside the plot that is the boundary wall, which is the strongest echo; inside the plot it is the villa wall.
- Echoes that bounce between the boundary wall and the villa wall would draw a fake facing wall one gap behind the facade. Their delay follows from the two measured wall echoes, so they are predicted and subtracted before imaging (review item I2).
- Images are coherent over 2 to 3 m stretches (15 cm cross-range at 5 m, 2 GHz, modelled), and stretches are added by power, as E8 found (simulated).
- A stretch that fails its sharpness check is dropped and re-walked.

**Walls and layout (C_layout plus levers).**
1. Estimate the front wall's thickness and permittivity. A permittivity error of 1 unit shifts everything behind a 20 cm wall by 4.3 cm (modelled).
2. Cut the early echoes: antenna coupling, front wall, boundary wall and ground bounce (the ground-bounce cut already exists in E10).
3. Back-project on the GPU, then remove the 20 to 50 strongest point echoes (CLEAN, Högbom 1974; coherent version Tsao and Steinberg 1988). Keep them as a list: door frames, wall ends, corners.
4. Run the mirror imager (E10) on what remains, for facing walls.
5. Run a corner imager along each facing wall. A corner has its own exact double-bounce path for every antenna pair, so it can be summed like a mirror (C_layout, new).
6. Vote for walls at right angles from the corner points, mirrored point pairs, and person-ghost pairs.
7. Shortlist matching plans from a library of UAE developer plans (Arabian Ranches 1 alone lists 70; broker sites, search summary). Ray-trace each and keep the one that best explains the echoes. Add or remove single walls the same way (propose and check).
8. Fill the rest with a floor-plan prior trained on generated UAE villas. Every wall carries one of three labels: seen, implied by a corner, or guessed. No public UAE villa plan dataset exists (C_layout, item 39), so we write a villa generator from 50 to 100 public brochure plans.

**People (E_people, checked against our results).** Decision by Abdulrahman, 2026-12-11: the job is to show that a person is there and to tell a human from an animal or an object ("a shoe or a cat"). Breathing rate is not a goal; small body motion is used only to separate a still person from furniture.
- Classes: human, animal, object. Cues: echo strength (a person returns far more than a cat), height extent from the panel's vertical aperture, and the motion pattern (two-legged gait, sway and breathing against four-legged gait; an object has no motion at all).
- Hardware choice (lead's pick): the chest panel rests on a monopod at each stop so the officer's own breathing drops out; this keeps one officer on foot. If M4 fails on still people deep in the house, the fallback is a taller panel on a car mast.
- While walking: moving people, updated about 10 times per second.
- Every 3 to 4 m, a 10 s stop for still people: breathing energy at 0.1 to 0.5 Hz, threshold set from empty scans.
- A blob is kept only if it appears in 2 of 3 sub-apertures and does not sit on a predicted mirror image. Only measured walls may mark a blob as a mirror image; the code will not let a guessed wall remove a person candidate, so a wrong guess cannot hide a hostage this way (review item B8). Floor and posture come from height.
- Check by the lead: in our two-side run, the raw blob list held 1.28 extra detections per scan on the ground floor, and the existing 12 dB rule removes all of them. The one ghost left is the ground-floor person showing up in the first-floor image, which needs height to remove (results/people2/people2.json).

**Objects (D_objects).** Blobs from the CLEAN list and the image, with classes from size, strength, position in the room and the metal flag. Material classes: metal, masonry, wood or soft. A second band at 5 to 8 GHz sharpens legs and frames to about 4 cm cells and costs only 1 to 7 dB more two-way through hollow block (source: NIST); it is an add-on for later.

**Display.** An iPad app first built as a web page (three.js) fed by the simulator, then moved to RealityKit. The display shows:
- walls in solid colour if seen, dashed if inferred, with a tap to show the reason; areas the radar did not observe are greyed and marked "not observed" instead of being filled in;
- a plan-library match is shown only above a set score; below it the display says "no plan match";
- people as figures with their posture and an age stamp ("seen 3 s ago");
- objects as boxes with a class and a confidence;
- one guidance bar for the walker: pace, standoff, and the next stretch to re-walk.

## Positioning against the Xaver 1000

Every product found works from one spot held still (F_product). The Xaver 1000 (Camero, 2022, 16.5 kg) shows people in live 3D with posture out to 42 m in a 120 degree cone (vendor figures). No public source shows any product building a whole-house plan while walking, or labelling inferred walls. Clew would be a 2 to 3 kg chest panel that builds the floor-by-floor plan of the whole house with live people in it. Clew's claims stay open until tested side by side. Its price target is under $20,000; the Xaver 1000 price is not public, and 2012 prices for this class ran from $6,000 to $47,500 (NIJ survey).

Novelty: no single part is new. Posture is in the Xaver 1000, corner echoes are published (Lagunas, Amin and co-authors 2013 and 2014), and phone-tracked handheld radar imaging is published at millimetre waves. The system as a whole has no published equal: one walker, one side, 1.6 to 4.8 GHz, whole-house model, seen and inferred walls marked, live people inside. The cross-model reviewer step was not available.

## Law, export and spectrum

- **UAE use:** Constitution Article 36 makes the home inviolable except as the law provides. A home search needs a Public Prosecution warrant outside flagrante delicto (source, article numbers from secondary sources). No UAE law or ruling on through-wall radar was found.
- **Export:** on the plain US export list text, a 1 to 3 GHz imaging radar very likely falls under ECCN 6A008 (national-security controlled; a walking aperture counts as SAR mode). Exports from the UAE would need an EOCN permit.
- **Spectrum:** the TDRA V5 limits for wall-probing radar are unread; we need a written answer from TDRA.

## Goals

1. **Walls:** on 20 generated, furnished, held-out villas with edge diffraction on, one walking side. At least 80% of wall shown, measured plus labelled inference. Ghosts under 10%. Facing-wall error under 5 cm. Inferred walls right in at least 80% of cases.
2. **People:** a person present is found within 0.5 m in 95% of scans, moving or still. Human, animal or object called right in at least 90% of cases. False alarm in 5% of empty scans or fewer. Floor right in 95%.
3. **Objects:** objects 0.5 m or larger detected in 70% of cases. Metal flag right in 90%. Class right in 60%.
4. **Live:** the map updates within 2 s of each stretch on a laptop GPU.
5. **Walking:** all of the above with gait sway and phone-grade drift added.

## Non-goals

Objects smaller than about 20 cm (spoons, phones, toys, food). Anything behind metal. Identifying who a person is. Weapon detection. Millimetre-wave imaging through walls.

## Milestones (each logged in plan section 20, each with a pass or fail gate)

| Step | Work | Gate |
|---|---|---|
| M0 | Furnished UAE villa in Sionna: 300 mm outer walls with an equivalent hollow-block material tuned to NIST; 130 mm partitions; concrete columns, beams and slabs; low-e and clear windows; a 2.5 m boundary wall 2 m out; 12 to 15 furniture pieces; 2 to 3 people (one still, one moving); a cat; a pair of shoes. Truth file plus iso figure. A link-budget script for UAE power limits with two walls in the path (review item B10). | simulated one-way wall loss within 2 dB of NIST at 1, 2 and 3 GHz; scene runs one side |
| M1 | One-side walking baseline: path at 1.2 m/s, chest height, real frame spacing; position error models (white 2 to 20 mm, gait sway, ARKit drift); max_depth raised until corners appear (refractions use up depth in Sionna: each wall crossed costs 2, so depth 5 hides corners behind inner walls; the boundary wall and furniture add more) | baseline logged: walls found, ghosts, wall error, with and without the boundary wall |
| M2 | CLEAN point removal, corner imager, person-ghost cue | ghosts under 10% with edge diffraction on; walls at right angles found or implied in at least 50% of cases |
| M1b | Walking test: the front-wall phase ruler on simulated gait sway (5 to 10 cm), a window, a concrete column, and the boundary wall in front | Goal 5: image loss under 3 dB against a perfectly known path |
| M3 | Plan-library match, propose and check, villa generator, learned prior, three labels. The 20 test villas come from plans kept out of the library, the generator and the prior | Goal 1 on 20 held-out villas |
| M4 | People while walking and at braced stops: found, then classed as human, animal or object | Goal 2 |
| M5 | Objects and the metal flag | Goal 3 |
| M6 | Live web view of the model at iPad size, from the simulated stream | Goal 4, judged from screenshots at 1024 and 1366 px |
| M7 | Bench test: software radio (bladeRF 2.0 micro, $540, source) and Vivaldi antennas through one real block wall (costs money; ask first) | person found behind a real wall; wall-echo phase noise measured |

The first two steps (M0, M1) need no money and run on the lab desktop.

## Alternatives weighed

- **Two trucks on four sides** (the earlier design): best numbers so far (77 to 92% of wall found, simulated), but it needs vehicles on all sides. Set aside by the author for this product.
- **Drone circling the house:** sees every side; kept as a later add-on.
- **The villa's own Wi-Fi as a transmitter inside the house** (passive radar; UCL detected moving people through brick in 2012 and breathing in 2016): kept as a backup route for people. Router position and timing are unknown, and Wi-Fi bandwidth gives coarse range.
- **Millimetre waves:** fine detail but blocked by block walls (about 81 dB one way at 24 GHz for 20 cm concrete, modelled). Useful only through clear glass. Rejected for the main band.
- **Stepped-frequency software radio as the product:** about 8 frames per second, too slow for a walking aperture (modelled). Kept for the bench test only.

## Open decisions for the author

1. Whether the officer walks outside the boundary wall or inside the plot.
2. Whether 10 s braced stops are acceptable during the walk.
3. Money for the bench kit (M7).
4. Whether and when to write to TDRA about the V5 limits.
