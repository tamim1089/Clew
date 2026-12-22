# Seismic and medical imaging ideas for Clew (2026-12-22)

Labels: SOURCE = a paper says it. MODELLED = my own calculation or simulation run tonight. HYPOTHESIS = not tested.
All Clew numbers are simulated.

## The short answer

1. Marchenko imaging should not be built. It needs data we do not take, and the thing it removes is a small part of our false marks (MODELLED).
2. Short-lag spatial coherence (from ultrasound) was worse than amplitude on 6 villas in a quick test (MODELLED).
3. The one experiment worth running: add the standing places of the left-behind transmitter coherently, as ultrasound plane-wave compounding does. Expected gain is modest and unproven.

## Measured tonight (all simulated, quick scripts in the session scratchpad, no project file changed)

### A. How many false marks are bounces between facing walls?

Run of the project's `sim/lab/ghost_who.py` on the raw surface-spray dots. "Chance" is the same share for dots at random depths.

| Villa | False dots | Explained by bounces between inner walls | Chance |
|---|---|---|---|
| A (3.3 m) | 1051 | 6.5 % | 2.0 % |
| G21 | 1490 | 0.0 % | 2.6 % |
| G22 | 875 | 1.7 % | 2.7 % |
| G23 | 875 | 0.0 % | 2.2 % |
| G24 | 745 | 0.0 % | 2.0 % |

Facade and garden-wall round trips were at or below chance on all five villas (A: 4.8 % against 18.9 %).
So removing internal multiples could remove about 5 % of false dots at best, on villa A only. Limits: these are the raw dots, not the best rule behind the 21 % / 18 % result, and the script models only first-order bounces.

### B. Short-lag spatial coherence against amplitude, facing walls, pole walk

Area under the ROC curve of walls against empty depths, where 1 means full separation and 0.5 means chance. I used one untuned setting.

| Villa | Amplitude | Coherence |
|---|---|---|
| G21 | 0.937 | 0.895 |
| G22 | 0.967 | 0.942 |
| G23 | 0.659 | 0.589 |
| G24 | 0.533 | 0.516 |
| G25 | 0.677 | 0.621 |
| G26 | 0.779 | 0.617 |

Coherence scored lower than amplitude on all six villas, with the limit that I correlated neighbouring 5 cm reflection points, not the 8 receivers inside one panel. G21 to G26 are held-out villas; I looked at them once for this.

### C. Coherent against incoherent sum over 4 standing places (villa A, side walls)

| Data, facing wall | Incoherent AUC | Coherent AUC |
|---|---|---|
| line_Amix, 5 m | 0.502 | 0.559 |
| line_Amix, 12 m | 0.686 | 0.603 |
| line_Ahang, 5 m | 0.759 | 0.771 |
| line_Ahang, 12 m | 0.617 | 0.687 |

Better in 3 of 4, worse in 1. This is weak evidence. My "incoherent" score is a plain mean, not the project's frozen rule.

## A fact about our data that decides most of this

In the walk files every transmitter-receiver pair is 2.5 to 49 cm apart (one panel). Transmit positions are 0.4 m apart along 20.8 m (53 places). Heights are 2.6 and 2.85 m.
Marchenko and interferometry need the response between all source and receiver positions along the line, sampled about every half wavelength or finer (3 cm at 4.8 GHz). Our source spacing is about 13 times too coarse, and wide pairs are missing. The left-behind `line_*` files have wide pairs (1.5 to 14 m) but only 4 source places.

Scale: 3.2 GHz bandwidth gives 4.7 cm range resolution in air and about 2.1 cm in a wall with eps 5. A 0.2 m wall with eps 5 has a 3.0 ns two-way delay against 0.31 ns resolution, so both faces are separable. Wavelength runs from 18.7 cm to 6.2 cm.

## Ideas, one by one

### 1. Marchenko imaging

- Mechanism (SOURCE): it needs "single-sided ... reflection data" and "an estimation of the first wavefield event" from a virtual source to the surface receivers, which a smooth velocity model can give. It returns the full field, with all multiples, from a virtual source inside (Brackenhoff et al. 2019).
- Map to Clew: put a virtual source behind the facade and record it at the walk line.
- New inference: images free of ghosts from internal multiples.
- Where it breaks:

| Assumption (SOURCE) | For Clew |
|---|---|
| Lossless medium | FAILS for damp walls |
| Sources and receivers densely sampled, both offset directions, enough aperture | FAILS (see above) |
| Reflection data with wavelet removed, correct amplitude | unknown (easy in simulation, hard on hardware) |
| No surface-related multiples, or they are handled | unknown (garden wall and facade round trips) |
| First arrival from a smooth model | holds roughly; 0.2 m walls add under 1 m of delay path and we model them |
| Evanescent waves ignored | holds at room distances |

- Source tests of broken conditions (Brackenhoff 2019): doubling the source spacing past Nyquist adds noise, quadrupling it "produces a result that is unusable".
- Has it been applied to radar? Yes in 1D only, in the sources I found: Zhang, Slob and co-workers for electromagnetic data on layered models and a synthetic waveguide. Their dissipative version needs reflection and transmission from both sides of the medium (SOURCE), which we cannot have. I found no through-wall or field GPR imaging use. That is a search result, not proof that none exists.
- The plane-wave variant (Thorbecke et al. 2023) still needs the full measured reflection response and time windows around a direct arrival (SOURCE).
- Verdict: do not build. MODELLED test A says the gain would be small even if it could run.

### 2. Prism (duplex) wave migration

- Mechanism (SOURCE, Dai and Schuster 2013): prism waves are doubly scattered waves that reach vertical faces that primaries do not. They first image the flat reflector, use that image as the reflector model, and migrate the double bounce separately. They report strong artifacts copied from the first image, and double the cost.
- Map: facing wall = flat reflector, side wall = salt flank.
- New inference: none that we lack. `duplex_map.py` with `radar_rows.py` already does this, and the radar's own facing-wall depths gave found 0.557 against 0.570 with true depths (GATES_leftbehind.md, 21:05).
- Note: with the two antennas together, the double bounce only returns from the corner. The side wall face needs the separated unit.
- Assumptions: flat mirror-like walls (holds in the simulator, unknown in a real house); the base reflector is imaged (FAILS where facing walls are not found).

### 3. Seismic interferometry, virtual source (Bakulin and Calvert)

- Mechanism (SOURCE, Wapenaar et al. 2010): cross-correlate what two receivers record, sum over sources, and get the response as if one receiver were a source. Bakulin and Calvert put receivers in a borehole below the messy overburden, so its velocities are not needed. One-sided illumination leaves artifacts. The plain method assumes no losses.
- Map: it would need radar units inside the house.
- New inference: none from the street. FAILS.

### 4. Full waveform inversion

- Mechanism (SOURCE, Operto et al. 2022 review): change the model until simulated data fit measured data. It cycle-skips when the start model mispredicts by more than half a period.
- Map: our start model has no inner walls. At 1.6 GHz half a period is 0.31 ns, about 4 cm of path inside an eps 5 wall (MODELLED). Unknown inner walls miss by far more.
- Assumptions: low frequencies or a good start model (FAILS); one-sided data give enough angles (FAILS for side walls).
- A radar paper on full-wave correction through walls (Watson et al. 2024, I read the introduction) takes the wall as approximately known.
- Verdict: only as a last fit of a few parameters, which the project's E5 step already tried.

### 5. Multipath exploitation with known geometry (radar, close to seismic mirror imaging)

- Mechanism (SOURCE, Setlur et al. 2014): treat bounce paths off known walls as extra views of a hidden target.
- Where it breaks (SOURCE): it "requires fairly accurate estimates of the geometry". We have no plan of the house.

### 6. Short-lag spatial coherence (ultrasound)

- Mechanism (SOURCE, Lediju et al. 2011): the image is the similarity of echoes on neighbouring elements, not their strength. It cuts clutter but "inability to detect point-like targets".
- Verdict: lost to amplitude in test B. The project already uses a coherence factor. Kill for facing walls. An element-by-element version inside the panel is still untested (HYPOTHESIS, low priority). It would likely lose corners.

### 7. Coherent plane-wave compounding (ultrasound)

- Mechanism (SOURCE, abstract only, Montaldo et al. 2009): add the complex images from several transmissions before taking the strength; fewer shots then reach the quality of focused imaging.
- Map: each standing place of the left-behind unit is one transmission. Today the places are scored separately and added in dB.
- New inference: with N places lighting a wall spot, noise falls by up to N instead of about the square root of N, and clutter that differs between places cancels (HYPOTHESIS for our geometry).
- Assumptions: phase stable between places (holds in simulation, unknown in hardware); delay error well under an eighth of a wavelength, about 1 cm (unknown); the wall's reflection phase does not change much with angle (unknown).

### 8. Synthetic aperture focusing and limited-aperture tomography

- Focusing is what our imagers already do. No new inference.
- Transmission tomography needs receivers on other sides. FAILS from one street. I read no tomography paper tonight.

## The one experiment for tonight: coherent compounding of standing places

Data: `line_*.npz` files (H[pair, freq] with positions) at the 21 standing places, 3.0 and 3.4 m. This laptop holds only 4-place files for villa A. The 21-place files must be on PC 1 or be traced again (about 1.5 minutes per simple villa, estimated from the log times).

Steps:
1. In `duplex_map.votes`, keep the complex sum `a` for each standing place and turn side instead of dB only.
2. Score three statistics per wall spot: today's rule, coherent |sum of a|^2 / sum of weights, and coherent times a coherence factor across places.
3. Set the threshold on villas A and B only. Freeze it. Run G1 to G20 once, then hard A and B.
4. Repeat with 1 cm rms position error.

Expected (HYPOTHESIS): found rises from 0.557 by a few points at the same ghost share of about 0.10. The bigger hope is hard villa B, today 0 found, where the wall is under noise and clutter.

Success: found at least 0.62 with ghost at most 0.10, or a true wall on hard villa B.

What kills it:
- On A and B the coherent sum finds no more wall at the same false share.
- Phases at true wall spots do not agree across places better than at empty spots.
- The gain disappears with 1 cm position error. Then it is useless on hardware.

It will not help facing walls, doors or people.

## Sources read (all 2026-12-22)

"Sections" means I read the relevant parts past the abstract, not the whole paper.

| Source | Read | Link |
|---|---|---|
| Brackenhoff, Thorbecke, Wapenaar, Virtual sources and receivers in the real Earth, 2019 | [sections] | https://arxiv.org/pdf/1901.03566 |
| Thorbecke et al., Marchenko plane-wave algorithm, 2023 | [sections] | https://arxiv.org/pdf/2305.17639 |
| Zhang, Slob, van der Neut, Staring, Wapenaar, EM Marchenko imaging in 1D for dissipative media, 2016 | [full] | https://pure.tudelft.nl/ws/portalfiles/portal/9396594/Seg_16d.pdf |
| Singh et al., Accounting for free-surface multiples in Marchenko imaging, 2017 | [sections] | https://pure.tudelft.nl/ws/portalfiles/portal/9367008/geo_17b.pdf |
| Dai, Schuster, Reverse time migration of prism waves, SEG 2013 | [sections, most of it] | https://csim.kaust.edu.sa/files/report/13_seg/Seg_13-Wei.pdf |
| Wapenaar, Slob, Snieder, Curtis, Tutorial on seismic interferometry part 2, 2010 | [sections] | https://www.pure.ed.ac.uk/ws/files/8259079/PDF_Wapenaar_Slob2010.pdf |
| Lediju et al., Short-lag spatial coherence, 2011 | [sections] | https://pmc.ncbi.nlm.nih.gov/articles/PMC3172134/ |
| Setlur et al., Multipath exploitation in non-LOS urban SAR, 2014 | [sections] | https://devroye.lab.uic.edu/wp-content/uploads/sites/570/2019/10/Setlur_Negishi_2014.pdf |
| Operto et al., FWI beyond the Born approximation, 2022 | [introduction and search hits] | https://arxiv.org/pdf/2212.10141 |
| Watson, Andre, Lionheart, Full-wave through-wall effects in multi-static SAR, 2024 | [introduction] | https://arxiv.org/pdf/2403.10354 |
| Zhang, Slob, EM Marchenko multiple elimination, IWAGPR 2017 | [abstract] | https://repository.tudelft.nl/record/uuid:a2cd3bbc-eaac-4c4f-9ffd-2d87e1010df0 |
| Montaldo et al., Coherent plane-wave compounding, 2009 | [abstract, from a search summary] | https://pubmed.ncbi.nlm.nih.gov/19411209/ |
| Dai, thesis page on prism waves | [full page] | https://csim.kaust.edu.sa/files/Theses/Wei.Dai/utah_thesis/node7.html |

Not opened: Marmalyevskyy et al. 2005 (I saw only summaries of it in other documents), Bakulin and Calvert 2006 (used through the Wapenaar tutorial).

## Links that did not load

- https://old.cseg.ca/assets/files/resources/abstracts/2007/183S0131.pdf (duplex waves, timed out)
- https://pulselab.jhu.edu/wp-content/uploads/2016/01/Lediju_SLSC.pdf (403)
- https://pmc.ncbi.nlm.nih.gov/articles/PMC3172134/ (robot check on plain fetch; loaded in a headless Brave without logins)
