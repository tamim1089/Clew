# Edge echoes that draw fake walls at knee height: published methods and tests

Written 13 Dec 2026. "Read" means the full text, or the named sections, was read in this session. "Abstract" means only the abstract or a search summary was read. "Lead to verify" means the citation or number was not confirmed here; check it before it goes in the paper.

## Three things found while reading that change the ranking

1. The current simulation cannot show any frequency cue. Sionna RT computes each path coefficient at the carrier and holds it constant over the band (Sionna RT technical report v2.1, eq. 115 to 116, read). `sim/e3_scene.py` `cfr_from_paths` does the same at 3.2 GHz. So in our data the UTD factor 1/sqrt(k) of an edge keeps its 3.2 GHz value at all 401 tones.
2. All 11 walks on disk with diffraction on are single-polarisation V (`sim/walk.py`, POL default "V"). The dual-pol walks (`data/oneside/walk_A_bnd_dir_polVH*.npz`) sit at 1.1 to 2.2 m and have no diffraction flag, so they predate diffraction. A polarisation test needs one new VH knee walk.
3. Both named knee ghosts match known edges (modelled, my arithmetic; depth = half the two-way path minus 3 m):
   - Window lintel at z = 2.2 m on the facade, direct path: 0.35 m from h = 0.7 m, 0.45 m from h = 0.5 m. Seen: 0.38 m.
   - Boundary-wall top mirrored in the facade (radar, facade, wall top, facade, radar): 2.31 m from h = 0.7 m, 2.39 m from h = 0.5 m. Seen: 2.32 m.
   If these hold, both ghost families can be predicted from geometry we already have.

## Methods

### 1. Predict each edge's ghost from known geometry, mirror paths included
- Papers: Setlur, Negishi, Devroye, Erricolo, "Multipath exploitation in non-LOS urban synthetic aperture radar", IEEE J. Sel. Topics Signal Process. 8(1):137, 2014 [read in part: abstract, introduction, end of section III, section IV.D, start of section V; figures did not extract] https://devroye.lab.uic.edu/wp-content/uploads/sites/570/2019/10/Setlur_Negishi_2014.pdf . Setlur, Amin, Ahmad, IEEE TGRS 49(10):4021 to 4034, 2011 [abstract]. Leigsnering, Ahmad, Amin, Zoubir, IEEE TAES 50(2):920 to 939, 2014 [abstract] https://ieeexplore.ieee.org/document/6850192 , and Leigsnering's thesis [summary] https://tuprints.ulb.tu-darmstadt.de/5245/ .
- Mechanism: when the reflecting walls are known, each multipath echo lands at a spot that can be computed, so it can be mapped back or removed there. Setlur 2014 assumes known walls and specular paths. It leaves diffraction out (assumption e, and the end of section III) and says diffraction ghosts could be handled the same way if they are modelled first.
- Numbers: Setlur 2014 is simulation only: 1.8 GHz carrier, 12 sensors a quarter wavelength apart (source). With wrong wall positions the mapped paths no longer meet at one point, and they report an "uncertainty polygon" instead (section IV.D, appendix B). Leigsnering's thesis: errors in interior wall positions make the exploitation fail completely (summary).
- Needs: facade plane, boundary-wall position and height, sill and lintel heights with their x-spans, slab height. A few cm is enough, because this is a mask by depth, not a coherent subtraction. Our own ghost mask kept its result with a 1 cm or 10% wrong street-side model (`RECIPE.md`, simulated).
- Our test, under 1 hour, no simulation: list every horizontal edge and its facade mirror. For each row height h and x, predict the depth sqrt((y_e + 3)^2 + (z_e - h)^2) - 3, or half the sum of both legs for a bistatic pair, only inside each window's x-span for window edges. Drop knee dots within 0.10 m of a prediction. Keep every other dot, matched in the other row or not. Score ghosts and furniture kept on `walk_A_bnd_knee_dir_diffr.npz` and its villa B twin. First check, a few minutes: do the 0.38 m dots sit only inside window x-spans? Yes supports the lintel reading; no kills it.

### 2. Polarisation: an edge echo differs between H and V; a face does not
- Papers: Kouyoumjian and Pathak, "A uniform geometrical theory of diffraction for an edge in a perfectly conducting surface", Proc. IEEE 62(11):1448 to 1461, 1974 [not read: the NASA scan https://ntrs.nasa.gov/citations/19740020597 has no text layer; coefficients read in the Sionna report]. Aït Aoudia et al., "Sionna RT: Technical Report" v2.1, arXiv 2504.21719, appendix A.8 [read] https://arxiv.org/abs/2504.21719 , which implements Hashimoto, Zhang, Sarris, IEEE TAP 69(8):4816 to 4826, 2021 for dielectric wedges [not read]. Cloude and Pottier 1996 for the Pauli split, already used in `sim/lab/pauli.py`.
- Mechanism: a wedge diffracts E parallel to the edge (soft) and E perpendicular to it (hard) with different coefficients, D = D1 + D2 -/+ (D3 + D4) for a perfect conductor. Our horizontal edges run along the walk, so H-pol is the soft case and V-pol the hard case. A wall or a furniture face at normal incidence returns |HH| = |VV|, and a face-floor corner returns HH = -VV. So |VV/HH| of a single dot separates an edge from a face without a second row.
- Numbers, modelled (my calculation: Kouyoumjian and Pathak coefficients, transition functions set to 1, Luebbers lossy form, edges as half-planes as in the thin-slab scene, concrete εr 5.24 - 0.65j at 3.2 GHz), |VV/HH| at h = 0.3 to 0.7 m:
  - boundary-wall top: +24 to +27 dB as a perfect conductor, about +12 dB as concrete;
  - slab edge at 3.5 m: +13 to +16 dB;
  - lintel: -8 to -19 dB (H stronger);
  - sill: +2 to +11 dB, smallest at h = 0.7 m, where the radar is near the sill face's own mirror direction and the transition function matters.
  - A flat face gives 0 dB. I found no published through-wall result that uses this to remove edge echoes.
- Needs: dual-pol knee rows, or one VH simulation. The sign changes from edge to edge, so the rule is on |ratio| in dB. Switching the knee rows to one polarisation would not work.
- Our test: one background walk with POL=VH, DIFFRACTION=1, knee rows, villa A, run when the CPU is free. Then 30 to 60 min: per CFAR dot, 20 log10 |VV/HH| and the HH-VV phase; histograms for ghost dots against true furniture and wall dots; threshold set on villa A, scored on villa B.

### 3. Locate each edge from its moveout over all six heights (seismic diffraction kinematics)
- Papers: Znak and Gajewski, "Traveltime signature of 3-D edge diffractions exemplified by triple-square-root moveout", arXiv 2508.19187, 2025 [read: sections I to III and VII] https://arxiv.org/abs/2508.19187 . Klokov and Fomel, "Separation and imaging of seismic diffractions using migrated dip-angle gathers", Geophysics 77(6):S131 to S143, 2012 [summary]. Fomel 2002 and Fomel, Landa, Taner 2007, plane-wave destruction [cited by Znak and Gajewski; lead to verify].
- Mechanism: Znak and Gajewski show that a horizontal edge behaves like a reflector along its length and like a point diffractor (double-square-root moveout) across it. That is our case: along the walk the edge draws a straight line, like a wall; across row heights its range follows R(h) = sqrt(a^2 + (z_e - h)^2), while a vertical wall gives the same R at every row. Klokov and Fomel use the same shape difference in dip-angle gathers: a reflection is curved with an apex, a diffraction is flat; a hybrid Radon transform separates them.
- Numbers: theory and synthetic seismic data only (30 Hz Ricker wavelet, edge 500 m deep, Born modelling; simulated). No radar numbers.
- Needs: the same x positions seen from several heights. We have six rows from 0.3 to 3.4 m. Height resolution λR/(2L) is about 6 cm at 3.2 GHz, R = 4 m, L = 3.1 m (modelled), but the 1.5 m gap between 1.5 and 3.0 m will leave ambiguities.
- Our test, about 1 hour, no simulation: from the knee, chest and pole walks on disk (`walk_A_bnd_knee_dir_diffr.npz`, `walk_A_bnd_dir_diffr.npz`, `walk_A_bnd_mast_dir_diffr.npz`), take dot ranges per x and fit (a, z_e) by a Hough vote over R(h). An apex at y below 0.1 m, or z_e above 1.8 m, marks the family as an edge; mask its predicted knee depth as in method 1. This needs no facade survey and finds edges missing from the model.

### 4. Frequency slope (GTD exponent)
- Papers: Potter, Chiang, Carrière, Gerry, "A GTD-based parametric model for radar scattering", IEEE TAP 43(10):1058 to 1067, 1995 [abstract]. Potter and Moses, "Attributed scattering centers for SAR ATR", IEEE TIP 6(1):79 to 91, 1997 [abstract]. Gerry, Potter, Gupta, van der Merwe, IEEE TAP 47(7):1179 to 1188, 1999 [abstract]. The usual table of exponents per shape is a lead to verify; I did not find it in a primary source.
- Mechanism: each scattering centre's amplitude goes as (jf/fc)^α, and α depends on its shape. The UTD edge coefficient carries 1/sqrt(k) (Sionna report eq. 157 to 160, read), so relative to a large flat face an edge echo has 10 log10(3) = 4.8 dB less power at 4.8 GHz than at 1.6 GHz (modelled).
- Needs: real data, or a simulation run at two carriers. Our present data cannot show it (item 1 at the top).
- Test: image the 1.6 to 2.4 and 4.0 to 4.8 GHz sub-bands; per dot, take the power ratio minus the same ratio on nearby wall echoes, so the wall-loss slope cancels. Cheap on the first bench data, nothing to gain in the current simulation.

### 5. Subaperture product and coherence weighting
- Papers: Gennarelli and Soldovieri, "Multipath ghosts in radar imaging: physical insight and mitigation strategies", IEEE JSTARS 8(3):1078 to 1086, 2015 [abstract]. Gennarelli, Vivone, Braca, Soldovieri, Amin, IEEE GRSL 13(9):1226 to 1230, 2016 [abstract] https://dblp.dagstuhl.de/rec/journals/lgrs/GennarelliVBSA16.html . Liu, Kong et al., first-order multipath ghosts in MIMO through-wall imaging, phase coherence factor, 2025 [listing only, lead to verify] https://www.semanticscholar.org/paper/b13dac878476048789d02fda1e8796d8bcb57421 .
- Mechanism: ghosts move between subaperture images while real targets stay put, so a pixel-by-pixel product of subaperture images, or a coherence factor, cuts them. Their ghosts come from target-to-target interaction, analysed with physical optics on metal scatterers (2015 abstract).
- Fit: Clew already does both (coherence-factor gate; the row-to-row moveout test is a two-subaperture product in height). The 2016 abstract names the same weakness we see: the product also suppresses weak real returns. Low added gain.

### 6. Others, low value for this problem
- Wall-clutter spatial filtering and subspace projection (Yoon and Amin, IEEE TGRS 2009; Tivive, Bouzerdoum, Amin, IEEE TGRS 2015; both lead to verify): they remove echoes that keep the same range along the aperture. Our edge echoes do, but so do the interior walls we want. Rejected.
- Learned ghost removal: Esposito, Catapano, Ludeno, Soldovieri, Gennarelli, "A deep learning strategy for multipath ghosts filtering via microwave tomography", IEEE TGRS 2023 [abstract] https://iris.cnr.it/handle/20.500.14243/453336 . Needs a training set, and Sionna-trained weights may not carry over to real walls. More than an hour.
- Few-baseline tomography: Gini, Lombardini, Montanari, "Layover solution in multibaseline SAR interferometry", IEEE TAES 38(4):1344 to 1356, 2002 [abstract]; Pauciullo, Reale, De Maio, Fornaro, "Detection of double scatterers in SAR tomography", IEEE TGRS 2012 [abstract]. Two rows give two height samples, enough for at most one scatterer per cell. A sofa seen by one row gives nothing to compare. Useful only as the six-height fit of method 3.
- Coherent subtraction of a UTD-predicted edge echo: needs edge positions to a small part of the 6 cm wavelength at 4.8 GHz. Our own model subtraction lost most of its gain at 1 cm or 10% error (`RECIPE.md`, simulated). Not worth it.
- Ahmad, Zhang, Amin, "Three-dimensional wideband beamforming for imaging through a single wall", IEEE GRSL 5(2):176 to 179, 2008 [abstract]: height adds target discrimination. Supports method 3.

## Ranking by expected gain per hour of work

1. Geometry prediction with facade mirrors (method 1): under 1 hour, data on disk, no simulation. It changes the rule from "drop if the other row has no match" to "drop if an edge predicts it", so furniture seen by one row survives. The window x-span check confirms or kills it within minutes.
2. Polarisation ratio |VV/HH| (method 2): one background simulation plus under 1 hour. It is the only cue here that classifies a single dot on its own. Modelled contrast for concrete edges is 4 to 19 dB against 0 dB for faces. It also decides whether the knee rows need dual-pol antennas.
3. Six-height edge fit (method 3): about 1 hour, data on disk. It finds edges the model misses and removes the need for a facade survey; it overlaps with method 1.

Next after these: the frequency slope (method 4), free on bench data and blind in the present simulation.

## Reading record and gaps

- Read: Setlur et al. 2014 in part (sections listed under method 1); Sionna RT technical report v2.1, the diffraction parts of sections 1 and 3.1 to 3.3, and appendix A.6 and A.8; Znak and Gajewski 2025, sections I to III and VII.
- Not reachable: the Kouyoumjian and Pathak NASA scan (no text layer); ARL reports on DTIC (HTTP 403, as before); full texts of Klokov and Fomel 2012, Potter and Moses 1997, Gennarelli 2015 and 2016.
- The polarisation numbers are my own estimate from the published coefficients, not a published result. Sionna uses a different dielectric-wedge heuristic (Hashimoto 2021), so the VH walk is the real check.
- I found no 2023 to 2026 paper on edge-diffraction ghosts of static structures in through-wall imaging. Recent papers treat ghosts of moving targets (people) instead.
