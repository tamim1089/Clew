# How far can house-building knowledge fill in weak radar evidence?

Written 2026-12-22, about 04:00. All radar numbers here are simulated. Labels: SOURCE (from a paper I opened), MODELLED (computed from our files), HYPOTHESIS (not tested).

## Short answer

- A prior about wall **shape** (walls are straight and run on between the places the radar saw) helps. On 20 villas it raised wall shown from 21% to 30%, with false share 18% to 19%. MODELLED, pilot.
- A prior about wall **position** (where villas usually put walls) gives almost nothing in our simulator, because the generator places partitions at random depths.
- Nothing here recovers side walls, doors, or rooms with no echo. A model that draws those is guessing from its training set.
- Recommendation: do not train a diffusion model now. Add one rule, "fill between marks at the same depth", draw the filled part as a guess, and test it once on fresh villas.

## 1. What we already have (MODELLED)

- Rule D on held-out villas G61 to G80: 21.2% shown, 17.8% false, 4 of 20 villas draw nothing (`docs/research/one-side/hard20_2026-12-16.md`). "Shown" means facing walls deeper than 0.3 m, so it includes the back wall.
- A radar 10 or 100 times stronger shows little more wall and more false marks (same file).
- A blind guess with no radar: the best single fixed plan chooses no inner walls at all. Random walls drawn by the generator's own rules show 5% of inner walls, with 88% false marks (`results/oneside/blind_baseline.json`).
- `sim/villa_gen.py` draws partition depth uniformly from 3 m to (house depth - 2.5 m), and draws the two floors independently.

So in this simulator, a learned position prior has little to learn. It could learn that walls are straight and axis-aligned, that most run the full width or half of it, and that there is a back wall 10.5 to 12.3 m deep. Any gain from that is partly an "inverse crime": the prior matches the program that made the test.

## 2. Pilot run tonight (MODELLED)

Input: rule D marks (the project's `many_looks.py`, BANDS=3, SEED=shield, THIN=deep, lines of 1.5 m, share 0.2) from the maps in `data/pc1`. Scorer: the project's `outside_filter.stats` at 2.7 m. Rule D reproduces the recorded 0.357/0.119 (G41 to G60) and 0.212/0.178 (G61 to G80).

Method: group the marks into lines of equal depth (within 0.08 m), then fill each line.

| Variant | G41-60 shown | G41-60 false | G61-80 shown | G61-80 false | G61-80 villas at 50% shown and under 30% false |
|---|---|---|---|---|---|
| Rule D as is | 35.7% | 11.9% | 21.2% | 17.8% | 2 |
| Fill gaps up to 1.5 m | 39.2% | 12.8% | 24.3% | 17.9% | 3 |
| Fill gaps up to 3 m | 43.6% | 13.2% | 25.9% | 19.1% | 4 |
| **Fill between the outermost marks** | 48.7% | 14.0% | **29.8%** | **18.6%** | 4 |
| Extend 1 m past both ends | 43.0% | 17.3% | 28.3% | 20.7% | 3 |
| Stretch every line to full width | 62.0% | 34.7% | 47.2% | 31.5% | 3 |
| Fit up to 2 lines to the unfiltered-by-rule-D marks, filled (60 x-steps needed) | 39.9% | 28.0% | 22.9% | 49.1% | 3 |

Fill between outermost marks, G61 to G80: shown rose in 13 villas and fell in 1 (Wilcoxon p 0.001). False share rose in 6 and fell in 7.

Read these costs before using it:

- The false **share** stays flat partly because more marks are drawn. False **length** rose from 1.9 m to 3.25 m per villa. Full width gives 17.6 m per villa, so reject it.
- By wall type (G61 to G80): partitions 27% to 37% shown, back wall 12% to 17%.
- Of the filled cells alone, 81% lie on a true wall (G41 to G60: 77%). So about 1 guessed cell in 5 is wrong.
- **Doors.** The scorer looks at 2.7 m, which is above the door openings, so a wall painted across a doorway is not counted as false. Marks already cross 26% of door-opening steps under rule D, and 39% after filling. So a drawn wall does not tell an officer there is no door at that spot.
- Fitting lines straight to the weaker marks was much worse. The prior cannot replace rule D's physics filtering.
- G61 to G80 had been scored once before, and I looked at every variant on both sets. This is not a clean held-out result. The gap choice also wins on G41 to G60, but it needs one run on fresh villas.

The script is temporary (`/tmp/claude-1000/s/314614984985/scratchpad/prior/pilot.py`). The rule is small enough to rewrite:

```python
# marks: rule D output (x, y). lines: greedy groups with |y - y_line| <= 0.08 m, y_line = median
for y_line, xs in lines:
    measured = xs
    guessed  = [x for x in grid_x_5cm if xs.min() < x < xs.max() and x not in xs]
```

## 3. Methods from the literature, for our case

| Method | What it does | How it shows doubt | Fair score | Verdict for us |
|---|---|---|---|---|
| Line completion (above) | Extends measured walls | Two layers: measured, guessed | Shown and false for each layer, plus false metres | Use now |
| Grammar or plan search (`plan_map.py`, `plan_dp.py`, `planinfer.py` already exist) | Picks the most likely simple plan | Margin to the next plan; share of plans containing each wall | Never put the true plan in the set; fresh villas | A small grammar fits our generator too well. Keep as a check, not as the picture |
| Plug-and-play or diffusion posterior sampling (DPS) | Learned prior plus a measurement model | Many samples; share of samples with a wall in each cell | Score measured and unmeasured cells apart, against the no-radar prior | Later. Needs a plan prior we do not have |
| Learned radar-to-plan network | Maps marks or raw data to occupancy | Per-cell probability, then calibration | Train and test on different house makers | Risky: learns the generator |

What the sources say:

- **The split that matters** (SOURCE: Yazdnian and Ghasempour, 2026). The answer factorises as p(scene | data) = p(seen part | data) x p(unseen part | seen part). The second factor is the prior alone, and more data in the seen part does not change it. Their Sionna RT outdoor test (11,000+ urban scenes, 10 m cells, hundreds of users per scene) reaches IoU 0.51 and F1 0.66. They average 32 samples per cell. Our problem is finer, indoor and from one side, so expect much less.
- **DPS** (SOURCE: Chung et al., ICLR 2023) needs a forward model you can differentiate and a trained diffusion prior. It gives different samples from different seeds. The likelihood step is an approximation with a hand-set step size. Our forward model is a ray tracer plus a rule pipeline, so DPS does not drop in.
- **False structure** (SOURCE: Bhadra et al., 2021). They split a reconstruction into what the measurement fixes and what only the prior fills (the null space), and map errors in each. A U-Net given inputs unlike its training data put false structures there. Our version of their map: score every drawn cell as "has its own mark" or "prior only". Section 2 does this.
- **Calibration** (SOURCE: Angelopoulos et al., 2022). Per-pixel intervals with a guarantee, set on held-out calibration data. The guarantee assumes new data look like the calibration data. Simulated villas do not stand in for real ones, so any "80% sure" we print is a simulation number.
- **Indoor radar with a learned prior** (SOURCE: Zhou et al., RISE, MIT, 2025/2026). Uses multipath from a moving person and a two-stage diffusion model pretrained on simulated data from 35,000 floor plans. Reports 16 cm Chamfer distance against 39 cm for the earlier method, on real 77 GHz-class TI radar data in 11 indoor places. The radar is inside the room. It does not show that this works through a facade.
- **Through-wall body capture** (SOURCE: Adib et al., RF-Capture, 2015). Walls and bodies act as mirrors at these bands, so one view shows only some parts. They combine views as the person moves and then fit a simple skeleton. The lesson matches ours: more viewpoints first, then a small model of the thing.
- **Wi-Fi mapping** (SOURCE: Fan et al., Walks2Maps, 2026). Maps only where people walked and leaves the rest unspecified. F1 0.985 is for walked corridor area, not walls seen through anything.
- **Radio-to-wall benchmark** (SOURCE: Hu and Wang, 2026, **withdrawn by its authors**, so do not rely on it). Reports F1 0.88 with receivers all over the room and about 0.24 along one walked path. It is a warning that random-viewpoint results do not carry over to one path.

## 4. How UAE villas are laid out

SOURCE (Rashid and Ara, City, Territory and Architecture 9:3, 2022):

- A villa is a one or two storey house in a walled plot.
- The men's majlis sits near the main entrance at the public front. Traditionally the women's majlis was next to a separate back entry, and current designs still give it indirect access.
- Families often add a separate majlis (tent or solid building) and a detached kitchen inside the plot, after the house is built.
- Early public houses were 90 to 120 m2 on 20 m x 20 m plots with a 3 m wall.

What this does **not** give: wall spacings, stair positions, or wet-room positions. I found no source with measured UAE villa plan statistics. So "a small set of rules predicts most inner walls" is **unproven**, and our generator cannot test it.

HYPOTHESIS rules worth checking against real drawings: a large room at the front beside the entrance; upper walls standing over ground-floor walls or beams; wet rooms stacked between floors; clear spans of 3 to 6 m. To test them, get 20 or more real Emirati villa plans, trace the walls, and count how often each rule holds. Without that, do not put them in the picture.

Public plan datasets do not fill the gap. ResPlan (17,000 vector plans, CC BY 4.0) comes from South Asian listings, is single-floor, and its authors report poor transfer between regions: room-labelling accuracy 58% to 65% across ResPlan and RPLAN, against 91% to 93% within each (SOURCE: Abouagour and Garyfallidis, 2025/2026). RPLAN is Chinese apartments.

## 5. Showing a guess as a guess

- Measured marks: solid. Filled spans: dashed or hatched, same colour.
- Caption the guessed layer with its tested rate: "guess, about 4 in 5 right in simulation".
- Blank means "not seen", not "empty". Say so on screen.
- Never draw a door or a gap as known. Label walls "doors unknown".
- Never fill a floor or region where rule D drew nothing.
- HYPOTHESIS: officers may read a dashed line as a wall anyway. Test with people before any field use.

## 6. The one experiment for tonight

**Freeze "fill between outermost marks" (depth tolerance 0.08 m) on top of rule D and score it once on villas G81 to G120.** Maps for G81 to G90 are already in `data/colab`; the rest come from the Colab queue (`tools/colab_score.sh`). Once maps exist the scoring takes seconds (40 villas ran in about 17 s).

Write these down before running:

1. Report rule D and rule D plus fill on the same villas: shown, false share, false metres, villas at 50% shown and under 30% false.
2. Report the guessed cells alone: share on a true wall.
3. Add a door metric at 1.2 m height, so painting a doorway counts.
4. Control: apply the same fill to rule D run with bands at random depths (BANDS=r3). The fill must not rescue the wrong filter.

Expected (from the pilot): shown up by 5 to 10 points (about 21% to 29%), false share within 2 points, false metres up 50 to 90%, guessed cells 75 to 85% correct.

It is killed if any one holds: shown gains under 4 points; guessed cells under 70% correct; false share rises more than 3 points; the random-band control gains as much in shown with no higher false share.

Even if it passes, it is a result about straight walls in our generator. The next test after that is villas the rule was not built around: L-shaped rooms, open plan, walls that stop mid-room, then a real wall.

## Sources

| Source | Link | Date | Read |
|---|---|---|---|
| Chung et al., Diffusion Posterior Sampling | https://arxiv.org/abs/2209.14687 | 2022, v4 2024 | full text, method and limitation pages |
| Yazdnian and Ghasempour, wireless scene reconstruction | https://arxiv.org/abs/2610.22120 | 2026-10 | full, main sections and dataset appendix |
| Fan et al., Walks2Maps (workshop) | https://arxiv.org/abs/2611.28532 | 2026-11 | full |
| Hu and Wang, RSSI to walls (withdrawn) | https://arxiv.org/abs/2611.35206 | 2026-11 | full, v1 |
| Zhou et al., RISE | https://arxiv.org/abs/2511.14019 | 2025, v5 2026 | full, main sections |
| Bhadra et al., hallucinations in tomography | https://arxiv.org/abs/2012.00646 | 2020, v3 2021 | full text, main pages |
| Angelopoulos et al., image-to-image uncertainty | https://arxiv.org/abs/2202.05265 | 2022 | full |
| Abouagour and Garyfallidis, ResPlan | https://arxiv.org/abs/2508.14006 | 2025, v2 2026 | full |
| Adib et al., RF-Capture | https://people.csail.mit.edu/hongzi/content/publications/RFcapture-TOG.pdf | 2015 | full text, method and limits pages |
| Rashid and Ara, Emirati villas | https://doi.org/10.1186/s40410-021-00146-x | 2022 | full page text, searched for layout passages |

Not opened, so not used as evidence: RF-Pose, CubiCasa5k, Structured3D, RPLAN's own paper, HouseDiffusion, Manhattan-world papers, the Dubai Building Code.

## Links that did not load

- https://www.researchgate.net/publication/358340551 (403; used the Springer copy)
- https://arxiv.org/pdf/2209.14687 (too large for the fetch tool; read through alphaXiv)
- https://link.springer.com/article/10.1186/s40410-021-00146-x (fetch tool redirected to a login step; plain download worked)
