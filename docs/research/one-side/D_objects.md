# D. Objects, furniture, materials and fine detail (items 47 to 57)

Written 2026-12-11 by a research agent, sources checked 2026-12-11. Labels: [read full] = text read; [abstract only]; [search summary] = only a search engine summary was seen. "Modelled" = computed here from standard formulas with the script `/tmp/claude-1000/s/425621381193/scratchpad/calc/rcs.py` (the formulas and inputs are listed in section 51, so the numbers can be redone without the script). Nothing here is measured by us.

## Detectability table

Geometry for every row: one officer walks 3 m past the house at about 5 m from the object, band 1 to 3 GHz, one 20 cm concrete-block wall in between (measured one-way loss of 203 mm hollow block: 11.5 dB at 1 GHz, 11.3 dB at 2 GHz, 15.0 dB at 3 GHz, NIST IR 6055). Resolution cell (modelled): 7.5 cm deep, 12 cm side to side, and roughly 1 m tall for a 40 cm tall panel at 2 GHz (vertical resolution is about λR/2H = 0.15 x 5 / 0.8 m). RCS values are best-aspect, modelled in section 51.

| Object class | Detectable from one side behind a concrete-block wall? | Evidence | Status |
|---|---|---|---|
| Person standing, moving | Yes, located to about one cell; outline coarse | moving target shows in Doppler, so static clutter drops out; every product in F_product does this | source (products), see E_people |
| Person sitting or lying still | Yes when breathing is picked up; posture as standing, sitting or lying, coarse | breathing motion; Xaver 1000 vendor claim "sitting, standing or lying" (F_product); hidden if directly behind a fridge or under a bed | source (vendor), modelled shadows |
| Bed | Likely as a blob about 2 m x 1.6 m; class from size and position | a metal spring mattress acts like a wire grid; a foam mattress is weak (eps near 1) | modelled |
| Sofa | Likely as a blob; outline coarse | wood frame and springs; foam and fabric return little | modelled |
| Table | Weak; legs and front edge only | wood front edge 1.2 m x 2.5 cm: -24 to -15 dBsm; wood leg about -21 dBsm; metal leg -9 to -6 dBsm. The top is seen edge-on, so its large flat face sends energy away | modelled |
| Chair | Metal frame: yes, as bright points. Wood chair: weak, merges with the table | steel leg -9 to -6 dBsm against wood leg about -21 dBsm | modelled |
| Wardrobe | Yes when its front faces the walk line | wood front 1 x 2 m: +12 dBsm (1 GHz) to +22 dBsm (3 GHz) at broadside | modelled |
| Fridge | Yes, the strongest object in the house; metal flag reliable | metal front 0.7 x 1.8 m: +24 dBsm (1 GHz) to +33 dBsm (3 GHz) at broadside; casts a full shadow | modelled |
| Oven, washing machine, dishwasher | Yes as "metal box"; telling them apart: no | 0.6 x 0.6 m metal face about +19 dBsm at 2 GHz; all are metal boxes of the same size, so only kitchen position helps | modelled |
| TV | Yes as a bright metal patch if it faces the walk line | 1.2 x 0.7 m metal back about +26 dBsm at 2 GHz broadside; on an inner wall it reads as a bright patch on that wall | modelled |
| Toy | No as "a toy" | 10 cm solid plastic ball -26 to -19 dBsm, one cell; hollow toys are weaker; a metal toy behaves like the spoon | modelled |
| Phone | No | -17 to -21 dBsm screen-on, -21 to -32 dBsm lying flat; one cell; sits on furniture that is brighter | modelled |
| Spoon | No | -11 dBsm at 1 GHz only when it lies along the polarisation (half-wave resonance), -19 to -18 dBsm at 2 to 3 GHz; one cell; the table edge in the same cell is about -18 dBsm | modelled |
| Food items | No as food; a large pot or water container may show as an unlabelled blob | apple-size water-rich item -24 to -18 dBsm; 20 cm metal pot about -17 to -14 dBsm | modelled |
| Door, closed | Maybe: a wooden door in an inner wall facing the walker shows as a weaker patch in the wall echo; metal doors are bright | wood reflects about -15 dB against concrete -7.5 dB (Fresnel, task brief) | modelled |
| Door, open or closed state | Weak; an open wooden door is a thin slab edge-on | same edge-on problem as the table top | modelled |
| Window in the walked wall | Yes: glass is a gap in the strong concrete echo and the aluminium frame outlines it; low-e glass looks like metal instead | 6 mm clear glass loses 0.5 to 2.5 dB one way at 1 to 3 GHz against 11 to 15 dB for 203 mm block; low-e double glazing 26 to 35 dB | modelled (glass), measured (block, low-e) |
| Window in a far wall | Maybe, through two walls | needs the C_layout two-wall budget | open |

## Five findings that matter most

1. Small static objects are limited by clutter and resolution, and noise has little to do with it. With the FCC through-wall power limit (-41.3 dBm/MHz EIRP over 2 GHz, so -8.3 dBm total; the 960 to 1610 MHz part is capped 5 dB lower), a 6 dBi receive antenna, 2 s of coherent walk and 20 cm solid concrete, the weakest object above noise at 5 m is about -69 dBsm at 1 GHz, -53 dBsm at 2 GHz and -41 dBsm at 3 GHz (modelled). A spoon at -19 dBsm clears noise by 30 dB or more. It still cannot be shown, because it shares its 7.5 cm x 12 cm x 1 m cell with a table edge of about the same strength, and because image sidelobes of a +30 dBsm fridge sit near 0 dBsm if sidelobes are 30 dB down (assumed).
2. The honest object list is: people (by motion and breathing), large furniture as blobs with a class guessed from size and position, metal objects flagged as metal, walls, doors and windows. Spoons, phones, toys and food cannot be shown as themselves at 1 to 3 GHz from one side through concrete. A sharp viewer would catch a model that drew them.
3. Metal is the one material label we can trust. Metal reflects 0 dB against -7.5 dB for concrete and -15 dB for dry wood, and metal objects make dihedral corners with the floor that flip the polarimetric phase. Splitting "metal / masonry / wood or soft" is realistic; finer material labels need a known object size and angle, which we lack.
4. Hollow block is far kinder to a second band than solid concrete. NIST measured 203 mm hollow masonry block (dry, ungrouted) at 11.3 dB one way at 2 GHz, 15.0 dB at 3 GHz, 15.7 dB at 6 GHz and 18.4 dB at 8 GHz (NIST IR 6055, measured, read full). So 5 to 8 GHz costs only about 1 to 7 dB more two-way than 3 GHz through block. The solid-concrete slab model (ITU-R P.2040) predicts 28 dB one way at 6 GHz and would have ruled the band out. A 5 to 8 GHz band roughly triples side-to-side detail (cells near 4 cm) for legs, frames and edges, though it still cannot lift a spoon out of its cell. 24 GHz stays blocked by masonry (81 dB one way modelled for 20 cm concrete) and is useful only through clear glass.
5. UAE villa windows may block more than the wall. Silver low-e double glazing measured 26 to 35 dB insertion loss over 1 to 5 GHz (Aalborg data via CEPT SE7(15)100, search summary), worse than the 11 to 15 dB measured for 203 mm hollow block. Clear glass loses 0.5 to 2.5 dB one way (modelled). The system must test each window, using its echo strength against the wall echo, before it trusts a window path.

## 47. Radar signatures of furniture

1. Established method and source. FDTD modelling of furniture RCS and depolarisation across a wide band, compared with a human. Bufler, Narayanan, Dogaru, "Radar signatures of furniture elements", IEEE TAES 51(1), 521 to 535, Jan 2015, https://pure.psu.edu/en/publications/radar-signatures-of-furniture-elements/ [search summary]. A later roadmap figure reproduced from this work states that furniture groups have RCS about 5 dB above a human over 1 to 5 GHz (arXiv 2111.02493, https://arxiv.org/pdf/2111.02493 [search summary]). The companion conference paper reports the highest returns when flat faces of the furniture point at the radar (https://pure.psu.edu/en/publications/radar-signatures-of-indoor-clutter-for-through-the-wall-radar-app/ [search summary]).
2. Strongest recent result. No 2023 to 2026 measured furniture-signature study through a wall was found in this session. The 2015 FDTD set remains the reference.
3. Transfer. Good for physics: same band, same objects. The key point transfers directly: a chest panel looks roughly level, so horizontal surfaces (table tops, beds, seats) are seen edge-on and return little, while vertical faces (wardrobe fronts, sofa backs, headboards, appliance doors) dominate. Our modelled numbers agree with this (table edge -18 dBsm, wardrobe front +18 dBsm at 2 GHz).
4. Cost. Free in simulation; Sionna RT gives specular and diffuse paths, but it does not compute resonant RCS of objects smaller than a wavelength, so chair legs and spoons need a full-wave check (openEMS or FDTD) for anything quantitative.
5. Sionna test. Place a wood wardrobe (1 x 2 x 0.6 m, ITU wood), a chipboard table with four legs, a sofa as a chipboard frame and a bed with a metal-sheet stand-in for springs, in a room behind a 20 cm ITU concrete wall. Walk a 3 m line at 5 m. Record per-object echo power at 1, 2, 3 GHz with and without each object. Compare with the RCS table in section 51.

## 48. Metal appliances as reflectors and shadows

1. Established method. Physical optics for flat metal plates: broadside RCS = 4πA²/λ². Knott, Shaeffer, Tuley, "Radar Cross Section" (textbook; formula standard).
2. Modelled result. Fridge front 0.7 x 1.8 m: +23.5, +29.5, +33.0 dBsm at 1, 2, 3 GHz. The flash is narrow: the half-power width is about 22, 11 and 7 degrees at 1, 2, 3 GHz for a 0.7 m wide face. A 3 m walk at 5 m spans about ±17 degrees, so the officer sees the flash only when passing the point square to the fridge face; elsewhere edges and the fridge-floor corner give the return.
3. Transfer. Direct. Kitchens group fridge, oven, dishwasher and washing machine in metal clusters that dominate the image and its sidelobes. The F_product survey notes Range-R 2D warns when a fridge blocks the view (2012 vendor e-mail), so competitors already treat this as a limit.
4. Cost. Low: the metal flag is a threshold plus a polarisation check (section 53).
5. Sionna test. Put an ITU metal box (0.7 x 0.7 x 1.8 m) in a kitchen, rotate it 0, 15, 30, 45 degrees to the walk line and record echo strength and image sidelobe level around it. This sets the "dead zone" radius for small objects near appliances.

## 49. Object detection and classification behind walls

1. Established method. DRDC (Sevigny, Fournier, Chan, DiFilippo): threshold the 3D through-wall SAR image, group voxels into blobs, compute 14 features per blob, classify, show in 3D. NATO STO-MP-SET-247 KN1, https://www.sto.nato.int/publications/STO%20Meeting%20Proceedings/STO-MP-SET-247/$MP-SET-247-KN1.pdf [search summary]. The companion slides list open needs: more human and furniture samples, better features, and whether false positives can be driven to zero at all (their own open question). A separate DRDC study found at least two features together are needed to separate humans from other targets (search summary).
2. Strongest results with numbers.
   - Wang, Xiang, Feng, Wang, Ergan, Fang, "Through-Wall Object Recognition and Pose Estimation", ISARC 2019, pp. 1176 to 1183, https://www.iaarc.org/publications/fulltext/ISARC_2019_Paper_231.pdf [read full]. Walabot, 3.3 to 10 GHz, 18 antennas, sensing box 10 x 18 x 9 cm at 1 to 10 cm range behind a wooden board. CNN: above 95% on 5 classes (background, cable, steel pipe, wooden stud, PVC pipe); 0.90 thickness, 0.98 content (water-filled or empty pipe), 0.82 shape; pose error 1.8 cm and 47.6 degrees. One object at a time on a clean background.
   - Pomerico, Wood, Cho, Results in Applied Mathematics, Aug 2024, through-wall object reconstruction with reinforcement learning: 90% shape classification for single objects, https://doaj.org/article/58a3ffcfa40748c59f14744221141c37 [search summary]; conditions not seen.
   - RF-Capture, Adib, Hsu, Mao, Katabi, Durand, ACM TOG 2015, https://people.csail.mit.edu/hongzi/content/publications/RFcapture-TOG.pdf [search summary]: about 5 to 7 GHz, through a wall, finds which body part moves with 99.13% accuracy at 3 m and 76.4% at 8 m; needs the person to move.
3. Transfer. Weak for furniture. The Walabot work is 1 to 10 cm range through a board at 3 to 10 GHz, with one object in an empty box: our range is 50 to 100 times larger, our wall is concrete and our rooms are full. RF-Capture works because people move. The DRDC pipeline is the right architecture for us (blobs, features, classes, 3D view) and its own authors flag furniture samples as the gap.
4. Cost. Blob pipeline: low. A learned classifier needs labelled through-wall furniture images, which do not exist publicly; simulation must supply them.
5. Sionna test. Generate 500 rooms with random furniture from a fixed library, image them, run threshold plus blob features (size, peak, mean, extent in each axis, metal flag), and train a small classifier. Report accuracy per class with a confusion table, and accuracy against distance from the wall.

## 50. Material identification from permittivity and frequency response

1. Established method. Fresnel reflection from the measured echo amplitude, plus ITU-R P.2040 frequency models: eps' = a f^b, sigma = c f^d. ITU-R P.2040-2 Table 3, https://www.itu.int/dms_pubrec/itu-r/rec/p/R-REC-P.2040-2-202109-S!!PDF-E.pdf [read full, table only]: concrete 5.24 / 0.0462 / 0.7822; brick 3.91 / 0.0238 / 0.16; plasterboard 2.73 / 0.0085 / 0.9395; wood 1.99 / 0.0047 / 1.0718; glass 6.31 / 0.0036 / 1.3394; chipboard 2.58 / 0.0217 / 0.78; plywood 2.71 / 0.33 / 0; marble 7.074 / 0.0055 / 0.9262; metal conductivity 10^7 S/m.
2. Recent result. Wang et al. ISARC 2019 (above) classify steel, wood, PVC and cable from short range with above 95% accuracy [read full]. No through-concrete material classification at room range with numbers was found.
3. Transfer. Partial. Amplitude alone mixes material with size, angle and wall loss: a small metal object and a large wood panel can give the same echo. Thickness resonances are out of band for furniture: a 2 cm wood panel resonates near 5.3 GHz and 12.5 mm plasterboard near 7 GHz, so at 1 to 3 GHz thin panels show no spectral fingerprint. Walls are different: 20 cm concrete has resonances every 330 MHz, so wall thickness and permittivity can be read in band (C_layout item 29). Realistic labels: metal, masonry, wood or soft.
4. Cost. Low once wall loss is estimated from the wall echo.
5. Sionna test. Same box (0.5 x 0.5 x 0.5 m) made of each ITU material in turn, behind the wall; record the echo spectrum 1 to 3 GHz and test whether a simple rule (level plus spectral slope) separates metal, concrete, wood, glass across 0 to 30 degree tilt.

## 51. Resolution limits and the smallest detectable object

1. Established method. Radar equation with standard RCS formulas: flat plate 4πA²/λ²; thin wire at broadside πL²/[(π/2)² + ln²(λ/(1.781πa))]; half-wave resonant wire peak 0.86λ²; spheres by exact Mie series (checked: matches 9πa²(ka)⁴ for a small metal sphere and πa² for a large one to 0.1%). Power limit from 47 CFR 15.510(d): through-wall imaging between 1990 and 10600 MHz, -41.3 dBm/MHz average EIRP from 1610 to 10600 MHz and -46.3 dBm/MHz from 960 to 1610 MHz, law enforcement only, https://www.law.cornell.edu/cfr/text/47/15.510 [search summary]. UAE TDRA rules are in A_hardware item 7 and may differ.
2. Modelled RCS, dBsm, best aspect:

| Object (model) | 1 GHz | 2 GHz | 3 GHz |
|---|---|---|---|
| Spoon, 15 cm metal wire, along polarisation | -11.1 | -18.7 | -17.6 |
| Phone, screen facing radar (plate) | -18.1 | -17.1 | -20.7 |
| Phone lying flat (equal-volume metal sphere) | -27.0 | -21.0 | -31.5 |
| Toy, solid plastic ball 10 cm, eps 2.6 | -26.4 | -23.2 | -19.0 |
| Food, 8 cm water-rich sphere, eps 50-15j | -17.6 | -23.5 | -17.5 |
| Metal pot, 20 cm (sphere proxy) | -13.5 | -17.0 | -15.0 |
| Chair leg, steel tube 45 cm | -8.6 | -6.8 | -6.1 |
| Chair leg, wood 45 cm | -22.7 | -21.4 | -21.2 |
| Table top front edge, wood 1.2 m x 2.5 cm | -24.4 | -18.3 | -14.8 |
| Wardrobe front, wood 1 x 2 m | +12.1 | +18.1 | +21.7 |
| Fridge door, metal 0.7 x 1.8 m | +23.5 | +29.5 | +33.0 |

   Link budget (modelled): EIRP -8.3 dBm, receive gain 6 dBi, noise figure 6 dB, 2 s coherent walk, 5 m range. Two-way loss of 20 cm solid concrete with all internal reflections: 15.6, 25.4, 34.0 dB at 1, 2, 3 GHz (our 25 dB at 2 GHz sits below the brief's 31 dB, which may include plaster or a thicker wall). SNR for a 0 dBsm object: 82, 66, 54 dB. Noise-limited smallest RCS at 13 dB SNR: -69, -53, -41 dBsm. With the measured NIST loss of 203 mm hollow block instead (two-way 23.0, 22.6, 30.0 dB at 1, 2, 3 GHz) the floor is -61, -56, -45 dBsm. Either way noise sits 25 dB or more below a spoon.
3. Transfer and the real limit. Every object in the table clears noise. What stops small objects is: (a) the cell is about 1 m tall, so a spoon, the table edge, the chair seat and the floor bounce share one cell, and the spoon and table edge are both near -18 dBsm, so signal-to-clutter is about 0 dB; (b) sidelobes and multipath ghosts of bright objects: with sidelobes assumed 30 dB down, the floor near a +30 dBsm fridge is about 0 dBsm and near a +18 dBsm wardrobe about -12 dBsm; (c) a 15 cm object fills one or two cells, so its shape cannot be seen. An isolated metal object of -15 dBsm in an empty part of a room could show as "unknown small metal object"; that is the realistic best case.
4. Cost. Better vertical resolution needs a taller panel or several passes at different heights (B_motion item 27): two passes 40 cm apart give an 80 cm aperture and halve the cell height. Using floor and ceiling mirror images (section 52) might do more at no hardware cost; untested.
5. Sionna test. Put an ITU metal 15 cm thin plate (spoon stand-in) on a chipboard table behind the wall; image with and without it; report the change in peak voxel power against the image sidelobe level. Repeat with the table removed. Then confirm the spoon number with a full-wave solver, since ray tracing is unreliable for objects near a wavelength.

## 52. Super-resolution (MUSIC, ESPRIT, sparse recovery)

1. Established method. Subspace methods (MUSIC, Schmidt 1986; ESPRIT, Roy and Kailath 1989) and sparse recovery (compressive sensing reviewed for through-wall radar by Amin and Ahmad, J. Electronic Imaging 22(3) 030901, 2013, https://www.spiedigitallibrary.org/journals/Journal-of-Electronic-Imaging/volume-22/issue-3/030901/ [search summary]).
2. Recent result. Turk et al., Int. J. Microwave and Wireless Technologies, compare compressive sensing, MUSIC and SAR on measured through-wall data, https://resolve.cambridge.org/core/journals/international-journal-of-microwave-and-wireless-technologies/article/highresolution-signal-processing-techniques-for-throughthewall-imaging-radar-systems/C2543A23E7B6BB93C2F58B731F8ECDAC [search summary]; no resolution gain factor was visible in what was seen.
   - Watson, Andre, Lionheart, "Resolving full-wave through-wall transmission effects in multi-static SAR", arXiv 2403.10354, Mar 2024, https://arxiv.org/abs/2403.10354 [read full, via alphaXiv pages]. Simulated, 350 MHz centre, 300 MHz bandwidth, 0.5 m cells, corner wall 0.2 to 0.3 m. A wall-aware model with TV or L1 regularisation puts targets back in place, cleans the background, and recovers the wall permittivity (2.09 found against 2.07 true). Peak sidelobes improve by only about 1.5 dB in range and 1.0 dB in cross-range. So wall-aware processing fixes position and focus; it does not shrink cells.
   - Wang, Tong, Eibert, "Multipath exploitation in highly reflective environments", ICCEM 2026, arXiv 2605.03888, https://arxiv.org/abs/2605.03888 [read full, via alphaXiv pages]. FEKO full-wave simulation, 8 to 10 GHz, sources between ideal metal plates. Treating plate reflections as mirror-image sources and adding them coherently gave about a threefold larger effective aperture; five dipoles 3 cm apart, unresolved in free space, became separable. Limits: ideal metal mirrors, radiating sources instead of scatterers, simulation only.
3. Transfer. Limited for MUSIC and sparse recovery. These methods assume a few point scatterers and an exact propagation model. Furniture is extended (many scatterers per object), and an unknown wall thickness and permittivity add delay and refraction errors that break the model. Where they help: separating two strong point echoes (two metal chair legs, a door frame and a wall corner) once the wall is compensated. They will not turn a 1 m tall cell into a 10 cm one. The mirror-image idea is the more promising route for height: the concrete floor slab and ceiling slab reflect about -7.5 dB each (Fresnel, brief), so their mirror images could enlarge the vertical aperture of a short chest panel. This is untested for lossy slabs and is worth one simulation.
4. Cost. Moderate CPU; sparse recovery per frame is heavier than back-projection.
5. Sionna test. (a) Two metal poles 5 cm to 15 cm apart behind the wall; measure separation success of back-projection, MUSIC and an L1 solver against pole spacing, with the wall permittivity off by 0, 5 and 10%. (b) Two small metal spheres 30 cm apart in height above an ITU concrete floor under an ITU concrete ceiling; image with the direct path only, then with floor and ceiling mirror paths added in the back-projection; report vertical cell size.

## 53. Frequency diversity and polarisation

1. Established method. Polarimetric decomposition from SAR: single-bounce (plate) gives HH and VV in phase; double-bounce (dihedral such as a fridge and the floor, or a wardrobe and a wall) gives them 180 degrees apart; thin wires return only the polarisation along them. Canon: Cloude and Pottier (1997) and Freeman and Durden (1998) decompositions; Bufler et al. 2015 used linear depolarisation ratios for furniture [search summary].
2. Recent result. No through-wall furniture polarimetry numbers from 2023 to 2026 were found in this session.
3. Transfer. Good for two splits: metal box corner (double bounce, strong) against flat wood panel (single bounce, weaker), and vertical poles (chair and table legs return mostly vertical polarisation). At normal incidence the concrete wall treats both polarisations the same, so the signature survives; at steep angles it does not, and the wall must be compensated per polarisation. A frequency-trend split between water-rich bodies and metal is a hypothesis only: our Mie numbers for an 8 cm water-rich sphere swing between -18 and -24 dBsm over 1 to 3 GHz with no clean trend, so test it before relying on it.
4. Cost. Dual-polarised antennas double the channels and switches (A_hardware item 4).
5. Sionna test. Sionna supports polarised antenna patterns: image the kitchen scene with V and H transmit and receive and compute the HH-VV phase per voxel; check that the fridge-floor corner reads as double bounce and a wardrobe front as single bounce.

## 54. Shadowing: what metal and furniture hide

1. Established method. Fresnel diffraction: behind an opaque strip of width w the geometric shadow fills in at about d = w²/(4λ).
2. Modelled result. Behind a 0.7 m fridge: shadow fills in after about 0.4 m at 1 GHz, 0.8 m at 2 GHz, 1.2 m at 3 GHz. A person crouched right behind a fridge or a metal cabinet is hidden; one standing 2 m behind it is partly seen through diffraction at reduced strength. A spring mattress acts like a wire grid (the spring spacing here is assumed; we have no measurement), so a person under a bed is likely hidden; a person on the bed is above the springs and visible. Wood wardrobes cost about 1 dB per door (4 cm wood, 0.7 dB one way, modelled), so they hide little.
3. Transfer. Direct, and it argues for showing shadow zones on the iPad as "not seen" volumes.
4. Cost. Low: the shadow volume falls out of the same ray model used for imaging.
5. Sionna test. Person phantom (ITU-like water-rich block or a human mesh) at 0.5, 1, 2, 3 m behind a metal box; record echo loss against the open case at 1, 2, 3 GHz.

## 55. Furniture as clutter for people detection

1. Established method. Remove static clutter by background subtraction or Doppler filtering; detect still people by breathing (E_people). Bufler et al. 2015: furniture RCS about 5 dB above a human over 1 to 5 GHz [search summary via roadmap].
2. Recent result. DRDC blob classifier separates humans from furniture with at least two features; the authors list residual false positives as an open problem [search summary].
3. Transfer. Good. Since furniture is stronger than people, people must be found by motion; the static furniture map is the background they are subtracted from. Walking itself makes everything move in the radar's frame, so breathing detection needs the officer to pause for a few seconds (E_people item 58 and B_motion).
4. Cost. Low.
5. Sionna test. Sionna RT is static per frame; simulate breathing as a 5 mm chest displacement across frames and test detection behind a sofa against an open room.

## 56. Matching to a furniture shape library

1. Established method. Model-based target recognition: predict the signature of each library model and match it to the measured one (the DARPA MSTAR line of work with X-band SAR vehicles). In MSTAR the vehicles span tens of resolution cells.
2. Recent result. RISE (arXiv 2511.14019, Nov 2025), one static mmWave radar indoors, diffusion model trained on a radar simulator: wall layout Chamfer distance 16 cm and furniture detection IoU 58%, on 50,000 frames from 100 real indoor walks, https://arxiv.org/abs/2511.14019 [abstract only]. The abstract does not say the scenes were seen through walls. It shows that even with mmWave detail and line of sight, furniture boxes overlap the truth by only about half.
3. Transfer. Useful as a prior. A sofa spans about 17 x 12 cells in plan and one cell in height; a chair 4 x 6 cells. Matching to a small library (bed, sofa, wardrobe, table set, fridge, oven, TV) by footprint, metal flag, and room type (kitchen, bedroom, majlis) can work. Matching to exact models cannot.
4. Cost. Moderate: render the library in Sionna at many poses offline.
5. Sionna test. Take the 500-room set from item 49, match each blob to the library by footprint and metal flag, and report top-1 and top-3 accuracy per class.

## 57. Showing objects in 3D with confidence

1. Established method. DRDC's chain ends in 3D blob display (source above). Display rules: show measured blobs as boxes with their measured footprint; add a class label only above a confidence threshold; draw inferred items (from room type or a library match) in a different style from measured ones; draw shadow volumes as unseen.
2. Recent result. None found specific to through-wall furniture display.
3. Transfer. Direct. For entry planning the officer needs: people, metal (possible cover), large furniture that blocks a route, doors and windows. Drawing a spoon or a phone that the radar cannot see would be false detail.
4. Cost. Low.
5. Sionna test. Not a radar test; check on the iPad that each label has a confidence and a source tag (measured, inferred, unseen).

## Second band and windows

Modelled one-way loss at normal incidence from ITU-R P.2040 parameters (all internal reflections included):

| Frequency | 20 cm concrete | 10 cm concrete | 20 cm brick | 6 mm glass | 4 cm wood |
|---|---|---|---|---|---|
| 1 GHz | 7.8 dB | 5.3 dB | 5.1 dB | 0.5 dB | 0.7 dB |
| 2 GHz | 12.7 dB | 6.8 dB | 5.5 dB | 1.5 dB | 0.7 dB |
| 3 GHz | 17.0 dB | 9.4 dB | 5.4 dB | 2.5 dB | 0.8 dB |
| 5 GHz | 24.7 dB | 13.1 dB | 6.0 dB | 3.3 dB | 1.3 dB |
| 6 GHz | 28.2 dB | 14.8 dB | 6.1 dB | 3.1 dB | 1.8 dB |
| 8 GHz | 35.0 dB | 18.2 dB | 6.3 dB | 1.6 dB | 2.1 dB |
| 24 GHz | 80.7 dB | 41.1 dB | 7.6 dB | 3.8 dB | 6.8 dB |

The brick row looks low because P.2040 brick conductivity barely rises with frequency; treat it with care.

Measured one-way loss of 203 mm hollow concrete masonry block, dry, ungrouted (NIST IR 6055, W. C. Stone, 1997, specimens CB1L and CB1H, evaluated from the report's regression fits, https://nvlpubs.nist.gov/nistpubs/Legacy/IR/nistir6055.pdf [read full, block section]): 11.5 dB at 1 GHz, 10.9 dB at 1.5 GHz, 11.3 dB at 2 GHz, 15.0 dB at 3 GHz, 14.7 dB at 4 GHz, 14.9 dB at 5 GHz, 15.7 dB at 6 GHz, 17.0 dB at 7 GHz, 18.4 dB at 8 GHz. The report gives the block's bulk density as about 1.04 g/cc, under half that of solid concrete. The solid-slab model overstates block loss above 3 GHz by 10 to 17 dB one way, so sizing a second band from P.2040 solid concrete would mislead us. UAE blocks and plaster may differ from 1997 US blocks (F_product item 69).

- 5 to 8 GHz through hollow block (measured): two-way about 30 dB at 5 GHz, 31 dB at 6 GHz, 37 dB at 8 GHz, against 30 dB at 3 GHz. The modelled noise floor stays low: -40 dBsm at 5 GHz, -37 dBsm at 6 GHz, -30 dBsm at 8 GHz. Through 20 cm solid concrete (modelled) the same band costs 49 to 70 dB two-way and the floor rises to about -12 dBsm at 6 GHz. Gain in detail: cross-range cells shrink by the wavelength ratio (12 cm at 2 GHz becomes about 4 cm at 6 GHz) and range cells shrink if bandwidth grows (3 GHz of bandwidth gives 5 cm). This helps chairs, table legs, bed frames and door frames. It does not fix the 1 m tall cell, and it does not make spoons visible, because the clutter in the cell stays. Hollow block cells (about 15 cm) are near the wavelength at 5 to 8 GHz, so expect extra scattering and ghosting from the block itself (not yet checked).
- 24 GHz and above: blocked by concrete (about 160 dB two-way for 20 cm solid, modelled). Through clear glass about 8 dB two-way: a 24, 60 or 77 GHz sensor through a clear window or an open door gives centimetre range and cross-range cells, limited to the cone the window opening allows. Curtain loss was not checked; metal blinds and low-e coatings block it.
- Low-e glass: 26 to 35 dB over 1 to 5 GHz for a double-coated window (Aalborg University measurements in CEPT SE7(15)100, https://cept.org/documents/se-7/25401/se7-15-100_building-absorption-and-the-rf-loss-through-glass [search summary]); vendor bulletins say more silver layers give more loss (Cardinal, Vitro [search summary]). ITU-R P.2109 treats "thermally efficient" buildings with metallised glass as a separate, higher-loss class (https://www.itu.int/dms_pubrec/itu-r/rec/p/R-REC-P.2109-1-201908-S!!PDF-E.pdf [search summary]).
- Clear window through the walked wall at 3 GHz: two-way 5 dB against 34 dB for 20 cm concrete (modelled), a 29 dB gain. That much margin buys depth and cleaner images of the room right behind the window, at 1 to 3 GHz, with no extra hardware.

Sionna test for this section: same furnished room imaged (a) through 20 cm ITU concrete and through a hollow-block stand-in (two 3.5 cm concrete shells with 3 cm webs every 20 cm, air between) checked against the NIST numbers above, (b) through a 1.2 x 1.2 m ITU glass window in that wall, (c) with the glass replaced by a thin metal sheet as a low-e stand-in, at 2 GHz and 6 GHz. Report per-object echo power and image entropy.

## Far ideas from other fields

- Sonar mine hunting reads an object's outline from the acoustic shadow it casts on the seabed behind it. Indoors the inner back wall can play the seabed: furniture between us and a bright back wall cuts a silhouette out of the wall echo. Limit: needs a strong, flat back wall in view and fails in cluttered rooms. Sionna test: back-wall echo map with and without a sofa.
- GPR utility detection fits hyperbolas to vertical pipes crossed by the scan line and gets their depth and the wave speed. Our walk line crosses chair and table legs the same way, so leg hyperbolas could give leg positions and a check on wall compensation. Limit: GPR works in a uniform soil; a room has many overlapping hyperbolas.
- Medical ultrasound tissue typing uses the slope of the backscatter spectrum over many speckle cells. Limit: furniture spans few cells, so the statistics are thin; it may still help for large soft items (sofa, mattress) against hard ones.
- Airport millimetre-wave body scanners see centimetre detail through clothing because fabric loses little at those frequencies. Limit: concrete loses about 81 dB one way at 24 GHz (modelled), so this transfers only to the window and open-door mode.

## Against the Xaver 1000

F_product records that Camero's vendor material lists "static objects" for the Xaver 1000 with no class list, and no public source claims furniture classes or material labels. A whole-side model with people, large furniture blobs, a metal flag, windows tested for low-e coating, and shadow zones marked as unseen would show more than any public competitor claim. Claiming spoons, phones or toys would be a claim we cannot back.

Status: finished 2026-12-11 before the 02:30 deadline. Sources above are the ones read or summarised that day. Not done: Sionna runs (none of the tests above has been run), full text of Bufler 2015 and the DRDC SET-247 paper (both blocked to automated download).
