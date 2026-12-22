# Problem 3: find the inner doors, open or shut (16 Dec 2026)

## Question
Unknown: the position and width of a 0.9 m by 2.1 m opening in a side wall (x = 6, x = 10) and in a facing wall (y = 5). Data: the double-bounce echo (standing unit, walker at y = -3, band 1.6 to 4.8 GHz). Condition: the opening must stand out from furniture, damp-wall changes and noise, using only heights, positions, bandwidth and walking length.

## Answer in three sentences
A door is a hole of about one Fresnel zone in the wall, so it can only take 5 to 13 dB out of the echo (modelled), and only when the bounce height is 0.7 to 1.4 m, so both antennas must be low or one low and one at 2 m. At 3.0 m and above the dip is 0 dB (modelled), so the 3.0/3.4 m scans cannot see doors. The cue is two minima 0.8 m apart along the walk (jamb edges), seen at a bounce height under 1.4 m and absent at 3 m; closed doors give no usable dip, and furniture can only be told apart by range, because height gives the same dip.

## Geometry and Fresnel calculation (modelled, mirror-image path, 3.2 GHz)
Script: `/tmp/claude-1000/s/314614984985/scratchpad/papers/3_doors/geo.py` (same path rule as `predict` in `sim/lab/left_behind.py`). Bounce height on the side wall: z_P = z_b + (d1/L)(z_a - z_b), where d1 is the walker-to-wall leg and L the whole path.
- Path L is 23 to 25 m, d1/L is 0.33 to 0.47, so z_P is near the mean of the two heights, not near the lower one.
- First Fresnel radius r = sqrt(lambda d1 d2 / L) = 0.72 m at 3.2 GHz (0.58 at 4.8 GHz, 0.83 at 1.6 GHz). The stated 0.5 m is too small for these 24 m paths.
- Zone fully under the lintel: z_P + r < 2.1, so z_P < 1.38 m. Zone clear of the floor: z_P > 0.72 m. So z_P must lie in 0.72 to 1.38 m.
- On the wall the zone is about 1.0 m wide along y (r over cos of incidence 0.73), the same as the 0.9 m door. This is the cap on the contrast.
- Bounce position: standing unit at x = -2, y = -3. Door x = 6 (y 3.6 to 4.6): walker x = -1.0 to 0.5 gives y_P = 4.47 to 3.52, slope 0.6 m of wall per metre walked. Door x = 10 (y 1.5 to 2.4): walker x = 4.0 to 5.0 gives y_P = 2.33 to 1.71, slope 0.5. The walk must cover door width plus one zone each side: about 3 m.
- Heights that put the whole zone under 2.1 m at both doors (z_P in range): (1.5, 1.0) gives 1.17 to 1.24; (1.0, 1.0) gives 1.0; (2.0, 0.5) gives 0.97 to 1.23; (2.0, 1.0) gives 1.3 to 1.5 (edge). The scan found 555 and 884 such position/height combinations for the two doors.
- The garden wall (y = -2, 1.8 to 3.0 m high) blocks every leg that is lower than the wall: +10.7 to 19 dB one way (brief, source). Heights 2.0 or more clear only the 1.8 m wall pieces. The path crosses the wall twice, at about z_a and z_b. So: one unit over the wall at 2.0 m and one low unit inside the wall (y = -1.8, 0.5 to 0.8 m) avoids the block; the hung unit already read 15 to 28 dB over noise (GATES_leftbehind, 20:34).

## Door signature, computed (modelled, scalar Kirchhoff, flat infinite wall, hole 0.9 m by 2.1 m, band mean of 2.4, 3.2, 4.0 GHz)
Dip = echo with the hole cut out, over echo of the full wall. Scripts `kirch2.py`, `hscan.py`, `tt.py` in the same folder.
| Bounce height z_P | Dip at door centre |
|---|---|
| 0.5 m | -3 dB (floor in the zone) |
| 0.8 to 1.4 m | -5 to -7 dB, up to -13 dB at best position |
| 1.6 to 2.4 m | -2 to -4 dB |
| 3.0 m | 0 dB |
- Pairs (heights, depth of best dip): (1.5, 1.0) -13 dB; (2.0, 0.5) -12 dB; (2.85, 0.7) -9 to -12 dB; (3.4, 3.0) -0.2 dB.
- With the unit hung at y = -1.8, z 0.8 and the walker at 2.0 m: -15.5 dB (x = 6) and -10.9 dB (x = 10); walker at 3.0 m: -5.6 and -3.5 dB; both at 3.0/3.4: -0.1 and -0.2 dB.
- Along the walk (x = 6 door, heights 2.0 and 1.0) the dip is a pair: -12.5 dB at y = 4.47, -6 dB at 4.1, -12 dB at 3.69, then 0 dB beyond 3.1. The two minima sit 0.8 m apart, close to the jambs at 3.6 and 4.6. This is the edge-diffraction pair seen as amplitude.
- Our own 20:30 scan saw about 30 dB (no noise) at one door edge; this model gives at most 16 dB. Not explained: the sim wall is finite, and the lintel and slab edges add terms I left out.
- Time resolution cannot split the jambs: 3.2 GHz gives 9.4 cm of path; the jamb detour at 0.5 m off the bounce is 2.3 cm (estimate: offset squared over twice 5.5 m). Only the walk separates them.
- Bandwidth: the dip changes by up to 5 dB between 2.4, 3.2 and 4.0 GHz (ripples of the zone size). Averaging over the whole 1.6 to 4.8 GHz steadies it; the range gate on the wall (9.4 cm) is what keeps furniture echoes out.
- Shut door (estimate, one slab, assumed eps 2.0, 40 mm, against block eps 3.91, 200 mm, incidence 43 deg): -12 to +4 dB depending on frequency and polarisation. The band mean is within a few dB, so no dip. A frequency ripple on the door segment is the only cue, unverified.

## Furniture against doors
- A wardrobe (up to about 2.2 m) and a door (2.1 m) give the same dip at heights 0.8 to 1.4 m; heights cannot separate them (modelled: z_P = 2.1 to 2.4 still dips 2 to 4 dB).
- Range does. A 0.6 m deep cabinet moves the reflecting plane forward by 2 x 0.6 x 0.73 = 0.88 m of path, 9 range cells at 9.4 cm (modelled). An open door leaves the wall cell empty and the next room's wall shows 5 m or more later. Rule: door = wall cell down, nothing in front; cabinet = wall cell down, new echo 0.9 m earlier.
- Cross-polarised returns from edges: not tested. A vertical jamb under vertical polarisation is co-polar for a horizontal path, so I expect no gain (unverified, no source). Dropped.

## Papers read
1. Liu, Y., "Narrowband Radar System for Indoor Doorway Detection", MEng thesis, NTU Singapore, Jan 2015 (DR-NTU) [part: abstract, chapter 1, section 2.6, chapters 4 and 6; chapter 3 calibration not read].
   - Problem: find an open doorway from a robot moving parallel to a wall. Method: the power returned drops when the radar faces the opening; threshold at mu x mean of the profile (eq. 4.1), total variation de-noising, edges give the left and right side. Quote (p. 57): "the returned power is high when the radar faces a wall, and low when it faces an open doorway."
   - Result (measured, 2 GHz USRP, 10 MHz bandwidth, door 150 to 390 cm, ranges 69, 126, 310 cm, 5 trials each): edge error mean square about 14.3 cm with de-noising (16.25 cm without); mid-point 250 to 280 cm against 270 true. Table 4.2 has edges off by 10 to 30 cm at 310 cm range.
   - Assumes: the radar faces the wall at 0.7 to 3 m, the wall is clutter-free, one wall, no wall in front. Holds: the dip-at-opening idea (our model agrees). Fails: ranges 0.7 to 3 m against our 7 to 12 m and a wall of 200 mm block in front; no furniture. Unknown: a door seen at 43 degrees, which gives a wider zone.
2. Haslinger, Lowe, Wang, Shi, "Time of Flight Diffraction for rough planar defects", NDT and E International (author manuscript, Liverpool) [part: abstract, sections 1 to 2.3 and 6; the Monte Carlo sections 3 to 5 only skimmed].
   - Problem: size a crack from the arrival times of waves diffracted at its tips. Method: separate transmitter and receiver either side of the crack; Delta T12 = 2 L cos(gamma)/c_p (eq. 5) gives 0.69 microseconds for a 6 mm crack at gamma = 70 deg. The paper says, for incident and diffracted P waves, the top and bottom tip signals differ in phase by pi.
   - Result (simulated, 5 MHz P-wave, steel): the best angle for both tips is gamma near 70 deg (65 to 70 deg accepted); at 50 deg the rough crack length is mostly underestimated.
   - Transfer: the pi phase flip between the two edges of a gap holds for a door (Babinet); expect the two jamb dips to have opposite sign in a coherent sum. Fails: time separation of edges, since our 9.4 cm cell is larger than the 2 cm detour. Wide-angle choice (70 deg) matches our 43 to 50 deg bounce only roughly. The crack case is a free flaw in a solid, not a hole in a wall with a wall behind it.
3. Not read, leads only: Dai and Schuster 2013 (SEG, in our left-behind file); Lagunas et al. SPIE 2013 (layout from sparsity; link below not opened); a Chinese survey, Jin et al., Journal of Radars 2021 (DOI 10.12000/JR20119) [summary]. The Chinese search found layout imaging (wall extraction by Radon and Hough) and no door or window detection method.

## Assumptions: holds, fails, unknown
| Assumption | Verdict |
|---|---|
| Opening = low power in a scan along the wall (Liu) | Holds for the dip, fails at distance: a 1 m zone smears a 0.9 m door to 5 to 13 dB |
| Two edges give a pair with opposite phase (Haslinger) | Holds in the model (pair 0.8 m apart); not tested with phase |
| Edge arrivals separate in time (TOFD) | Fails: 2.3 cm detour against 9.4 cm cell |
| Bounce under 2.1 m (brief) | Needs mean height 0.7 to 1.4 m; fails for 3.0/3.4 m |
| Low antennas see the wall | Fails behind the garden wall unless hung inside it |
| Shut door looks different | Unknown: model gives no band-mean dip |
| Cross-polar edge return | Unknown, no gain expected |

## Gain with arithmetic
- Heights 3.0/3.4 to 0.8/2.0: dip 0.2 to 15 dB (modelled); z_P 3.2 to 1.4 m.
- Walk 3 m at 5 cm steps is 60 positions; the pair of minima gives a width 0.8 m against the 0.9 m door (error about 0.1 m).
- Noise: the hung unit read 15 to 28 dB over noise (simulated); a 6 dB dip at 15 dB SNR is detectable, at 5 dB SNR it is not. The x = 6 wall still failed there (no dip at the door), so the 15 dB SNR is not enough alone.

## Where it breaks
- Dip depth is capped by the door width: 0.9 m door in a 1.0 m zone. Paths of 24 m are the cause; a shorter path (standing unit closer, walker nearer the wall) shrinks the zone.
- The low unit must be inside the garden wall; a pole over the wall puts z_P at 1.5 to 2.1 m, which weakens the dip to 2 to 4 dB.
- A damp wall or a shut door removes the contrast; furniture hides the wall row.
- Facing walls: the same hole in a facing wall (single bounce, range about 8 m, zone 0.5 m wide, 0.5 m high) gives a larger dip because the door exceeds the zone; I did not compute it.

## Test for tonight (existing simulated scan, no new trace)
Inputs: the hung-unit data (standing y = -1.8, 0.5 and 0.8 m; walker 2.6 and 2.85 m). Predicted z_P is 1.1 to 1.6 m. Compute z_P and y_P per pair with `predict` and keep pairs with z_P under 1.4 m. Pass: at x = 10 the band-mean echo drops at least 6 dB between y = 1.5 and 2.4 with two minima 0.6 to 1.0 m apart, and at x = 6 the same for y = 3.6 to 4.6, with the control rows (x = 6, y 1.0 to 3.0) staying within 3 dB. Fail: the x = 6 dip stays under 3 dB, as in the 20:34 note; then the reason is the TV (metal) at 1.5 to 3.0 m, not height. Optional second pass: new scan at heights 3.0/3.4; dip must be under 1 dB.

## Sources
- [part] Liu 2015 thesis, https://dr.ntu.edu.sg/server/api/core/bitstreams/695a5f34-2283-4369-a34a-43d674905813/content
- [part] Haslinger et al., https://livrepository.liverpool.ac.uk/3136676/1/TOFD_roughcracks_Haslinger_etal_Author_Accepted.pdf
- [summary] Jin et al., J. Radars 2021, https://radars.ac.cn/article/doi/10.12000/JR20119 ; RISE, arXiv 2511.14019; ThruMapper (UCL).
- Our files: left_behind_2026-12-16.md, GATES_leftbehind.md, C_layout.md section 41.

## Links I could not open
- Lagunas et al. SPIE paper, https://orbilu.uni.lu/bitstream/10993/25004/1/SPIE_CS_paper.pdf (download failed; need it for layout and opening recovery by sparsity).
- Side-scan sonar shadow and ultrasonic TOFD standard EN ISO 16828 (paywalled; not searched for sonar papers).
- Honest limit: no paper read fully in every section; nothing here shows through-wall door detection from one side with real data.
