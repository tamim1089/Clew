# How radar-simulation researchers make a simulation real, and where ours stands
Written 2026-12-22, from 06:32. Read in full: the two US Army lab papers and the five recent papers below. Everything about Clew is simulated unless it says otherwise.

## What they do that we do not
1. **They measure one real place and model the same place.** The US Army lab surveyed an empty barrack by hand, built it from 40,000 triangles, then drove a real radar past it (Dogaru and Le 2008, https://apps.dtic.mil/sti/pdfs/ADA503440.pdf). Our checks only compare our code with itself.
2. **They check the ray tracer against an exact wave solver.** For a furnished room the two agree within about 2 dB at 8 of 9 points; at the far room corner the ray tracer is 6 to 9 dB too strong at 0 degrees elevation (Dogaru and Le 2010, table 2, https://apps.dtic.mil/sti/pdfs/ADA522101.pdf). So: do not trust our corner echoes.
3. **They sort every mismatch by cause before they change a number.** In a real office a physics-only radar simulation put 70.8 % of the strong echoes in the right place. Of the misses, 33 % were shifted, 26 % too weak, 22 % came from missing physics, 16 % were peaks with no support, 3 % were missing paths (mmRadarTwin, https://arxiv.org/abs/2607.28108).
4. **They write the pass mark first, then test on measured data.** One such study won in simulation and lost on a real street, by 3.2 to 4.1 dB, with our own simulator (Sionna RT). Cause: "the simulated channels were too clean" (https://arxiv.org/abs/2611.05128).

## Which factors mattered most in their measurements
| Factor | What they saw | In our simulator tonight |
|---|---|---|
| Clutter and rough surfaces | measured street has 16 to 21 % of its energy in late echoes, the ray-traced one 0 to 11 % | missing: scattering is switched off (R017) |
| Real antenna pattern, position and direction | decide the match more than any solver setting (Rome, https://arxiv.org/abs/2507.19653); measured patterns bring the error to about 4 dB (their ref. 9) | partly: a standard pattern, no measured one (R060, R066) |
| Material of furniture, metal legs, thin wood | worst errors sit around cupboards and under the table; up to 12 dB in signal strength (lab room, https://arxiv.org/abs/2605.10352) | partly: one value per material (R023) |
| Antenna closer than its far-field distance | larger error at 0.35 m from a 12 cm horn | an 18 cm antenna needs 1.04 m at 4.8 GHz (calculated): the house wall at 1.8 m is far enough, the ground under the 0.35 m foot row is not |
| Metal air ducts, roof gutter, window frames, lamps, studs | bright lines in the real picture, some brighter than the walls | ducts yes, frames and lamps no (R021, R035) |
| Block walls eat the signal | only the first two block walls were visible; nothing behind them, at 0.3 to 1.8 GHz | loss is in. Noise is heat noise at 1 microwatt: the strongest echo is 47 dB over it per tone (simulated, G42 west). The LibreVNA's floor is 53 dB higher (R070) |
| Walls that run away from the radar | not visible from that side; need a second side | in: this is why we walk around all four sides |
| Ghost of a person on the wall behind | seen in the exact solver | in for walls, not tested for people |
| Front and back face of a wall | visible as two lines | was missing; added tonight in sim/walk_slab.py |
| Radio traffic, phase noise, channel errors | they remove interference and mismatch before imaging | missing (R074, R075, R077) |

## What we test tonight
All levels are assumptions unless a source is named. They are added to clean scans of villa G42 by results/oneside/around/reality/stress.py; walls are then found with the frozen version 3 rule.
- clutter: small scatterers all over the house carrying 10 % of the energy of the inside echoes (size from the measured street above)
- bands: no transmission in phone, Wi-Fi and satellite bands (1.559-1.610, 1.805-1.880, 2.110-2.170, 2.400-2.4835, 2.500-2.690, 3.300-3.800 GHz)
- chan: 0.5 dB and 4 degrees left over on every antenna pair after calibration
- floor: noise 70 dB under the total signal
First all four at once; only if walls get lost, one at a time.

## What came out (all simulated, read from the score files at 06:46)
Villa G42 has 36.5 m of real inside wall. The rule is the frozen version 4 (version 3 in brackets). The foot and street scans were left clean in these runs, so they are kinder than a full test.

| Added to the side scans | Wall shown, m | Wall drawn wrong, m |
|---|---|---|
| nothing | 32.7 (32.65) | 0 (0) |
| front and back face of every wall | 30.4 (32.7) | 0 (0) |
| blocked bands: 118 of 401 tones off | 14.85 (14.7) | 0 (0) |
| blocked bands, clutter, channel errors, noise floor | 14.85 (14.7) | 0 (0) |

- Villa G43 with both wall faces: 35.8 of 35.8 m shown, 2.8 of 39.05 m drawn wrong (0.55 m wrong when clean).
- The blocked bands do all the damage. With them, no inner wall that runs along y is found (0 marks), and the dot files are 2 to 3 times smaller.
- This does not show that clutter, channel errors and noise are harmless. They were tested here only on top of the band loss, which had already removed the weak walls. The run without the band loss is label `noband`.
- Both-face test: the 10 cm slab response was put on every echo, outer walls and furniture included, which is harsher than a real house.

## Repair for the blocked bands
Each sweep is made of a few sharp echoes in delay, so the missing tones can be computed from the good ones (results/oneside/around/reality/fill.py, sparse recovery by accelerated soft thresholding). The idea is known: a US Army patent describes recovery of missing bands in ultra-wideband signals ([US 8,824,544](https://patents.google.com/patent/US8824544), Nguyen and Do). A 2026 preprint gets close to the full-band error with 50 % and 75 % of the band when few range cells hold an echo, in simulation only ([2605.29364](https://arxiv.org/abs/2605.29364)).
First check, no noise, 273 sweeps of G42 west, 3 to 14 m deep: inside echoes -105.1 dB, error with tones missing -107.3 dB, error after the repair -134.7 dB.

### Repair on noisy data, villa G42 (scored 06:58)
Clutter, channel errors, noise floor and heat noise were added first, then the bands were switched off, then the tones were rebuilt.

| Run | Wall shown, m of 36.5 | Wall drawn wrong, m |
|---|---|---|
| bands off, no repair, foot scans blocked too | 11.35 | 0 |
| clutter, errors, noise, all bands open | 32.8 | 24.95 |
| the same with bands off and rebuilt | 32.8 | 18.45 |

- The repair gives the lost walls back.
- The table above this one hid a second failure: clutter, errors and noise draw 25 m of false wall once the weak walls are not already lost. Single-effect runs (labels chan, clutter, floor, bfill) show which one.
- Dropped: calibrating every antenna pair on the outer wall's own echo (selfcal.py). On G42 west, 3 to 6 m deep, the errors sit at -127.6 dB, 22 dB below the echoes, and the calibration leaves -125.2 dB, so it adds as much as it removes. Its measure of a clean pair already carries 4.2 degrees of ripple from the house itself.

### One effect at a time, villa G42 (read 07:16)
| Added | Wall shown, m of 36.5 | Wall drawn wrong, m |
|---|---|---|
| antenna pair errors only | 32.7 | 0 |
| clutter only | 33.0 | 28.35 |
| everything on side scans AND foot scans, bands repaired | 32.8 | 39.7 |

- Clutter alone draws the false walls. The older strict map draws them, and version 4 takes that map over unchecked (strict part alone: 35.7 of 67.8 m wrong).
- With the foot scans treated the same way it gets worse: 39.7 of 72 m drawn is wrong. The runs with clean foot scans were too kind.
- In all runs above the clutter had new random places for every side of the house. A real house shows the same objects to every side. Label "house" in stress.py puts that right; reruns are labels hfixed, hc10, hc3, hc1.
- Tried and dropped: scaling the learned background to how full the map is (no change, because the strict map does not use it); leaving the strict map out (wrong wall about 1 m, but only 21.35 of 36.5 m shown on the clean scan).

### Clutter at fixed places in the house (read 07:32)
1200 small scatterers per villa, the same ones for every side ("house"), plus antenna pair errors and receiver noise; bands open unless said. Metres of wall drawn wrong:
| Villa, clutter share of the inside echoes | version 3 with tidy | version 4 | version 4 with near side check |
|---|---|---|---|
| G42, 1 % | 0 | 0 | 0 |
| G42, 3 % | 6.05 | 1.0 | 0 |
| G42, 10 % | 45.1 | 11.1 | 1.9 |
| G43, 10 %, blocked bands rebuilt | 0 | 4.25 | 4.25 |
Shown wall stays: G42 32.7 of 36.5 m, G43 35.8 of 35.8 m (version 3: 31.7).
So the earlier runs, with new clutter places for every side, overstated the damage for version 4 (28.35 m became 11.1 m). The near side check helps in G42 and does nothing in G43. Two villas only; the 10 % share is our assumption.

### Ceiling, ground floor walls
results/oneside/around/ceiling/walls.py: G47 to G54 0.866 drawn, 0.128 missed with an echo in the soft maps, 0.007 without. G111 to G120 0.770 drawn, 0.173 with an echo, 0.014 at blind depths, 0.043 without. Clean scans, no clutter.

## Edge echoes had the wrong sign (found and corrected 2026-12-22, 08:13)
How it came up: the furniture agent calculated that a 4 to 5 cm table board is 22 to 30 dB weaker than a wall and said the simulator would show it too strong. Test with our settings (edge diffraction on), free space, metal, simulated:

| Face | Distance | Theory | Before | Corrected |
|---|---|---|---|---|
| Board 1.6 x 0.045 m | 3 m | -18.2 dB | +5.5 dB | -13.8 dB |
| Door edge 0.04 x 2.0 m | 3 m | -19.4 dB | +5.7 dB | -15.4 dB |
| Square 0.2 m | 3 m | -10.6 dB | +7.1 dB | -2.5 dB |
| Chair back 0.45 x 0.45 m | 6 m | -2.8 dB | +5.3 dB | +0.4 dB |
| Washer 0.6 x 0.85 m | 3 m | +2.6 dB | -2.4 dB | +2.3 dB |
| Wall 6 x 3 m | 3 m | 0.0 dB | 0.0 dB | 0.0 dB |

dB relative to an endless mirror at the same place, mean over 1.6 to 4.8 GHz. Theory is the Fresnel integral of the rectangle. An edge moving past the mirror point (3 m, 1 cm of face beyond the point): theory 0.52, before 1.43, corrected 0.56.
Cause: in Sionna RT 2.2.1, `_diffraction_matrix`, the terms for the mirror boundary enter with a minus. The jump of the edge part across that boundary was -0.97 in 12 metal box cases (two polarisations, level and upright edge, three spacings) and in all thin sheets; it must be +1. The straight-through part is right for metal. Correction in `sim/edge_fix.py`.
Still open: faces or strips narrower than about 0.2 m stay 4 to 17 dB too strong, and up to 35 dB when a ray misses one of the edges (0.05 m square at 6 m); the library treats sheets as opaque in the straight-through part. 

Check against an exact solution (reality agent, raw output read again by the main session at 08:28): Macdonald's answer for a point source at a metal half plane, 6 sender angles, 282 receiver places per case, 3.2 GHz, simulated. Mean error of the total field, in units of the free field:

| Formula | Field along the edge | Field across the edge |
|---|---|---|
| Library | 0.110 | 0.126 |
| Edges switched off | 0.099 | 0.090 |
| Corrected (`edge_fix.py`) | 0.039 | 0.004 |
| Full weights (`sim/lab/edge_full.py`, test only) | 0.005 | 0.004 |

So the library's edges were worse than no edges in this test. In 6 of the 282 places no edge path is found, and the error there reaches 1.0 with each formula. Sionna's report (arXiv 2504.21719, eq. 147) has the same signs as the code, according to the reality agent; the paper it cites (Hashimoto 2021, IEEE TAP 69, 4816) could not be opened.
Sheets that let much through: jump of the total at the straight line past the edge, corrected and full weights: plasterboard 0.93 and 0.15, wood 0.94 and 0.23, brick 0.67 and 0.06, concrete 0.06 and 0.12. Doors and furniture are wood, so G501 west and east run once with the full weights. Rule set at 08:27, before the result: if marks at doorways or furniture change by more than 10 %, all scans switch to the full weights.
Consequence: every scan before 08:13 used the old edges.

## Two more faults, corrected at 08:39 and 08:50 (2026-12-22, all simulated)

**Too few rays through walls.** At each wall Sionna lets a ray either pass or bounce, picked at random by power. With 200,000 rays only 18 of about 2,300 paths at the back of G501 touched an inner wall or furniture, and the clean echo of the hallway wall (7.14 m deep) was missing. `sim/ray_share.py` gives both ways an equal share; it changes which paths are found, their strength stays (middle difference 0.000 dB on the paths both runs found).
The number of rays matters more than the shares. One way, against 16 million rays, middle of 82 links at one place (people agent, 09:00):

| Inner walls behind the outer wall | 200,000 | 2 million | 8 million |
|---|---|---|---|
| 0 | -0.3 dB | -0.1 dB | 0.0 dB |
| 1 | -1.5 dB | -0.5 dB | -0.1 dB |
| 2 | -4.9 dB | -2.3 dB | -0.5 dB |
| 3 or more | -10.2 dB | -6.4 dB | -3.0 dB |

An echo goes both ways, so the loss doubles. Behind three or more inner walls 16 million may still be too low.

**False edges at seams.** A wall is built from flat pieces. Every seam echoed like a free edge: 10,338 of 14,597 paths at the back of G501 and 9,514 of 13,263 at the west side (1.5 million rays). `sim/seam_rays.py` stops these rays, `sim/seams.py` scales the seams between two different materials. Checked against theory: within 1 dB up to 0.3 m from the seam, 3 dB at 1 m, up to 10 dB off at 3 m, where the seam is 41 dB under a mirror.

**Consequence:** every scan before 08:53 is void for what lies behind an inner wall.


## A known shortcut, measured at 09:30: reflection at one frequency only
sim/walk.py takes the reflection of every surface at 3.2 GHz (sc.frequency = FC); only the loss inside walls follows the frequency. Found by the upper floor agent, checked in the code. Size of the error, slab straight on, calculated (sim/lab/one_tone_error.py):
| Material | used, dB | true in 1.6-2.4 / 2.4-3.2 / 3.2-4.0 / 4.0-4.8 GHz | peak over the band, true minus used |
|---|---|---|---|
| outer block 20 cm | -10.7 | -10.1 / -10.2 / -10.3 / -10.3 | +0.4 dB |
| inner block 10 cm | -12.3 | -10.0 / -10.1 / -10.1 / -10.2 | +2.0 dB |
| wooden door leaf 3 cm | -20.0 | -10.2 / -13.9 / -22.8 / -13.3 | +1.9 dB |
| chipboard 1.8 cm | -8.3 | -8.1 / -7.8 / -9.4 / -13.8 | -0.5 dB |
| glass 6 mm | -3.6 | -5.6 / -4.1 / -3.3 / -2.9 | -0.1 dB |

Walls: small, the scans stay valid. Not valid from these scans: any statement about damp from the outer wall's own echo, and any clue from the frequency shape of doors, furniture or glass. A second answer with reflection by frequency and hollow blocks is being built (H_hollow, HOLLOW=1).

## Fifth fault: the list of paths was cut (found 09:36, cause proven 09:41, simulated)

Sionna keeps at most 1,000,000 candidate paths per sender, for all receivers together, and drops the rest without a message. Real scan windows with 52 receivers wanted 2.8 to 3.8 million.
Proof, villa G501, back side, 9.1 m along the wall, antennas 2.0 m high, 2 million rays with equal shares: garden wall echo -39 dB under the outer wall with the limit, -17 dB with room for all paths.
The upper floor agent found it because an echo whose strength follows from geometry was missing (sim/lab/copy_missing.py). Tests with one antenna pair never fill the list, so they missed it.
Fix: sim/walk.py has room for 5,000,000 paths and traces a window again with more room when the list was full; every scan saves `paths_wanted`; sim/lab/scan_check.py runs on every finished scan.
Void for conclusions: the G501 scans with 2 million rays at 1.5 m height and above. The G502 scans with 4 million rays: see the comparison against the control (sim/lab/path_cap_cmp.py).

## Outer wall, once through: is H or Stone nearer to a UAE wall? (2026-12-22, 09:55)

**Answer.** Dry wall: Stone is nearer. Expect about 13 to 15 dB with plaster (Stone's measurement plus a calculation for plaster). H would give more, because it counts part of the loss twice. Damp wall: not decidable. No source I read gives the extra loss of a damp hollow block at our tones. For villa G501, H has 22 dB where 18 dB was asked for, so H is too dark by about 4 dB there, 8 dB there and back. H stays as it is.

**Why H is darker than what we asked for (calculated from the villa files).**
- Stone's 14.9 dB is the whole loss through the wall, with reflection in it. sim/villa_hard.py uses it as absorption alone; the simulator then adds reflection.
- After that the loss is changed again by a random factor of 0.85 to 1.15 and by the random permittivity.
- 12 villas, G501 to G512: asked for 19.1 dB on average (block 15.3, damp 3.7), H has 20.4 dB, from 15.9 to 25.3. The average is 1.3 dB too dark; G501 is one of the darker ones.

**What each source measured**

| Source | Wall | Result | Limits |
|---|---|---|---|
| Stone 1997, NISTIR 6055, [link](https://nvlpubs.nist.gov/nistpubs/Legacy/IR/nistir6055.pdf) | dry US hollow block, 194 mm, no plaster | MEASURED: 10.9 dB at 1.6 GHz, 11.3 at 2.0, 14.9 at 3.2, 14.8 at 4.8 | first arrival only (1 ns window); no data from 2 to 3 GHz |
| Zhekov 2018, [link](https://vbn.aau.dk/ws/files/287592036/mat_attenuation_VBN.pdf), DOI 10.1109/LAWP.2018.2872620 | Danish cavity block, 212 mm, two large holes, no plaster | MEASURED: mean 13.2 dB upright field, 12.4 dB level field, 0.4 to 2.7 GHz; about 10 to 28 dB above 1.6 GHz (read from the figure) | nothing above 2.7 GHz; moisture not stated |
| Thajudeen 2011, PIER B 30, [link](https://www.jpier.org/ac_api/download.php?id=10091004) | hollow block, 299 mm, dry, then soaked and measured for 28 hours | MEASURED, 1 to 3 GHz: from 0 to 28 hours after soaking the loss tangent hardly changes above 1.8 GHz (about 0.19 at 2 GHz, 0.06 at 3 GHz) | the separate dry curve is higher (about 0.3 and 0.09), which would make a dry wall lossier than a soaked one. So I take no damp number from it |

**Plaster (calculated, Stone's block, permittivity 6, loss tangent 0.05, his 1 ns window, mean of five tones).** Bare 12.9 dB. With 15 to 20 mm on both sides 13.4 to 14.8 dB. So plaster adds 0.5 to 2 dB if there is no metal mesh in it. Script: sim/lab/block_plaster.py.

**Damp (assumed).** The 1 to 8 dB in sim/hard_numbers.json is an estimate without a source. If damp raised every loss tangent to 0.08 or 0.12, the wall would have 16 or 19 dB (calculated from an assumed input).

**H_hollow is probably too bright.** G501's outer wall has 11.8 dB with 3.5 dB of damp in it, so about 8 dB dry. That is less than either measured block.
- One UAE maker lists its 400 x 200 x 200 mm hollow block at 1,375 kg/m3 ([link](https://www.emcongcc.com/products/masonry-blocks/), maker's figure). With concrete at 2,100 to 2,300 kg/m3 (assumed) that is 60 to 65 % concrete. sim/hollow.py draws 40 to 56 %.
- Calculated, 24 random dry plastered blocks each: loss 10.8 dB (7.8 to 13.8) as drawn now, 12.9 dB (10.0 to 17.1) at 60 to 65 % concrete. Script: sim/lab/block_weight.py.

- Changed at 09:57: sim/hollow.py now draws 60 to 65 % concrete for all four wall groups. G501's outer wall is 12.2 dB with damp (was 11.8). 24 drawn blocks, dry, bare, with Stone's window: 14.4 dB on average against his 13.0, and 18.3 against 14.9 at 3.2 GHz. The text above describes the older draw.

**Not known**
- No measurement of a UAE block or a plastered UAE wall was found.
- The extra loss from damp, salt or paint at 1.6 to 4.8 GHz.
- Blocks with a 60 mm foam insert, which the same maker sells for outer walls; metal mesh in the plaster.
- Tampere's 2019 paper on moisture in concrete was blocked by the site and is not read. A search summary says 6 to 12 dB more when the outer layer is wet, measured at 7 to 13 GHz; not used here.

**What would settle it:** one wall of a real villa, a VNA with one antenna on each side, dry and after wetting.

## Sixth fault: the duplicate table was too small (found and fixed 09:58, simulated)

Sionna marks each found path in a table to avoid counting it twice. A real path whose slot is already taken is dropped. With 64 million slots and 2.5 million paths about 2 percent were lost at random, more in full windows.
G501 back, 6.1 m along: two random starts differed by -45 dB at an echo of -39 dB, 0.5 to 2 m behind the wall; with 134 million slots or more by -67 dB. 268 against 536 million slots: -92 dB or better.
Scan settings from 09:59 on: 8 million rays, 80 percent through, one sender per trace, room for 8.4 million paths (more when needed), 268 million slots. Left over: ray error, 10 to 21 dB under the echo 2 to 7 m deep in the worse of two windows (sim/lab/spec_cmp.py, sim/lab/ray_seeds.py).

## Seventh fault: wrong distance from an edge to the target (found by the people agent 10:05, confirmed 10:12, simulated)

Sionna needs the distance from an edge to the target for the strength of an edge echo. For a path with fewer touches than the largest depth its loop walks one step too far, to a slot where the edge point is stored. The distance becomes edge, last touch, back to the edge, target.
Wrong are paths that touch something after the edge: about 6 dB too weak, a quarter to a third of all edge paths with 3 to 7 touches. Echoes of flat walls are right.
Size for a scan, G501 back at 6.1 m, 300,000 rays: the change is 42 dB under the outer wall echo itself, 23 to 24 dB under the echo at 0.5 to 4 m, 9 dB under it at 4 to 7 m and 20 dB at 7 to 10 m; at 9.1 m along 21, 23, 9 and 19 dB. Two separate codes found the same (sim/lab/s_check.py; the reality agent path by path, depth 4 against 6).
Repair: sim/s_fix.py, on in every scan from 10:13 on, field s_fix in the raw file.

## Edge code of Sionna RT 2.2.1: what was read, and what is not checked (2026-12-22, 10:31)

**Faults found**
- Distance behind an edge: image_method.py writes the edge point into the first empty slot of a path, and field_calculator.py steps into it. Paths that touch something after the edge came out too weak, 6 to 7 dB in the middle (G501 back, simulated), unless they had exactly the largest number of touches. Repaired by sim/s_fix.py. Proof: metal rim behind 1 and 2 empty sheets, library 2.77 and 4.21 dB too weak, detour by hand 2.78 and 4.22 dB.
- Edge terms: the library gives the reflection to d1 and d4, the textbook to d3 and d4. With sim/edge_fix.py metal is exact across the rim; along the rim d1 and d3 have the wrong sign (fit over 14 directions). The edge also counts as opaque: the field jumps at the shadow edge by 0.92 of the free field for 4 cm wood, 0.71 to 0.78 for 6 mm glass, 0.07 for 20 cm block. sim/edge_mix.py, EDGE_MIX=2, brings all of them to 0.01. Off by default.

**Read and found clean** (by reading, unless marked tested)
- field_calculator.py: path length, ray tube length, first and last stretch of a path.
- image_method.py: the backward loop skips empty slots.
- paths_buffer.py, add_paths: writes real touches only.
- sb_candidate_generator.py: stores a path at the largest depth as at any other.
- Angles, distance factor L and transition function of the edge formula (tested on metal).
- Our own seams.py, seam_rays.py, edge_fix.py, slab_delay in walk.py, keep_first in fast_sum.py, hollow.py. This was about empty slots only: at edges walk.py and hollow.py had a fault of their own, see the tenth and eleventh fault.

**Not checked**
- Box corners: checked since, see the ninth fault.
- The slab form against a measurement or an exact solution for wood or block. It is supported by smoothness only. The full text of Burnside and Burgener 1983 was not found.
- How seams.py weights, made for the library form, work together with EDGE_MIX=2.
- sb_deterministic.py.
- Rule for everyone who reads paths.vertices: look at the kind of touch first; an empty slot can hold an edge point.

**Largest number of touches.** Depth 8 against 12, G501 back, two places, simulated: the lost part is 22 dB or more under the echo at every depth from 0.5 to 10 m. Depth 8 stays.

## Eighth fault: edges of sheets that let waves through (found 10:15, repaired in all scans from 10:33:50 on 2026-12-22)

The library computes the echo of an edge as if the sheet were opaque. A wooden door, a window pane or an inner wall lets part of the wave through, so the field right behind its edge jumps instead of passing smoothly.

| Sheet | Jump at the shadow edge, library | With sim/edge_mix.py (EDGE_MIX=2) |
|---|---|---|
| Metal | 0.01 | 0.01 |
| Block, 20 cm | 0.07 | 0.01 |
| Wood, 4 cm | 0.92 | 0.01 |
| Plain glass, 6 mm | 0.71 to 0.78 | 0.01 |

The jump is a share of the free field (simulated, sim/lab/edge_smooth.py, run twice, by the agent and by the lead).

Size in a real scan (G501 back, simulated): at x 6.1 m the change is 14 dB under the echo at 0.5 to 2 m deep and 17 dB at 2 to 4 m; the difference between two seeds is 39 and 31 dB under it. The rule fixed before the test (restart when a change is larger than the seed difference) was met, so all scans started again. About 20 minutes of card time were lost.

Not repaired: box corners keep the library's form; the hollow field keeps the solid wall's factors at edges. Support for the formula is the smoothness test; no paper has been read in full for it yet.

## Ninth fault: panes, shut doors and box corners (found 10:36, repaired in all scans from about 10:46 on 2026-12-22, simulated)

**Panes and concrete frames.** They lie in the plane of the wall, so the wall's rim and the pane's rim are one line. The library's duplicate table knows an edge by its two end points only and drops one of the two. Our seams.py then scaled the rest by (Ra - Rb) / Ra, which is wrong for the part that passes straight on.
Repair: sim/joints.py, one rim with (Tb - Ta)(d1 + d2) + (Ra - Rb)(d3 + d4) inside the library's edge formula, at the true angle. Adding both rims would be wrong: one sheet cut in two would then echo at -11.6 dB where the exact value is -62.8 dB (sim/lab/joint_check.py, 2D moment method, thin sheets, one polarisation). The repaired form is 0 to 7 dB off that exact solution, most where the echo is weak.

Shut doors are not in this group: in the villas a shut door is a box 4 cm thick with a gap of about 2 cm, not a sheet in the wall's plane (G501, sim/lab/edge_all.py list). The door row below is therefore a made-up case. The free edge of a door sheet passes (largest jump 0.012 in H). The upright corners of a door box seen from the side are the wooden box corner in the list of known limits.

**Box corners.** Two faces that meet share a line in the same way, and one rim was dropped. Repair: sim/rim_pairs.py, both rims added. A sum of two rims is not a true corner: on metal up to 9 dB off, 17 dB near a null (sim/lab/corner_check.py).

| Place | Jump at the shadow edge, old | New | At the mirror edge, old | New |
|---|---|---|---|---|
| Glass 6 mm in 20 cm block | 0.48 to 0.53 | 0.005 | 0.02 to 0.03 | 0.003 |
| Wood door 2 cm in the plane of 10 cm block (made-up case) | 1.11 to 1.15 | 0.006 | 0.04 to 0.07 | 0.001 |
| Metal box corner | 0.002 to 0.004 | 0.002 to 0.004 | 1.00 | 0.01 |
| Wooden box corner, 2 cm | 0.68 to 0.71 | 0.68 to 0.71 | 0.26 to 0.33 | 0.004 |

Share of the free field, both polarisations, straight and slanted, through our own chain (sim/lab/joint_smooth.py, joint_more.py).

Size in G501 back, 4 million rays, dB under the outer wall echo, 0.5 to 2, 2 to 4, 4 to 7, 7 to 10 m deep:

| Place | Echo | Second seed | Change by joints | Change by corners |
|---|---|---|---|---|
| Window, x 10.56 m | -42 -35 -52 -78 | -83 -51 -60 -66 | -47 -44 -59 -81 | -79 -98 -89 -103 |
| Window, x 9.02 m | -44 -35 -51 -66 | -69 -46 -62 -64 | -49 -48 -61 -72 | -72 -84 -107 -89 |
| Window, x 0.98 m | -47 -37 -55 -64 | -55 -59 -68 -63 | -52 -55 -73 -64 | -56 -84 -110 -96 |
| Plain wall, x 2.50 m | -37 -40 -51 -67 | -51 -62 -59 -64 | -47 -53 -63 -74 | -78 -64 -94 -102 |
| Plain wall, x 6.00 m | -37 -40 -56 -58 | -78 -67 -64 -63 | -47 -53 -59 -64 | -85 -89 -73 -84 |
| Plain wall, x 13.50 m | -37 -40 -60 -70 | -57 -62 -64 -64 | -45 -56 -65 -71 | -60 -67 -93 -100 |

**Not repaired**
- Behind a wooden box corner a jump of 0.7 stays, old and new: past the corner the wave crosses two sheets, and the rays find one of the two rims only.
- Within about 1 m of the point where pane, concrete and block meet, jumps of 0.16 to 0.40 stay (old 0.30 to 1.8). The formula knows endless edges and has no term for the end of an edge. No rim is counted twice there.
- The hollow field (repaired since, see the eleventh fault): it multiplied the solid wall's rim echo by R hollow / R solid. Beside glass or a wood door the error is about as large as the rim echo itself (middle -3 to +2 dB against it), at a free rim -9 dB for 20 cm and -5 dB for 10 cm walls (calculated, straight back, sim/lab/hollow_edge.py).
- T and R of pane and door are those of 3.2 GHz, as for every other echo in H.

## Tenth fault: edges kept the passage of 3.2 GHz (edge_tones, found 10:54, repaired in all scans from 11:18:01 on 2026-12-22, simulated)

walk.py gives a wave that passes through a block wall its slab delay and its loss at every tone. The echo of the wall's edge kept the value of 3.2 GHz. Away from 3.2 GHz the two no longer fit together, and the field behind the edge jumped: by 0.63 of the free field (middle of 5 tones, largest 0.96) at a 10 cm wall, by 0.06 (largest 0.16) at a 20 cm wall. Earlier tests ran at 3.2 GHz only and did not show it.
Repair: switch_H in sim/hollow_rims.py, field edge_tones in the npz. Delay and loss are still defined in walk.py only. Largest jump now 0.013 at block walls. H at 3.2 GHz is unchanged (-79 dB, below the -72 dB by which two equal runs differ).

## Eleventh fault: the hollow field treated an edge as a reflection (hollow_rims, found 10:48, repaired in all scans from 11:18:01 on 2026-12-22, simulated)

hollow.py multiplied the solid wall's edge echo by R hollow / R solid. An edge needs T and R of the hollow wall itself, and of the pane or frame beside it. Repair: switch in sim/hollow_rims.py, field hollow_rims in the npz. H_hollow of earlier scans is not to be used.

| Hollow wall, jump at the shadow edge, middle of 5 tones | Before | After |
|---|---|---|
| 20 cm: free rim / glass / wood door | 0.52 to 0.54 / 0.25 to 0.28 / 0.09 to 0.16 | 0.011 or less |
| 10 cm: free rim / glass / wood door | 0.63 to 0.75 / 0.58 to 0.63 / 0.39 to 0.45 | 0.013 or less |

**Size of both in G501 back**, 4 million rays, dB under the outer wall echo, 0.5 to 2, 2 to 4, 4 to 7, 7 to 10 m deep (sim/lab/hollow_rims_size.py):

| Place | H echo | Second seed | Change, tenth | Hollow echo | Second seed | Change, eleventh |
|---|---|---|---|---|---|---|
| Window 10.56 m | -46 -36 -52 -80 | -86 -59 -67 -66 | -76 -79 -83 -102 | -45 -33 -46 -73 | -78 -53 -60 -56 | -56 -47 -68 -86 |
| Window 9.02 m | -46 -35 -51 -67 | -90 -67 -68 -64 | -75 -77 -83 -98 | -44 -32 -45 -62 | -81 -62 -62 -55 | -48 -42 -69 -81 |
| Window 0.98 m | -48 -37 -55 -82 | -65 -72 -69 -68 | -76 -81 -99 -90 | -44 -33 -49 -64 | -62 -53 -59 -58 | -49 -42 -76 -74 |
| Plain wall 2.50 m | -37 -40 -52 -68 | -75 -69 -59 -76 | -63 -77 -81 -91 | -35 -33 -45 -50 | -71 -67 -54 -61 | -46 -55 -61 -75 |
| Plain wall 6.00 m | -37 -41 -59 -59 | -91 -83 -69 -67 | -67 -77 -79 -80 | -35 -34 -51 -48 | -79 -70 -62 -59 | -51 -55 -64 -64 |
| Plain wall 13.50 m | -37 -40 -61 -73 | -74 -69 -67 -82 | -65 -77 -83 -89 | -35 -34 -48 -62 | -70 -66 -64 -67 | -51 -61 -67 -72 |

The tenth is small (20 to 44 dB under the echo), the eleventh large (4 to 16 dB under it at 0.5 to 2 m).

**Which scans count:** started 11:18:01 or later, with s_fix 1, edge_mix 2, joints 1, rim_pairs 1, edge_tones 1, hollow_rims 1 in the npz.

**Test of all edges:** sim/lab/edge_all.py, to be run again after every change of the simulator. Sheets and neighbours as they occur in G501, 5 tones, both polarisations, straight and slanted, H and H_hollow; a row passes at 0.05. Plain blocks: 118 of 123 rows passed in the first full run (results/oneside/around/profile/edge_all_plain_1.txt); two of the five were level sheets in H_hollow and were corrected for the straight case. The three others are the corners below. Damp blocks: only the rows with a block wall were run, 22 of 22 pass (edge_all_damp.txt). After the last correction the plain table was run again in parts only.

## Twelfth fault: double bounces in a corner were dropped (short_bounces, found 11:36, confirmed 11:39, repaired in all scans from 11:40:40 on 2026-12-22, simulated)
Sionna drops a path when the piece between two bounces is under 1 cm (MIN_SEGMENT_LENGTH in image_method.py). With sender and receiver at the same height the double bounce wall plus ground, or wall plus ceiling, hits the corner exactly and the piece is zero. Equal height pairs lost that echo, mixed pairs kept it.
| Wall plus ground, G503 west, dB relative to the outer wall | 2.0/2.0 | 2.0/2.3 | 2.3/2.3 | 2.9/2.9 | 3.2/3.2 |
|---|---|---|---|---|---|
| before | -62.4 | -27.4 | -64.0 | -76.0 | -74.9 |
| scan code with the repair | -24.9 | -27.4 | -28.3 | -37.1 | -42.5 |
Repair: limit 0.1 mm, senders 2 mm lower and receivers 2 mm higher in the trace, saved heights unchanged (sim/walk.py, short_bounces and run_split).

### What it uncovers: an inner wall fades near the hung ceiling
The rooms have a hung gypsum ceiling (12.5 mm) at 2.69 to 2.90 m. Its double bounce with an inner wall lies only 0 to 5 cm behind the wall's own echo, is almost as strong at grazing angles, and has the opposite sign.
| Mean antenna height, ceiling at 2.80 m | 0.5 to 1.9 m | 2.15 | 2.30 | 2.50 | 2.70 | 2.90 | 3.05 | 3.20 |
|---|---|---|---|---|---|---|---|---|
| Inner wall against the wall alone, dB, middle over 3 to 13 m (calculated) | -0.1 to +1.5 | +3.8 | +2.3 | -5.0 | -26.6 | -3.6 | +0.7 | +2.8 |
Seen in the path list of G503 back at x 1.3 m (simulated): 2.6/2.6 m, wall -48.9 dB and ceiling echo -49.0 dB, 0.3 cm apart, phases 161 degrees apart.
Rule for the radar: keep the mean antenna height 0.4 m or more away from the ceiling height. 1.5 to 2.3 m works for every ceiling in the practice villas. The front pole scan (2.6 and 2.85 m) is weak for inner walls downstairs; the front also has the plain rows, which are not affected.
Not known: how strong the effect is on a real ceiling with lamps, frames and gaps. A test with one inner wall and one gypsum ceiling would show it.

## Known limits of the edge echoes (2026-12-22, simulated unless noted)

| Limit | Jump, share of the free field | Size in the echo |
|---|---|---|
| Inner wall ending on an outer wall (T): no edge echo | 0.23 | at most 14 dB under the echo |
| Corner of two outer walls (L), corner at the side | 0.23 | with the next row: at most 25 dB under the echo |
| Wooden box, corner at the side | 0.71 | see above |
| Level sheets, slanted, H_hollow only: 3 cm wood / slab beside chipboard | 0.14 / 0.10 | not measured |
| Pane, concrete and block meeting, within about 1 m | 0.16 to 0.40 | not measured |
| End of an edge at a corner: the path is dropped about 1 cm before the next edge begins, no path for the corner itself | found by the people agent, size of the jump not listed here | paths within 2 cm of an edge end: at most 13 dB under the echo |
| Open door: a real one has its leaf standing in the room, our villas leave the leaf out | not a jump, a missing object | from the front 0.2 dB or less, from the side up to 3.3 dB (full field, against the empty doorway) |
| Shut wooden door seen from 1 m beside the doorway | not a jump: 10.5 dB (along) and 11.2 dB (across) too strong | its repair changes 0 of 42 window values by more than a second seed (solid block) |
| Metal box corner against the textbook | none | up to 9 dB off, 17 dB near a null |

Sizes: 12 places in G501, back and west, 6 of them within 1 m of a T, 4 million rays, 0.5 to 7 m deep (sim/lab/corner_size.py). For L and the wooden box the size is the change by a trial repair (CORNERS, off) that brings L to 0.05 but the box only to 0.49, so the box may be somewhat larger. For T it is the change when the inner walls end 1.5 cm before the wall they meet.

Number of rays (sim/lab/corner_rays.py): the echo of one box corner in the open, wood or metal, is the same to 0.01 dB from 100,000 to 8 million rays, three seeds each; at 20,000 one of three seeds missed a rim and came out 5 to 6 dB weaker. In G501 back more rays find more corner paths: second rims joined 24 at 200,000 and 160 at 2 million (one place, 9 receivers). 8 million was not reached there, the card ran out of memory.

End of an edge (sim/lab/edge_ends.py, same 12 places, but 200,000 rays, so the echo below 4 m is up to 23 dB weaker than with 4 million): the change when all paths that touch an edge within 2 cm of its end are taken out. It is a stand-in for the missing corner echo, which the tracer cannot give. Smallest distance to the echo: 15 dB at 0.5 to 2 m, 17 dB at 2 to 4 m, 13 dB at 4 to 7 m; 0 of 12 places within 10 dB. About 2 to 3 % of the edge paths are of this kind.
The place where it was found (G501 back, x 10.15 m, sill at 1.00 m): the 3.8 cm between column edge and glass edge are neither a frame nor a gap. villa_hard.py puts a 30 cm column every 5 m (here 9.85 to 10.15 m), the window drawn at random begins at 10.112 m and cuts into it. Beside the window the column ends at 10.112 m, above and below it goes on to 10.15 m. A real builder would not cut a column for a window.

Reflection R and passage T of thin sheets in H are those of 3.2 GHz (calculated, straight on). H_hollow has them at every tone.

| Error in H | 1.6 GHz | 4.8 GHz |
|---|---|---|
| Glass 6 mm, R | 3.3 dB too strong | 0.7 dB too weak |
| Glass 6 mm, T | 1.6 dB too weak | 0.7 dB too strong |
| Wood 2 cm, R | 1.0 dB too weak | 8 dB too strong |
| Wood 2 cm, T | within 0.3 dB | within 0.3 dB |

## Jiggle test and list of thresholds (22 December, 12:06, simulated, laptop)
Question: is there another fault that hides when everything is lined up, as the twelfth one did?
Three windows (G501 back, G502 east, G503 west), 16 height pairs, 12 moves of 3 and 15 mm, 300,000 rays, without the hollow block response. Raw numbers: `results/oneside/around/profile/jiggle/`, recounted from the files by the main session.

| Window | Moves over the limit, of 768 | Largest change for 3 mm, up to 4 m deep | 4 to 7 m deep | Control with the old fault |
|---|---|---|---|---|
| G501 back | 0 | 0.3 dB | 0.1 dB | fails in 4 places, up to 19.8 dB |
| G502 east | 0 | 0.6 dB | 1.0 dB | fails in 1 place, 3.5 dB |
| G503 west | 4, all one height pair | 0.2 dB | 7.9 dB | fails in 4 places, up to 16.5 dB |

The limit was loose from 4 m on (3 times the spread between seeds, up to 41 dB), so there the changes themselves count and not the pass mark.
No second fault of that kind was found. The thresholds in the tracer that were switched one by one change the two windows tested by less than a second seed does, except the shortest piece of 1 cm, which is repaired. Not checked: whether our call uses source boxes.

**New weakness, not repaired:** an echo that touches an edge and then bounces several times is not found, even with 6 million rays. Example in G503 west, 2.9 to 3.2 m: outer wall, air duct, slab, outer wall. The path crosses the outer wall exactly where the block ends and the concrete beam begins, so a move of 1 mm changes the echo from -64 to -56 dB under the outer wall. It was seen in 1 of 48 height pairs and only from 4 m deep on. With 8 million rays and in other villas it is not tested. The scans were not stopped for it, because from 4 m deep on the rays alone already bring errors of 10 to 11 dB in the worst window.

## Check against a separate solver (2026-12-22, all simulated)

A two-dimensional full-field solver (`sim/lab/fdtd2.c`, no shared code with the tracer) was run on simple cases. dB = tracer minus full field.

| Case | Difference |
|---|---|
| plain 20 cm wall | 0.1 |
| wall and ground corner (repair `short_bounces`) | 0.3 to 0.8 |
| end of a 10 cm wall, from the side | 1.0 |
| end of a 10 cm wall, seen end on | -1.3 |
| box, back side | 1.7 |
| window, from the front | 4.7, too strong |
| wooden box corner, from the front | 10, too strong |

Cells of 2.5 mm, mean of 9 receivers (`corner_table.json`, corrected at 12:49: before that the depth window cut off part of the echo for senders 1 m aside):

- **Metal corners need the repair `rim_pairs`.** Without it they are 3 to 46 dB too weak, with it -4.5 to +4.0 dB off.
- **Wood corners are 6 to 16 dB too strong with it**, 3 to 10 dB too strong without it.
- **The free edge of every thin sheet is too strong**, 0.5 to 7.5 dB for 2 cm wood and 4.3 dB for a 20 cm wall. The cause is the tracer's own edge formula.

**Leaf in open air, does not occur in our villas: its end is 14.6 to 15.6 dB too strong**, both polarisations, 0.5 and 1 m aside. Every leaf in the scans is shut, with a wall end 2 cm beside it; that case is tested separately. A leaf in the villas is a closed box of two 2 cm skins, so the tracer adds the rims of box corners where the full field sees the end of 4 cm of solid wood.

**Shut door in its doorway** (10 cm wall, 2 cm gaps, leaf 0.9 m wide and 4 cm thick), dB under the plain wall peak. For the sender 1 m beside the doorway the plain wall echo is taken off first.

| Sender | Field | Shut: full / tracer | Open: full / tracer | Shut minus open: full / tracer |
|---|---|---|---|---|
| in front | along | -14.4 / -13.9 | -21.5 / -21.7 | +7.2 / +7.8 |
| in front | across | -14.9 / -14.1 | -22.7 / -27.1 | +7.8 / +13.0 |
| 1 m beside | along | -34.9 / -24.4 | -35.7 / -33.9 | +0.8 / +9.6 |
| 1 m beside | across | -38.0 / -26.8 | -36.4 / -33.6 | -1.6 / +6.8 |

From the side a shut door looks almost like an open one in the full field (within 2 dB), but 7 to 10 dB stronger in the tracer. From the front the tracer is right for a shut door. Two sender places and one door width were tested.

**Leaf standing open at 90 degrees, as in a real open door** (our villas leave it out). Against the empty doorway the full field gives +0.0 dB (along) and +0.2 dB (across) from the front, +3.3 and +1.2 dB from 1 m beside. One hinge side was tested.

**Edge strength from the full field: failed, not built in.** Tables from the full-field solver replace the tracer's edge formula (`sim/edge_tab.py`, two switches, both off).

| Switch | Result | What it missed |
|---|---|---|
| Door leaf as one end of a 4 cm sheet | 17 of 18 cases inside the limits; shut door from the side +10.5 to +0.3 dB (along), +11.2 to +1.7 dB (across) | leaf in open air, sender 1.2 m in front, along: +3.05 dB against a limit of 3 |
| Free ends of walls | all 24 planned check angles inside the limits | 10 cm wall near the mirror direction gets 2.1 and 2.2 dB worse than now, 2 allowed |

Both were judged after a coding error was fixed at about 13:26 (the table entry for 0 degrees lay on the wrong side of the mirror direction). Before the fix they failed more clearly.
**Doors seen from the side are not to be trusted in any score.**

**Six real windows** (G501 and G502, three sides, 300,000 rays, 36 values, rerun at 13:02; the first run had west and east at the back side's standing distance and is void). A value counts when the change is larger than the change by a second seed.

| Change | Above the second seed | Closest to the echo |
|---|---|---|
| `rim_pairs` off | 2 of 36, one by 0.1 dB and one by 11 dB (G502 east, 2 m rows, 0.5 to 2 m) | 8 dB under it (G501 back) |
| trial repair WEDGE and THIN | 10 of 36, by 5 to 24 dB | 12 dB under it (G502 east) |
| WEDGE alone | 3 of 36 | 11 dB under it (G502 back) |

`rim_pairs` stays on, because metal corners need it.

The two table switches, each alone, in these six windows and in G501 west 8.0 (1 m beside a shut door), 42 values:

| Switch | Above the second seed | Closest to the echo |
|---|---|---|
| Door leaf | 0 of 42 | 26 dB under it |
| Free ends of walls | 10 of 42, by 0.6 to 14.5 dB | 14.5 dB under it (G502 west 8.5), there below the seed |

The door switch is therefore closed, and the error at doors is a known limit. In G501 west 8.0 the edge of the shut door lies 72 dB under the outer wall echo, because the wave crosses the 20 cm outer wall twice. The wall table gets one second test. These windows use solid block, not the hollow block table of the scans; with that table the size is not measured.

**Trial repair by formula: failed, not built in.** WEDGE = textbook corner term for closed corners, THIN = weaker edge for sheets that let waves through. The limits were set before the test on 12 cases the formula had not seen: metal 2 dB; free ends 3 dB along and 5 dB across the edge; 10 cm wall end 3 dB; wood corners closer than now and at most 6 dB off; nothing more than 2 dB worse than now. dB = tracer minus full field.

| Unseen case | Now | WEDGE and THIN | WEDGE alone | THIN alone | Verdict on both together |
|---|---|---|---|---|---|
| metal corner, 0.5 m, field along | +3.3 | +0.2 | +0.2 | -1.0 | pass |
| metal corner, 0.5 m, field across | -2.6 | +0.1 | +0.1 | -4.0 | pass |
| wood, one corner, 0.5 m, field along | +13.5 | +4.8 | +8.1 | -4.6 | pass |
| wood, one corner, 0.5 m, field across | +11.6 | -0.5 | +3.6 | +0.1 | pass |
| wood 2 cm end, 0.5 m, field along | +5.8 | -0.3 | +5.8 | -0.3 | pass |
| wood 2 cm end, 0.5 m, field across | +3.9 | -1.7 | +3.9 | -1.7 | pass |
| wood 2 cm end, 1.4 m, field along | +8.1 | +0.0 | +8.1 | +0.0 | pass |
| wood 2 cm end, 1.4 m, field across | +7.1 | -8.1 | +7.1 | -8.1 | fail |
| wood 4 cm end, 0.5 m, field along | +10.8 | +1.9 | +10.8 | +1.9 | pass |
| wood 4 cm end, 0.5 m, field across | +5.5 | -5.1 | +5.5 | -5.1 | fail |
| 10 cm wall end, 0.6 m, field along | +3.1 | -2.6 | +3.1 | -2.6 | pass |
| 10 cm wall end, 0.6 m, field across | -6.1 | -4.9 | -6.1 | -4.9 | fail |

Three of 12 fail, all free ends with the field across. WEDGE alone fails too: one wood corner is 8.1 dB off against a limit of 6. The next trial, a table from the full-field solver, is described above.

**Joint of block and concrete beam: not explained.** In the control, with the joint 10 cm above the crossing point, the full field gives -86.1 dB and the tracer -94.8 dB. The test was stopped, no conclusion is drawn from it.

All scans up to now are "before the edge repair": free ends of walls are too strong in them. What that does to the door score is not known.

## The radar's own body as a reflector (not in any scan yet)

The outer wall's echo hits the antenna panel, goes back to the wall and arrives a second time. The copy lies at a depth equal to the standing distance a. All values are calculated, on simulated scans.

- Two formulas agree within 1 dB of the lead's for a plate of 10 to 45 cm; the plain cross-section 4 pi A^2 / lambda^2 alone is 1.3 dB too strong at 45 cm and 1.57 m, because the plate is no longer far from the image antenna.
- The designed panel is 45 by 40 cm with antennas on its edges (A_hardware.md, marked as an assumed size; no mechanical drawing exists). As a full metal plate its copy is 10 to 17 dB under the outer wall on the west, east and back sides of G501 and G502, and 13 to 19 dB under after the walk mean is taken off. The scans have 26 to 37 dB under at the same depth. The walk mean removes only 2.5 to 3.7 dB there, because windows change the wall echo from place to place.
- True inner walls within 0.2 m of depth a, both floors: G501 west 9.6 m of 55 m, east 5.3 m of 55 m, back 0; G502 back 7.8 m of 35 m, west and east 0.
- No measured cross-section of a matched patch at 1.6 to 4.8 GHz was found in open sources. One simulated value: an 80 mm patch board at 4.3 GHz has -28 dBsm (arXiv 2306.17406); a metal plate of that size has -9.8 dBsm (calculated). That is one frequency in the antenna's own band.
- Left out: tilt of the panel, a third trip, the gaps of an open frame.

Files: sim/lab/own_body.py (formula and add_copy), sim/lab/own_body_size.py (G501, G502).

### Tilt and fit (calculated)

| Side | a, m | drop at 5 / 10 / 13 / 15 degrees up, dB |
|---|---|---|
| G501 west | 1.76 | 4.1 / 12.6 / 15.5 / 16.3 |
| G501 east | 1.98 | 4.6 / 13.2 / 16.0 / 16.7 |
| G501 back | 2.79 | 5.8 / 14.7 / 16.9 / 17.5 |
| G502 front | 1.57 | 3.5 / 11.8 / 14.9 / 15.9 |
| G502 east | 1.83 | 4.3 / 12.8 / 15.7 / 16.5 |
| G502 west | 2.24 | 5.1 / 13.9 / 16.4 / 17.1 |
| G502 back | 3.29 | 6.3 / 15.2 / 17.2 / 17.8 |

Gain loss both ways with a 65 degree beam: 0.14 / 0.57 / 0.96 / 1.28 dB. The limit (15 dB on every side, under 1 dB) was missed by all three planned angles. 13 degrees, added afterwards, misses it by 0.1 dB on one side.

(Best case, every fit number in this section: the copy is built and fitted from the same outer wall echo.) The fit uses one complex gain for each height pair and band part over the whole walk, with a steady part beside it that carries the panel's measured sway and stays in the data. Chosen on G501, run once on G502: 23.7 / 19.5 / 19.8 / 15.8 dB below the walk mean on west, east, back and front; a made-up wall at depth a loses under 0.5 dB. Without the steady part it loses about 6 dB.

Tilt 10 and fit together leave 2.0 to 10.7 dB under what the scans have there; three of seven sides are nearer than 5 dB (G502 west 2.8, east 4.9, back 2.0). More tilt hardly helps, because what is left then is the fit's own error from the echoes of the house. The gap is not closed. Left out: receiver noise, tilt sway, edges of the plate, changes in the plate during the walk.

Files: sim/lab/own_body_tilt.py, sim/lab/own_body_fit.py.

One filter for all sides of a house together, tilt 10 degrees, 5 mm sway, receiver noise 70 dB under the outer wall (best case). Loud places count less in the fit; this form was chosen on G501 and run once on G502. What is left lies under the scan's present level by:

- G501 west 14.5, east 19.0, back 19.0 dB
- G502 west 12.2, east 11.7, back 7.4, front 8.2 dB

A made-up wall along the whole side loses 0.1 dB or less. The limit (5 dB on all seven sides, wall loss at most 2 dB) is met. In practice the filter would be measured once in front of a plain wall. File: sim/lab/own_body_four.py.

## Wall table, second test (simulated)

Result: failed the first set narrowly, passed a second set. The 10 cm wall got four more table angles near straight ahead (-12, -4, 4, 7 degrees). All 14 check angles pass; the largest miss is 2.0 dB (55 degrees, across), the four new check angles are within 0.05 dB. Eight open doorways of new width and distance pass 8 of 8: left error -2.5 to +1.0 dB, before -2.3 to +3.2 dB. Not deployed.

In the ten window values above the seed difference, the change is 23 dB or more under the present level in the same window. Against a first inner wall, spread over the same depth part, it is 2 to 35 dB lower in nine values and 0.8 dB higher in one (G501 west 5.4 m, 2 m rows, 2 to 4 m). With the second table the ten values move by 0.8 dB at most. The narrow doorway from close in front is the case the table does not improve. Script: sim/lab/wall_table_ten.py.

Peak against peak, five places 0.25 m apart (sim/lab/wall_table_peaks.py): the change's highest peak is 10.3 to 31 dB under a first inner wall in nine of ten cases. In the tenth, G501 back, it is 7.2 dB under and stays at 3.06 m depth over 1.0 m of wall, so the limit set before the test (10 dB) is exceeded there. That depth is the copy of the outer wall by the garden wall (gap 3.04 m), which stands 26 dB under the outer wall in the scans; the table changes it by 0.2 to 0.3 dB. No inner wall parallel to that side lies there.

Decision (lead, 2026-12-22): over the limit on G501 back (7.2 dB, keeps its depth over 1 m), accepted by the lead after the result. Reason: it changes a garden wall copy that is already in the scan by 0.2 to 0.3 dB, at a depth the rule knows, and no inner wall stands there; G501 is in no score. The peak at 2.35 m on G501 east (garden wall gap 2.23 m) is not explained. The table stays undeployed, the edge error is a known limit, the door switch stays closed.

## What a guess without radar reaches, and how alike the made-up villas are (14:43)

Made-up houses only, no radar data. Learned on G600 to G699, scored on G700 to G799 (100 houses). The guess knows the outline, outer windows and doors, garden wall gaps and which sides have a neighbour. It does not know the neighbour's distance. Limits are picked on the test houses, which favours the guess. A better guess may exist. Scripts: sim/lab/guess_walls.py, sim/lab/guess_things.py.

| Part | Real ones | Found at 1 % wrong | Found at 5 % wrong | Drawing a set amount |
|---|---|---|---|---|
| Walls, both floors | 10,589 m | 0.0003 | 0.0003 | 15 % of the metres: 0.057 shown, 0.598 wrong |
| Inner doors, place | 1,732 | 0 | 0 | as many as real: 0.113 found, 0.864 wrong |
| Furniture, place | 1,900 | 0 | 0 | as many as real: 0.136 found, 0.758 wrong |
| Furniture, place and type | 1,900 | 0 | 0 | as many as real: 0.027 found, 0.942 wrong |
| Furniture, place, type and size | 1,900 | 0 | 0 | as many as real: 0.022 found, 0.950 wrong |
| People, place | 400 | 0 | 0 | as many as real: 0.062 found, 0.938 wrong |

Definitions: wall 0.3 m; door same direction and floor, wall within 0.35 m, middle within 0.5 m; furniture middle within 0.4 m of the piece, 19 generator names, both sides within 0.3 m for size (the size limit is our choice); person within 1.0 m on the right floor. "Shut" is right for 73.2 % of the real doors, so always saying "shut" scores 0.732.

Spread over G600 to G799: width 15.00 m in all 200; depth 10.51 to 12.28 m (sd 0.53); every outline a plain rectangle, the same on both floors; 4 to 13 closed areas per floor (middle 9); street-side hall wall 4.92 to 7.97 m from the front (sd 0.75).

Real plans: 13 published villa plans, table with links in real_villa_plans.csv. House sizes were read off the drawings by eye, using the printed plot size (11 plans), one printed room length or a scale bar; reading error about 0.3 m, more on the last two. Width 11.8 to 33.7 m (middle 22.0, sd 7.1), depth 15.1 to 34 m (middle 20.1, sd 5.3). None has a depth inside the generator's range; one of 13 is within 0.5 m of its width. Eleven have clearly stepped, L, U or courtyard outlines, two have small notches. All 13 are recent designs of two developers near Abu Dhabi, so this is no fair sample of the country's houses; older and smaller villas are missing.

## Second set of villas, H (sim/villa_wide.py, 14:53): plans only, no scans

Made-up houses. Width 11 to 28 m and depth 10 to 24 m drawn apart; the low ends are our allowance for smaller villas, not from the 13 plans. Hall and stairs move; upper floor drawn on its own, 66 % of villas with a void over one ground floor room. Outline is still a plain rectangle: a stepped side breaks 20 places in the scan, focus and scoring files, and another width alone breaks more (list in the log of the lead, 2026-12-22). Loading an H villa needs WIDE=plans; H401 to H440 are refused. H541 and H542 are copied from Jubail V4 Select and Nawayef Homes 06, notches straightened.

Inner wall metres on the ground floor, counted straight through as in firstline.py:

| Villas | First in line from some side | At most one wall in front |
|---|---|---|
| G501 to G510 | 0.799 | 0.987 |
| G600 to G799 | 0.821 | 0.986 |
| H600 to H799 | 0.564 (95 % range 0.550 to 0.580) | 0.899 (0.888 to 0.909) |
| H under 200 m2 a floor (21) | 0.825 | 0.993 |
| H over 400 m2 a floor (48) | 0.462 | 0.835 |
| H541, copied | 0.700 | 0.999 |
| H542, copied | 0.836 | 0.995 |

The H numbers hang on our room sizes: 0.538 / 0.881 with smaller rooms, 0.611 / 0.923 with larger ones. H has 0.41 m of inner wall per m2 on the ground floor, the two copied plans 0.28 and 0.26, so H is probably too densely walled. The drawings show bearing inner walls of about 0.3 m; we use 0.10 m. Table: sim/lab/wide_check.py. Picture: results/figures/progress/villa_wide_12.png.

## Real inner walls are mostly 20 cm block, not 10 cm (14:59)

Sources opened and read: (1) Rauf, Attoye, Crawford 2022, a two-storey villa in the UAE, 532 m2, Table 2 (https://www.mdpi.com/2075-5309/12/9/1469): 620 m2 of 20 cm and 150 m2 of 10 cm uninsulated hollow block, 440 m2 of insulated 20 cm block, 60 m2 of solid 20 cm block, 21 m3 of columns, 26 m3 of beams. So a concrete frame filled with block; of the uninsulated hollow block 81 % is 20 cm. The table does not say what stands indoors; garden or roof walls may be in the 620 m2. (2) STG Concrete Products (https://www.stgcp.ae/products/hollow-block/): 10, 15, 20 cm blocks weigh 14, 18, 22 kg. (3) Tiger Stone (https://tigerstoneblock.ae/en/blog/concrete-block-sizes-uae): 10 and 15 cm for inner partitions, 20 cm for bearing and outer walls. (4) Master thesis, BUiD (https://bspace.buid.ac.ae/server/api/core/bitstreams/b723ca94-2df5-4703-b386-d3fbe6156522/content): outer walls 200 mm block or 200 mm concrete with 20 mm plaster on both faces, half and half. (5) Drawing of Jubail V4 Select, measured by pixel: thin inner walls 0.15 m, thick ones 0.22 to 0.35 m, outer walls 0.27 to 0.29 m, without wall finishes. Seen only as a search summary, not opened (site down): the bill of quantities of a two-storey villa in Dubai, inner walls 723 m2 of 200 mm, 296 m2 of 100 mm, 30 m2 of 150 mm, plaster 15 mm.
Open: whether the thick walls in the drawing are 20 or 25 cm block, a column line or a duct. None of the sources calls them bearing.

Calculated with the solver and ranges of hollow.py, plaster on both faces, 24 blocks, straight on (sim/lab/wall_thick.py, results/oneside/wall_thick.txt). Change against today's 10 cm wall, as the map reads it, middle and 5 to 95 % of the blocks:

| Inner walls | Loss once through | First wall behind the facade | Second wall |
|---|---|---|---|
| 10 cm (today) | 10.6 dB | 0 | 0 |
| 15 cm | 12.1 dB | -0.5 (-1.6 to 1.2) dB | -3.8 (-6.3 to -0.8) dB |
| 20 cm | 13.1 dB | +0.3 (-0.7 to 1.3) dB | -5.5 (-9.4 to -1.9) dB |
| 30 cm | 16.5 dB | +0.1 (-1.0 to 1.5) dB | -12.8 (-17.5 to -7.1) dB |

With the block weights of source 2 instead of one concrete share for all: 15 cm second wall -7.1 dB, 20 cm -5.7 dB, 30 cm -13.3 dB.

Against the even 10 cm slab of the ordinary scans (H, not H_hollow; design values, echo -9.4 dB, once through -7.3 dB): 20 cm hollow block gives +0.7 dB (-1.3 to 1.6) for the first wall and -11.1 dB (-15.5 to -8.2) for the second.

### The Dubai bill opened, and the switch in villa_wide.py (15:07)

The bill of quantities seen earlier only as a search summary is now read (bill of quantities of a two-storey villa in Dubai; link left out, it names a private person). Main house: outer walls 612 m2 of 250 mm thermal block; inner walls 723 m2 of 200 mm hollow block and 296 m2 of 100 mm, so 71 % is 20 cm. Service block: 30 m2 of 150 mm and 20 m2 of 100 mm. Plaster 15 mm inside, 20 mm outside. Columns 30 m3, slabs 250 mm. It does not say which rooms have the thin walls. One house.
villa_wide.py: INNER_WALL=20 (normal) draws 20 cm, 10 cm for closets and baths (our rule); INNER_WALL=10 draws 10 cm everywhere and gives the accepted H villas unchanged (200 of 200). At 20 the thick share is 0.888 of the metres, above the 0.71 of the bill; first in line 0.567 against 0.564. Only 106 of 200 villas keep the same list of walls at both settings, so the two settings are not pairs.
sim/wide/: copies for any width, built by sim/wide/build.py. For G villas equal to the originals in focus, scene, block tables, features and scores (G502 to G504). No trace run. hollow.py there has a 20 cm inner block (in20); the original stops at such a villa.
Open: the wall reader's extra depth for inner walls (0.087 m) belongs to a 10 cm wall. Outer walls are 20 cm here, 25 cm in the bill.

## The outer wall: 25 cm thermal block against our 20 cm hollow block (15:11)

What a thermal block is: the foam is INSIDE the block, between two concrete leaves. Ducon 250 mm block, 60 mm insert of 25 kg/m3 polystyrene (https://www.protenders.com/companies/duconind/products/10-inch-6cm-insulated-block), also sold with a 110 mm insert (https://www.protenders.com/companies/duconind/products/10-inch-11cm-insulated-block). ABMCO, "sandwich" block, 200, 250 and 300 mm, 0.4 % foam by weight (https://manage.epdhub.com/declarations/file/download/epdSigned/228). STG thermo block 200 mm, 22 kg (https://www.stgcp.ae/products/thermo-block/): with 60 mm of foam and solid leaves it would weigh 24 to 26 kg, so the leaves are nearly solid. Photos of the ABMCO and STG blocks show foam teeth keyed into the leaves and narrow slits in the leaves. The bill of quantities does not name maker or insert.

Calculated (sim/lab/wall_outer.py, results/oneside/wall_outer.txt), 24 draws, straight on, dry, 20 mm plaster outside and 15 mm inside, one way in and out, as the map reads it. Slit and tooth sizes are read from the photos by eye (ours).

| Outer wall | Loss once through | Every wall behind it, against 20 cm hollow | Walls behind appear deeper than through air |
|---|---|---|---|
| 200 mm hollow | 13.1 dB | 0 | 25 cm |
| 250 mm thermal, 60 mm foam, solid leaves | 14.2 dB | -2.0 (-5.7 to 1.3) dB | 34 cm |
| 250 mm thermal, 60 mm foam, slits as in the photos | 16.2 dB | -6.5 (-10.0 to -2.1) dB | 28 cm |
| 250 mm thermal, 110 mm foam, solid leaves | 12.9 dB | +1.0 (-2.5 to 4.3) dB | 22 cm |
| 200 mm hollow, 50 mm foam outside | 14.3 dB | -2.2 (-2.9 to -0.7) dB | 24 cm |

The even 20 cm slab of the ordinary scans, with its damp as drawn (G501 to G540): 35.9 dB in and out (28.8 to 48.5), of which about 6 dB is damp; the dry hollow block has 26.1 dB. For outer walls the ordinary scans are therefore not milder than hollow block.

## Is the wide generator too dense? Three large villas copied (15:13)

Jubail V5 Executive, V6 Select and V6 Elite, ground floor only, read by eye (about 0.1 m) and checked by laying the walls over the drawings (results/figures/progress/big_plans_overlay.png). sim/lab/big_plans.py, table in results/oneside/big_plans.txt. Metres without doors and openings, INNER_WALL=20 (89 % of inner wall thick, 71 % in the one bill of quantities).

| | Inner wall per m2 of rectangle | per m2 of real floor | First in line, outline straightened | First in line, stepped outer walls counted in front |
|---|---|---|---|---|
| V5 Executive (230 m2) | 0.188 | 0.216 | 0.735 | 0.721 |
| V6 Select (337 m2) | 0.156 | 0.198 | 0.693 | 0.445 |
| V6 Elite (381 m2) | 0.161 | 0.223 | 0.637 | 0.428 |
| three together | 0.165 | 0.212 | 0.680 | 0.506 |
| generator, H600 to H799 | 0.353 | 0.353 | 0.567 | no steps |

All three plans are from one developer, ground floors only. Nothing was tuned.

## Sparser second setting, checked once (15:18)

ROOMS=grow in villa_wide.py: a room is cut until it is smaller than a size drawn from 25 to 90 m2 times the root of (floor area / 170 m2). ROOMS=fixed (12 to 45 m2 at every size) stays the normal setting. grow was picked from 16 tried settings on five copied plans, then checked once on three plans that were not measured before (Nawayef Heights 01 and 05, Al Naseem 4 bed; the 5 bed has the same ground floor and is left out). Generator numbers: the 40 of 200 villas nearest in floor area. INNER_WALL=20 (89 % thick at ROOMS=fixed, 71 % in the one bill of quantities). Ground floors only.

| Check plan | m of inner wall per m2: real, fixed, grow | First in line: real with notches walked, real from the straight outer line, fixed, grow |
|---|---|---|
| Nawayef Heights 01, 491 m2 | 0.233, 0.371, 0.234 | 0.600, 0.397, 0.475, 0.679 |
| Nawayef Heights 05, 316 m2 | 0.174, 0.358, 0.238 | 0.739, 0.564, 0.590, 0.730 |
| Al Naseem 4 bed, 298 m2 | 0.221, 0.353, 0.235 | 0.742, 0.417, 0.610, 0.738 |

grow fits the density of two of the three; Heights 05 is sparser still. All 200 villas: fixed 0.353 m per m2, first in line 0.567, at most one in front 0.901; grow 0.236, 0.728, 0.968. All six large plans: first in line 0.676 and at most one in front 0.932 if the officer can walk into every notch, 0.471 and 0.850 if he only walks the straight outer line. (Counted: with notches walked the result is the same as with the outline straightened.) fixed lies between the two, grow is a little milder than the better one.

## A stepped house on paper

**Idea of the lead: every straight piece of outer wall is a side of its own.** It fits. A piece has a start, a direction, a length, the ground in front of it, and its own distance, garden wall and neighbour. The six large plans have 6 to 17 stepped pieces, so 10 to 21 sides in place of 4.

**Solved by the list (13 of the 20 places):** 1, 2, 3 (street walk, outside scene, shift test: "all outer pieces" in place of one name), 4 (one slab entry per rectangle), 5, 6, 7, 8 (depth, turning into house coordinates, distance, walk ends), 9, 10 (plane and length for the focus), 13, 14, 16 (gaps, copies, cannot-tell zone per piece).

**Only partly solved (7):**
- 11, 12: a piece sees its own wall as reference, but near its ends the antenna also sees the wall round the corner and the next piece behind. These are outer walls the officer has measured, so they can go in as known walls and not as inner ones.
- 15, 17: "own depth" and "nearer side" become a value per place in the house. One inner wall may be seen from one piece or from four; the rule now takes exactly two sides.
- 18, 20: the margin at the outer wall and the "touches" test need the true outline as a mask, not 0 and D.
- 19: the second pass shifts copies by one gap; it needs the gap of the piece that saw the wall.

**Not solved by it:**
- Echoes between the walls of a notch. A notch has a wall on two or three sides, so there are new copies that no straight side has. They need a scan to be seen.
- The learned rule. It was trained on two opposite sides of a rectangle. With a free number of sides its inputs change, so it has to be trained and tested again.
- A terrace: the upper floor has another outline than the ground floor, so each floor needs its own list.

**The walk for an officer.** Follow the outer wall at a fixed distance with the antenna facing it. At an outer corner go round it; at an inner corner stop, turn 90 degrees and go on along the next wall. Example, porch of Jubail V6 Select, 4.0 m wide and 2.6 m deep: he passes along its back wall at 1.8 m, which is 0.8 m inside the mouth, and has 2 m to each side wall if he stands in the middle. A notch narrower than about 2 m is only looked into from its mouth. Some notches cannot be walked: the basement ramp and the open light wells of the Nawayef plans. The outline has to be measured first, because every distance hangs on it.
How long a piece must be for a sharp picture is not known; short pieces are the first thing to test.

## How well can two officers measure the outside? (15:33)

Question: are the errors assumed for the visible shell (outer walls 3 cm, garden walls 3 cm, window edges 5 cm, neighbours 10 cm) what real tools give? All numbers below were measured by others, against a better instrument unless noted. No source gives a 95 % value.

| Tool | Source | What was measured | Error | Time |
|---|---|---|---|---|
| Tablet with depth sensor, 5 m range | [Treccani 2024](https://doi.org/10.5194/isprs-archives-XLVIII-2-W8-2024-431-2024), text read in full | street of 72 m, 4 m wide, house fronts, against a tripod scanner | best apps: mean distance 4 to 7 cm, standard deviation 5 to 8 cm; other apps "much higher"; single corners up to 4 times the mean | scan and processing typically under 20 min |
| Hand-held laser scanner, professional | [Teppati Losè 2025](https://doi.org/10.3390/s25082488), text read in full, the web copy lacks the table values; two authors work for a maker | office building, outside and three floors, against a tripod scanner | mean point distance about 5 cm (two devices), 8 cm (cheaper one); wall lines 2 to 4 cm and 3 to 7 cm off, the best device often on the line | about 15 min walk, processing not given |
| Hand-held laser scanner, low cost | [Gao 2025](https://doi.org/10.5194/isprs-archives-XLVIII-G-2025-497-2025), read in full | 7 km of road with house fronts | fronts: mean distance only "better than 0.3 m", one 0.5 to 0.7 m | not given |
| Laser distance meter (Disto D8), hand held | [US Forest Service 2010](https://www.govinfo.gov/content/pkg/GOVPUB-A13-PURL-gpo237254/pdf/GOVPUB-A13-PURL-gpo237254.pdf), text and result table read, not every single reading | tree outdoors, 3 to 30 m, 3 people, against a fibreglass tape | mean off by 0 to 12 cm, RMS of the ten means 6 cm (my sum), standard deviation 3 to 21 cm; the tape and the 3 cm steps of the table are part of this | not given |
| Drone photos with satellite correction, no ground marks | [Alkan 2026](https://doi.org/10.52939/ijg.v22i7.5078), read in full | two-storey building, window corners and wall panels | window corners sideways RMS 2.9 cm, largest 7.1 cm; lengths RMS 1.6 cm; wall panels RMS 1.8 to 9.6 cm, mean of seven 5.4 cm (my sum) | 352 photos, minutes not given |

The maker of the Disto states 1 mm at best, and 5 mm at 5 m or 10 mm at 10 m from point to point on a tripod. That is a maker's figure, not a test. An independent test of such a meter on house walls was not found.

Rule for the verdict (mine): measured typical error over 1.5 times the assumed one = too kind, under 1/1.5 = too harsh, between = fair.

| Tool | Outer walls 3 cm | Garden walls 3 cm | Window edges 5 cm | Neighbours 10 cm |
|---|---|---|---|---|
| Tablet or phone | too kind (4 to 7) | too kind (4 to 7) | too kind (corners up to 4 times the mean) | fair within 5 m, else cannot be measured |
| Hand-held scanner, professional | fair (2 to 4), too kind for the cheaper one (3 to 7) | same, carried over | fair (points about 5), cheaper one too kind (8) | too harsh (5), cheaper one fair (8) |
| Laser distance meter | open: 6 in the field test, millimetres by the maker | open | open, no test on edges | too harsh (6), if a wall can be hit |
| Drone photos | too kind (5.4) | too kind, carried over | too harsh (2.9) | not measured |

Garden walls and neighbours were not measured as such in any source; those columns carry the wall figures over.

Conditions:
- Darkness: no source tested it. A paper on the same tablet sensor says light does not matter ([Díaz-Vilariño 2022](https://doi.org/10.5194/isprs-archives-XLIII-B4-2022-303-2022)), without a night test. The scanner paper names light as untested. Drone photos need light.
- Not seen from the windows: the tablet sends near infrared, no visible dot, but the officer must stand within 5 m of the wall. The distance meter shows a red dot on the wall. A drone is heard and seen, so it is out. For the scanner, whether its beam can be seen was not checked.
- Glass gives false points: a conference abstract on phone scans of house fronts gives RMS 4.6 cm, and "geometric consistency" about 50 % better once the glass points were cut out ([Hamdan 2026](https://meetingorganizer.copernicus.org/EGU26/EGU26-2752.html), abstract only).

Meaning for the shell test: the assumed set is not too harsh on walls. A professional hand-held scanner is the only tool here that comes near it in about 15 minutes; for a phone, 5 cm or more on walls would be honest. These errors are also those left after the scan was fitted onto the reference. Our row must be placed in the same map as well, and that error comes on top.
