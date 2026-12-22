# Levers for one-side Clew

Written 2026-12-11 with the levers engine. Status labels: source, modelled, measured, estimate, hypothesis.

## Frame

Job: a police entry team needs the layout, furniture and people inside a villa before going in, from one officer walking one outside side.

Cost now: one side finds 23% (ground) and 26% (first floor) of wall cubes (simulated, smooth walls). So about three quarters of the layout is missing.

Ideal result: the team gets the layout without the radar having to image every wall. The expensive step is imaging the walls the radar cannot see from one side. The ideal removes that step.

## Fingerprint (probes answered yes)

- **Same system asked many questions.** Many UAE villas share a small set of floor plans. Arabian Ranches 1 alone lists 70 plans across its phases, and Arabian Ranches 3 lists 41 ([fäm Properties AR1](https://famproperties.com/arabian-ranches-dubai/arabian-ranches-1-townhouses-villas/floorplans), [AR3](https://famproperties.com/wadi-al-safa-5-dubai/arabian-ranches-3-villas-townhouses/floorplans); search summary, checked 2026-12-11; broker sites, not Emaar documents). Levers 12, 22, 63.
- **Data produced by a model.** The echo comes from a physical model, and Sionna RT is differentiable. Levers 30, 94.
- **Runs differ only a little.** Each walking step adds a small new stretch; a furnished house differs from its empty plan by a few objects. Levers 4, 96.
- **Signal mostly zeros.** Walls are a few lines; people are a few points. Lever 20.
- **A cheap check can verify an answer.** A proposed floor plan can be checked by ray-tracing its echoes and comparing them with the measured echoes. Levers 70, 58.
- **Huge search space.** All possible layouts. Levers 18, 70, 73.
- **Result must be trusted.** Police will act on it. Lever 98: every wall carries its error and its source (measured or inferred).
- **A known limit blocks the way.** "One side cannot see perpendicular walls." It rests on four assumptions:
  1. the only transmitter is our own panel on the one side;
  2. only single-bounce echoes are used;
  3. the layout must be measured from scratch;
  4. walls are smooth mirrors.
  
  Each can be dropped. In-house transmitters (the villa's own Wi-Fi router and phones) light the house from inside. Two-bounce echoes carry hidden walls (RISE, CVPR 2026). Plan libraries give the layout before any scan. Real walls have door frames, sockets and wall ends that scatter in all directions.

## Six moves on the expensive step

| Move | Answer |
|---|---|
| Skip | Get the plan first: from developer plan libraries, or from the municipality's permit drawings through police channels. The radar then confirms the plan and finds changes. |
| Once | Ray-trace each library plan once and store its echo signature, so matching becomes a lookup. |
| Roughly, then check | A layout model proposes walls; the ray tracer checks them against the measured echoes. |
| Elsewhere | Light the house from inside with its own Wi-Fi, or from above with a small drone or a node placed on the roof. |
| Differently | Describe the house as a graph of rooms and doors (a plan grammar) instead of millions of voxels. Far fewer unknowns. |

## Lens rotation (four fields, two far)

- **Seismology (far).** Seismic surveys image the ground from the surface only, so steep faults return little reflected energy, which is our problem. They find faults from the diffractions at fault edges and image those separately ("diffraction imaging by focusing-defocusing", Khaidukov, Landa, Moser, Geophysics 2004; [paper](https://repository.geologyscience.ru/bitstream/handle/123456789/38786/Khai_04.pdf?sequence=1), search summary). Translation: our door-frame and wall-end "ghosts" carry the positions of wall ends and doorways. Separate them, image them as points, and join the points into walls with a plan grammar. Limit: seismic diffractions are imaged over kilometres with thousands of sensors; we have one walking panel.
- **Medical ultrasound (far).** Ultrasound also images from one side, and tissue boundaries parallel to the beam return weak echoes. Spatial compounding fixes part of this by steering the beam at several angles and adding the images. Translation: the walking path gives look angles; steer the panel's beams at wide angles. Limit: transmission through the outer wall falls at wide angles, and a wall exactly side-on still returns nothing. Lead to verify: a primary source for ultrasound spatial compounding gains.
- **Robotics mapping.** The Manhattan-world assumption (Coughlan and Yuille 1999) says indoor walls mostly run along two perpendicular directions. We already use it. Floor-plan reconstruction from lidar uses corner and edge graphs (Floor-SP, HEAT).
- **Passive radar (near).** The UCL group detected moving people through a brick wall using the building's own Wi-Fi as the transmitter (Chetty, Smith, Woodbridge, IEEE TGRS 2012), and later detected breathing (Chen, Chetty, Woodbridge, Tan, IEEE Radar Conference 2016) ([UCL paper](https://discovery-pp.ucl.ac.uk/id/eprint/1492847/1/ChenQ_IEEE%20Radar%20Conference%202016.pdf), search summary, checked 2026-12-11). Translation: a receiver on the panel listens to the villa's router; the router lights every room from inside. Limit: router position and timing are unknown, and Wi-Fi bandwidth (20 to 160 MHz) gives coarse range (about 1 to 7.5 m, modelled as c/2B).

## Combination and random draw

- **Plan library plus propose-and-check (63 + 70 + 30).** Shortlist library plans that fit the measured outer size and the facing walls, ray-trace each, score each against the echoes, then move walls by gradient steps through the differentiable ray tracer.
- **Random draw 48 (let it crash).** Treat each 2 to 3 m walked stretch as its own unit. If a stretch fails its sharpness check because the tracker slipped, drop it and ask the walker to repeat it, instead of trying to correct it.
- **Random draw 88 (property-based testing).** Generate thousands of random villas from a plan grammar and test the pipeline on all of them, instead of on two hand-built houses.

## Scoring

| # | Candidate | Generator | Levers | Work removed | Test hours | Cheap check |
|---|---|---|---|---|---|---|
| 1 | Match to a plan library, radar confirms and finds changes | fingerprint | 12, 22, 63 | most hidden walls in community villas (estimate; fails on renovated or custom villas) | 4 | yes: pick the right plan among 10 simulated variants |
| 2 | Propose layouts, check by ray tracing, refine by gradient | combo | 70, 30, 94 | hidden walls in any villa where the visible parts constrain them (hypothesis) | 12 | yes: wall error on held-out houses |
| 3 | Image door frames and wall ends as points, join them with a plan grammar | lens:seismology | new: diffraction-point imaging | turns the 23 to 51% ghost problem into wall-end data (hypothesis) | 4 | yes: wall-end recall in simulation |
| 4 | Listen to the villa's own Wi-Fi | lens:passive radar | new: in-house illuminator | moving people seen from inside light; walls unclear (hypothesis) | 6 | yes: add a router inside the simulated house |
| 5 | Two-bounce echoes for hidden walls | move:differently | 18 | part of the hidden walls (RISE: 16 cm mean wall error, inside the room, mmWave) | 12 | yes |
| 6 | Wide-angle beam steering while walking | lens:ultrasound | 13 | some oblique walls (hypothesis) | 2 | yes |
| 7 | Random villa generator for testing and training | random | 88, 1 | removes the two-house overfitting risk | 6 | yes |
| 8 | Drop failed stretches and re-walk them | random | 48 | removes motion-correction work for bad stretches | 1 | yes |

Strongest candidate from a family other than my first idea (plan matching): candidate 3, diffraction-point imaging, because it uses the ghosts we already measure.

## Pick

Candidates 1 and 2 together, because they remove the largest gap (about three quarters of the walls missing) per test hour and both have a cheap simulation check. Backups: candidate 3, then candidate 4. Candidate 7 is required anyway for honest testing.

Test: not yet run. First test: build 10 plan variants of one villa type in Sionna, simulate one-side walking scans of each, and measure how often the right plan scores highest. Pass: right plan first in 9 of 10 or more.

Limit: plan matching fails on custom-built or renovated villas, and the national housing programmes describe "diverse designs" for citizens ([Dubai Media Office, 2023](https://mediaoffice.ae/en/news/2023/september/24-09/mbr-housing-establishment-announces-compeltion-of-136-villas), search summary). Next lever there: candidate 2 alone, which needs no library.
