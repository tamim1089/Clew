# 5. Show that a person is there, and that it is a human

Written 2026-12-16. Labels: measured / simulated / modelled / source / estimate. Arithmetic script: `/tmp/claude-1000/s/314614984985/scratchpad/papers/people/budget.py` (numpy, 1 s). Old people results (faulty path table) are not quoted.

## Question
Unknown: the smallest body movement, and the shortest stand or walk by the officer, that proves a person is behind 1, 2 or 3 block walls, and the feature that says human, not cat, fan or curtain. Data: our noise model (P_INST 1 uW per tone, G_RX 4 dB, NF 6 dB, 401 tones, 3.2 GHz), block walls 10.7 to 19 dB one way, officer at y = -3 m. Condition: false alarm at most 1e-8 per cell, detection 0.9, hardware as bought (LibreVNA, 40 ms per 401-tone sweep).

## Answer in three sentences
A walking person and a swaying standing person are the same size of problem: whole-body motion of 5 mm changes the echo by only 3.5 dB less than walking, so sway (not breathing) is the signal to use, and Peabody et al. saw standing people through 10 cm and 20 cm concrete this way. With our power (-30 dBm per tone) the echo is too weak beyond 2 block walls: 2 walls needs about 0.7 s at 24 dB of antenna and array gain, 3 walls needs about 20 hours, so 3 walls is out unless transmit power rises by about 30 dB (modelled). Human against cat rests on three things we can build: echo strength (cat 11 to 14 dB lower, modelled), echo height (needs a pole at least 1 m tall), and speed lines (walking 21 Hz, which our 25 sweeps per second cannot see); a fan is told apart by height above 2.4 m and by lines at exact multiples of its blade rate.

## Papers read in full
**P1. Peabody, Charvat, Goodwin, Tobias, "Through-wall imaging radar", Lincoln Lab J. 19(1), 2012 [full, all 11 pages].**
- Problem: find humans behind walls from a standoff. Method: 2 to 4 GHz FMCW, 1 W peak, 1 ms chirps, 44 virtual elements, 10.8 frames per second, each frame coherently subtracted from the one before. Detection threshold "15 dB below the peak SNR in the image", clustered to human size. Their budget: human 0 dBsm, 20 cm concrete 90 dB two-way, range limit where "SNR greater than 13.66 dB" (p. 66).
- Result (source, Table 1 and p. 70): free space, all cases detected. 10 cm concrete: standing still and holding breath detected; "not ... sitting still and holding their breath". Cinder block: same. 20 cm concrete: "a human can be detected only if he/she is walking around. The same human can be detected sometimes when standing still, but not standing still and holding his/her breath." Quote on p. 70: "Even when standing still, a human could be detected through the concrete walls because the human body moves slightly when breathing and while trying to remain upright." Behind 20 cm they had to "subtract from the tenth frame back" (0.93 s at 10.8 Hz). Setup: radar 6 m from the wall, people 10 m from the radar, one image frame shown per case.
- Assumes a fixed radar (their array did not move), a fixed human RCS of 0 dBsm, 60 dB more power than ours (1 W peak against -30 dBm per tone, my arithmetic), and walls built for the test. Cinder block gave strong clutter from air gaps. Not tested: cats, fans, curtains, several walls in a row, any false-alarm rate. The paper counts "approximately half" of frames as yellow, so no Pd number exists.

**P2. Wang, Zhang, Ma, Liang, An, Xue, Yu, Lv, Wang, "Method for distinguishing humans and animals in vital signs monitoring using IR-UWB radar", IJERPH 16(22):4462, 2019 [full text; figures 19 and 20 seen only as described in the text].**
- Problem: tell people from pets. Method: 7.29 GHz, 1.4 GHz bandwidth, 1 m free space; 10 humans, 5 dogs (10 to 22 kg), 5 cats (1 to 3.5 kg), 5 rabbits. Energy of the echo after background removal, E_x = sum of s_x(n)^2 (their eq. 5), then a breathing-to-heartbeat energy ratio (RHER) from variational mode decomposition.
- Result (source, sect. 4.1): "the energy of humans is much higher than that of rabbits and cats, and most data of rabbits and cats meets the threshold conditions. However, there are still some data from cat and rabbit which cannot be accurately discriminated"; for dogs "the dog's energy is sometimes higher than that of the human". They also warn that "some cats are often overweight ... their energy indicator would be higher". No accuracy number is given. RHER separated the groups better but needs heartbeat, which we cannot see through walls (our table: 0.3 mm heartbeat needs about 6 days at 2 walls without the extra gain).
- Assumes 1 m range and no wall, so SNR is high; human at rest. For our villa the energy test holds only as a weak rule (unknown), RHER fails.

**P3. Adib, Kabelac, Katabi, "Multi-person localization via RF body reflections", NSDI 2015 (WiTrack2.0) [part: sections 6, 9, 10, Table 1; read by text search of the PDF].** Static people found from "subtracting frames in time that are few seconds apart"; a 2.5 s window localised a sitting person (Fig. 10d) but smears a walker (Fig. 10c); results use 10 s windows. Through a 6-inch hollow office wall, breathing localisation median error 11.2 cm over all users and up to 4 people reliably. Table 1: 5 (line of sight) and 4 (through wall). One thin drywall wall only.

## Transfer table: what holds, fails or is unknown
| Assumption in the papers | Our villa |
|---|---|
| P1: radar stands still while the person is still | Holds for the officer at a stop; fails while walking (his own 2 mm shake is 15 deg of phase, 0.7 rad at 5 mm, as big as the sway) |
| P1: 1 W peak power | Fails: we have 60 dB less (modelled) |
| P1: 10 m behind a 20 cm concrete wall, 90 dB two-way | Our 3 block walls at 13 dB give 78 dB two-way, near their wall; our 2 walls give 52 dB |
| P1: a still body shows through sway and breath | Holds in the budget below for 1 and 2 walls |
| P2: cat energy below human | Unknown for walls; overlap seen even at 1 m with real cats |
| P2: heartbeat is visible | Fails through walls (-28 dB below sway) |
| P3: 10 s window, thin wall | Holds in time scale, fails in wall loss |
| Human RCS about -4 dBsm (Schultz 1958, 2.89 GHz: -8.5 to +0.2 dBsm; lit_pointbody.md) | Holds, from a single man in 1958 [source] |
| Cat RCS | Unknown: no measured value found; -13.6 dB by weight, -11.8 dB by length squared (estimates, lit_people.md) |

## Gain, with arithmetic
Noise per tone (oneside.py line 66): sigma^2 = KT x 10^(NF/10) / (t_tone x P_INST x G_RX). KT = 4.00e-21 W/Hz, NF 6 dB gives 3.98, t_tone = 0.04 s / 401 = 99.8 us. sigma^2 = 1.59e-20 / (9.98e-5 x 1e-6 x 3.98) = 4.0e-11, so sigma = 6.3e-6 and noise = -104.0 dB (simulated model, amplitude squared against a 1 uW tone).
Echo per tone, isotropic antennas, free space: |h|^2 = sigma_RCS x lambda^2 / ((4 pi)^3 R^4), lambda = 93.7 mm. Add 2 x wall loss x number of walls (13 dB each way, mid value).
Tone sum over 401 tones: +26.0 dB. Moving part: change amplitude against the carrier = 4 pi d / lambda for movement d (5 mm gives 0.67, -3.5 dB; 2 mm gives -11.4 dB; 4 mm -5.4 dB; 0.3 mm -27.9 dB). Walking: full change, but the difference of two sweeps costs 3 dB.
Needed SNR for a Rayleigh-fading target (Swerling I, as in lit_people.md): SNR = ln(Pfa)/ln(Pd) - 1 = 18.42 / 0.1054 - 1 = 173.8 = 22.4 dB for Pfa 1e-8, Pd 0.9.
Time = frames needed x 0.04 s. Frames are added coherently up to 10 s (the sway line stays coherent for a few seconds; estimate), then only as the square root of the count.
Gain added in the second block of the table: 6 dBi antenna at each end (+12 dB, Vivaldi datasheet class, estimate) and 16 coherent pairs (+12 dB, modelled) = +24 dB.

Range R is 4, 6, 8 m for 1, 2, 3 walls (garden wall plus facade is already 2 walls for the first room). Body -4 dBsm, chest only -14 dBsm (10 dB below body, estimate), cat -17 dBsm (estimate), cat chest -20 dBsm.

| Person state | Walls (R) | Movement | Echo, one sweep, dB (re 1 uW tone) | SNR after 401 tones, one sweep, 1 pair, dB | Time, 1 pair, no extra gain | Time, +24 dB | False alarm cause |
|---|---|---|---|---|---|---|---|
| Walking | 1 (4 m) | 1 m/s, 21 Hz | -107.6 | +19.4 | 0.12 s | under 0.01 s | officer's own motion, fan |
| Walking | 2 (6 m) | same | -140.7 | -13.7 | 162 s | 0.64 s | same, plus ghosts from wall mirrors |
| Walking | 3 (8 m) | same | -171.7 | -44.7 | about 57 h | 18 h | cannot be trusted |
| Standing, sway | 1 | 5 mm | -107.6 | +18.9 | 0.12 s | under 0.01 s | air draught on a curtain |
| Standing, sway | 2 | 5 mm | -140.7 | -14.1 | 180 s | 0.72 s | curtain, fan, officer shake |
| Standing, sway | 2 | 2 mm | -140.7 | -22.1 | 1128 s | 4.5 s | same |
| Standing, sway | 3 | 5 mm | -171.7 | -45.1 | about 63 h | 23 h | none usable |
| Sitting or hiding, breath only | 1 | 4 mm chest | -117.6 | +7.0 | 1.4 s | 0.01 s | officer's own breath |
| Sitting or hiding, breath only | 2 | 4 mm chest | -150.7 | -26.1 | 2820 s | 12.6 s | officer's breath at the same 0.2 to 0.3 Hz |
| Hiding, heartbeat only | 1 | 0.3 mm | -117.6 | -15.5 | 249 s | not shown | none usable |
| Cat walking | 2 | full change | -153.7 | -26.7 | 3232 s | 16.6 s | looks like a still person |
Walls at 10.7 dB: 2 walls, sway 5 mm needs 0.1 s with the +24 dB. At 19 dB: 3258 s. Damp walls (+8 dB one way) put 2 walls at about 80 h without the gain (modelled), so a damp 2-wall case is as bad as 3 dry walls.
Sanity check against P1: their 90 dB wall is worse than our 2 walls (52 dB) and near our 3 (78 dB), and they detected walkers at 10 m with 60 dB more power. Our table says the same thing from the other side: 3 walls at -30 dBm per tone is hopeless, 30 dB more power cuts the coherent time by 1000.

Answers to the sharpened question:
- Smallest movement that works: 2 to 5 mm of whole-body sway, found in the stand-still case through 2 walls in 0.7 to 4.5 s with the extra gain. Breathing chest motion is 3 to 5 dB weaker than sway in this model but needs 18 times longer, because the chest is a smaller target (assumed 10 dB). Heartbeat is not usable.
- Officer time: stand still 5 s per stop through 2 walls (ground floor, first room), 20 s to catch a sitting person; a walker needs 1 s. At 3 walls nothing works.
- Hiding still holding breath: not seen through 20 cm concrete in P1 either. Our table gives no answer below 0.3 mm.

## Human, cat, fan, curtain
- Cat against human by echo: 11.8 dB (length squared, modelled) to 13.6 dB (weight, estimate) lower, a cat walking at 2 walls needs 16.6 s against 0.64 s for a person (same gain). Rule: a target that needs more than 10 times the dwell is "small". P2 shows the overlap: overweight cats and dogs reach the human level. Use only as a weak vote.
- Height: a cat is under 0.5 m, a sitting adult 1.0 to 1.2 m, a standing adult 1.6 to 1.8 m. Our pole has two rows 0.4 m apart. Height resolution is lambda R / (2 L) = 0.094 x 6 / 0.8 = 0.7 m, and 0.6 m at 8 m for a 1 m aperture (modelled, E_people.md). A 1 m tall pole or a second pass at another height is needed. This is the strongest separator we can build.
- Speed lines: walking torso 21 Hz, limbs 3 m/s about 64 Hz, cat at 0.5 m/s about 11 Hz (2v/lambda). At 25 sweeps per second only 12.5 Hz is visible, so all of these fold. A cat or a person cannot be told by speed with a VNA; a 1 ms chirp radar like P1 could.
- Fan: tip speed 12.6 m/s gives 269 Hz and moves 0.5 m during one 40 ms sweep, so the fan smears into a broad echo. It sits above 2.4 m and at a fixed spot. A blade-pass line at a multiple of 10 Hz (3 blades at 200 rpm; the blade count is an assumption) is a periodic comb; sway is a 0.1 to 1 Hz line with no harmonics. Reject echoes above 2.4 m.
- Curtain: moves with air from a door or air conditioner, with no repeated cycle, and is a dielectric sheet with a very small echo. No source or number found; unknown.
- Officer: his own phase noise (0.7 rad for 5 mm) is as big as the signal, so the stand needs a braced pole and a reference from the facade echo (E_people.md finding 2). Using a second, fixed pair to confirm is the best fix: a still pair does not see the walker's motion.

## Where it breaks
- 3 walls, damp walls and 19 dB walls: more than 3000 s at 2 walls, so the stop cannot work (modelled).
- Sway of 5 mm is an estimate. The one search for measured sway gave only centre-of-pressure speed of about 9 mm/s in young adults (search summary, not read), not a displacement. Test it before relying on it.
- Gains of +24 dB are assumed (antenna datasheet class and 16 coherent pairs). One pair, isotropic, gives the first time column.
- The 22.4 dB detection level assumes a Rayleigh target. A non-fading one needs 14 dB, 8 dB less (about 6 times shorter).
- Everything else in the room that moves (curtain, plants, birds, the officer) has no false-alarm rate yet.

## Test for tonight
Use only the noise model, no ray trace. For one empty-villa walk file in `data/oneside/` (or white noise at sigma = 6.3e-6), add a synthetic point echo at 6 m, 2 walls, of amplitude 10^(-140.7/20) with sway d(t) = 5 mm x sin(2 pi 0.3 t), 25 sweeps per second, using `oneside.add_noise` with t_pair = 0.04 s. Sum 16 identical pairs with independent noise. Take an FFT of 0.7 s, 3 s and 10 s windows over 20 000 empty runs for the false-alarm rate and 2000 runs with the person for the detection rate. Pass: detection at least 0.9 at false alarm at most 1e-8 (use the exponential tail to extend) with 0.7 s window. Fail: needs more than 3 s, which means the +24 dB is not real and 2 walls moves to the 180 s row.

## Sources
- Peabody et al. 2012 [full]. https://www.ll.mit.edu/sites/default/files/page/doc/2018-05/19_1_4_Peabody.pdf
- Wang et al. 2019 [full text, figures not seen]. https://www.mdpi.com/1660-4601/16/22/4462
- Adib, Kabelac, Katabi 2015 [part]. https://www.usenix.org/system/files/conference/nsdi15/nsdi15-paper-adib.pdf
- Schultz, Burgener, King, Proc. IRE 1958 and Ram et al. TGRS 2010 [summary, via lit_people.md and lit_pointbody.md].
- Postural sway: search summary only [summary]; Chinese search (through-wall stationary human, breathing, micro-Doppler): pages found but not opened, e.g. https://jeit.ac.cn//cn/article/pdf/preview/10.11999/JEIT211042.pdf (breathing detection with prior SNR estimate for UWB through-wall radar) [summary].
- Our files: effect_sizes_2026-12-16.md (fan 268 Hz, walker 21 Hz) [source], E_people.md, lit_people.md, lit_pointbody.md, sim/oneside.py lines 31 and 66.

## Links I could not open
- Postural sway amplitude in mm (RMS of body sway in quiet standing): no paper opened. Results found were https://pmc.ncbi.nlm.nih.gov/articles/PMC10170532 and https://pmc.ncbi.nlm.nih.gov/articles/PMC8623280, not read. Needed to replace the 5 mm estimate.
- Penn State "Through-the-wall detection of stationary human targets using Doppler radar" https://pure.psu.edu/en/publications/through-the-wall-detection-of-stationary-human-targets-using-dopp/ : needed for a measured distance and wall type for sway-only detection. Not opened.
- Human against animal through a wall (400 MHz study, beagles) from lit_people.md: authors not confirmed.

## Check by the main session (21:05, simulated, `sim/lab/sway_test.py`)

The 0.64 to 0.72 s times above are wrong in practice: one sway at 0.3 Hz lasts 3.3 s, and a shorter window cannot separate it from a still object. With still echoes removed and 1 false alarm in 1,000: two dry walls, 5 mm sway, 16 ideal pairs give 0% at 0.7 s, 19% at 1.5 s, 91% at 3 s, 100% at 6 s. With 2 mm sway: 6% at 6 s, 62% at 30 s. One pair: 4% at 30 s. Damp walls, one pair: 0% at 30 s. White noise only, one person, no fan, no curtain, no officer shake, ideal sum over 16 pairs.
