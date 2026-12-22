# Problem 1: other echoes hide the wall (16 December 2026)

## Question
Unknown: a processing step that removes or uses the multiple, beam, duct and neighbour echoes, and its gain in dB.
Data: a walking multi-static scan, antenna positions known, 1.6 to 4.8 GHz, 401 tones, one side of the house only, separate Tx and Rx spots, missing offsets.
Condition: no house model, block walls losing 10.7 to 19 dB one way, the wall echo up to 40 dB under the strongest clutter.

## Answer in three sentences
No published step removes 40 dB of clutter blind. A multiple can be subtracted only if it is predicted to within 1% in amplitude and phase (my calculation below), and Marchenko needs two-sided data once walls lose energy (Slob 2016), which we cannot have. The part that is worth building is a data-driven sparse inversion that models each multiple as the strong primary shifted by a delay (the patent US9335408 idea), used first as a mask, and it covers only the wall-to-wall multiples, not beams, ducts or the neighbour, which are real primaries.

## Step 0: split the clutter, because the cures differ
| Clutter | What it is | Can a blind step remove it? |
|---|---|---|
| Facade bouncing with the garden wall | internal multiple, lands at 2y plus wall delays | partly: predictable from the facade primary itself |
| Facade bouncing with ground or pole | surface-related multiple | yes in principle (SRME), small in our data |
| Beam, duct, sill, lintel edges | real primaries, in the wrong place (height) | no; use geometry, row-to-row moveout, polarisation (already in `surface_spray.py`) |
| Neighbour house | real primary, far, in range gate | range gate only |
Reason a flat-wall multiple cannot be told apart by moveout (modelled, geometry): the facade echo bouncing twice off a garden wall is the same path as a primary from a flat wall at about 2y plus the extra block delay. On one straight walking line both give the same x-dependence. Only amplitude, delay shift through the walls, and polarisation differ. `RECIPE.md` row 7 and `surface_spray.py` (shift list, `strip_layers`, `vertical_check`) already use these three. So the new gain has to come from beyond them.

## Papers read in full or in part
1. Slob, Thorbecke, Wapenaar, "Marchenko equations for acoustic Green's function retrieval and imaging in dissipative media", SEG Expanded Abstracts 2016, 5160-5165 [full text read, 5 pages; the example has only two figures with no dB numbers].
- Problem: Marchenko removes internal multiples from single-sided reflection data but assumes no loss.
- Method: pair the lossy medium with an "effectual" medium of negative loss, "the time-reverse adjoint of the dissipative medium". Two coupled sets, eq. 5 and 6: f1-(x,xi,t) = integral of R(x',x,t-t') f1+(x',xi,t'); f1+(x,xi,-t) = integral of Rbar(x',x,t-t') f1-(x',xi,-t'). Rbar is the reflection response of the effectual medium.
- Result (simulated): layered model with a Maxwell-type loss, Q = 63 at the wavelet centre. The new scheme gives an image "almost free of artefacts due to multiples"; a ghost remains at reduced amplitude at 1630 m. The lossless scheme on the same data had "more ghosts"; standard migration was "severely contaminated". No dB number given.
- Quote that decides it: "The new scheme can only be implemented when double sided reflection and transmission data are available. This is feasible in a laboratory set up" (conclusions, p. 5; sentence continues past the page text I extracted).
- Assumptions: both-side data (FAILS: we have one side), initial first-arrival time to each image point (UNKNOWN: needs wall velocity, the facade primary could give it), dense Tx and Rx grid (FAILS), 2D or 3D acquisition area (FAILS: one line), mild loss (FAILS, see arithmetic).
2. Brackenhoff, Thorbecke, Wapenaar, "Virtual sources and receivers in the real Earth", arXiv 1901.03566v2 [part: abstract, section on limitations of reflection data, Table I, conclusion].
- Method: single-sided homogeneous Green's function retrieval from Marchenko focusing functions, tested with five data limits.
- Source sentence: "An important requirement is that the medium of interest needs to be lossless, which is an unrealistic approximation in real media. Also, the reflection response needs, preferably, to be densely sampled, contain both positive and negative source-receiver offsets and have sufficient recording length and aperture."
- Results (simulated, field-scale metres): sampling above Nyquist adds noise; missing 125 m of near offsets "still comparable", 250 m "less accurate", 500 m "events below and above the virtual source position are missing and strong artifacts are present"; one sign of offset only is fixed by reciprocity; absorption factors 0.9e^-0.2t to 0.7e^-0.4t make physical events "start to vanish and the artifacts more pronounced".
- Fit to us: missing near offsets FAILS (we have a Tx-Rx spacing gap), one-sided offsets HOLDS after reciprocity, loss FAILS.
3. US 9,335,408 B2 (Mansour, MERL), "Through-the-wall imaging using sparse inversion for blind multi-path elimination" [full description and summary read; this is a patent, it states no measured gain and no dB result].
- Problem: multiples from walls make ghosts, and the scene geometry is not known.
- Method: signal r = s*(gp + gm); multiples gm are modelled as the primary gp convolved with a sparse delay operator d: r = r - s*gk - s*dk*gk, iterate, with an l1 sparse fit and an estimate of the wall's pulse distortion. Quote: "removes internal wall reflections (impulse responses) in a through-the-wall-imaging (TWI) system without prior knowledge of a geometry of a scene."
- Setup in text: 21-element array, 5 GHz centre, 80% of receivers switched off, "channel is noisy at about 5.4 dB" (SNR), walls of 3 cm eps 10 plus 1.2 cm eps 5.
- Assumptions: the same delay operator for every receiver (HOLDS for a facade-garden pair seen near normal, FAILS at the ends of the walk where the path is oblique); sparse scene (FAILS in a furnished villa); known source pulse (HOLDS, we set it); monostatic centre transmitter (UNKNOWN for our separate Tx and Rx); thin low-loss wall (FAILS for 200 mm block).
4. Lediju et al., "Short-lag spatial coherence of backscattered echoes: imaging characteristics", IEEE TUFFC 2011, PMC3172134 [part: abstract, methods summary, discussion].
- Result (simulated and phantom): higher SNR and CNR than B-mode in speckle; "challenged by limited point target conspicuity". CNR peaks at Q = 10 percent of aperture.
- Physics: coherence at short lag separates incoherent haze from coherent echoes. A wall and its multiple are both coherent specular echoes. So it keeps both. Gain on coherent multiples: 0 dB (reasoning, no test). It only helps against diffuse clutter and noise, and `surface_spray.py` already has a coherence gate (`CF`).
5. Oyekan, "Marchenko Theory, Algorithms, and Applications: A Review", arXiv 2608.05214, Aug 2026 [part: sections on dissipative media, limits, data bandwidth]. Reports the same two-sided limit: "its input is double-sided. That restricts it to configurations where the target is accessible from two sides." Also: with a lossless scheme on lossy data (Q = 50) "ghost events do appear" in the upgoing function; the scheme is stable against first-arrival errors.

## Transfer table: holds, fails, unknown
| Assumption | Marchenko | Sparse inversion (MESI) | Coherence factor / SLSC | CLEAN |
|---|---|---|---|---|
| One walking line, one side only | fails (needs areal surface, both offset signs) | holds (array model) | holds | holds |
| Separate Tx and Rx spots, gap in offsets | fails (near-offset hole is shown to break it) | unknown | holds | holds |
| Lossy block walls | fails (needs two-sided data) | fails if the wall pulse is not estimated | holds | holds if the point spread is known |
| No house model | holds except the first-arrival time | holds | holds | needs the point spread, which we compute |
| Removes multiples that are strong coherent echoes | yes in theory | yes in theory | no | only as sidelobe removal |
| Removes beams, ducts, neighbour | no (real primaries) | no | no | strongest-first removal helps only if their sidelobes hide the wall |

## Gain with arithmetic
Loss per wavelength (modelled). One-way wall loss 10.7 dB over 0.2 m of block with eps 3.5 at 3.2 GHz: wavelength in block 9.4 cm / sqrt(3.5) = 5.0 cm, so 4 wavelengths, so 2.7 dB per wavelength. Slob's Q = 63 gives 8.686 x pi / 63 = 0.43 dB per wavelength. So our wall is 6 times lossier per wavelength than their mildest test, 11 times at 19 dB (4.75 / 0.43), and the garden wall plus the facade are two such walls. No Marchenko result exists at that loss.
Subtraction limit (my calculation, `/tmp/claude-1000/s/314614984985/scratchpad/papers/1_clutter/sub.py`, simulated numpy, noise-free). A multiple 40 dB over the wall is predicted with a smooth gain and phase error of rms eps across the band, then one complex gain is fitted and subtracted. What is left of the multiple, relative to the wall:
| prediction error eps | left over (dB re wall) |
|---|---|
| 10% | +20 to +23 |
| 1% | 0 to +3 |
| 0.1% | -17 to -19 |
So 40 dB of removal needs a prediction better than 1%; a 10% error gains only 20 dB and leaves the multiple 20 dB above the wall. If the wall echo sits within half a range bin of the multiple (bin = c / 2B = 4.7 cm), the fit also removes the wall: 1% error and zero separation kept the wall at -34 dB re its true size. At 0.5 bin the multiple left over was +0.7 dB at 1% and the wall survived at -2 dB, so the usable limit is about half a bin.
Estimate of what we can reach: the multiple is 60 to 90 dB over the noise (it is 40 dB over a wall that is 19 to 47 dB under the noise), so noise is not the limit; aperture cut-off and wall delay errors are. I did not find a source that gives their size, so the gain is unmeasured. My planning figure is 0 to 20 dB on wall-to-wall multiples only (estimate, assumes prediction error 1 to 10%), and 0 dB on beams and ducts.

## Where it breaks
- Beams, ducts and the neighbour are primaries, so subtraction by multiple prediction does nothing to them. They are why "30 dB more power did not help": the wall sits under their sidelobes and range gate, not only under multiples.
- A real wall at the multiple's delay is removed with the multiple (zero-separation row above). Use the result as a mask with a label, not as an erase.
- The delay operator changes with offset at the walk ends, so a single fit per walk is wrong there; fit per 2.5 m stretch.
- Sparse priors fail in a furnished villa (tens of scatterers per range gate).
- CLEAN [summary, Hogbom 1974 not read]: removing the strongest echo is limited by the same 1% rule, because it subtracts a scaled point spread. `sim/lab/edge_clean.py` already exists; I did not read it for its result.

## Test for tonight (existing simulated data, no new scan)
Inputs: villa B walk, noise off, one stretch of 2.5 m with the facade and garden wall both in view; per-pair delay profiles from `oneside.profiles`. Insert a synthetic wall: copy the facade primary, scale it to -40 dB relative to the strongest multiple, and place it at 0.5 bin, 1 bin and 3 bins from the multiple delay, in 20 pairs. Model each multiple as the facade primary times a delay operator and fit by least squares (the patent step, one complex gain and one delay per stretch), then subtract and image with the frozen method.
Pass: the synthetic wall comes back within 3 dB of its inserted level at 1 bin and 3 bins, and the multiple left over is at least 10 dB under the wall.
Fail: the multiple left over stays above the wall, or the wall drops by more than 6 dB. A fail at 1% prediction error means the method is limited by the delay model, so treat the multiples as a masked zone.
Then add the stored noise level and repeat once. Report the gain as the dB the multiple fell, not the picture.

## Sources
- Slob, Thorbecke, Wapenaar 2016, SEG, https://repository.tudelft.nl/file/File_a5e12ec3-6e25-4649-9621-57df56f9acd5 [full]
- Brackenhoff, Thorbecke, Wapenaar, https://arxiv.org/abs/1901.03566 [part]
- Mansour, US 9,335,408 B2, https://patents.google.com/patent/US9335408B2/en [full text, patent; no results stated]
- Lediju et al. 2011, https://pmc.ncbi.nlm.nih.gov/articles/PMC3172134 [part]
- Oyekan 2026 review, https://arxiv.org/abs/2608.05214 [part]
- Chinese-language search: Chinese patent CN107219523B on single back-wall multipath suppression in 3D through-wall imaging, and a 2022 paper on wall compensation with multi-view fusion (signal.ejournal.org.cn) [summary only, search snippets; not read]
- Not read, named for lead only: Jakubowicz 1998 internal multiple prediction; Verschuur and Berkhout, surface-related multiple elimination; Lin and Herrmann, estimation of primaries by sparse inversion; Mallart and Fink 1994 coherence factor; Hogbom 1974 CLEAN [all summary or memory, paywalled or not fetched]

## Links I could not open
- Slob and Zhang, "Electromagnetic Marchenko imaging in 1D for dissipative media", GPR 2016 (https://repository.tudelft.nl/record/uuid:e5a47613-6f6c-48a6-a81e-16430c319586): not fetched; it is the radar version we would need to see.
- PRL version, Slob 2016, https://link.aps.org/doi/10.1103/PhysRevLett.116.164301: paywalled.
- Gennarelli and Soldovieri 2015 and Setlur 2014 were not re-read here; see `docs/research/one-side/lit_edge_ghosts.md`.
- The patent PDF from uspto.gov is an image scan with no text; I used the Google Patents text instead.

## Air-conditioner on the ground outside (22 December, 12:11, simulated, G502 back)
A metal unit 0.60 m in front of the back wall, 0.1 to 0.9 m high, gives a false line behind the wall: its front face and the ground together send the wave back like a corner.
Depth of the line behind the wall = sqrt((D - 0.60)^2 + ((z1 + z2) / 2)^2) - D, with D the distance from antenna to wall (3.29 m) and z1, z2 the antenna heights.
| Antenna heights | depth calculated | depth in the scan | strongest level against the outer wall |
|---|---|---|---|
| 2.9 / 3.2 m | 0.78 m | 0.78 m | -13 dB |
| 3.2 / 3.2 m | 0.89 m | 0.90 m | -12 dB |
An inner wall at that depth should come at about -40 dB, so along the 0.9 m of the unit nothing behind it can be read there in the high rows.
What helps: the team sees the unit and the radar shows it in front of the wall, so its line can be calculated and taken out or the stretch marked as not readable. At other antenna heights the line stands at another depth.
