# Realism master list: what makes a real UAE villa harder than our simulator

Made 2026-12-16 from sim/villa_hard.py, hard20_2026-12-16.md, docs/research/audit/*.md, engineering-idea-bank.md and realism-register.md. Finding ids are file number plus finding number, for example 02-B005 is finding B005 in 02_real-uae-villa.md. "hard20" is the hard20 note. "realism-register R7" is an older-project row. I read each finding's first sentence, not every evidence paragraph, so sizes are only those that sentence or the code gave; the rest say unknown. "Yes" means I saw it in sim/villa_hard.py or sim/walk.py.

## Top 25 by damage (rows marked no or partly that could change antenna, radio, pole height or processing)

Order is my judgement from the sizes in the table. Sizes with a unit are in the rows.

1. R072: no receiver dynamic range in the sim, while the facade echo is 60 to 80 dB above interior walls (simulated), so the ADC and IF gate choice is untested.
2. R070 and R071: the sim noise floor is 53 dB below the LibreVNA floor and assumes 16 receivers at once, so the radio plan may not reach the simulated SNR.
3. R096: the bench radio is 36 dB over the UAE peak limit and the lawful power is unproven, so every SNR claim depends on an unsettled power budget.
4. R001 and R003: concrete beams and slabs cost 18 to 52.8 dB one way (source), which sets pole height and whether first-floor rows work.
5. R020: coated glass 20 to 50 dB (source) decides how much of the facade lets signal in, and the older villas still use clear glass.
6. R066: the real Vivaldi is 180 mm wide so 16 receivers cannot sit at the 5 cm pitch the sim uses, which changes the array and the aliasing limit.
7. R060 and R061: the sim default is isotropic and a 30 dB front-to-back; the real element beam costs 9 to 20 dB two way at corner angles, so the antenna buy depends on it.
8. R064: cross-polar leakage and H/V imbalance are missing, yet the side-wall corner method needs balance under 1 degree.
9. R080: the panel moves during a sweep that takes 5.1 s on a LibreVNA while it walks 6.2 m, so the sweep must be faster or the sim wrong.
10. R069: the sim is stepped tones with 739 us dwell, the hardware is a ramp that cannot cover 1.6 to 4.8 GHz in one sweep.
11. R073: leakage is a fixed -40 dB assumed; the switch isolation is 50 to 60 dB at best above 2.94 GHz (source), so the switch part matters.
12. R074 and R075: phase noise and channel errors are missing and limit dynamic range next to the facade echo.
13. R082 and R081: pole sway and tilt are missing, so a 3 to 5 m pole may blur the high rows; the sway model is one sine on one axis.
14. R083: no position sensor is chosen, and the imager needs mm-level position.
15. R011 and R002: foil insulation, render and rebar are missing, so wall loss can be higher than any value in the sim.
16. R017: diffuse scattering is off in the traced data, so the ghost level is not known.
17. R097: the lowest tones lie inside the RNSS band, which sets the lower band edge.
18. R088: single-bounce imager and no multipath removal, so ghost share (predicted above 0.20) may rule out some mounts.
19. R049: neighbour wall and house behind the walker, so back-lobe level sets the antenna backing.
20. R056: 50 C heat has no model, so cables, synthesiser and enclosure choice is untested.
21. R077: other radios in 1.6 to 4.8 GHz are not simulated, which may call for filters.
22. R054: the 8 MHz step wraps echoes beyond 37.47 m (computed), which sets tone spacing or the ramp design.
23. R034 and R035: false ceiling and metal ducts are in the hard villas, but only as boxes, so their size on pole rows is an estimate.
24. R013: block loss rises about 3.7 dB across the band per 200 mm (source: NIST fit) and the sim uses one frequency, so the band top may be wrong.
25. R078: battery, power and mass of a carried unit are not planned, so pole and panel mass are open.

## Dots that connect

1. R001 + R034: beams plus a gypsum ceiling with metal ducts both block the high rows; trace a villa with HARD_OFF=beam only, then HARD_OFF=ceiling,duct only, and compare inner wall share for 3.0 and 3.4 m rows.
2. R001 + R003: the same concrete number is used for a wall beam and a slab; set slab loss to 18, 35 and 52.8 dB one way and watch the first-floor rows.
3. R003 + R045: slab loss hits the upstairs person twice (down and up); trace P4 with slab 16.5 and 35 dB and read the echo drop (should be twice the one-way change).
4. R002 + R001: rebar sits inside the same concrete; add a wire grid to the beam and see if loss goes above 52.8 dB one way.
5. R011 + R012: foil insulation plus damp block add loss; add a metal sheet layer to a damp block villa and measure wall loss.
6. R012 + R055: damp walls and wet ground both come from irrigation; sweep wall damp and ground eps together and see which changes the facade echo more.
7. R013 + R060: loss rises with frequency and the element beam narrows with frequency; trace at 1.6, 3.2, 4.8 GHz with a real pattern and see which end reaches the inner wall.
8. R013 + R097: low frequency gets through the block better, but the lowest tones lie in the RNSS band; move the first tone above 1610 MHz and see how much SNR is lost.
9. R017 + R088: rough walls scatter and the imager has only single bounce; turn on diffuse reflection and measure ghost share.
10. R017 + R072: diffuse scatter fills the range profile while the facade saturates the receiver; add clipping and diffuse together and see what is left of the weak echoes.
11. R020 + R072: coated glass makes a window 20 to 50 dB (source) weaker than clear glass but a window with metal frame can still give a strong specular return; compare facade echo level with and without a frame.
12. R020 + R021: a window with a metal frame is a corner reflector; add a frame box and see the extra echo at the window edge.
13. R021 + R062: frame edges are point scatterers and the phase centre moves with frequency; image a frame with a real Vivaldi phase centre drift.
14. R027 + R033: closed doors hide inner gaps and the detector cannot separate door and wall; run plan search with all doors closed.
15. R028 + R031: a metal front door and a metal gate are strong echoes at the same range; trace both and check whether the ruler locks onto the wrong one.
16. R031 + R084: the gate echo can capture the boundary wall ruler; run the ruler across a gate section.
17. R019 + R082: the garden wall top is 1.8 to 3.0 m and a pole sways above it; measure edge diffraction from the wall top at the pole row.
18. R019 + R084: wall height changes where the ruler echo sits relative to the pole row; run ruler with wall 1.8 and 3.0 m.
19. R034 + R037: a ceiling plenum plus a floor slab both give bounce copies; image with both and count ghost dots above the ceiling.
20. R035 + R066: metal ducts running along the house reflect back to a wide array with grating lobes; image with real pitch and see duct ghosts.
21. R041 + R025: a flat-faced person box mirrors and gives echoes too strong; replace with a curved body and see how P2 and P4 detection moves.
22. R041 + R072: a strong person echo and a saturating receiver clip each other; lower the ADC range and see if a person near a wall is lost.
23. R042 + R080: breathing is 5 mm and the panel moves during a sweep; add 1 cm panel jitter and see if breathing is still found.
24. R042 + R081: gait sway is 5 cm peak to peak, ten times a breath; run differencing with sway and without the ruler fix.
25. R043 + R018: a person lying in bed behind a mattress (54 to 61 dB one way, simulated) is hidden twice; trace a person on a bed behind a partition.
26. R044 + R043: pets look like crawling people under a height rule; place a dog and a crawling person and run the class rule.
27. R046 + R100: officers behind the walker create false movers; add two moving boxes behind the walker and count false alarms.
28. R047 + R061: the officer's body behind the panel changes the back lobe; put a body slab behind the panel and compare ghost share for 20 and 30 dB front-to-back.
29. R049 + R061: a neighbour wall behind the walker is lit by the back lobe; sweep front-to-back 10 to 30 dB and see ghost share.
30. R049 + R054: the neighbour house is 11 to 19 m behind and wraps by 37.47 m path limit; add a wall at 18 m and look at where its copy lands.
31. R050 + R068: outdoor AC units and gates give edge returns near the panel; add edge diffraction at unit corners.
32. R053 + R016: standoff changes the angle seen on walls (up to 70 degrees); sweep standoff 1 to 4 m and score side walls.
33. R054 + R069: the 8 MHz step sets 37.47 m path wrap, a ramp sets another; compute the wrap for the real ramp rate and check the far wall.
34. R060 + R066: a wide Vivaldi forces a coarse pitch and grating lobes; run the imager at 18 cm pitch and count ghosts.
35. R060 + R089: the element beam costs 9 to 20 dB two way at the angles where corners are seen; run the corner method with the real pattern.
36. R064 + R089: the corner method needs clean H and V; add 1 degree and 3 degree imbalance and see if the corner survives.
37. R064 + R062: cross-polar leakage and phase-centre drift both move the corner peak; add both.
38. R069 + R071: a ramp and one ADC per 2 channels set how many pairs per second; recompute pair time with 8 ADC devices.
39. R070 + R073: real floor is 53 dB higher and leakage is -40 dB assumed; set both from the bench and rerun the facade-to-wall dynamic range.
40. R072 + R073: leakage adds to the facade echo at the receiver; sum both at the LNA input and check against ADC range.
41. R074 + R072: phase noise spreads the strong facade echo over range cells; add multiplicative noise and see which weak walls vanish.
42. R075 + R064: switch path errors are the same for all 16 pairs of one Tx, and the Pauli method needs matched H/V; add a per-Tx error and measure corner score.
43. R056 + R075: heat shifts cable phase; run a bench warm up and read channel drift.
44. R056 + R074: heat shifts the synthesiser; warm the radio and log phase noise.
45. R077 + R097: other radios and the RNSS notch both reduce usable tones; mask the cellular and Wi-Fi bands and the RNSS band and see the resolution left.
46. R078 + R082: a heavy panel on a long pole sways more; put a mass on a 3.4 m pole and measure tilt.
47. R080 + R081: sweep time and gait sway add; compute the panel shift during one cycle (6.2 m in 5.1 s) plus sway.
48. R081 + R083: sway needs a position sensor; compare sine sway to measured IMU data to pick a sensor.
49. R083 + R084: with no position sensor the ruler is the only pose source; run the ruler where the wall echo is missing.
50. R085 + R086: monopod stops need time and time on target is longer than the walk; time a full 6-stop run.
51. R087 + R015: the imager is told design eps but the wall differs by 0.85 to 1.15; hide the design values and see wall position error (can be used to estimate eps).
52. R090 + R009: a grammar built on our own plans may not match real plans; test on three real plans.
53. R088 + R089: ghosts and side-wall walls interact; ghosts may look like corners; score both together.
54. R096 + R072: legal power limits sets the SNR, SNR sets how much dynamic range is useful; compute SNR at 1 uW EIRP vs ramp limit.
55. R098 + R096: a transmit gate and a proximity sensor are part of the rule and add hardware; list them in the BOM.
56. R055 + R007: wet ground and floor tile change the floor bounce seen by the knee row; sweep both.
57. R007 + R001: the floor-wall corner is a strong return and a column corner adds one more; trace the facade corner.
58. R052 + R049: parked cars and walls behind the walker; add a second car at 3 m behind and see ghosts.

## Counts

(made with a script over the files)

| File | Findings read |
|---|---|
| 01_sionna-fidelity.md | 36 |
| 02_real-uae-villa.md | 45 |
| 03_materials-em.md | 45 |
| 04_link-budget-regulation.md | 35 |
| 05_hardware-architecture.md | 50 |
| 06_antenna-array.md | 36 |
| 07_motion-positioning.md | 43 |
| 08_imaging-algorithms.md | 34 |
| 09_layout-inference.md | 40 |
| 10_side-walls-corners.md | 50 |
| 11_people.md | 60 |
| 12_ghosts-multipath.md | 52 |
| 13_calibration.md | 49 |
| 14_validation-statistics.md | 68 |
| 15_realtime-compute.md | 38 |
| 16_prior-art-niche.md | 44 |
| 17_code-audit.md | 70 |
| 18_physics-assumptions.md | 40 |
| 19_field-ops.md | 45 |
| 20_end-to-end.md | 52 |
| total | 932 |

Rows: 104. In simulator: yes 12, partly 36, no 56. Finding ids placed in rows: 478. Finding ids left out: 454. Dots: 58.

Not read as findings: GOALS.md, HARDWARE_SPEC.md, MISTAKES.md, NIGHT_2026-12-14.md, PIPELINE.md in the audit folder (no finding ids). docs/engineering-idea-bank.md is about a camera and fixed-station plan and adds no row for a one-sided walk. docs/realism-register.md rows R7 to R13 and R16 are cited in the wall-delay row; the rest is about the drone and path planner.

## Rows by group

### Building frame

| ID | What is real | Size of the effect (unit, status) | In our simulator now? | How to add or test it in one line | What it changes in the hardware we buy | From |
|---|---|---|---|---|---|---|
| R001 | Concrete columns and edge beam under each slab, flush in outer walls | beam 0.30 to 0.60 m deep (estimate); 200 mm concrete 18 to 52.8 dB one way, likely 35 (source: ITU low, NIST IR 6055 high) | yes (villa_hard.py: rc_s, rc_z, concrete_200mm) | HARD_OFF=beam,column ablation; get a real drawing | Pole height and row choice: beam blocks high rows | 02-B013 02-B040 hard20 |
| R002 | Rebar mesh in slabs, columns, walls, plaster mesh | pitch unknown (hard_numbers.json has rebar_pitch_m, not used by the code); loss unknown | no | Add a wire grid to one slab and trace; or measure a block wall | Lower band edge, more dynamic range | 01-B014 02-B014 03-B005 18-B007 19-B031 |
| R003 | Slab (floor) loss to upstairs | 16.5 dB one way in sim, about 3 times lower than NIST for plain concrete (source: NIST); person upstairs loses an extra 33 dB two way (simulated) | partly (slab is there, loss too low; hard villas use 18 to 52.8 dB walls only) | Use concrete_200mm range for slabs and rerun P4 | Needs a pole and more power to see first floor | 03-B001 11-B030 16-B006 18-B034 20-B042 |
| R004 | Floor-to-floor height 3.5 m | no source | partly (3.5 m fixed, F1=3.5 in villa_hard.py) | Draw from 3.0 to 4.0 m | Pole height | 02-B015 |
| R005 | Stairs, double-height hall, atrium void | stair plate 0.05 m concrete in sim; real stairs unknown | partly | Add a void to one villa | Row height | 02-B010 02-B036 02-B041 03-B027 08-B015 |
| R006 | Roof parapet, roof tanks, rooftop AC, rooftop majlis | unknown | no | Add boxes on the roof and score ghosts | Upper-row ghosts, pole height | 02-B016 02-B017 |
| R007 | Floor tile, screed, plinth, ground slab | unknown | no | Add a 0.1 m slab with tile eps | Floor echo seen by knee row | 01-B020 02-B029 06-B029 18-B033 20-B011 |
| R008 | Villa size, layout style and count of rooms | sim 15 x 12 m, 2 beds upstairs; real villas larger with four bedrooms upstairs (source: Gulf Today summary) | partly (20 generated layouts G1 to G20) | Generate bigger footprints | Range and unambiguous distance | 02-B020 02-B021 02-B022 02-B023 02-B035 02-B045 09-B013 19-B007 |
| R009 | No real villa plan used | unknown | no | Obtain 3 real plans | All buy decisions | 02-B001 02-B034 |
| R010 | Villa codes differ by emirate (Abu Dhabi, Dubai, Sharjah) | unknown | no | Draw wall build-up per emirate | Which wall loss to design for | 02-B031 02-B045 |

### Walls and materials

| ID | What is real | Size of the effect (unit, status) | In our simulator now? | How to add or test it in one line | What it changes in the hardware we buy | From |
|---|---|---|---|---|---|---|
| R011 | Wall build-up: insulated thermal block, render, foil-backed insulation, cavity wall | at least three build-ups; 200 mm block loss 11 to 19 dB one way at 3.2 GHz (source: NIST fit) | partly (block_200mm range, no foil or render layers) | Add a foil layer (metal sheet) to one wall and trace | Lower band edge, more power | 02-B003 02-B004 02-B028 03-B013 03-B033 16-B042 20-B011 |
| R012 | Damp or new concrete and block, salt | 2 to 10 dB extra one way for damp block (estimate) | yes (block_damp_extra_loss_db, half the villas) | Sweep damp 0 to 10 dB | More power or lower frequency | 03-B014 03-B024 03-B041 04-B026 18-B024 19-B016 |
| R013 | Block loss rises with frequency | about 3.7 dB from 1.6 to 4.8 GHz per 200 mm (source: NIST fit) | partly (hard villa uses 3.2 GHz value; walk.py amplitudes at one frequency) | Trace at three frequencies | Chooses the top of the band | 03-B003 03-B020 03-B044 18-B016 |
| R014 | Hollow cores act as resonators, not a solid slab | unknown | no | Trace a modelled cored block | Band edges and wall echo level | 03-B017 03-B006 10-B029 18-B027 |
| R015 | Wall delay and eps differ from design, per wall group | eps factor 0.85 to 1.15 (estimate) | yes (EPSF in villa_hard.py) | HARD_OFF=block | Imager must estimate eps, no hardware change | 01-B007 08-B016 11-B018 16-B014 20-B014 realism-register R7 |
| R016 | Reflection from a thick wall at oblique angles, not only normal incidence | loss measured one way at normal incidence only; walker sees walls up to 70 degrees (source: 03-B009) | partly | Compare slab model against a closed form | Array aperture | 01-B025 03-B009 03-B031 03-B037 20-B012 |
| R017 | Walls are rough (plaster, tiles, bathroom walls) and scatter | unknown (hard_numbers.json lists a scattering coefficient, code sets diffuse_reflection=False) | no | Switch diffuse on for one villa | Ghost level, dynamic range | 01-B002 03-B016 10-B022 12-B005 18-B003 18-B006 |
| R018 | Partition wall thickness 0.10 m bare block vs real plastered | unknown | partly | Use 0.15 m plastered | Inner wall loss, power | 01-B016 02-B027 03-B008 03-B040 |
| R019 | Boundary (garden) wall: height, material, thickness | height 1.8 to 3.0 m (estimate); no source for 2.5 m | yes (height drawn; hollow block 0.20 m) | Measure walls in the street | Pole height: wall top blocks low rows | 02-B007 02-B030 03-B033 19-B021 |
| R020 | Glass: coated, low-E, double glazed | coated glass 20 to 50 dB (source); sim comment says 30 dB but film gives 13.6 dB (03-B002) | yes (coat material) in hard villas; older villas partly | Check coat film model gives the stated dB | Frequency choice, how much of the facade is seen | 02-B011 03-B015 03-B002 03-B030 03-B035 01-B035 18-B013 18-B035 19-B023 16-B042 |
| R021 | Metal window frames, mullions, door frames, sills | unknown | no | Add thin metal boxes to window edges | Corner and edge ghosts | 01-B013 02-B012 18-B032 10-B038 |
| R022 | Metal foil on wall boards and mirrors; marble and mirrors in interiors | unknown | no | Add a mirror panel and marble floor | Ghost rate | 16-B043 16-B042 |
| R023 | Material values for furniture, people, mattress are assumed | mattress 54 to 61 dB one way for 0.20 m (simulated, assumed); human eps 50 sigma 1.5 (assumed) | partly | Measure one of each | Detection threshold for people | 01-B023 02-B042 02-B043 03-B004 03-B012 03-B021 03-B028 03-B029 03-B043 |
| R024 | Metal appliances modelled as perfect 2 mm conductors | unknown | partly | Use measured fridge or TV echo | Dynamic range | 03-B022 03-B032 18-B019 |
| R025 | Reflection from flat facets returns like a mirror | mesh bodies 20 to 50 dB too strong (memory: sionna-facet-mirror, estimate) | no (sim uses flat facets) | Replace by curved bodies and recheck | Detection threshold | 01-B015 01-B005 11-B007 18-B002 |
| R026 | Eps band limits: NIST has no data 2 to 3 GHz | unknown | partly | Bench-measure a block at 2.5 GHz | Band choice | 03-B020 03-B034 03-B045 |

### Openings

| ID | What is real | Size of the effect (unit, status) | In our simulator now? | How to add or test it in one line | What it changes in the hardware we buy | From |
|---|---|---|---|---|---|---|
| R027 | Interior doors closed, wooden leaves | wood door loss at 3 GHz in hard_numbers.json (low, likely, high); 70% of inner doors shut (estimate) | yes (door_wood boxes in villa_hard.py) | HARD_OFF=doors | Inner wall detection from one side | 01-B004 02-B002 03-B007 18-B005 |
| R028 | Front door metal | 40% of front doors metal (estimate) | yes (itu_metal) | HARD_OFF=doors | Entry echo | 02-B037 hard20 |
| R029 | Door and window sizes vary; sill and head heights vary | sim fixed 2.1 m height, sill 1.0 m | no | Draw sizes per villa | Row height | 02-B037 02-B038 02-B039 |
| R030 | Side and back walls have windows and doors | sim has none | no | Add openings to side walls | Side wall detection | 02-B025 02-B026 |
| R031 | Vehicle gate and walk gate in the boundary wall, metal | gate width from hard_numbers.json (value unknown here) | yes | HARD_OFF=gates | Strong echo near the walker | 02-B006 19-B003 |
| R032 | Separate majlis entrance | unknown | no | Add a street door | Map shape | 02-B025 |
| R033 | Door gaps in side walls not detected | unknown | no | Add door detector test | Side wall method | 10-B032 |

### Ceiling and services

| ID | What is real | Size of the effect (unit, status) | In our simulator now? | How to add or test it in one line | What it changes in the hardware we buy | From |
|---|---|---|---|---|---|---|
| R034 | False ceiling, plenum 0.3 to 0.5 m (estimate) | ceiling at 2.6 to 3.2 m in 80% of floors (estimate) | yes (ceilings in villa_hard.py) | HARD_OFF=ceiling | Pole-row echoes blocked or reflected | 02-B005 hard20 |
| R035 | Metal air ducts and cable trays in the plenum | duct width and height in hard_numbers.json | yes (duct_main, duct_branch) | HARD_OFF=duct | Ghosts for pole rows | 02-B005 hard20 |
| R036 | Water pipes, plumbing, wet areas, bathrooms, tile | unknown | no | Add metal pipe lines and tiled walls to a bathroom | Ghosts near corners | 02-B009 hard20 |
| R037 | Floor slab overhead makes ceiling-bounce copies | unknown | partly | Imager test with floor bounce | Row height | 12-B006 12-B007 12-B043 |

### Furniture and clutter

| ID | What is real | Size of the effect (unit, status) | In our simulator now? | How to add or test it in one line | What it changes in the hardware we buy | From |
|---|---|---|---|---|---|---|
| R038 | Furniture is boxes, no soft furnishings, few items | unknown | partly | Add curtains, sofa, rugs | Clutter ghosts | 01-B015 02-B024 hard20 |
| R039 | Curtains and blinds | unknown | no | Add a cloth layer in front of glass | Glass loss | 01-B013 hard20 |
| R040 | Furniture heights wrong in spray | unknown | partly | Compare spray height against truth | Row spacing | 18-B020 06-B011 |

### People and pets

| ID | What is real | Size of the effect (unit, status) | In our simulator now? | How to add or test it in one line | What it changes in the hardware we buy | From |
|---|---|---|---|---|---|---|
| R041 | Person is a curved, lossy body, not a flat box | flat slab 0.25 m (simulated, assumed); returns 5 times narrower beam than real (01-B005) | partly (box) | Replace with ellipsoid | Detection range | 01-B005 01-B017 11-B007 11-B040 16-B011 18-B002 18-B031 |
| R042 | Breathing and walking motion | breathing is 5 cm or 5 mm box shift, one frame lag 5 s (simulated) | partly | Use real chest motion at 0.25 Hz | Frame time, coherence | 01-B022 01-B030 11-B008 11-B009 11-B010 11-B025 11-B044 18-B011 16-B020 |
| R043 | Lying, sitting, crawling person called animal by height rule | rule uses height under 1 m | partly | Test a person in bed | Classifier | 19-B014 19-B018 11-B049 16-B028 |
| R044 | Cats and dogs | cat 0.45 x 0.15 x 0.25 m box moved 3 cm | partly | Add a dog | False human alarm | 11-B041 19-B015 11-B004 |
| R045 | Person upstairs | slab loss 16.5 dB each way plus (simulated) | partly | Row at 4.6 to 5.0 m | Pole height | 11-B030 19-B019 18-B039 |
| R046 | Body in motion changes the frame difference, others standing nearby | unknown | no | Add moving officers behind the walker | False movers | 19-B013 11-B027 16-B012 16-B039 16-B041 |
| R047 | Operator body and hands change antenna coupling and loss | unknown | no | Place a body model behind the panel | Antenna backside | 01-B017 04-B035 06-B008 13-B028 |
| R048 | Clothing (thobe, abaya) changes body echo | unknown | no | Measure one | Detection threshold | 03-B043 |

### Street side and neighbours

| ID | What is real | Size of the effect (unit, status) | In our simulator now? | How to add or test it in one line | What it changes in the hardware we buy | From |
|---|---|---|---|---|---|---|
| R049 | Neighbouring walls, houses, cars behind the walker | neighbour wall and house 11 to 19 m behind; parked car (estimate) | yes (BEHIND in villa_hard.py) | HARD_OFF=behind | Back lobe, front-to-back ratio | 02-B008 03-B033 20-B035 hard20 |
| R050 | Outdoor AC units, metal fences, gates, roller shutters | two units (estimate) | yes (units) partly (fences, shutters no) | HARD_OFF=units | Near-field clutter | 19-B003 02-B018 hard20 |
| R051 | Trees, hedges, pool, garden | unknown | no | Add a tree trunk and a hedge to one villa | Ghosts and loss | 02-B019 hard20 |
| R052 | Car porch, street furniture, other cars | unknown | partly (one car) | Add a second car | Ghosts | 02-B018 |
| R053 | Walker only 1 m from the wall in the sim; real road edge differs | unknown | partly | Sweep 1 to 4 m | Range and near-field | 02-B032 19-B039 19-B027 |
| R054 | Far clutter wraps into the image because of 8 MHz step | 37.47 m path unambiguous (computed from step) | partly | Place a far wall at 40 m | Tone spacing / FMCW | 04-B025 05-B026 12-B015 20-B035 11-B057 16-B022 08-B032 19-B007 |

### Weather and ground

| ID | What is real | Size of the effect (unit, status) | In our simulator now? | How to add or test it in one line | What it changes in the hardware we buy | From |
|---|---|---|---|---|---|---|
| R055 | Ground is dry soil 1 m thick; real paving, grass, wet soil | unknown | partly | Sweep ground eps | Floor echo | 01-B020 02-B029 03-B026 12-B033 18-B022 |
| R056 | Heat 50 C affects electronics, cables, antennas | unknown (stated field heat 50 C) | no | Warm-bench the radio | Which radio parts, enclosure | 13-B020 13-B021 19-B008 05-B045 |
| R057 | Dust, sun, rain, salt air | unknown | no | Enclosure test | Connectors, pole, antenna cover | 19-B030 05-B048 |
| R058 | Sun-heated walls raise noise temperature | unknown (sim uses 290 K) | no | Compute noise from wall temperature | Noise floor | 04-B020 04-B021 |
| R059 | Rain, trees in wind | unknown | no | Not tested | Pole sway | hard20 |

### Antenna

| ID | What is real | Size of the effect (unit, status) | In our simulator now? | How to add or test it in one line | What it changes in the hardware we buy | From |
|---|---|---|---|---|---|---|
| R060 | Antenna pattern: wideband Vivaldi or log-periodic vs isotropic or 3GPP patch | sim default is isotropic (ELEMENT=iso in walk.py); element beam costs 9 to 20 dB two way at corner angles (simulated) | partly | ELEMENT env var set a pattern; compare | Antenna choice | 01-B018 06-B004 06-B034 10-B010 18-B018 20-B039 06-B016 06-B018 12-B031 |
| R061 | Front-to-back ratio and back lobe | sim 30 dB; hard test uses 20 dB (estimate for a cheap wideband antenna) | partly | Sweep 10 to 30 dB | Antenna choice, backing | 03-B036 hard20 12-B031 |
| R062 | Phase centre moves with frequency | unknown | no | Move phase centre with frequency in imager | Antenna type (Vivaldi vs log-periodic) | 05-B025 06-B006 06-B023 13-B012 |
| R063 | Antenna gain flat 6 dBi tx and rx across 3:1 band | unknown | no | Apply gain vs frequency | Gain, power | 04-B015 05-B024 |
| R064 | Polarisation: only one co-polar channel; cross-polar leakage and H/V imbalance | unknown; Pauli method needs balance well under 1 degree (13-B004) | no | Run POL=VH with cross-pol leakage | Dual-pol antenna and calibration | 01-B021 06-B014 06-B015 10-B005 10-B023 12-B032 13-B004 13-B044 05-B039 05-B047 20-B048 03-B035 |
| R065 | Mutual coupling between 24 elements | unknown | no | Add coupling matrix | Spacing, shielding | 06-B009 13-B025 |
| R066 | Element pitch and layout: 16 Rx do not fit at sim pitch (Vivaldi 180 mm wide) | sim Rx pitch 5 cm; Vivaldi 180 mm (source: 05-B005) | no | Run sim at real pitch | Array size, element count, grating lobes | 05-B005 06-B001 06-B002 06-B003 06-B019 06-B020 06-B024 06-B025 12-B017 13-B047 11-B047 01-B019 20-B018 05-B037 |
| R067 | Panel flex, element position error, panel yaw | unknown | no | Add position noise to elements | Mount stiffness | 06-B021 06-B031 13-B026 |
| R068 | Edge diffraction at panel and body edge | unknown | no | Add panel as a solid | Edge ghosts | 06-B030 01-B012 |

### Radio electronics

| ID | What is real | Size of the effect (unit, status) | In our simulator now? | How to add or test it in one line | What it changes in the hardware we buy | From |
|---|---|---|---|---|---|---|
| R069 | Stepped tones vs FMCW ramp, dwell time | sim dwell 739 us; real a few us (source: 04-B010); ramp cannot do 1.6 to 4.8 GHz in one ramp (05-B004) | no | Rewrite sim as FMCW | Radio parts | 04-B007 04-B010 05-B004 05-B016 16-B023 20-B002 12-B016 20-B003 |
| R070 | Receive floor: LibreVNA floor 53 dB above sim floor at same dwell (simulated vs bench) | 53 dB (05-B001) | no | Bench-measure noise floor | Radio choice | 05-B001 04-B033 05-B042 05-B046 |
| R071 | One receive port, 16 channels in sim | 5.1 s per 8x16x401 cycle on LibreVNA while panel walks 6.2 m (computed) | no | Time-share model in sim | Number of ADCs, receiver count (ADC3660 dual channel; 8 devices for 16 Rx) | 04-B009 05-B002 05-B003 05-B010 05-B014 05-B015 05-B022 05-B023 05-B027 13-B014 13-B048 20-B001 11-B023 07-B002 07-B035 |
| R072 | Receiver compresses on the strong facade echo; no dynamic range or ADC limit | facade 23 to 70 dB above corners (10-B005) and 60 to 80 dB above interior walls (12-B051) (simulated) | no | Add a clip and an ADC bit depth | ADC bits, IF gate, LNA | 04-B012 05-B012 08-B020 11-B032 13-B034 16-B002 20-B022 05-B008 05-B040 13-B017 16-B024 12-B051 |
| R073 | Tx to Rx leakage and switch isolation | sim -40 dB residual (assumed); LibreVNA above 2.94 GHz 50 dB min, 60 dB typ isolation (source: data sheet 05-B019) | partly (-40 dB fixed) | Sweep -30 to -60 dB | Switch part, isolation | 01-B027 03-B036 04-B013 05-B013 05-B019 05-B020 06-B032 13-B009 13-B024 16-B003 04-B017 |
| R074 | Phase noise, LO drift, clock jitter | unknown | no | Add multiplicative noise | Synthesiser and clock | 04-B014 05-B017 13-B041 05-B043 13-B002 13-B003 |
| R075 | Per-channel gain, phase and delay errors; cable phase vs temperature and flexure | unknown | no | Add random channel errors | Cables and calibration load | 13-B002 13-B003 13-B005 05-B034 13-B021 05-B035 13-B013 |
| R076 | Calibration procedure while walking; no reference path | unknown | no | Add a calibration loop | Add a coupler or reference loop | 05-B021 13-B007 13-B030 13-B018 13-B019 13-B033 13-B036 13-B038 05-B049 |
| R077 | Other radio users: cellular, Wi-Fi, other radars; interference | unknown | no | Add band noise from a measured scan | Filters, band choice | 04-B022 18-B037 20-B023 19-B042 |
| R078 | Power, battery, mass of a carried system | unknown | no | Weigh and budget it | Battery, pole mass | 05-B033 19-B011 19-B036 |
| R079 | Hann window cost and sidelobes | 1.76 dB noise bandwidth, 6 dB peak (04-B031) | partly | Compare windows | Processing | 04-B031 12-B051 |

### Walking and position

| ID | What is real | Size of the effect (unit, status) | In our simulator now? | How to add or test it in one line | What it changes in the hardware we buy | From |
|---|---|---|---|---|---|---|
| R080 | Panel moves during the sweep | each pair is a frozen position in sim | no | Move panel during 5.1 s cycle | Slower sweep or faster hardware | 04-B011 05-B011 07-B001 08-B004 06-B017 07-B031 |
| R081 | Gait sway | 5 cm peak to peak at 1.33 m period (simulated, from Tesio and Rota 2019); one sine, one axis | partly (y sway only; hard villas add 1 cm rms and 0.1% drift per hard20) | Add x, z, roll, pitch, yaw | Position sensor needed | 07-B004 07-B005 07-B006 07-B008 07-B012 07-B015 07-B016 07-B037 20-B016 20-B029 |
| R082 | Pole sway and tilt | unknown | no | Add a tilt model | Pole stiffness, pole height | 06-B013 07-B010 19-B010 13-B007 20-B017 07-B024 |
| R083 | No position sensor chosen (iPad ARKit is out of scope; UWB is not phase grade) | unknown | no | Pick IMU and test | Position sensor purchase | 07-B003 07-B018 07-B020 07-B029 07-B030 05-B050 |
| R084 | Boundary wall echo used as ruler may be missing or lie below the pole row | unknown | no | Run ruler on scenes without a wall | Ruler fails | 07-B007 20-B017 07-B028 |
| R085 | Stop and shake: 10 s stops on a monopod | 0.3 to 1 mm between frames assumed (07-B021); jitter 0.3 and 1 mm have no source | partly | Measure real monopod jitter | Monopod | 07-B021 07-B022 11-B036 16-B030 |
| R086 | Time on target longer than the walk | unknown | no | Log real time on target | User time | 19-B012 19-B045 19-B001 |

### Processing and software

| ID | What is real | Size of the effect (unit, status) | In our simulator now? | How to add or test it in one line | What it changes in the hardware we buy | From |
|---|---|---|---|---|---|---|
| R087 | Imager is told design wall values | thickness and eps given to imager | partly (hard villas hide all but wall height) | HARD scene | Processing | 01-B007 08-B016 08-B005 08-B022 08-B023 16-B014 |
| R088 | Single-bounce imager misses multipath and corner copies; ghost rule | ghost share predicted above 0.20 (prediction, hard20) | no | Add multi-bounce model | Processing | 08-B006 08-B009 12-B002 12-B009 12-B010 12-B019 12-B020 12-B022 12-B028 12-B030 12-B037 12-B038 12-B041 12-B045 09-B016 09-B017 09-B018 09-B020 09-B021 |
| R089 | Side walls and corners found only 28 to 33% (simulated) | 28 to 33% | partly | Pauli and corner image trial | Dual-pol antenna, panel turn | 10-B002 10-B003 10-B006 10-B007 10-B009 10-B013 10-B015 10-B016 10-B017 10-B018 10-B019 10-B020 10-B024 10-B030 10-B031 10-B033 10-B035 10-B039 10-B048 09-B014 20-B041 |
| R090 | Plan search uses grammar that matches the truth | unknown | partly | Held-out villa | Processing | 09-B001 09-B002 09-B003 09-B004 09-B007 09-B009 09-B010 09-B011 09-B012 09-B015 09-B027 09-B029 09-B030 09-B031 09-B033 09-B034 20-B010 20-B050 08-B011 |
| R091 | Detection thresholds and false alarms | 13 dB single pixel; false alarm depends on pixel count | partly | Estimate false alarm on empty runs | Processing | 04-B024 08-B010 08-B027 09-B022 11-B003 11-B017 11-B021 11-B022 11-B056 09-B032 08-B033 |
| R092 | Imaging resolution, grid, sparse methods, autofocus | unknown | no | Add autofocus | Processing | 07-B009 07-B025 08-B013 08-B014 08-B017 08-B018 08-B019 08-B021 08-B024 08-B029 08-B031 12-B037 |
| R093 | Ray tracer noise, ray count, depth, one scene per villa | noise as large as people signal (01-B011, 11-B015) | partly | Fix seeds; run more draws | Not a hardware item | 01-B009 01-B010 01-B011 01-B029 01-B036 11-B013 11-B015 20-B037 |
| R094 | Real-time compute on laptop or Jetson | unknown | no | Time the imager on target | Compute purchase | 20-B044 |
| R095 | Wall loss compensation uses fitted constants | unknown | partly | Estimate from data | Processing | 08-B028 11-B019 13-B019 11-B020 11-B031 |

### Rules and law

| ID | What is real | Size of the effect (unit, status) | In our simulator now? | How to add or test it in one line | What it changes in the hardware we buy | From |
|---|---|---|---|---|---|---|
| R096 | Legal basis for a 3 m stand-off scan; peak and mean limits; 1 uW EIRP assumption | bench power breaks the UAE peak limit by 36 dB (05-B007); other bench radio 30 dB or more above (20-B005) | partly | Review TDRA text | Power budget, whole product | 04-B001 04-B002 04-B003 04-B019 04-B028 04-B029 04-B030 05-B007 05-B009 05-B030 16-B032 20-B004 20-B005 04-B018 04-B027 05-B041 04-B034 |
| R097 | Tones 1600 and 1608 MHz inside RNSS band 1559 to 1610 MHz | limit -75 dBm/kHz mean (source) | no | Move lowest tone above 1610 | Lower band edge | 04-B004 04-B005 04-B006 04-B008 |
| R098 | Release rule: transmit gate and proximity sensor | 10 s rule (04-B018) | no | Add a gate | Hardware gate | 04-B018 |
| R099 | Sensor use on private roads or compounds | unknown | no | Ask | Where officer can walk | 19-B039 19-B006 |

### How the officer uses it

| ID | What is real | Size of the effect (unit, status) | In our simulator now? | How to add or test it in one line | What it changes in the hardware we buy | From |
|---|---|---|---|---|---|---|
| R100 | Operator exposed on the street, team behind creates false movers | unknown | no | Field trial | Hardware | 19-B013 19-B027 19-B035 |
| R101 | One side only: occupant can leave by other sides | unknown | no | Policy | None | 19-B032 |
| R102 | Result display: one-line answer first | unknown | no | Design | Display | 19-B043 |
| R103 | Walking radar vs doctrine of keeping the radar still | unknown | no | Compare walk and stop | Pole or monopod | 19-B001 19-B012 |
| R104 | Prior art: no real-data precedent for the headline task | unknown | no | Bench tests | All | 16-B001 16-B005 16-B008 16-B016 16-B019 16-B021 16-B025 16-B031 16-B035 16-B037 16-B034 |
| R105 | Front and back face of a wall both echo (second echo 5 to 6 dB weaker, 0.19 m deeper, calculated) | seen as two lines in the exact solver (source: ARL 2010, ADA522101) | yes since 2026-12-22 in sim/walk_slab.py, no in walk.py | Score villas traced with walk_slab | Wall rule must merge the pair | papers read 2026-12-22 |
| R106 | Tones blocked by phone, Wi-Fi and satellite bands | 118 of 401 tones with the band list in results/oneside/around/reality/stress.py (5G at 3.3 to 3.8 GHz: source; the rest assumed) | yes as a test: G42 falls from 32.7 to 14.9 of 36.5 m (simulated) | Rebuild the missing tones (fill.py) | Band choice, filters | papers read 2026-12-22 |
| R107 | Late weak echoes from things nobody modelled | measured street 16 to 21 % of energy late, ray-traced 0 to 11 % (source: arXiv 2611.05128) | yes as a test (10 % of the inside energy) | stress.py clutter | How far to trust weak marks | papers read 2026-12-22 |
| R108 | Ray tracing is 6 to 9 dB too strong at far room corners | one room, 0.85 to 1.95 GHz (source: ARL 2010, ADA522101, table 2) | no | Lower corner echoes by 9 dB and rescore | Corner and door-post rules | papers read 2026-12-22 |
| R109 | Roof gutter, lamps, cable pipes and other metal overhead | gutter is the first long line in the measured picture; lamps and conduits were put in the model by hand (source: ARL 2008, ADA503440) | no | Add a gutter and four lamps to one villa | False walls outside and at ceiling height | papers read 2026-12-22 |
| R110 | Wall and ground form a corner that echoes more than the wall | strongest line in both the measured and the modelled building (source: ARL 2008, ADA503440) | partly (ground is there) | Compare foot row with and without ground | Foot row | papers read 2026-12-22 |
| R111 | Metal legs, poles and shelves inside wooden furniture | signal strength errors up to 12 dB in the room, largest near furniture (source: arXiv 2605.10352, figure 6) | no | Add metal legs to tables and beds | Furniture size and people | papers read 2026-12-22 |
| R112 | A person's ghost and shadow on the wall behind | visible in the exact solver, both polarisations (source: ARL 2010, ADA522101) | partly (walls bounce, not scored for people) | Score people marks within 0.5 m of a wall | False people | papers read 2026-12-22 |
| R113 | Antenna too close to a surface for a far-field pattern | an 18 cm antenna at 4.8 GHz needs 1.04 m (calculated); larger errors measured near that limit (source: arXiv 2605.10352) | no: the foot row is 0.35 m above ground | Lift the foot row or measure the antenna near ground | Foot row | papers read 2026-12-22 |
| R114 | Antenna and circuit ringing right after the direct pulse | removed by hand before imaging (source: ARL 2008, ADA503440) | no | Add a decaying tail to the leakage | Nearest wall | papers read 2026-12-22 |
| R115 | Horizontal against vertical polarisation on the ground | 22 dB stronger wall-ground echo with horizontal at 20 degrees down (source: ARL 2010, ADA522101) | no | Trace one villa with both | Antenna direction, receiver range | papers read 2026-12-22 |
| R116 | Residuals sorted by cause | 33 % shifted, 26 % weak, 22 % missing physics, 16 % unsupported, 3 % missing path (source: arXiv 2607.28108) | no | Use this table on the first real scan | How we fix the simulator | papers read 2026-12-22 |
| R117 | The radar's own plate sends the outer wall's echo back to the wall, so a copy of the outer wall shows at a depth equal to the standing distance; the person behind the antennas does the same, a little deeper | metal plate 45 x 40 cm (planned panel, size assumed in A_hardware.md): copy 10 to 17 dB under the outer wall on G501 and G502 (calculated on simulated scans), 11 to 19 dB after the walk mean; person of -4.3 dBsm alone: about 35 dB under at 1.83 m, wall -8 dB (calculated) | no; OPEN, not calculated: recessed windows and ledges at the height where a tilted panel throws the wave (standing distance x tan(2 x tilt) above the antennas); our villas have flush windows and no ledges | sim/lab/own_body.py adds it to a finished profile; in practice measure the plate's filter once in front of a plain wall | Open frame or absorber on the panel, standing distance, processing | 06-B030 (panel as a scatterer), lead 2026-12-22 |
| R118 | Upstairs bedrooms each have their own bath, so there are many more thin walls | 8 of 8 two floor ordinary plans (counted: one reader, small sample) | no: sim/villa_real.py draws 1 to 3 closets or baths a floor | Draw a bath to every upstairs bedroom in a new generator version | none; changes how hard the upper floor is | gecko/desk.md, P7.2.9 |
| R119 | Inner doors sit near a wall corner | 19 of 19 plans (counted by eye: one reader, small sample) | no: doors are placed at random along the wall | Start doors 0.1 to 0.3 m from a corner in a new generator version | none; changes door and wall scores | bee/plans_habits.md, P5.5.10 |
| R120 | A driver's room stands apart from the house, so a person can sleep outside the walls scanned | 4 of 9 developer plans (counted: one reader, small sample) | no | Add an outbuilding with a person to a new test villa | Scan places must cover the whole plot | gecko/desk.md, P7.2.5 |

## Left out, and why

These findings are about code bugs, test design, scoring rules, plan wording, or are covered in a merged row by topic and not by id. None adds a separate real-world effect.

| File | Finding ids |
|---|---|
| 01 | 01-B001 01-B003 01-B006 01-B008 01-B024 01-B026 01-B028 01-B031 01-B032 01-B033 01-B034 |
| 02 | 02-B033 02-B044 |
| 03 | 03-B010 03-B011 03-B018 03-B019 03-B023 03-B025 03-B038 03-B039 03-B042 |
| 04 | 04-B016 04-B023 04-B032 |
| 05 | 05-B006 05-B018 05-B028 05-B029 05-B031 05-B032 05-B036 05-B038 05-B044 |
| 06 | 06-B005 06-B007 06-B010 06-B012 06-B022 06-B026 06-B027 06-B028 06-B033 06-B035 06-B036 |
| 07 | 07-B011 07-B013 07-B014 07-B017 07-B019 07-B023 07-B026 07-B027 07-B032 07-B033 07-B034 07-B036 07-B038 07-B039 07-B040 07-B041 07-B042 07-B043 |
| 08 | 08-B001 08-B002 08-B003 08-B007 08-B008 08-B012 08-B025 08-B026 08-B030 08-B034 |
| 09 | 09-B005 09-B006 09-B008 09-B019 09-B023 09-B024 09-B025 09-B026 09-B028 09-B035 09-B036 09-B037 09-B038 09-B039 09-B040 |
| 10 | 10-B001 10-B004 10-B008 10-B011 10-B012 10-B014 10-B021 10-B025 10-B026 10-B027 10-B028 10-B034 10-B036 10-B037 10-B040 10-B041 10-B042 10-B043 10-B044 10-B045 10-B046 10-B047 10-B049 10-B050 |
| 11 | 11-B001 11-B002 11-B005 11-B006 11-B011 11-B012 11-B014 11-B016 11-B024 11-B026 11-B028 11-B029 11-B033 11-B034 11-B035 11-B037 11-B038 11-B039 11-B042 11-B043 11-B045 11-B046 11-B048 11-B050 11-B051 11-B052 11-B053 11-B054 11-B055 11-B058 11-B059 11-B060 |
| 12 | 12-B001 12-B003 12-B004 12-B008 12-B011 12-B012 12-B013 12-B014 12-B018 12-B021 12-B023 12-B024 12-B025 12-B026 12-B027 12-B029 12-B034 12-B035 12-B036 12-B039 12-B040 12-B042 12-B044 12-B046 12-B047 12-B048 12-B049 12-B050 12-B052 |
| 13 | 13-B001 13-B006 13-B008 13-B010 13-B011 13-B015 13-B016 13-B022 13-B023 13-B027 13-B029 13-B031 13-B032 13-B035 13-B037 13-B039 13-B040 13-B042 13-B043 13-B045 13-B046 13-B049 |
| 14 | 14-B001 14-B002 14-B003 14-B004 14-B005 14-B006 14-B007 14-B008 14-B009 14-B010 14-B011 14-B012 14-B013 14-B014 14-B015 14-B016 14-B017 14-B018 14-B019 14-B020 14-B021 14-B022 14-B023 14-B024 14-B025 14-B026 14-B027 14-B028 14-B029 14-B030 14-B031 14-B032 14-B033 14-B034 14-B035 14-B036 14-B037 14-B038 14-B039 14-B040 14-B041 14-B042 14-B043 14-B044 14-B045 14-B046 14-B047 14-B048 14-B049 14-B050 14-B051 14-B052 14-B053 14-B054 14-B055 14-B056 14-B057 14-B058 14-B059 14-B060 14-B061 14-B062 14-B063 14-B064 14-B065 14-B066 14-B067 14-B068 |
| 15 | 15-B001 15-B002 15-B003 15-B004 15-B005 15-B006 15-B007 15-B008 15-B009 15-B010 15-B011 15-B012 15-B013 15-B014 15-B015 15-B016 15-B017 15-B018 15-B019 15-B020 15-B021 15-B022 15-B023 15-B024 15-B025 15-B026 15-B027 15-B028 15-B029 15-B030 15-B031 15-B032 15-B033 15-B034 15-B035 15-B036 15-B037 15-B038 |
| 16 | 16-B004 16-B007 16-B009 16-B010 16-B013 16-B015 16-B017 16-B018 16-B026 16-B027 16-B029 16-B033 16-B036 16-B038 16-B040 16-B044 |
| 17 | 17-B001 17-B002 17-B003 17-B004 17-B005 17-B006 17-B007 17-B008 17-B009 17-B010 17-B011 17-B012 17-B013 17-B014 17-B015 17-B016 17-B017 17-B018 17-B019 17-B020 17-B021 17-B022 17-B023 17-B024 17-B025 17-B026 17-B027 17-B028 17-B029 17-B030 17-B031 17-B032 17-B033 17-B034 17-B035 17-B036 17-B037 17-B038 17-B039 17-B040 17-B041 17-B042 17-B043 17-B044 17-B045 17-B046 17-B047 17-B048 17-B049 17-B050 17-B051 17-B052 17-B053 17-B054 17-B055 17-B056 17-B057 17-B058 17-B059 17-B060 17-B061 17-B062 17-B063 17-B064 17-B065 17-B066 17-B067 17-B068 17-B069 17-B070 |
| 18 | 18-B001 18-B004 18-B008 18-B009 18-B010 18-B012 18-B014 18-B015 18-B017 18-B021 18-B023 18-B025 18-B026 18-B028 18-B029 18-B030 18-B036 18-B038 18-B040 |
| 19 | 19-B002 19-B004 19-B005 19-B009 19-B017 19-B020 19-B022 19-B024 19-B025 19-B026 19-B028 19-B029 19-B033 19-B034 19-B037 19-B038 19-B040 19-B041 19-B044 |
| 20 | 20-B006 20-B007 20-B008 20-B009 20-B013 20-B015 20-B019 20-B020 20-B021 20-B024 20-B025 20-B026 20-B027 20-B028 20-B030 20-B031 20-B032 20-B033 20-B034 20-B036 20-B038 20-B040 20-B043 20-B045 20-B046 20-B047 20-B049 20-B051 20-B052 |
