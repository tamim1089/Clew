# Clew pipeline: from the hardware to buy to the 3D model of the inside

Date: 2026-12-12. Scope: one person walks one side of a furnished UAE villa with a radar panel (chest, knee and pole rows, 1.6 to 4.8 GHz, 401 tones, 8 TX x 16 RX). The iPad is out of scope.

How to read this file.
- Every number is tagged: (simulated), (modelled), (measured), (source), (estimate). Numbers come from the 20 audit files in this folder. I did not re-run any of them for this file.
- Item ids are written as file number and id, for example 05-B004 means 05_hardware-architecture.md item B004.
- Many audit sources were search summaries, not full texts. Where an audit says so, the claim here keeps that status.
- No real measurement of a built panel exists in this repo. Every result in results/oneside is simulated (16-B001).

Spine of the argument: today's headline numbers (side walls 28 to 33% found, 61 to 67% ghosts, people 12/12 standing, 46 false blobs per scan, all simulated) rest on a simulator that is kinder than the real world in at least ten ways, and on scoring that is kinder than the simulator. The order of work is: make the scoring honest, make the simulator hostile in the ways the audits list, then choose hardware that survives that simulator.

---

## 1. The pipeline, stage by stage

### Stage 0. Legal frame and what to buy

- Method: settle the legal frame before power numbers. Write to TDRA about three things: the 3 m stand-off, how the "undesired emissions" table applies to an air-coupled device, and chirp measurement. Pick one waveform and compute its legal duty with EN 302 066 Annex C (C.3, C.4). Start the band at 1.612 GHz, and keep a 1.99 to 4.8 GHz case as the FCC reference (47 CFR 15.510 starts at 1990 MHz, summary only).
- Hardware profiles to simulate, each with floor, power, parallel RX and sweep time: (a) LibreVNA, bench only, one RX port, a full 8x16x401 cycle takes 5.1 s (modelled, 05-B003); (b) SDR; (c) custom FMCW panel. Three rows of 8 TX plus 16 RX are 72 antennas, about USD 14,400 (estimate, 05-B006), not 24.
- Source: MIT Lincoln Laboratory 2 to 4 GHz range-gated FMCW radar (Ralston, Charvat, Peabody 2010, read in part by audits 05 and 13); ETSI EN 302 066 V2.2.1 Annex A and C (full text, audit 04); TDRA UWB and SRD Regulations V4.0 clause 4.5.
- Blocked by: 04-B001 (WPR must work within 1 m of the wall per Annex A, Clew walks at 3 m), 04-B002, 04-B003, 04-B004 (tones at 1600 and 1608 MHz sit in the RNSS band, about 19 dB over the line limit, modelled), 04-B005 (tone-major order is 4.3 dB over the mean limit, modelled), 05-B006, 05-B007 (bench power is 36 dB above the UAE peak limit), 05-B009, 19-B005, 19-B006, 20-B004, 20-B005.

### Stage 1. Waveform and RF front end

- Method: choose stepped tones or FMCW once, then synthesise the beat signal in the simulator from the Sionna channel (nonlinearity, IF filter, ADC rate). Keep an ungated low-gain path beside the range-gated path, because the facade echo is the position ruler. LNA at each RX element before the switch (MIT design). One clock and SYNC for all 16 ADC channels.
- Source: MIT LL paper (range gate, LNA per element, 16-bit ADC); TI LMX2595 datasheet SNAS736C (full text, audit 05); ADC3660 datasheet (full text, audit 05).
- Blocked by: 05-B004 (LMX2595 cannot ramp 1.6 to 4.8 GHz in one chirp; ramp example is 7.5 to 15 GHz), 04-B007, 13-B016, 20-B002, 05-B008, 05-B010 (ADC3660 is dual channel, 16 coherent RX need 8 chips), 05-B013 to 05-B015, 05-B012.

### Stage 2. Array

- Method: freeze the mechanical layout first (element, pitch, fin orientation, depth). Rebuild antennas() from real positions with per-pair timing. Check array factor in free space against theory, then re-run the villa with that element. Measure one bench pair on a metal plate before buying all elements.
- Source: Lincoln Lab Vivaldi array measured on a metal pipe (A_hardware.md citation, not re-read by audit 06); TI SWRA554 for TDM-MIMO virtual array spacing (full text, audit 06); Amador et al., Sensors 24(20):6536 (partial full text).
- Blocked by: 06-B001 (sim array is not the designed array), 06-B002 (16 RX at 6 cm pitch is 48 cm, panel is 45 cm), 06-B003 (sim pitch 5 cm, hardware 6 cm), 06-B004, 06-B006 (phase centre moves with frequency; bound 1.3 range cells, estimate), 06-B007, 06-B008, 05-B005 (Sevskiy Vivaldi is 180 mm wide), 16-B007.

### Stage 3. Acquisition and timing

- Method: every pair gets a time stamp and a pose. Burst under 5 ms per TX so the panel moves under lambda/10 (6 mm at 4.8 GHz, modelled, 07-B001). Dead time (PLL lock, switching) goes into the energy budget. One energy budget shared by all rows on the panel, with receive parallelism as one named parameter.
- Source: TI SWRA554 (Doppler correction for TDM-MIMO); WiTrack (Adib et al., NSDI 2014, full text, audit 11) for short frames.
- Blocked by: 07-B001, 07-B002, 05-B001, 05-B002, 05-B003, 05-B011 (panel moves 9.6 mm, 74 degrees at 3.2 GHz, inside an 8-TX cycle, modelled), 04-B008 (3.0 to 4.8 dB too optimistic), 04-B009, 04-B010 (real dwell about 4 us per tone against 739 us in the model), 04-B011, 06-B017, 08-B004, 12-B016, 13-B015, 15-B006, 15-B007, 17-B001, 17-B005, 18-B009, 20-B001, 20-B003.

### Stage 4. Calibration

- Method: three steps. (1) Factory bench: switch and cable delays, H/V balance on a plate, phase centres. (2) Pre-walk known-target solve of per-TX and per-RX delay, gain, phase (per-pair regularised division from a pole, MIT LL section IV-G, but at 5 to 7 m or with a near-field pole model, because 3 m is inside 2D^2/lambda = 4.3 m at 3.2 GHz, modelled). (3) Per-sweep reference path and temperature log.
- Source: MIT LL calibration matrix (full text read by audit 13); NIST IR 6055 for material coupons.
- Blocked by: 13-B001 to 13-B007, 13-B010, 13-B018, 05-B013, 06-B009, 06-B015, 19-B009 (heat moves phase 7.69 degrees per mm, modelled).

### Stage 5. Motion and pose

- Method: error budget first (random line-of-sight error under 6 mm rms at 3 GHz, modelled, 07 best method). Use the facade first-surface echo phase as the y ruler inside a fused pose filter (IMU plus camera or lidar), then a near-field geometric autofocus per 2.5 m stretch with a corner-brightening guard. One shared 6-DOF motion model for every lab script, scored as perfect, uncorrected and corrected paths on villa A and a held-out villa.
- Source: Sandia SAR motion report and PGA (Jakowatz, Wahl, IEEE TAES 1994, abstracts only); handheld mmWave work (IFNet, mmSight, CompenSAR, summaries only). These are leads, not read.
- Blocked by: 07-B003 to 07-B012, 07-B018, 07-B019, 07-B021, 08-B007, 08-B012, 08-B013, 06-B012, 06-B013, 19-B010 (1 degree tilt of a 5 m pole is 8.7 cm, modelled), 11-B011, 17-B004.

### Stage 6. Imaging of facing walls

- Method: keep the mirror imager as the fast path. Add layer stripping: put found interior walls into walls_known and re-image deeper. Hann taper in x. CLEAN-style removal of point targets before wall imaging. Estimate wall delay and loss from the data instead of reading them from villa.py.
- Source: MIT LL range migration with Stolt transform (partial read, audit 08); Setlur et al. 2011/2014 (read in part, audit 10).
- Blocked by: 08-B005, 17-B006, 08-B017, 12-B011, 12-B013, 14-B006, 14-B007, 16-B014, 18-B014, 18-B015, 20-B014.

### Stage 7. Surface spray and ghost removal

- Method: predict and subtract multiples from known planes at every height (image-source prediction): repeat-echo filter orders 1 to 3, street-side mask, floor-bounce and ceiling-bounce copies, with the gap estimated from the facade echo autocorrelation. Treat the coherence gate as a sidelobe stage only and noise-normalise it.
- Source: Setlur 2011/2014 (map ghosts through known walls); Leigsnering 2014 (multipath in a sparse model); Verschuur 1992 seismic multiple prediction (summaries only, audit 12).
- Blocked by: 12-B001 to 12-B011, 12-B015, 08-B006, 08-B009, 08-B019, 18-B008.

### Stage 8. Layout inference (walls, rooms, doors)

- Method: keep the plan search but calibrate it. Per-wall complexity prior, depth likelihood that is Gaussian, effective sample count along x, door as a wall with weaker echo in a second stage. Always print the true plan's score next to the chosen plan. Compare to a Hough baseline and to a dictionary solver on the same data.
- Source: Villanova group wall and corner dictionaries (Amin, Ahmad, Lagunas; summary only, audits 09, 16).
- Blocked by: 09-B001 to 09-B010, 09-B016, 09-B017, 09-B019, 09-B020, 09-B023, 16-B015.

### Stage 9. Side walls and corners

- Method: polarimetric (Pauli) corner detection with a measured H/V calibration, wide-beam dual-pol element, walk 10 to 15 m past each house end, pool even-bounce energy along y per x instead of per-cell thresholds, then draw walls from corner columns and door jambs.
- Source: Cloude and Pottier (citation only); Setlur 2014; Lagunas, Amin, Ahmad (summary).
- Blocked by: 10-B001 to 10-B015, 13-B004, 06-B015.

### Stage 10. People

- Method: WiTrack chain. Difference short consecutive frames at several lags (0.1, 1, 5 s), bottom contour, jump rejection, Kalman tracker with an M-of-N rule. Threshold from a Gumbel tail fitted to at least 100 empty maxima through the same pipeline. Curved bodies with time-varying breathing. Classify by RCS, height extent, Doppler spread and size, with an "unsure" output.
- Source: WiTrack, Adib et al., NSDI 2014 (full text read, audit 11): median error 13.1, 10.25, 21.0 cm through a wall (measured, source). Wi-Vi (summary).
- Blocked by: 11-B001 to 11-B015, 08-B001 to 08-B003, 08-B007, 08-B014, 14-B001 to 14-B004, 14-B017, 14-B019, 14-B020, 16-B009 to 16-B011, 17-B007, 19-B013 to 19-B015.

### Stage 11. The 3D model of the inside, with an unknown map

- Method: build the model from stages 6 to 10, and draw a per-voxel detection-probability map so every weak area shows as hatched unknown, never as empty. Flag any cell whose path could wrap past 37.47 m (modelled). Report found walls per wall, with counts, not one blended percentage.
- Source: NIJ best practices NCJ 245746 (full text read, audit 19): do not move the device while scanning; metal and rebar block.
- Blocked by: 19-B002, 19-B007, 12-B015, 17-B003, 14-B010, 15-B015 of 02 is not a link, ignore; the stairwell hole is 08-B015.

### Stage 12. Validation, gates, real time

- Method: one gate per X-test with a pass mark from a simulated twin of the same bench scene. Gate values computed from runs. Code hash, villa hash, seeds, rays, tone count stored in every data file. Live path timed from data end to painted frame, p95 over at least 300 stretches on a named CPU.
- Source: audit 14 and 15 methods (no outside source opened by either); MIT LL staged build-up from free space to wall (slide 8, audit 16).
- Blocked by: 14-B001 to 14-B020, 15-B001 to 15-B018, 17-B002, 20-B006, 20-B007, 20-B009, 20-B013.

---

## 2. The 40 fixes to do first

Ranked by how much each changes what the system can read inside a real building per hour of work. Rank 1 to 12 are mostly small code edits that change what we are allowed to believe. Rank 13 onward are larger builds. Effort tags are my estimates.

1. Honest scoring (hours). Report facing and side walls separately with counts; one tolerance with an in-between class; score each height against truth at that height; count real wall edges and back-wall copies as edge class, not ghost; hits need 3D match with decoys and a random-position baseline. 14-B010, 14-B011, 14-B013, 14-B019, 17-B003, 17-B013, 17-B023, 12-B009, 12-B010, 08-B002, 11-B006, 09-B001.
2. Measured false alarm and a real threshold (hours). Run at least 200 empty scans, fresh seed, same pipeline, drifting clutter; report blobs per scan with a Clopper-Pearson bound; fit a Gumbel tail or per-voxel CFAR instead of the 95th percentile of 12 maxima; calibrate on A versus a re-traced empty scene, not A plus noise. 11-B001, 11-B002, 11-B003, 14-B001, 14-B002, 14-B003, 14-B020, 15-B016, 20-B008, 08-B003, 10-B012.
3. Turn the solver on correctly (hours). Pass diffraction=True and edge_diffraction=True and record both; add diffuse scattering sweep S = 0, 0.2, 0.4; deterministic solver with fixed seed; ray-count (2e4, 1e5, 4e5) and depth (8, 10, 12) convergence on one window. 01-B001, 01-B002, 01-B009, 01-B010, 01-B011, 10-B008, 10-B011, 03-B016, 12-B005, 18-B003, 11-B015, 01-B012.
4. Gate ledger from runs, not literals (hours). Compute false_alarm_empty, edge_diffraction flags and first_floor_found from data; store code and villa hashes; m3 gate reads per-villa rows; list which gates have no file. 17-B002, 20-B006, 20-B007, 20-B009, 14-B001.
5. One parameter for receive parallelism and a hardware profile object (hours). Run every headline per profile: 1 chain costs 12.0 dB, 4 chains 6.0 dB (modelled). 05-B001, 05-B002, 20-B001, 13-B014, 04-B009.
6. Energy budget split across rows and dead time (hours). Divide PAIR_S_PER_M by simultaneous rows; add dead-time fraction; per-tone dwell weight in the upper band. 04-B008, 04-B010, 17-B001, 07-B002, 04-B006.
7. Motion during the sweep and TDM cycle (a day). Per-tone and per-pair pose in walk data and imager; sweep time 1 to 400 ms test, peak loss under 1 dB at the chosen time. 07-B001, 05-B003, 05-B011, 06-B017, 08-B004, 12-B016, 13-B015, 15-B006, 17-B005, 18-B009, 20-B003, 04-B011.
8. Frequency-dependent amplitude and materials (a day). Trace at 5 centre frequencies with per-frequency materials, or apply a modelled tilt: free-space 9.5 dB between 1.6 and 4.8 GHz, wall tilt about 14 dB over four crossings (modelled). 01-B003, 01-B008, 03-B003, 06-B005, 17-B012, 18-B004, 04-B015.
9. Door leaves, frames and curtains (a day). Wood and steel leaves at 0, 50, 100% open; aluminium frames; curtain layer. 01-B004, 01-B013, 02-B002, 03-B007, 18-B005.
10. Apply the repeat filter and street-side mask to the spray, with the gap estimated (hours). In spray_A_cf0.3.bin, 82% of chest-height ghost dots sit at predicted repeat depths (simulated, 12-B001). 12-B001, 12-B002, 12-B004, 12-B008, 09-B017, 09-B020.
11. Layer stripping for interior walls (hours). 0.1 m block shifts deeper walls 0.087 m each (calculated), above the 0.10 m hit tolerance. 08-B005, 17-B006, 08-B015.
12. Twenty procedural held-out villas with off-grid depths, own furniture, frozen grammar, locked test split (a day or two). 14-B005, 14-B008, 09-B004, 09-B009, 17-B008, 17-B009, 20-B009, 20-B010, 02-B020, 02-B021, 15-B008 is not needed here.
13. Remove the inverse crime (hours). Perturb wall thickness 3 cm and eps 20% per trial, inject slab delay after tracing with a different thickness, then build the facade estimator. 14-B006, 14-B007, 18-B015, 16-B014, 20-B014, 18-B014.
14. Slab loss bracket (hours). Carry 17 dB (ITU, modelled) and 51 dB (NIST C88H at 3.2 GHz, measured, 03-B001) one way; print per-target two-way budget. Two-way with NIST is 2 x (13.7 + 51) = 129 dB (modelled, 03-B011). 03-B001, 03-B010, 03-B011, 16-B006, 14-B016.
15. Curved, moving people and a cat (a day). Ellipsoid or capsule parts, chest patch moves, breathing as a time sinusoid, scatter coefficient 0.5; several placements and ray seeds. 01-B005, 11-B007, 11-B013, 03-B012, 18-B002, 18-B011, 16-B011, 14-B004.
16. Calibrate the RCS estimator (hours). A 0 dBsm point target must come back within 3 dB; reject any value above +30 dBsm (today: human 16.4, cat 162.9 dBsm, simulated). Use apparent RCS at range, since body is in the near field. 08-B001, 11-B005, 18-B001, 18-B010, 14-B017, 13-B018.
17. Real-villa model spec (section 4). 02-B001 to 02-B009, 02-B016, 02-B020.
18. Rebuild the simulated array to the designed layout and real pitch (a day). 06-B001, 06-B002, 06-B003, 16-B007, 05-B005.
19. Wideband element with real pattern, front-to-back sweep 30, 20, 15, 10 dB, torso behind the panel (a day, needs full-wave). 06-B004, 06-B007, 06-B008, 04-B015, 10-B010.
20. Floor-bounce and ceiling-bounce copy prediction (a day). 12-B006, 12-B007, 08-B006, 08-B009, 02-B005.
21. CLEAN point removal, Hann taper, noise-normalised coherence gate (hours). 12-B011, 12-B013, 08-B019, 12-B002.
22. Per-channel gain, phase and delay errors plus a solver (a day). 10 deg rms phase error leaves a -54 dB floor, 1 dB gain error -57.5 dB (modelled), against side walls 23 to 70 dB under the facade. 13-B002, 13-B003, 13-B006, 13-B010, 05-B013.
23. Real coupling and ADC dynamic range (a day). Coupling to 3 m of path and no hard 1 m gate; quantiser with ENOB 10 to 16; clip. 13-B001, 17-B011, 16-B003, 04-B013, 05-B012, 04-B012, 16-B002, 09-B? none.
24. 6-DOF pose error in all scripts (a day). 07-B004, 07-B005, 07-B006, 07-B008, 07-B012, 07-B011, 08-B012, 11-B011, 17-B004.
25. Pole tilt, sway and a pose-sensor spec (a day plus bench). 06-B013, 07-B010, 19-B010, 07-B003, 07-B018, 07-B019, 06-B012.
26. Autofocus from the facade echo, ruler independent of a boundary wall (two days). 07-B007, 07-B009, 08-B013, 10-B015.
27. Pick the waveform and fix the chirp plan (decision plus bench). 05-B004, 04-B007, 13-B016, 20-B002, 05-B008, 05-B009.
28. People chain: short-lag differencing, breathing, bottom contour, Kalman, M-of-N (two days). 11-B008, 11-B009, 11-B010, 11-B012, 16-B009, 16-B010, 08-B007, 13-B005, 13-B006.
29. Class rule with "unsure" and a confusion matrix on at least 20 labelled targets. 11-B014, 17-B007, 19-B014, 19-B015.
30. Per-target link budget and the unknown map (a day). Script fails when minimum detectable RCS exceeds target RCS (today about -5 dBsm for P1, +25 for the cat, +35 for P4, plus or minus 10 dB, estimate). 11-B004, 19-B002, 19-B004.
31. Calibrate the plan search. 09-B002, 09-B003, 09-B005, 09-B006, 09-B007, 09-B008, 09-B009, 09-B010, 09-B016, 09-B019, 09-B023.
32. Corner method fixes. Report corners found over corners true (today 28% and 33% are one corner per villa, simulated, 10-B001); add a villa with no clear window on the path (10-B002); draw corner columns only (10-B003); compare Sionna paths with the corner model term by term (10-B004); polarimetric imbalance and cross-pol (10-B005, 13-B004, 06-B015); simulate a real chevron (10-B006); 3 dB polarisation split (10-B007); extend walk past the ends (10-B009).
33. Glazing: low-E sheet resistance about 6 ohm/sq for 30 dB (03-B002), coated windows by default, clear as a labelled variant, 6-12-6 double glazing. 03-B002, 03-B015, 02-B011, 18-B013.
34. Rebar grid option swept at 70, 150, 200 mm pitch (NIST Table 4.20d: 2.8 dB at 140 mm, 5.3 dB at 70 mm, measured). 03-B005, 01-B014, 18-B007, 20-B011.
35. Wrap guard for paths over 37.47 m (modelled) and finer step (4 MHz gives 75 m). 12-B015, 19-B007.
36. Legal answers in writing. TDRA stand-off, undesired-emission reading, state-user route; start at 1.612 GHz; TX-major sweep order; 1.99 to 4.8 GHz case. 04-B001 to 04-B005, 19-B005, 19-B006, 20-B004.
37. Bench power discipline: attenuate to -36 dBm port power in every through-wall test, scale pass marks by the noise ratio. 05-B007, 20-B005, 05-B003.
38. Validate the wall model against an independent solver and a coupon. gprMax or openEMS, then a real block and plaster coupon, reflection as well as transmission, at 0, 30, 60 degrees. 01-B006, 01-B007, 20-B012, 20-B013, 03-B006, 03-B008, 03-B009, 16-B004.
39. Field objects and doctrine. Metal gate, car, fridge, foil insulation, street movers, team behind the operator, dogs; make stop-and-scan the doctrine for people. 19-B001, 19-B003, 19-B013, 19-B015, 12-B? none, 02-B006.
40. Real-time gate M6 measured: CPU named, p95 over at least 300 stretches, data-end to painted timestamps, bounded queues, cached tables, frame format and replay reader. 15-B001 to 15-B007, 15-B010, 15-B011, 15-B013, 15-B018.

Duplicates merged: the "no motion during sweep" finding appears in 12 files and is one fix (7). The "16 parallel RX" finding appears in 5 files (5). The "typed false alarm 0.05" finding appears in 7 files (2). The "flat 3.2 GHz amplitude" finding appears in 5 files (8). The "doors are holes" finding appears in 6 files (9).

---

## 3. Experiments that must pass before buying hardware

Order matters. Each row has a pass number. Pass numbers are proposals taken from the audits (estimate); they are not yet agreed gates. Steps E1 to E8 cost no hardware.

| # | Experiment | Pass number | From |
|---|---|---|---|
| E1 | Point scatterer 0 dBsm in a free-space sim run; RCS estimator output | within 3 dB | 08-B001 |
| E2 | Same frame traced twice, deterministic solver | differs by under -100 dB | 01-B011 |
| E3 | Diffraction on versus off on one window | differs by more than 1e-3 relative, fail the run under 1e-6 | 01-B001 |
| E4 | Sweep-time test at 1.2 m/s, sweep 1 to 400 ms | peak loss under 1 dB at the chosen time | 07-B001 |
| E5 | 200 empty scans through the full people pipeline, fresh seed | upper 95% bound (Clopper-Pearson) at or below 0.05 scans with a detection; extra blobs per scan below 1 | 14-B002, 11-B001 |
| E6 | Rerun all headline scores per hardware profile and at 0, 6, 12 dB receive penalty | every claim marked pass or fail per profile | 05-B001, 20-B001 |
| E7 | Twenty procedural villas, 20 noise seeds each, frozen thresholds, test split scored once | median and worst result with bootstrap interval over villas | 14-B005, 14-B008 |
| E8 | Slab bracket: rerun upstairs person with 17 and 51 dB slab | detection and false rate both reported | 03-B001 |
| E9 | Wall coupon in gprMax or openEMS, then on a bench | slab reflection and transmission within 1 dB at 2, 3, 5 GHz; path amplitude within 3 dB | 01-B006, 01-B007 |
| E10 | LMX2595EVM ramp on a spectrum analyser, with the chosen band split | linearity and phase noise recorded; ramp must cover the chosen band without recalibration | 05-B004 |
| E11 | Fixed thru, ports terminated, S21 at 10 s spacing, 1.6, 3.2, 4.8 GHz (LibreVNA, no radiation) | phase under 0.1 deg rms common and under 1 deg per pair | 13-B005 |
| E12 | One-pair bench at -36 dBm port power: plate at 1.000 m, then block wall | delay residual under 1 mm after phase-centre correction; SNR falls by the attenuation within 1 dB | 06-B006, 20-B005 |
| E13 | Pole calibration at position 1, image at position 2 | position error under 5 mm, peak within 1 dB | 13-B007 |
| E14 | Dual-pol plate and dihedral, HH/VV ratio at 1.6, 3.2, 4.8 GHz | imbalance under 0.36 deg and 0.055 dB to reach -50 dB leakage; otherwise corners stay a stretch goal | 13-B004 |
| E15 | Per-channel coherence of 16 receive inputs on one tone, 1 hour | phase spread under 2 degrees | 05-B010 |
| E16 | Pose sensor logged on a 20 m real wall against tape marks | end drift under 0.5% and 1 s error under 2 cm | 07-B003 |
| E17 | Cart test at walking speed with the real sweep time | facade peak loss under 3 dB (gate M1b) | 20-B003 |
| E18 | Switch repeatability and cable flex (SP4T board, all unselected ports) | unselected ports at least 60 dB down; repeatability inside the E11 numbers | 05-B013, 20 best method |
| E19 | Written TDRA answer on stand-off and undesired-emission reading | reference number stored in docs/ | 04-B001, 19-B006 |
| E20 | One real block wall, bench scan, matched to its Sionna twin | measured and simulated curves overlay within the stated error bar | 20-B013, 16-B001 |

Stop rule: if E9 or E20 miss by more than 6 dB, stop buying and recompute all headline numbers with the measured values.

---

## 4. Real-villa simulation model spec

Every row is a parameter in villa.py with a sweep, not a single value. Status says how firm the source is. Most sources were summaries (audit 02 could not open the Dubai Municipality PDFs). Closing the gap needs hand-obtained drawings (DBC Part K, DM Type 2 and Type 6 villa drawings).

| Item | Spec | Source and status |
|---|---|---|
| Plans | Digitise at least 5 real plans (Bayti, Dubai Home First, SZHP) and score them with no tuning, next to villas A and B | 02-B001; The National 2021 summary on Bayti 108 designs |
| Size | Add villa C 20 x 14 m and villa D 24 x 16 m; export W and D from villa.py instead of three hard-coded 15 x 12 m | 02-B020, 02-B021; built-up 366 to 472 m2 (Gulf Today, summary) |
| Wall build-ups | Four presets: plain 0.20 m block; thermal block U at or below 0.5 W/m2K; block plus 75 mm insulation; Estidama 0.32 W/m2K. Thickness range 0.215 to 0.35 m. Render 15 mm per face | MOEI NGBR v1.06 section 301.01 (full text); DM Type 2/6 drawings (summary); World Bank 0.57 W/m2K, Estidama 0.32 (Scribd summary) |
| Wall RF values | One-way loss 11.3, 15.0, 14.9 dB at 2, 3, 5 GHz for US ASTM C90 block (measured, NIST IR 6055); carry plus or minus 4 dB because it is not a UAE block | 03-B006 |
| Boundary wall | Height sweep 1.8, 2.2, 2.5, 3.0 m; 1.0 m pedestrian gate and 4.0 m metal vehicle gate, open and closed | 02-B006, 02-B007; no primary height source found |
| Neighbours | Side boundary walls and neighbour villas at 1.5 and 3 m gaps | DBC Table B.1 side setback 3 m (summary); 1.5 m for Emiratis (Gulf News summary) |
| Ceiling | False ceiling plane at 2.7 m plus metal duct boxes | Al Raha DCR full text lines 123 to 136 (gypsum false ceiling); 2.7 m is my estimate |
| Structure | 0.2 m lintels over openings, 0.3 m slab edge beams, columns beyond the 8 points, 1.2 m roof parapet; rebar grid option | 02-B013, 02-B016; DBC B.4.2.5.2 1.2 m guard (summary) |
| Stairs | 20 risers of 0.175 m, 19 treads of 0.28 m, L or U stair with landing; assert rise at most 0.18 m and run at least 0.28 m. Today 0.25 m riser breaks the code | DBC B.6.4.1.4 (summary); 3.5 / 0.18 = 19.4 (computed) |
| Doors | itu_wood leaf about 0.04 m (estimate), open fraction 0, 0.5, 1; door widths per DBC B.6.5.1 | 02-B002 |
| Windows | Coated by default (SHGC at most 0.3 is a national rule); clear glass as a labelled variant; 6-12-6 double glazing | NGBR 301.01 lines 481 to 487 (full text) |
| Wet areas | One tiled bathroom per bedroom with tub and a pipe riser | 02-B009; Al Warqa 4 plans (summary) |
| Furniture | Own list for villa B; no box crosses a wall (check by assert); random layouts, at least 20; curved bodies | 17-B008, 01-B015 |
| Slab | Plain concrete and rebar variants; stairwell hole used in the delay | NIST C88H 50.8 dB at 3.2 GHz (measured); 08-B015 |
| Mattress | Foam plus sparse wire grid, three settings, loss 0, 10, 30, 55 dB bracket | 03-B004 |

---

## 5. What is out of reach, and the nearest reachable thing

| Wish | Why it is out of reach | Source and status | Nearest reachable |
|---|---|---|---|
| People on the upper floor through a concrete slab at 1 uW per tone | One-way slab loss 51 dB at 3.2 GHz for plain 203 mm concrete (measured, NIST), 129 dB two-way with two block walls (modelled). Wi-Vi reports 40 dB one-way for reinforced concrete at 2.4 GHz and cannot see through concrete over 8 in (summary). Clew's 1 uW is 63 dB under the 2 W Lincoln Lab radar (calculated) | 03-B001, 03-B011, 16-B005, 16-B006 | Report two floors as a stretch goal; show upstairs as unknown unless the slab bracket at 17 dB passes E8; use the stairwell and slab edges |
| A scan from 3 m on the street under current UAE and ETSI wording | EN 302 066 Annex A requires contact or within 1 m of the wall (full text); TDRA limits are for undesired emissions, in-band rule unread; FCC 15.510 starts at 1990 MHz (summary) | 04-B001, 04-B002, 04-B003 | Written TDRA answer (E19); a variant at 1 m where geometry allows; a 1.99 to 4.8 GHz reference case; start at 1.612 GHz |
| Any scan with a LibreVNA walking | 5.1 s per cycle means 6.2 m of walking (modelled); one receive port costs 12 dB | 05-B002, 05-B003 | Use it as a stopped bench tool at -36 dBm (E11 to E14) |
| Rooms behind metal: gates, cars, foil insulation, fridges, metal shutters | Solid metal blocks, even thin; rebar is erratic (NIJ NCJ 245746, full text) | 19-B003; 20-B011 | Draw shadows as unknown (stage 11) |
| Furniture under 1 m, static people, from one side | No real-data precedent for static interior mapping from one side; products detect movers and breathers (Lincoln Lab, WiTrack, Wi-Vi abstracts; RF-Capture says Xaver and Range-R only locate humans) | 16-B001 | Movers and breathers first; knee row (0.3 and 0.7 m) is the only simulated row that puts dots on furniture under 1 m (simulated); keep furniture as a goal until E20 |
| Cat or small animal, walking and lying people at today's link budget | Minimum detectable RCS about +25 dBsm for the cat, plus or minus 10 dB (estimate); today hit rate 0.17 equals chance 0.18 (estimate) | 11-B004, 08-B002 | Claim only the targets the budget table passes; list the rest as unknown |
| Cross-range detail like Lincoln Lab | 0.45 m panel gives 10.6 degrees (1.1 m at 6 m, modelled) against 2.3 degrees (0.24 m) for their 2.24 m aperture. Gain must come from the 17 m walk, so needs mm tracking | 16-B008 | Walk synthesis with autofocus (stage 5); tracking error spec from the wall-hit versus drift sweep |
| Rear rooms of deep villas | Unambiguous path is 37.47 m; a 20 m deep villa gives about 48 m two-way (estimate) | 19-B007, 12-B015 | Finer tone step (4 MHz gives 75 m, modelled); mark depth beyond about 15 m as unknown |
| Deep corners from a 21 m walk | Deep corners are visible from almost none of the walk; Brewster window needs 4.27 to 14.98 m offset for 8 m depth (modelled) | 10-B009 | Extend the walk 10 to 15 m past each end |
| Walls and corners to polarimetric accuracy without calibration | Corners sit 23 to 70 dB under the facade; -50 dB leakage needs 0.36 deg and 0.055 dB (modelled) | 13-B004, 10-B005 | E14 decides; otherwise detect side walls from door jambs and multipath |
| Proof for any of the above from this repo today | All results are simulated; no sweep has been compared with a measured one | 20-B013, 16-B004 | E9 and E20 |

Closing statement of limits. This file ranks fixes and tests; it does not show that any of them works. The ranking itself is my judgement from the audit lists, not a measured effort or gain. Audits 14 and 15 opened no outside source, and audits 02, 04 (partly), 07, 09, 10, 12, 16 and 20 leaned on summaries, so every source tagged "summary" needs a full read before it supports a purchase.
