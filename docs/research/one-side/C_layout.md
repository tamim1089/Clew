# C. Imaging, walls and layout from one side (items 29 to 46)

Written 2026-12-11, 01:45 to 02:30 local, by a research agent in one 45-minute pass.
Source labels: [read full], [abstract only], [search summary], and once [read in part] where only some sections of a PDF could be read. A source marked "not checked this session" is from memory and must be verified before use. All links checked 2026-12-11.
Our own numbers come from section 20 of /home/hex/Clew/through-wall-rescue-plan.md (simulated, Sionna RT 2.2.1, noise-free unless stated).
Gain labels: source (a paper reports it), modelled (computed here), assumed (a guess to test).

## Top 5 findings

1. **A flat wall perpendicular to the walking side gives no single-bounce mirror echo to antennas on that side (modelled, geometry, for walls at right angles).** For any transmitter and receiver both outside the front wall, the mirror point on a wall plane x = x0 lies at their depth or between them, so it falls outside the house. Squint, more antenna pairs, or walking past the ends of the house cannot change this. A front wall with parallel faces shifts each ray sideways and leaves its direction unchanged, so it does not help either. Perpendicular walls can only show through double bounces, edges and corners, people and objects inside, or a prior.
2. **The double bounce off a perpendicular wall and any parallel wall behind it focuses at one point: the corner where the two planes meet.** With transmitters and receivers close together on one panel, the echo comes from within about one Fresnel zone of the corner (about 0.6 m at 5 m range and 2 GHz), so the two walls must meet there; a doorway at the junction removes it. The echo is strongest when the corner is seen about 45 degrees off the perpendicular wall, so the walk has to extend roughly one corner depth to each side of a junction (modelled, geometric optics). Published corner work exists (Lagunas et al. SPIE 2013 and IEEE GRSL 2014; Jia et al. Sensors 2016, one side; Chen et al. EURASIP 2014; Yin et al. PIERS 2024; CWSNet, IEEE SPL 2026), but none I found reports a measured detection rate for perpendicular walls through a real wall. Vertical polarisation matters: on concrete (relative permittivity 6, thick wall) a 45 degree double bounce loses 10.8 dB with vertical polarisation and 21.6 dB with horizontal, against 7.5 dB for one facing wall (modelled, Fresnel). Counting range too, a corner should be only about 6 to 8 dB weaker than the facing wall it sits on with vertical polarisation (modelled, geometric optics).
3. **Our diffraction "ghosts" (23 to 51% ghost walls) are the same kind of echo as these corners.** Door frames, wall ends and T-junctions all act as points. Removing them first with coherent CLEAN (Tsao and Steinberg 1988) and keeping them as a feature list should both clean the mirror image and give the perpendicular-wall evidence (assumed; test 1 below).
4. **People and objects inside light up perpendicular walls through their mirror ghosts.** A scatterer at (xp, yp) next to a wall at x0 makes a two-bounce ghost at (2x0 minus xp, yp), and that mirror point does lie inside the house. RISE (Zhou, Dodds, Afzal, Adib, CVPR 2026) uses moving people this way with one static 77 GHz radar in line of sight: 16 cm Chamfer distance and F1 83.6% at 15 cm over 100 real trajectories in 11 rooms (source). Through concrete at 1 to 3 GHz it is untested. Our own simulation already showed a person's ghost via the back wall (section 20, "breathing ghost" 1.5 m behind the person).
5. **Learned completion helps a lot, but its walls are guesses and must be shown as guesses.** In RISE the diffusion step cut Chamfer distance from 32.3 to 19.8 cm (source). It trains on 35,000 real floor plans with a crude first-hit ray model plus random deletion, rotation and scaling. No public UAE villa plan dataset was found; the closest are hand studies (30 government and 30 private villas). We would have to build a UAE villa generator.

## Recommended pipeline in 8 steps

1. **Front wall model.** Estimate thickness and permittivity from the front and back face echoes and from moveout across panel offsets; refine by image-domain autofocus (Jin, Chen, Zhou, IEEE TGRS 2013). Gain: a 1 unit error in permittivity (6 against 5) shifts everything behind a 20 cm wall by 4.3 cm (modelled), so this step protects the 3 cm wall error we have now.
2. **Gate the strong early echoes.** Remove antenna coupling, the front wall and the ground bounce (the ground-bounce cut is already in E10). Gain: already measured in our simulation (the 2 m ghost ring on the first floor disappears).
3. **Back-projection on the GPU, then coherent CLEAN.** Pull out the 20 to 50 strongest point echoes with 3D position, amplitude, polarisation and angular spread; subtract their modelled echoes from each antenna pair. Gain: assumed, from ghosts 23 to 51% back toward the 0 to 2.4% of the smooth-wall runs.
4. **Mirror imager on what is left.** Our E10 method for walls parallel to the walking side. Gain: 9.8 times faster than back-projection (measured, our code).
5. **Corner imager, then sort the point echoes.** Along each parallel wall from step 4, sum each pair's echo at the exact double-bounce path length for a corner at every candidate x0 (see "A corner imager" below). Then sort the CLEAN points: trihedral corners (wall, wall, floor or ceiling: points in 3D), vertical dihedral edges (lines in height), free edges (door jambs, weak, polarisation-dependent) and moving points (Doppler: people and their ghosts). Use position on the parallel walls from step 4 and the phase pattern over the array (patent US 9851439: dihedral quadratic in azimuth and linear in elevation; trihedral quadratic in both). Gain: assumed.
6. **Perpendicular-wall candidates.** Vote for lines x = x0 from three cues: corner points sitting on detected parallel walls (each implies a wall running from that corner toward the radar), with extra weight when several corners share one x; pairs of point echoes mirrored about x0 at equal depth; person and ghost pairs. Gain: assumed; this is where the 23 to 26% one-side figure should rise.
7. **Check each candidate by simulation.** Forward-simulate the layout with and without each candidate wall in Sionna and keep it only if it explains the point echoes better. Use discrete add or remove moves, since our E5 found no usable slope at 5 cm steps. Gain: assumed.
8. **Complete the plan with a prior and label it.** Manhattan rules plus a learned floor-plan prior trained on generated UAE villas. Every wall carries one of three labels (seen, implied by corners, guessed from the prior) and a probability per voxel for the iPad. Gain: source for completion in general (RISE: 32.3 to 19.8 cm Chamfer from the prior step), assumed for our case.

## Perpendicular walls from one side (items 32 and 33, priority)

### The geometry, worked out (modelled)

Put the walking line at y = yr < 0, the front wall at y = 0, and a perpendicular inner wall in the plane x = x0.

- **Single bounce.** A transmitter at (xt, yr) and receiver at (xr, yr) see a specular point on x = x0 where the line from the mirrored transmitter (2x0 minus xt, yr) to the receiver crosses x0. That crossing is at y = yr, on the walking line, which is outside the house. With antennas at two different depths it lies between them, still outside. This holds for any pair, any squint, and any walk length. Mirroring the walking line in the back wall, the end walls, the floor or the ceiling gives virtual paths that are also outside the house's depth range, so first-order mirror paths cannot help either.
- **Double bounce with a parallel wall behind.** Two perpendicular planes reflect a ray back as if reflected through their line of intersection, so the radar's double image is the radar mirrored through the corner point (x0, y1). For a transmitter and receiver at the same spot, the unfolded path runs straight through the corner, so the double bounce images at (x0, y1) and its energy comes from about one Fresnel zone around the junction. The walls must meet there; a gap or doorway at the junction removes the echo. For wide transmitter-receiver spacing the image moves slightly in front of the corner.
- **View angle.** Let the angle between the line of sight and the back-wall normal be phi. The two bounces hit at phi and 90 minus phi. The echo vanishes when looking along either wall (phi near 0 or 90 degrees) and peaks near 45 degrees. For a junction 5 m inside a house seen from 2 m outside, the best view is about 7 m to the side of it. Each side of a T-junction is a separate corner, so walking past on both sides lights both.
- **The near end.** The junction of the perpendicular wall with the inner face of the front wall opens away from the radar, so it gives no double bounce. It shows only as a weak edge. So the far end of a perpendicular wall is bright and the near end is dark; the near end must be inferred.
- **Floor and ceiling.** The floor-wall dihedral of a perpendicular wall does not return to the radar (it flips the x and z directions and keeps the y direction). The trihedral at wall, wall and floor does return to a chest-height panel, and so does wall, wall and ceiling. These are the strongest point echoes in a room.
- **Reflection loss on concrete** (half-space, relative permittivity 6, computed with the Fresnel equations): facing wall 7.5 dB; one bounce at 45 degrees 5.4 dB vertical polarisation (electric field along the wall), 10.8 dB horizontal. A 45/45 double bounce: 10.8 dB vertical, 21.6 dB horizontal. So with vertical polarisation a corner costs only 3.3 dB more in reflection than a facing wall.
- **Corner against wall strength (modelled, geometric optics, tall walls, half-space reflection).** For a transmitter and receiver at one spot, the radar sits on the edge of the corner's double-reflected beam, which halves the field for each bounce order; the two orders (perpendicular wall first, or back wall first) share the same image point, so together they act like one full image source at T''. Compared with a facing back wall at the same depth seen head-on, a corner seen at 45 degrees is 3 dB further (path longer by the square root of 2) and loses the reflection difference above. Result: corner echo about 6.3 dB below the facing wall for concrete (permittivity 6), 6.6 dB for our sim's concrete (5.24), 7.3 dB for our sim's brick (3.91), with vertical polarisation; 17 to 21 dB below with horizontal. Front-wall transmission at 45 degrees costs a little more on top. So a T-junction should be one of the brightest interior echoes. Section 20 reports two or three spots on the y = 3.5 and 5.0 m walls about 25 dB above every other interior echo; check whether their x positions match the junctions (x = 4.0, 5.0, 6.5 m) or the door jambs. If they do, the corner cue is already in our data. A first look by eye at results/figures/e10_mirror.png (four sides, ground floor): the largest inner-wall cluster found sits on the y = 5.0 m wall from about x = 3.2 to 4.6 m, centred on the T-junction with the x = 4.0 m wall at (4.0, 5.0), which opens toward the north trucks. A door jamb at x = 4.8 m is also close, so treat this as a lead to measure.
- **Scatterers inside.** For a point P at (xp, yp) in a room, the leg from P to the radar can reflect off the wall at x0, and that mirror point does lie inside the house. The path radar, wall, P, wall, radar images at the full mirror point (2x0 minus xp, yp); its midpoint with P lies on the wall. The stronger one-bounce ghost (radar, P, wall, radar) images between P and its mirror. RISE separates these ghost types by angle of departure and angle of arrival.

### Every published approach found, with result and conditions

| Rank for us | Approach | Primary source | Result and conditions | Transfer to one side, concrete, 1 to 3 GHz |
|---|---|---|---|---|
| 1 | Corner (dihedral, trihedral) echoes at junctions, then join corners with Manhattan rules | Lagunas, Amin, Ahmad, Najar, SPIE 8717 (2013), corner dictionary after wall detection [search summary] https://orbilu.uni.lu/bitstream/10993/25004/1/SPIE_CS_paper.pdf ; same authors, IEEE GRSL 11(12):2193 (2014), oblique illumination strengthens corners and separates them from people [search summary] https://upcommons.upc.edu/entities/publication/d443646b-28db-469b-a4cb-2da193626231 | Simulated data only; corners mark the ends of parallel walls and locate perpendicular walls. No detection rate seen | Good: same band and geometry as ours. The far end of each perpendicular wall is a corner facing us |
| 1 (same family) | Two squinted positions on one side, back-projection, incoherent fusion, CFAR | Jia, Zhong, Liu, Guo, Sensors 16(9):1441 (2016) [read full] https://mdpi.com/1424-8220/16/9/1441 | CST simulation, 3 m by 3 m room, 10 cm walls, permittivity 6, Vivaldi 1 to 3 GHz, 460 and 770 MHz bandwidth, 2T8R array (2.25 m aperture), squint plus or minus 25 degrees: all 4 corners and 3 metal balls found; no position errors given; authors call it preliminary | Close to our band. Shows the outer corners from one side; inner T-junctions not tested |
| 1 (same family) | Structure-coupled sparse Bayesian learning: wall continuity plus corner extension, variational EM with GAMP | Yin, Zeng, Yang, Liao, Gong, PIERS 2024, doi 10.1109/PIERS62282.2024.10618659 [abstract only] https://pure.bit.edu.cn/en/publications/structure-coupled-variational-bayesian-method-for-building-layout | Real through-wall data; "walls and corners extracted accurately"; no numbers on the page | Good, and it gives a posterior variance per cell (item 45) |
| 1 (same family) | CWSNet: CNN wall and corner features, fused, transformer graph reasoning | Zhong, Ma, Zeng, Liu, Yang, IEEE SPL 33:703 (2026), doi 10.1109/LSP.2026.3654540 [abstract only] https://pure.bit.edu.cn/en/publications/cwsnet-a-building-layout-sensing-network-with-corner-and-wall-inf/ | Simulated and real data; better wall position and connectivity than earlier methods; no numbers on the page | Needs training data; useful once steps 3 to 5 produce corner maps |
| 1 (same family) | Wall-wall-floor trihedrals as graph nodes, walls as edges, minimum spanning tree with rules to reject targets inside | Chen, Jin, Lu, Zhou, EURASIP J. Adv. Signal Process. 2014:31, doi 10.1186/1687-6180-2014-31 [abstract only] https://api.crossref.org/works/10.1186/1687-6180-2014-31 ; earlier conference version with Zheng (IEEE) [search summary] | Anechoic chamber measurement supports the method; no numbers in the abstract. The conference version notes that a missed trihedral or a target inside changes the whole graph | Good fit for step 6: trihedrals are the strongest point echoes from a chest panel |
| 1 (same family) | Corner type from phase over a 2D array; polarisation null at grazing for dihedrals | US patent 9851439 [search summary] https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/9851439 | Dihedral: quadratic phase in azimuth, linear in elevation; trihedral: quadratic in both. No measured rates seen | Needs a panel with some height (item 37) |
| 2 | Mirror pairs of point echoes about a vertical line (static furniture, door jambs, corners and their ghosts) | No through-wall paper found. Nearest: image-source room geometry in acoustics, Dokmanic et al., PNAS 110(30):12186 (2013) [search summary] https://infoscience.epfl.ch/record/186657 | Acoustics: first-order echoes fix a convex polyhedral room uniquely from one sound source and a few microphones | Plausible; works for any static scatterer in a room, so it does not need people. Untested: assumed |
| 3 | Moving people as probes: their multipath ghosts mark reflectors, their paths mark free space | RISE, arXiv 2511.14019 [read full] https://arxiv.org/abs/2511.14019 | One static TI cascade radar (77 GHz), line of sight, 1.2 m high, 30 s walks, 11 rooms: Chamfer 16.0 cm, F1 83.6% at 15 cm (baseline EMT 39.1 cm, 63.4%). Ghost step alone: 32.3 cm, 73.4% | Only rooms with people. Moving or breathing people are separable from static clutter by Doppler, which is an advantage. Front wall loss and 1 to 3 GHz resolution untested |
| 3 (same family) | Moving-target ghosts recognised by a Hough transform on the range-Doppler map, no prior room geometry | Feng, De Greef, Rykunov, Sahli, Pollin, Bourdoux, IEEE TGRS 60 (2021/2022), doi 10.1109/TGRS.2021.3109381 [abstract only] https://www.aminer.cn/pub/6228460d5aee126c0f00341d/multipath-ghost-recognition-for-indoor-mimo-radar ; related imec patent US 12080060 claims joint target tracking and wall estimation [search summary] https://patents.google.com/patent/US12080060 | Indoor MIMO radar, line of sight; abstract gives no wall error | Same use as RISE; the Doppler line between a person and their ghost is a cheap test |
| 3 (same family) | Multipath model for targets behind a wall with known interior walls | Setlur, Amin, Ahmad, IEEE TGRS 49(10):4021 (2011) [search summary] https://dblp.dagstuhl.de/rec/journals/tgrs/SetlurAA11.html ; Leigsnering, Ahmad, Amin, Zoubir, IEEE TAES 50(2):920 (2014) [search summary] https://dblp.uni-trier.de/rec/journals/taes/LeigsneringAAZ14.html | Wall position errors make multipath exploitation fail completely; a joint wall-position and image estimate handles layout uncertainty (Leigsnering thesis, TU Darmstadt 2016) [search summary] https://tuprints.ulb.tu-darmstadt.de/5245/ | Use in reverse: fit wall positions so that ghosts collapse onto their targets |
| 3 (related) | Layout and target estimation around an L-shaped corner from second-order reflection times of arrival | "NLOS Building Layout and Target Estimation in an L-Shaped Corner with Complex Geometries", IEEE Trans. Instrum. Meas. 2025 (Tampere University) [search summary] https://researchportal.tuni.fi/en/publications/nlos-building-layout-and-target-estimation-in-an-l-shaped-corner-/ | No numbers seen; page refused automated access | Same second-order geometry as our corner cue, from outside a corner |
| 4 (older form) | Room-adjacency graph as a global constraint on floor plans from stand-off radar delays and wall penetration | Hickman and Krolik, IEEE TSP 57(5):1877 (2009) [abstract only] https://scholars.duke.edu/publication/781877 ; Krolik and Hickman, Asilomar 2007 [abstract only] https://scholars.duke.edu/individual/pub781889 | Theory and performance bounds; no measured result in the abstract | A rule-based prior that needs no training data |
| 4 | Learned completion from partial walls | RISE diffusion step (above); CWSNet | RISE: 32.3 to 19.8 cm Chamfer from adding the diffusion model, 16.3 cm with the free-space check | Gives plausible walls; must be labelled "guessed" |
| 5 | Analysis by synthesis with a ray tracer | Sionna RT, arXiv 2303.11103 [abstract only] https://arxiv.org/abs/2303.11103 | No layout-discovery result found | Our E5: loss falls only at the exact position (section 20); use discrete hypotheses |
| 6 | Combining two sides | Le, Dogaru, Nguyen, Ressler, IEEE TGRS 47(5):1409 (2009) [search summary] https://dblp.org/rec/journals/tgrs/LeDNR09 | Measured impulse SAR of an army barrack; two sides combined to get the interior layout | Out of scope for one side; it is the baseline we try to match |
| 6 (same family) | DARPA VisiBuilding: model-based 3D building deconvolution in heavy multipath, array moved around the outside | Baranoski, J. Franklin Institute 2008 overview, and patent US 8207886 [search summary] https://patentimages.storage.googleapis.com/97/78/f5/e81225b9ea1a4a/US8207886.pdf | No final results report found; the patent finds the floor plan by moving the array around the building | Confirms that the programme assumed access to several sides |
| 7 | Transmission shadow: a perpendicular wall dims echoes whose path crosses it | Our E9 shadow mode (section 20) | Two-sided links: 48% missed against 69%, blotchy, 69% ghosts | From one side, bistatic legs to the back-wall mirror cross perpendicular walls at an angle; a step of a few dB in back-wall strength marks x0. Weak, assumed |
| 8 | Diffuse backscatter from rough perpendicular faces | Degli-Esposti et al. IEEE TAP 2007 (lead in section 20, not checked this session) | No through-wall result found | Grazing-angle backscatter is weak; low gain |
| None | Squint or walking past the ends to see the perpendicular faces directly | Geometry above | Impossible for single bounces | Squint still raises corner echoes (Lagunas 2014; Jia 2016) |

**Ranked answer.** (1) Corner and trihedral echoes at the far ends of perpendicular walls, joined by Manhattan rules: largest expected gain, published support, works with no one inside. (2) Mirror pairs of static point echoes about x = x0: cheap to test on data we already have, no published radar result. (3) People and their ghosts: strong published result in line of sight, only where people are. (4) Prior-based completion, labelled as guessed. (5) Simulation check of each candidate wall. Lower: shadow and diffuse cues.

**Expected effect on our 23 to 26% (assumed).** On ground floor building 1 the missed perpendicular walls (x = 4.0, 6.5, 5.0 m) all end on parallel walls, so each should give a far-end corner. If corners plus Manhattan joining recover most perpendicular inner walls, one side could approach the two-opposite-side figure (layout A: 48% of cubes found on the ground floor, 59% on the first floor); reaching the four-side 77% and 92% would need the prior. These are guesses to measure.

### A corner imager to sit beside the mirror imager (modelled, new)

The mirror imager works because a flat wall has a known echo path for every pair. A 90 degree vertical corner at A = (ax, ay) has one too: reflecting the transmitter T through both walls gives T'' = (2ax minus tx, 2ay minus ty, tz), and the double-bounce path length is the distance from T'' to the receiver R, for any spacing between T and R, as long as both bounce points fall on real wall. For a wall-wall-floor trihedral the image is the full 3D point reflection, T''' = 2A minus T. So a corner image is a sum over pairs of the echo at that path length, with the front-wall delay per leg as in E10. Candidates only need testing along the parallel walls the mirror imager has already found, so the search is pairs times a 1D list of x0 values per wall: cheaper than E10 itself. This also fixes a problem with plain back-projection: our truck rows have transmitters and receivers up to 18 m apart, and for wide pairs the double bounce is shorter than the path via the corner point, so back-projection smears it.

### Predictions for our building 1 (from sim/building.py, south walk 3 m out, x from minus 3 to 15 m)

- Every ground-floor perpendicular wall has its far end on a parallel wall facing the walking side: x = 5.0 m meets y = 3.5 m at (5.0, 3.5); x = 4.0 and 6.5 m meet the north outer wall at (4.0, 8.0) and (6.5, 8.0). Seen from the north side the far ends are the other ends. So the corner cue exists for all three missed walls.
- View angle: (5.0, 3.5) is 6.5 m from the walk line, so a 45 degree view needs x = minus 1.5 or 11.5 m, both inside the walk. (4.0, 8.0) and (6.5, 8.0) are 11 m deep; a 45 degree view needs x = minus 7 to 17.5 m, outside the current walk, so they are seen at up to about 30 to 40 degrees only.
- Ray depth: the data were made with max_depth 5 (sim/e3_scene.py). The corner at (5.0, 3.5) needs 4 interactions (front wall in, two bounces, front wall out). The north corners need about 8 (two inner walls each way plus the front wall). If Sionna counts each refraction toward max_depth, which I have not checked, our current data cannot contain the north corners at all; one-side corner tests need depth 8 or more.

### Tests in our simulator

1. **CLEAN first** (no new physics): on the diffraction-on data `CLEW_SFX=DF`, run coherent CLEAN on the back-projection image (20, 50, 100 points), subtract, run E10 `fused`, report missed and ghosts against the 23 to 51% baseline. Plot the CLEAN points over the true plan and count how many sit within 15 cm of a T-junction, a wall end or a door jamb.
2. **Corner positions:** with one side only (layout of one truck), histogram CLEAN point x positions weighted by amplitude; peaks at the true perpendicular-wall x values are a pass. Repeat with the walk extended 0, 3 and 7 m past each end of the house and plot corner amplitude against view angle (prediction: peak near 45 degrees). Then draw a wall from each corner peak to the front wall or the nearest parallel wall in front, and score missed and ghosts.
3. **Polarisation:** rerun the one-side scene with vertical and horizontal antennas; compare corner amplitudes with the 10.8 against 21.6 dB prediction.
4. **Mirror pairs:** place 5 metal boxes in rooms; search CLEAN points for pairs at equal depth and vote for midpoints; compare with the true x0.
5. **Corner imager:** regenerate the south-side ground-floor data with max_depth 8, run the corner imager along y = 3.5, 5.0 and 8.0 m, and check for peaks at x = 5.0 on y = 3.5 and at x = 4.0 and 6.5 on y = 8.0. Compare peak height with and without a 1 m doorway cut at each junction (prediction: the doorway removes the peak).
6. **People:** move one box-shaped person along a path in a room (Sionna supports moving objects through repeated scenes), keep only the Doppler part, find person and ghost pairs, and locate the room's perpendicular walls.

**Far idea.** Seismic imaging has the same shape: a steep salt flank sends little primary reflection back to surface receivers, so it is imaged with "prism waves" that bounce once off the flank and once off a nearby flat layer. Dai and Schuster (SEG 2013) migrate prism waves by reverse time migration once the flat reflectors are put into the velocity model, without picking them by hand [search summary] https://www.slb.com/resource-library/technical-paper/se/seg-seg2013-414 . For us: put the parallel walls from step 4 into the forward model, then migrate the double bounces. Limit: prism waves are weaker than primaries, and they only image the flank where both bounces are lit, which for a 90 degree corner shrinks to the junction region.

## Item notes (29 to 46)

### 29. Outer wall permittivity and thickness
1. Method: the front-face echo amplitude, after calibration on a metal plate, gives the reflection coefficient and so the permittivity; the delay between front and back face echoes gives thickness = c times delay / (2 times square root of permittivity). Image-domain estimation for autofocus: Jin, Chen, Zhou, IEEE TGRS 51 (2013), named in a search result list [search summary], paper not opened. Reinforced walls: Nikolic et al., IEEE TAP 2009 [search summary].
2. Recent: deep networks on FDTD and measured through-wall data estimate thickness, permittivity profile and conductivity profile with up to 95%, 96% and 90% accuracy (arXiv 2602.11463) [search summary] https://arxiv.org/abs/2602.11463 .
3. Transfer: 1 GHz bandwidth gives 6.1 cm range resolution inside a wall of permittivity 6 (modelled: 15 cm divided by 2.45), so 20 cm faces separate. UAE hollow blocks have air cores, so the wall is layered, and a single permittivity is an approximation (see F_product.md item 69).
4. Cost: low; runs once per pass.
5. Test: Sionna front wall 20 and 25 cm, permittivity 4, 6, 8; estimate from the two face echoes; report error in cm and in permittivity.
Far idea: ground-penetrating radar uses common-midpoint velocity analysis from seismics: the back-face delay against transmitter-receiver offset gives the wave speed inside the wall. Limit: offsets on a chest panel (up to about 0.5 m) are only a few wall thicknesses.

### 30. Wall delay and refraction compensation
1. Method: trace each leg through the slab with Snell's law inside back-projection. Ahmad, Amin and Kassam, "Synthetic aperture beamformer for imaging through a dielectric wall", IEEE TAES 41(1):271 (2005), doi 10.1109/TAES.2005.1413761; it also studies the effect of errors in wall thickness and permittivity [search summary] https://repository.upenn.edu/ese_papers/40 . Refocusing through walls with SAR: Dehmollaian and Sarabandi, IEEE TGRS 46(6):1589 (2008) [search summary] https://dblp1.uni-trier.de/rec/journals/tgrs/DehmollaianS08.html .
2. Recent: Jia et al. 2016 note that their approximate (normal-incidence) compensation leaves residual focus errors [read full].
3. Transfer: an uncompensated 20 cm wall of permittivity 6 pushes everything 29 cm deeper (modelled: 0.2 m times (2.45 minus 1)). Our E10 already applies a per-leg delay.
4. Cost: small inside the GPU kernel.
5. Test: compare per-leg Snell paths against the normal-incidence delay for pairs at large squint; measure wall error on the far walls.

### 31. Mirror model limits
1. Method: Lagunas et al., J. Electronic Imaging 22(2) 2013 (used in E10).
2. Limits, modelled: (a) roughness: Rayleigh limit about 1.9 cm at 2 GHz (section 20); (b) a wall must be flat over about one Fresnel zone, radius = square root of (wavelength times range / 2) = 0.61 m at 5 m and 2 GHz, so wall pieces shorter than about 1.2 m or broken by doors give a weak mirror echo; (c) perpendicular faces are invisible (geometry above); (d) furniture against walls (wardrobes, kitchen units) breaks the mirror.
3. Transfer: keep the mirror imager for parallel walls only and hand everything point-like to CLEAN.
4. Cost: none.
5. Test: cut gaps of 0.5, 1 and 2 m into an inner wall and measure detection against gap length.

### 32 and 33. Corners and multipath
See the priority section above.

### 34. Point-echo removal (CLEAN, sparse, joint)
1. Method: CLEAN, Högbom, Astron. Astrophys. Suppl. 15:417 (1974), radio astronomy: find the brightest point in the image, subtract its response, repeat [search summary] https://www.aanda.org/articles/aa/pdf/2009/22/aa12148-09.pdf (Cornwell 2009 commentary); coherent CLEAN for microwave imaging: Tsao and Steinberg, IEEE TAP 36(4):543 (1988), doi 10.1109/8.1144 [search summary] https://scilit.com/publications/47e361b32496ae1e453f11e247921f99 .
2. Recent: classical CLEAN assumes isolated targets; variants for contiguous targets ("Sequence CLEAN", "Lean CLEAN") exist [search summary] https://impact.ornl.gov/en/publications/lean-clean-deconvolution-algorithm-for-radar-imaging-of-contiguou/ . Wall and corner dictionaries for sparse recovery: EURASIP JASP 2014, doi 10.1186/1687-6180-2014-100 [search summary].
3. Transfer: good, because our ghost source is point-like diffraction. Risk: CLEAN will also pick bright spots on walls; restrict it to points that focus for all antenna positions (a mirror spot moves with the antenna, a corner does not).
4. Cost: each iteration is one back-projection peak search plus one subtraction; 50 iterations on GPU are cheap.
5. Test: test 1 above.

### 35. Joint wall-and-corner models
1. Method: sparse dictionaries with wall and corner atoms (Lagunas et al. SPIE 2013).
2. Recent: structure-coupled SBL (Yin et al. PIERS 2024) [abstract only]; block-coupled SBL (J. Electronics and Information Technology, 2018) [search summary] https://jeit.ac.cn//cn/article/pdf/preview/10.11999/JEIT170719.pdf ; size-adaptive block-sparse with reweighted ADMM for UAV-borne through-wall radar (Zhong et al. 2026) [search summary] https://pure.bit.edu.cn/zh/publications/through-the-wall-radar-building-layout-reconstruction-with-size-a/ ; CWSNet graph reasoning [abstract only].
3. Transfer: good; BIT's group works on exactly this problem with real data.
4. Cost: SBL with GAMP is iterative but avoids matrix inversion.
5. Test: after steps 3 to 5, fit a Manhattan graph (walls as edges, corners as nodes) by minimum description length; compare with the plain threshold rules.

### 36. Compressive sensing
1. Method: Lagunas et al. JEI 2013; review: Amin and Ahmad (eds.), "Compressive sensing for through-the-wall radar imaging", J. Electronic Imaging 22(3):030901 (2013) [search summary] https://www.spiedigitallibrary.org/journals/Journal-of-Electronic-Imaging/volume-22/issue-3/030901/ .
2. Recent: no 2023 to 2026 result found in this pass.
3. Transfer: weak. A walking pass gives plenty of samples; our gap is angular coverage, which fewer samples cannot fix. Useful only to cut switching time for live frames.
4. Cost: solvers are slower than back-projection.
5. Test: drop 75% of positions at random and compare E10 output with and without L1 recovery.

### 37. 3D: floors, slabs, stairs
1. Method: 3D back-projection with a 2D aperture; slab heights from the floor-wall and ceiling-wall dihedrals of each parallel wall (these flip the y and z directions and keep x, so for each antenna the point straight ahead on the junction line returns: a line echo at slab height; modelled).
2. Recent: no through-wall slab or stair result found. Nearest: DimRad, a 77 to 81 GHz MIMO radar that finds consecutive stair corners in the open and estimates tread depth and riser height to about 1 cm after a small neural network (arXiv 2105.14634) [search summary] https://arxiv.org/abs/2105.14634 . It shows that stair edges are found as a row of corner points, which fits the CLEAN-then-sort pipeline.
3. Transfer: a chest panel 0.4 m tall gives elevation resolution of about 0.94 m at 5 m range (modelled: wavelength times range / (2 times height) at 2 GHz), too coarse for 20 cm slabs. Passes at two heights (item 27) or a car-mounted mast help. Stairs: each tread and riser is a small dihedral, so a flight facing the radar is a periodic retroreflector (17 cm risers, 28 cm treads give a comb in delay); assumed.
4. Cost: 3D grid is 60 times more voxels than one slice at 5 cm.
5. Test: add a slab and a stair flight to the Sionna villa; image with a 0.4 m and 1.2 m tall aperture; measure slab height error.

### 38. Learned reconstruction and sim-to-real
1. Method: encoder-decoder or diffusion models from radar images to wall maps.
2. Recent: RISE [read full]: 35,000 real floor plans turned into 2D skeletons, a virtual radar placed at random, only the first hit per ray kept, random boxes as objects, and three augmentations (random missing angular sectors, random rotation, random radial scaling). Two-stage diffusion (objects, then walls), then latent optimisation so that no wall crosses the people's tracks. Real result: 16 cm Chamfer, F1 83.6%. CWSNet uses simulated and real TWR data [abstract only]. Wall-and-object estimation with a DNN: arXiv 2111.04568 [search summary].
3. Transfer: train on the outputs of steps 3 to 6 (corner points, mirror lines) instead of raw echoes, which are far more sensitive to wall material. RISE shows that even a crude simulator works when the input is geometric.
4. Cost: generating 10,000 Sionna villas is GPU days; a geometric simulator like RISE's is minutes.
5. Test: 500 generated villas, train a small U-Net on E10 plus CLEAN maps, test on building 2.

### 39. Floor plan priors and UAE data
1. Datasets [search summary]: RPLAN about 80,000 plans (Asia); CubiCasa5K about 5,000 (Finland); Modified Swiss Dwellings 5,372 plans and 18.9k apartments (arXiv 2407.10121) https://arxiv.org/abs/2407.10121 ; ModRes from ResPlan (arXiv 2610.17178).
2. UAE: no public villa plan dataset found. A study of 30 government and 30 private Emirati villas notes that no systematic documentation of the contemporary villa type exists [search summary] https://cogitatiopress.com/urbanplanning/article/download/7775/3670 ; TU Delft thesis on Dubai housing (Arish, Barajeel, Sha'bi, modern villa) [search summary] https://repository.tudelft.nl/record/uuid:5d44e277-1f94-4dcb-91eb-95822579ac05 .
3. Transfer: the European and Asian apartment sets lack majlis, separate guest entries and service wings. Hand-digitise 50 to 100 public developer brochure plans and write a procedural generator from them.
4. Cost: a few days of digitising.
5. Test: train the prior on RPLAN and on the UAE generator; compare completion accuracy on held-out UAE-style villas.

### 40. Layout completion with honest labels
1. Method: occupancy grids with log-odds per cell (robotics SLAM; Thrun, Burgard, Fox, Probabilistic Robotics, not checked this session).
2. Recent: RISE rejects any completed wall that crosses a person's track; this free-space cue is honest evidence.
3. Proposal: three labels drawn differently on the iPad: seen (a direct echo), implied (corner plus Manhattan rule, evidence at one end), guessed (prior only). Score each label separately in simulation so the officer knows how often "guessed" walls are right.
4. Cost: small.
5. Test: per label, report the share of true wall cubes and of ghosts on buildings 1 and 2.

### 41. Doors and windows
1. Method: a door is a gap in a parallel wall plus two edge echoes (jambs) 0.8 to 1.0 m apart; metal frames make them strong. This turns our diffraction ghosts into door detections.
2. Recent: no through-wall door detection rate found in this pass.
3. Transfer: good; the iPad camera and ARKit can also map outside doors and windows directly, which the officer sees anyway.
4. Cost: small after CLEAN.
5. Test: pair CLEAN edge points 0.7 to 1.2 m apart on detected wall lines; score doors found against truth.

### 42. Windows as low-loss paths
1. Source: 3GPP TR 38.901 building penetration model, as reproduced in a 2017 overview (arXiv 1708.02557) [search summary] https://arxiv.org/abs/1708.02557 : standard multi-pane glass loss = 2 + 0.2 f dB, infrared-reflecting (IRR) glass 23 + 0.3 f dB, concrete 5 + 4 f dB, with f in GHz. Measurements at 6.75 and 16.95 GHz fit the model for clear glass (1.2 dB RMS error) and show it under-predicts IRR glass loss (arXiv 2405.01362) [search summary] https://arxiv.org/abs/2405.01362 .
2. At 2 GHz (modelled from those formulas): plain glass 2.4 dB, coated glass 23.6 dB, concrete 13 dB. So plain windows are about 10 dB better than concrete and coated glass is about 10 dB worse. Many UAE villas use coated glass for heat; this needs checking per house.
3. Transfer: weight legs through known windows, or avoid them when glass is coated. Window positions come from the iPad camera.
4. Cost: small.
5. Test: give the Sionna front wall two windows with each glass type; compare inner-wall detection behind them.

### 43. Differentiable ray tracing to refine the layout
1. Method: Sionna RT (arXiv 2303.11103) [abstract only].
2. Recent: material estimation by differentiable RT with a vision-language prior (arXiv 2601.18242); RF inverse rendering (arXiv 2604.07086) [abstract only, from alphaXiv list] https://arxiv.org/abs/2601.18242 .
3. Transfer: our E5 found the loss drops only at the true wall position. Reason (modelled): the echo phase wraps once each time the wall moves half a wavelength (7.5 cm at 2 GHz, since the path changes by twice the move), so a phase-sensitive loss has no slope beyond that. Fix: fit envelopes (magnitude after matched filtering) first, then phase; or test discrete add, remove and shift moves.
4. Cost: each Sionna forward run takes seconds to a minute on our machine.
5. Test: rerun E5 with an envelope loss from 20 cm away and check that it converges.

### 44. Real-time GPU imaging
1. Method: back-projection is one independent sum per voxel.
2. Ours: mirror imager 9.8 times faster than back-projection (measured). Published: Ralston, Charvat, Peabody (MIT Lincoln Laboratory, IEEE conference 2010): 2 to 4 GHz switched MIMO array, 2 W peak, range-migration imaging at 10.8 frames per second, 7.5 cm range resolution and 45 cm worst cross-range resolution, a person imaged behind 10 cm of solid concrete from about 6 m; a GPU version was benchmarked [read in part: abstract and system sections] https://archive.ll.mit.edu/mission/space/Real-time%20Through-wall%20Imaging.pdf .
3. Budget (modelled): a 20 by 10 by 3 m house at 5 cm is 4.8 million voxels; one new panel position with 128 pairs is 6 times 10^8 voxel-pair sums; at 20 positions per second and about 20 operations each, about 0.24 trillion operations per second, within an iPad-class GPU. Incremental update per position keeps latency low.
4. Cost: Metal kernel on iPad, or a laptop GPU in the car.
5. Test: time the current E10 kernel on the laptop GPU per position.

### 45. Per-voxel uncertainty
1. Methods: posterior variance from sparse Bayesian learning (Yin et al. 2024); spread of several diffusion samples (RISE notes outputs vary more with short tracks); log-odds occupancy.
2. Recent: no calibrated through-wall uncertainty result found.
3. Transfer: show probability per wall with the three labels of item 40.
4. Cost: several samples per frame for diffusion; SBL gives it free.
5. Test: calibration plot in simulation: walls shown at 70% should be real about 70% of the time.

### 46. Simulation to real walls
1. Known gaps: edge diffraction (our 23 to 51% ghosts), roughness, hollow block cores (layered, dispersive), rebar grids (frequency-selective), tiles and plaster, furniture against walls, metal (air conditioners, water tanks), antenna coupling, position error (B_motion.md).
2. Measured reference: Le, Dogaru, Nguyen, Ressler 2009 compared a measured army barrack with physical-optics ray tracing [search summary].
3. Transfer: CLEAN plus corner features should be less sensitive to wall material than raw amplitudes; assumed.
4. Cost: an FDTD run (gprMax, for example) of one hollow-block wall section is hours.
5. Test ladder: Sionna with diffraction and scattering, then FDTD of a hollow-block wall to get its true reflection and transmission, then one real wall with a lab radar.

## Gaps left by this pass

- No measured perpendicular-wall detection rate through a real wall was found. The CWSNet and Yin papers may have one; their full texts were not read.
- Lagunas et al. SPIE 2013 and GRSL 2014 were read only as search summaries (the university server's certificate failed, and an insecure download was refused).
- Whether Sionna RT 2.2.1 counts each refraction toward max_depth decides whether our depth-5 data can show corners behind inner walls. The PathSolver docs define max_depth only as "Maximum depth" and do not say how refractions count [read full] https://nvlabs.github.io/sionna/rt/api/paths_solvers.html . Test it on a toy scene before test 5: one metal plate behind 1, 2 and 3 thin slabs, max_depth 3, and see which paths survive.
- The corner imager and the mirror-pair vote are my proposals; I found no paper that tests either through a wall.
- Thrun, Burgard and Fox (occupancy grids) and Degli-Esposti et al. 2007 are cited from memory and need checking. The 3GPP glass formulas come from a secondary source, not the 3GPP document.
- The corner-against-wall estimate (6 to 8 dB) uses half-space Fresnel reflection; our sim walls are thin slabs, whose reflection swings with frequency, so test 5 should measure it directly.
