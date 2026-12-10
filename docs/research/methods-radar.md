# Methods radar for the two-truck Clew

Date: 10 December 2026. Scope: review points 43 to 92 in `project-realism-review.md`.

This file lists methods from the literature for five areas. Each method gives what it does, the strongest number its source reports, the review points it addresses, the cheapest test in Clew's existing code, and the main way it fails. It ends with the five methods most likely to change a design decision this week.

How to read the source marks:
- **read in full**: I read the whole text.
- **read in part**: I read the method and results sections, or searched the full text for the numbers quoted here.
- **abstract only**: I saw the abstract or index record, not the paper.
- **computed here**: I worked the number out from a stated formula. No source measured it.

I did not run any Clew simulation.

## Sources opened

| ID | Source | Status |
|---|---|---|
| S1 | Lagunas, Amin, Ahmad, Nájar, "Determining building interior structures using compressive sensing", J. Electronic Imaging 22(2) 021003, 2013 | read in full |
| S2 | Lagunas, Amin, Ahmad, Nájar, "Improved interior wall detection using designated dictionaries in compressive urban sensing problems", SPIE 2013 | read in full |
| S3 | Aftanas, Drutarovský, "Imaging of the building contours with through the wall UWB radar system", Radioengineering 18(3) 258-264, 2009 | read in part |
| S4 | "Building interior layout reconstruction from through-the-wall radar image using MST-based method", EURASIP J. Adv. Signal Process. 2014:31 | read in part |
| S5 | Ertin, Moses, "Through-the-wall SAR attributed scattering center feature estimation", IEEE TGRS 47(5), 2009 | abstract only |
| S6 | Leigsnering, Ahmad, Amin, Zoubir, "Multipath exploitation in through-the-wall radar imaging using sparse reconstruction", IEEE TAES 50(2) 920-939, 2014; and Leigsnering, PhD thesis, TU Darmstadt, 2016 | abstract only |
| S7 | Protiva, Mrkvica, Macháč, "Estimation of wall parameters from time-delay-only through-wall radar measurements", IEEE TAP 59(11) 4268-4278, 2011 | abstract only |
| S8 | Chen, Chen, "Wall parameters estimation based on support vector regression for through wall radar sensing", EURASIP J. Adv. Signal Process. 2015:57 | read in part |
| S9 | Ghorbani, Soleimani, "Simultaneous estimation of wall and object parameters in TWR using deep neural network", arXiv 2111.04568, 2021 | read in full |
| S10 | Nezirović, "Trapped-victim detection in post-disaster scenarios using ultra-wideband radar", PhD thesis, TU Delft, 2010 | read in part |
| S11 | Adib, Kabelac, Katabi, "Multi-person localization via RF body reflections" (WiTrack2.0), USENIX NSDI 2015 | read in part |
| S12 | Krieger, Rodriguez-Cassola, Younis, Metzig, "Impact of oscillator noise in bistatic and multistatic SAR" (DLR conference version of the IEEE GRSL 2006 letter) | read in part |
| S13 | Lipiński, Włostowski, Serrano, Alvarez, White Rabbit PTP sub-nanosecond synchronization paper, CERN, ISPCS 2011 | read in part |
| S14 | Savory, Sherman, Romisch, "White Rabbit-based time distribution at NIST" | abstract only |
| S15 | Rodrigues-Silva, Rodriguez-Cassola, Krieger, Moreira, "GNSS-based phase synchronization for bistatic and multistatic SAR", IEEE TGRS 62, 2024 | abstract only |
| S16 | Ettus Research, UHD manual, "Board mounted GPSDO (OCXO)" page for USRP X3x0 | read in part |
| S17 | Ralston, Charvat, Peabody, "Real-time through-wall imaging using an ultrawideband MIMO phased array radar system", MIT Lincoln Laboratory | read in part |
| S18 | Fioranelli, "Through-the-wall detection using ultra wide band frequency modulated interrupted continuous wave signals", PhD thesis, Durham University, 2013 | read in part |

Searched but not opened, so no number from them is used: the ARL SIRE vehicle radar papers (SPIE 6947, 2008; DTIC ADA522101 and ADA571740 refused automated download), the jump-diffusion layout paper for moving sensors (IEEE TAP 57(3), 2009, cited in S1), the 140 GHz self-interference cancellation papers (MIT JSSC 2022, Berkeley 2025), and the Analog Devices SFCW GPR article.

## Numbers computed here

These use ITU-R P.2040 concrete (real permittivity 5.24, conductivity 0.0462 f^0.7822 S/m with f in GHz), a 25 cm wall and normal incidence. Clew's wall uses permittivity 5.2, so the numbers are close but not identical.

| Quantity | 1 GHz | 2 GHz | 3 GHz |
|---|---|---|---|
| Loss inside concrete (dB/m) | 32.9 | 56.6 | 77.8 |
| One-way transmission through the wall (dB) | -9.7 | -15.6 | -20.9 |
| Rear-face echo relative to front-face echo (dB) | -17.9 | -29.8 | -40.4 |
| First front-wall reverberation relative to front-face echo (dB) | -50.5 | -74.2 | -95.4 |

- The rear-face echo arrives 3.8 ns after the front-face echo (1.15 m of extra two-way path in air). With 2 GHz of bandwidth the range resolution is 7.5 cm, so the two faces separate cleanly. (computed here)
- If the wall is ignored, interior objects appear 32 cm too deep, because the wave travels slower in concrete. (computed here)
- A permittivity error of ±0.5 moves interior objects by about ±2.7 cm. A thickness error of ±2 cm moves them by about ±2.6 cm. Both are small next to Clew's 20 cm cubes. (computed here)
- A timing precision of 10 ps equals 3.6° of phase at 1 GHz and 10.8° at 3 GHz. A timing error of 50 ns equals 15 m of path. (computed here)
- An oscillator with fractional stability 1e-10 over 1 s drifts by roughly 108° in 1 s at 3 GHz. One at 1e-11 drifts by about 11°. This is an order-of-magnitude estimate. (computed here)

## 1. Building layout from one or two sides

### 1.1 Wall dictionary with sparse recovery (S1, S2)

- **What it does.** It assumes every interior wall is parallel or perpendicular to the front wall, and builds a dictionary of possible wall segments. Orthogonal matching pursuit then picks the few segments that explain the data. For a monostatic array parallel to the wall, each antenna only "sees" the wall portion directly in front of it.
- **Strongest number.** Both walls of a plywood lab scene were recovered from 6.4% of the data: 84 of 335 frequencies at 18 of 71 positions, 1 to 2 GHz, 2.2 cm spacing, walls at 3.25 m and 5.1 m (S1, measured in a lab). The paper gives no wall-position error in centimetres. Its quantitative metric is earth mover's distance against SNR, shown only in figures.
- **Review points.** 73, 74 (finds walls without a true-wall initialiser), 46 and 48 (fewer frequencies and positions per scan), 61 to 63 only partly.
- **Clew already has this.** `sim/e10_specular.py` is the bistatic version of S1's first stage: one specular point per pair per candidate line. S1 adds the sparsity step (pick a few walls, not every bright line) and a block grid for wall extent.
- **Cheapest test.** Add an OMP step on top of the e10 line scores: limit the number of walls per family, then compare ghosts (now 8%) and wall extent errors on the same ground-floor data.
- **Main risk.** Wall extents snap to the block size. S1 used 0.53 m blocks, so a 0.22 m wall was recovered as a full block and a 0.76 m wall as two blocks. In S1's lab, ghost walls appeared just behind each true wall because of wall-floor dihedral returns. S1 also states that walls perpendicular to the array are only detectable "when imaging from another side of the building".

### 1.2 Corner (dihedral) dictionary for perpendicular walls (S1, S2)

- **What it does.** After walls parallel to the array are found, it searches along each one for corner reflectors where a perpendicular wall meets it. A corner returns energy only to antennas on its concave side, with an aspect pattern sinc(ω L sin(θ - θ̄)/c), where L is the corner length.
- **Strongest number.** In simulation (1 to 2 GHz, 6.4% of data, 10 dB front-wall loss), the corner stage corrected the wall extents that the wall stage got wrong (S2, simulated). In the lab, with a 3.8 cm plywood perpendicular wall, the corner stage **failed** to find the two corners on the back wall, because most antennas saw only a weak corner response (S1, measured). The authors conclude that corner detection "by itself may not be sufficient".
- **Review points.** The 65% of walls missed today, 70 (room connectivity), 69 (wall ends give door edges).
- **Cheapest test.** Add one more family to `e10_specular.py`: candidate corners at points along each detected wall, with the concave-side indicator and the sinc aspect pattern, scored per bistatic pair. Score how many perpendicular walls it recovers from one side, on the existing ground-floor data.
- **Main risk.** Sionna in Clew runs specular only. A corner seen from one side is a double bounce, which Sionna does model at depth 2 or more, so the test is fair for specular corners. It will still be optimistic if real junctions are rounded, plastered or cluttered.

### 1.3 Hough transform with known wall directions (S3)

- **What it does.** It forms a back-projection image, thresholds it, and runs a Hough transform. It keeps only the Hough peaks at the two known wall angles, then draws the lines back.
- **Strongest number.** No error figure. A wooden building was scanned from 3 sides with a 0.3 to 3 GHz bistatic horn pair and an M-sequence radar (DC to 2.25 GHz), and the walls were drawn as lines (S3, measured, qualitative only).
- **Review points.** 73, 67 and 68 (clean lines make severe local errors visible).
- **Cheapest test.** Run a two-angle Hough on Clew's existing back-projection image from `e4_image.py` and score it with the same metric as e10.
- **Main risk.** It cleans the image but adds no physics. It only redraws lines the back-projection image already holds, so on its own it does not add the perpendicular walls Clew misses today.

### 1.4 Corner features joined into a layout graph (S4)

- **What it does.** It extracts wall-wall-floor trihedral corners from the radar image, treats them as graph nodes, and joins them with a minimum spanning tree with rules on angle and distance. A restricted version ignores interfering point targets.
- **Strongest number.** Validated in an anechoic chamber with a vector network analyser, two horns, a 3.8 m aperture, 0.05 m steps and 2 to 4 GHz in 2 MHz steps (S4, measured). I did not find an error figure in the part I read.
- **Review points.** 70 (connectivity is built in), 69.
- **Cheapest test.** Take the corner detections from test 1.2 and join them with an MST. Score room connectivity and door gaps.
- **Main risk.** A missing corner breaks the tree into a wrong layout. The method needs clear corner returns, which S1's lab result shows are not guaranteed.

### 1.5 Scattering-primitive fit (S5)

- **What it does.** It models the building as plates, dihedrals and trihedrals, each seen through a wall transfer function. It detects primitives with sparse reconstruction and refines them with nonlinear least squares to build a 3-D floor plan.
- **Strongest number.** None seen (abstract only).
- **Review points.** 77 (3-D), 75 and 76 (joint fit of geometry and wall).
- **Cheapest test.** None this week. It is the general form of 1.1 plus 1.2.
- **Main risk.** Many parameters. It needs a good initial layout, which is what Clew lacks.

### 1.6 Multipath exploitation for walls not facing the radar (S6)

- **What it does.** Given the room geometry, it models the interior-wall bounces of each target and inverts them, so ghosts fold back onto the true target. It uses a joint sparse model for walls and targets.
- **Strongest number.** None seen (abstract only). The thesis abstract states that errors in interior wall positions lead to complete failure of multipath exploitation, and proposes estimating wall positions jointly.
- **Review points.** 90 (multipath copies of people), 60.
- **Cheapest test.** After e10 finds the walls, predict the first-order ghost positions of each breathing detection and check if they match extra detections in the existing people runs.
- **Main risk.** It needs walls placed accurately. With Clew's 8 cm wall error, ghost predictions are only as good as that.

### 1.7 Two adjacent sides (L-shaped access)

- **What it does.** One truck scans a long side and the other scans a short side at right angles. Walls perpendicular to the first truck are parallel to the second, so each family of walls faces one truck.
- **Strongest number.** No paper I opened scores it. S1 cites earlier work that combined images "obtained from two sides of the building". S4 reports that in ARL field tests on an abandoned barrack "the radar system moves along two mutual vertical sides" and the two images were combined coherently (read in part, secondary). S3 scanned from 3 sides. Clew's own result says the walls it misses are the ones perpendicular to the scanning side.
- **Review points.** 78 (sides at matched effort), 43, 44, and the 65% missed walls.
- **Cheapest test.** Clew already has four-side data. Re-score `e10_specular.py` (`sides_test` exists) on two subsets with no new simulation: one long side plus one short side (adjacent), and the two long sides (opposite). Use the same detection threshold and the same total pairs.
- **Main risk.** Site access. Rubble or other buildings may block one side. The test also uses specular-only data, so it does not show how much diffuse scattering would help the opposite-side layout.

### 1.8 Moving-vehicle synthetic aperture

- **What it does.** The truck drives along the side, and each sweep adds new antenna positions, so the aperture is longer than the truck.
- **Strongest number.** No primary source opened (see the unopened list above). S3 mentions building imaging "from a moving vehicle" in a reference I did not open. S17 shows the cost of a slow aperture: moving one antenna on a rail took 20 minutes per data set, and an electronically switched array took 1.9 s (measured).
- **Review points.** 43, 44, 45, 46, 53, 55.
- **Cheapest test.** Write the schedule as code: truck speed v, time per full transmit-receive cycle T, and antenna row length L. The row advances v·T per cycle, so v·T must stay below the row's virtual length for gap-free coverage. Then feed the time stamp of each pair into the people simulation so breathing phase changes between pairs.
- **Main risk.** Position error. At 3 GHz a 1 cm along-track error is 36° of two-way phase (computed here). Without position tracking at the centimetre level the coherent aperture breaks. A parked truck with a fixed row avoids this.

## 2. Wall parameters from the front-wall echo

### 2.1 Delay across many transmit-receive offsets (S7)

- **What it does.** It borrows common-midpoint processing from seismic work. It measures front-face and rear-face echo delays at several transmitter-receiver separations, and solves for thickness and permittivity together.
- **Strongest number.** None seen (abstract only).
- **Review points.** 58 (validates the patched wall-delay model), 76, 59.
- **Cheapest test.** Clew's truck row already has many offsets. From the existing simulated responses, pick the two face echoes per pair, fit delay against offset, and compare the fitted thickness and permittivity with the true 0.25 m and 5.2. The rear face is 18 dB below the front face at 1 GHz and 40 dB at 3 GHz (computed here), so use the low end of the band.
- **Main risk.** Real walls have plaster, rebar and cavities, so the two-face model can fit the wrong layer.

### 2.2 Learned regression (S8, S9)

- **What it does.** It trains a regressor on simulated wall echoes to output permittivity and thickness.
- **Strongest number.** S8: permittivity error (RMSE) 0.02 to 0.05 and thickness error 0.09 to 1.25 cm, on FDTD simulations with permittivity 4.5 to 14.5 and thickness 7 to 27 cm. The worst case was a target 1 cm behind the wall (simulated). S9 claims "99% accuracy" with one 3 GHz source and a lossless wall, without defining accuracy (simulated, weak evidence).
- **Review points.** 76.
- **Cheapest test.** Not worth it this week. 2.1 needs no training data.
- **Main risk.** Trained and tested only on the same simulator.

### 2.3 Effect on interior positions

The numbers computed above say that a ±0.5 permittivity error or a ±2 cm thickness error shifts interior walls by under 3 cm at normal incidence. Ignoring the wall shifts them by 32 cm. Wall parameters therefore matter for the delay model (point 58) and for amplitude compensation, but they are not what limits Clew's 8 cm wall error today. Oblique pairs will see larger shifts. That is a quick check inside test 2.1.

## 3. Breathing and people detection

### 3.1 Slow-time detection with a set false-alarm rate (S10)

- **What it does.** It splits the slow-time data by singular value decomposition and band-limits each part to breathing rates (0.1 to 0.35 rad/s cut-offs in S10's table). A threshold set for a chosen false-alarm probability then decides "victim" or "no victim".
- **Strongest number.** Probability of detection 0.8 at -11.1 dB input SNR, with false-alarm probability 1e-2 (S10, Monte Carlo with a measured breathing waveform plus white noise). This assumes the breathing frequency and range bin are known, and no moving clutter. S10 also states that telling breathing apart from moving clutter was done "by visual inspection" by an operator.
- **Review points.** 79, 80, 81, 82, 83, 91.
- **Cheapest test.** `e3_scene.py` already has `gen_empty_det`. Run the existing detector on empty-building scans, set the threshold so that the false alarms per building scan meet a target (for example 1 per 10 scans), then report detection rate on the people runs at that threshold. Report "not assessed" for any voxel where a reference breather would fall below that threshold.
- **Main risk.** The empty-building noise in simulation is cleaner than a real site, so the threshold will be too low in the field.

### 3.2 Multi-person localisation by successive cancellation (S11)

- **What it does.** It finds the strongest reflector, removes its modelled contribution from every transmit-receive pair, and repeats. Static people are found from the small motion of breathing, averaged over windows of about 10 s.
- **Strongest number.** Through a wall, it reliably detected up to 4 static breathing people and up to 3 moving people, where "reliably" means the right count at least 95% of the time. Median error for static people was 11.2 cm, measured against a VICON motion-capture system (S11, measured, 5.46 to 7.25 GHz, 6-inch hollow walls with steel frames, about 300 experiments).
- **Review points.** 84, 85, 90, 92.
- **Cheapest test.** Add the cancel-and-repeat loop to Clew's breathing localiser. Test two people at different breathing rates and phases on the same floor (points 84 and 85).
- **Main risk.** The wall. S11 used hollow office walls. Clew's 25 cm concrete costs about 19 dB two-way at 1 GHz and 42 dB at 3 GHz (computed here). Errors in the first person's removal leave residues that look like a second person.

### 3.3 Competing motion, prone people and ghosts of one person

- **Competing motion (point 89).** I did not find a peer-reviewed source that measures false alarms from fans, curtains or responders through a wall. S10 separated a nearby loader's motion from breathing by singular value decomposition, but needed an operator to decide. S11 cancels moving people one by one. This gap is open.
- **Prone and obscured people (points 87, 88).** S10 cites Arai's 1215 MHz interferometric radar, which detected breathing from a person under rubble lying face-up, face-down and on the side in a collapsed building. I did not open that paper. S10 also cites a two-system radar (450 MHz and 1150 MHz) that detected breathing and heartbeat of a lying person through 1.8 m of brick, cinder block and rebar rubble.
- **Ghosts of one person (point 90).** My proposal, with no source: every multipath copy of a person carries the same breathing waveform, delayed. Group detections whose slow-time waveforms correlate strongly, and report one person per group at the earliest-arriving position.
- **Cheapest test.** In the Clew people runs, give the chest motion a different rate in each person, rotate the box so only the chest moves, and add a second motion source at 0.2 to 0.5 Hz (a fan or curtain range). Score count error and false people per scan.

### 3.4 Real measurements that set expectations

- A 60 cm reinforced concrete wall attenuated about 14 dB one-way at 2 GHz, with the transmit antenna touching the wall (S10, measured).
- Literature summarised in S18 gives the expected power loss for a standing human at 5 m with 10 dBi antennas as about 85 dB through 9.2 cm brick and 115 dB through 14.6 cm solid concrete at 2.2 GHz. Bistatic angles up to 75° add up to 18 dB for concrete. For 20 cm walls at 2 m over 1 to 3 GHz, the range is 84 to 113 dB for brick and 93 to 124 dB for concrete (secondary, cited in S18).

## 4. Synchronisation between two trucks

### 4.1 Keep each truck self-coherent and drop cross-truck coherence

- **What it does.** Each truck uses one local oscillator for all its transmitters and receivers, so oscillator drift cancels within the truck. The two trucks are fused by adding magnitudes, which needs only a time stamp.
- **Strongest number.** S12: when transmitter and receiver use different oscillators, the slow phase errors no longer cancel. Uncompensated phase noise then causes a time-varying shift, extra sidelobes and a wider point response (analysis). Its example oscillator has an Allan deviation of about 1e-11 at 1 s. Clew's own result: coherent combination across trucks did not beat summing per-truck magnitudes.
- **Review points.** 52, 45.
- **Cheapest test.** In `e10_specular.py`, add a random-walk phase per truck (the drift sizes in the computed table) to cross-truck pairs only. Compare wall error with cross-truck pairs, without them, and with magnitude fusion.
- **Main risk.** Breathing detection may need cross-truck pairs to see a person from two angles. Test it before dropping them.

### 4.2 White Rabbit over fibre (S13, S14)

- **What it does.** It combines Synchronous Ethernet, digital phase detection and the Precision Time Protocol over fibre, and corrects the link delay.
- **Strongest number.** Sub-nanosecond accuracy and precision below 10 ps over a 5 km fibre link (S13, measured). 10 ps is 7° of phase at 2 GHz (computed here). S14 evaluated it at NIST between two buildings (abstract only).
- **Review points.** 52.
- **Cheapest test.** Use the same phase-drift test as 4.1, with 10 ps jitter in place of free drift.
- **Main risk.** A fibre cable between trucks on a rubble site, and the extra phase noise when the 125 MHz reference is multiplied up to 3 GHz.

### 4.3 GPS-disciplined oscillators (S16) and GNSS phase sync (S15)

- **What it does.** Each truck's oscillator is steered to GPS. S15 goes further and estimates oscillator phase errors from GNSS receiver data.
- **Strongest number.** Ettus board-mounted GPSDO: 1 PPS jitter under 50 ns (1 sigma), holdover under 20 µs over 3 h, and phase noise at 10 MHz of -75 dBc/Hz at 1 Hz and -110 dBc/Hz at 10 Hz (S16, datasheet). 50 ns is 15 m of path (computed here), so GPS timing alone is fine for time stamps and far too coarse for phase. S15's abstract notes that TanDEM-X needed relative phase "within a few degrees".
- **Review points.** 52, 45.
- **Cheapest test.** None needed if 4.1 holds. If cross-truck pairs stay, measure the direct truck-to-truck path in each sweep and use it to correct timing and phase, then test that in the drift simulation.
- **Main risk.** Multiplying a 10 MHz reference to 3 GHz raises phase noise by about 50 dB (20·log10(300), computed here).

## 5. Hardware realism

### 5.1 Analog range gating before the ADC (S17)

- **What it does.** An FMCW radar turns range into beat frequency. A high-Q filter in the intermediate-frequency stage rejects the beat frequencies of the air-wall boundary before digitising, so the ADC range goes to the scene behind the wall.
- **Strongest number.** 2 to 4 GHz chirps in 1 ms, 44 bistatic pairs from 21 Vivaldi-type antennas, a 16-bit ADC at 1.25 MS/s, over 10 images per second, imaging a person behind 10 cm of solid concrete (S17, measured). An earlier rail system imaged through 10 cm concrete at 9.1 m stand-off.
- **Review points.** 49, 50, 51, 46.
- **Cheapest test.** See 5.3.
- **Main risk.** Clew uses stepped frequency. In stepped-frequency CW, every range arrives at once at each step, so an analog filter cannot remove the wall echo. This is a waveform decision, not a tuning detail.

### 5.2 Interrupted waveform (FMICW) for leakage and wall removal (S18)

- **What it does.** It switches transmit and receive on and off in a pattern, so the receiver is off while the antenna crosstalk and the wall echo arrive.
- **Strongest number.** The thesis reports that FMICW removed or reduced antenna crosstalk and wall returns in measurements at Durham (S18, measured). I did not extract a dB figure for the suppression in the parts I read.
- **Review points.** 50, 49.
- **Cheapest test.** A NumPy model of the gate on Clew's simulated time responses: zero the first nanoseconds of each response, which models the gate, and check which interior echoes survive.
- **Main risk.** The gate also removes near interior targets and costs average power through the duty cycle.

### 5.3 ADC dynamic range on Clew's own data

- **What it does.** It sets the receiver full scale by the strongest signal per pair (direct path or front wall), quantises, adds noise, and rebuilds the map.
- **Strongest number.** None from a source. S17 shows that 16 bits was enough with an analog wall gate in front of it.
- **Review points.** 49, 51, 57.
- **Cheapest test.** From the existing Sionna responses, compute per pair the direct-path, front-wall and interior-wall powers. Quantise each response to 10, 12, 14 and 16 bits with full scale set by the largest term, then rerun e10. The bit count where wall error rises tells you whether stepped frequency without a gate is workable.
- **Main risk.** Sionna's isotropic antennas overstate direct coupling along the row and understate the front-wall echo at the main lobe. Repeat once with a directional pattern.

### 5.4 Antenna patterns, calibration transfer, link budget at fixed scan time

- **Antenna patterns (point 54).** No source opened for a pattern number. Cheapest test: replace the isotropic antennas in `e3_scene.py` with a directional pattern, or one exported from a gprMax model of a Vivaldi element, and rerun one floor.
- **Calibration transfer (point 56).** No source found. Cheapest test: calibrate on one ground permittivity in Sionna, apply it to data over another, and measure the change in wall error.
- **Link budget at fixed scan time (points 46 to 48).** S17 gives one real schedule: 44 pairs at 1 ms per chirp gives a frame in tens of milliseconds. Clew needs the same table: pairs × frequencies × (settling + dwell) + switching + transfer. Then compare the noise in a fixed total time against the 85 to 124 dB through-wall losses in 3.4. No source gave stepped-frequency settling times.

## Five methods most likely to change a design decision this week

1. **Adjacent versus opposite truck sides (1.7).** Decision: where the two trucks park. Experiment: re-score the existing four-side data with `e10_specular.py` on two subsets, one long plus one short side versus both long sides, at the same threshold and pair count. If adjacent sides recover most of the perpendicular walls that one side misses, the two-truck design should require an L-shaped approach.
2. **Corner dictionary as a second stage (1.2).** Decision: whether one side can ever map perpendicular walls, or the L-shape is mandatory. Experiment: add a corner family with the concave-side indicator to e10 and count perpendicular walls recovered from one side. S1's lab failure says expect partial success at best.
3. **ADC bits with and without a wall gate (5.1, 5.3).** Decision: stay with stepped frequency or move to gated FMCW or FMICW. Experiment: quantise the existing responses to 10 to 16 bits with full scale set by the direct path and front wall, rerun e10, and repeat with the first nanoseconds zeroed to model a gate.
4. **Empty-building threshold for breathing (3.1).** Decision: whether Clew can report "no person" and "not assessed" at a stated false-alarm rate. Experiment: run the detector on `gen_empty_det` scans, fix the threshold for a target number of false alarms per building scan, and report detection rate and position error on the people runs at that threshold.
5. **Drop cross-truck coherence (4.1).** Decision: GPS time stamps only, or fibre White Rabbit between trucks. Experiment: add per-truck phase drift to cross-truck pairs in e10 and to the breathing runs. If maps and detections hold with per-truck pairs only, buy GPSDOs and skip the fibre.
