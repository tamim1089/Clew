# 4. Furniture and the inside picture (16 December 2026)

## Question
Unknown: the shape and place of sofas, beds, tables, wardrobes and metal appliances inside a villa.
Data: radar echoes from one walker on one side, through a garden wall and the house front (2 x block, 10.7 to 19 dB one way each), 1.6 to 4.8 GHz.
Condition: no furniture pixel may be drawn unless the radar measured it, and no free space may be drawn as "empty" unless the radar saw it empty. Which published method gives the most correct pixels without inventing objects?

## Answer in three sentences
No paper recovers furniture through a wall from one side. The nearest results are in-room (RISE, 58% furniture IoU in 2D, with a diffusion model filling in) and small hidden objects scanned from above (Wave-Former, 72% recall at 85% precision), and both break on our geometry. The safest gain is a three-state picture (measured, seen empty, unknown) with a "furniture-sized echo here" marker, and any learned fill must be drawn in a different style and scored on its own.

## Where we stand today (simulated)
- `results/oneside/inside_A_first.json`: right pixels 61.4% (radar) vs 46.7% (walls every 5 m); furniture 0.0%, person 0.0%, "nothing" 0.0%.
- I counted the truth pixels of the same 5 rooms x 4 views (`inside_view.truth_boxes`, calculation, villa A): wall 75.4%, furniture 13.1%, person 2.1%, floor 3.8%, ceiling 2.1%, nothing 3.6%.
- So perfect furniture adds at most +13.1 points (61.4 to 74.5%). It is a ceiling, not a forecast.
- The score needs the same kind AND depth within 10 cm or 5%. A box in the right place with 30 cm depth error scores zero. This is stricter than the IoU used in papers.

## Papers read in full
**1. RISE, Zhou, Dodds, Afzal, Adib, arXiv 2511.14019 v5 [full: all 10 pages and appendix text]**
- Problem: layout and furniture from one static mmWave radar in a room.
- Method: a person walks; ghost reflections (radar to wall to person) give wall positions. A two-stage diffusion model (Eq. 8, 9: X0 = f1(O, X1000), Y0 = f2(O, Y1000, X0)) turns the fragments into a wall map and a furniture mask. Trained on a simulator built from 35,000 floor plans with random boxes.
- Result (measured, 11 real rooms, TI cascade radar at 1.2 m, depth camera as truth): furniture IoU 57.78%, Dice 69.34%; the best baseline IoU 7.70%; wall Chamfer 16.03 cm, F1 83.63% at 15 cm. Per room IoU ranges 29.5% to 96.0%. Ablation: diffusion cut Chamfer 32.31 to 19.82 cm.
- Assumes: radar inside the room with line of sight to the walls; a person moving about for 30 s (a 40% trajectory still beat the baseline); 2D top-down output only ("the current system outputs 2D top-down geometry rather than full 3D meshes", Discussion); boxes axis-aligned.
- Hole for us: it reports IoU, so a drawn sofa that is not there costs only a little, and there is no uncertainty output. The diffusion model "generates more diverse outputs" when input shrinks (Sec. 5.4). That is the invented-object risk, stated by the authors.

**2. Wave-Former, Dodds, Lam, Akbar, Cheng, Adib, arXiv 2511.14152 [full: method, results, ablations, microbenchmarks]**
- Problem: whole 3D shape of an object hidden in a box, from specular mmWave echoes.
- Method: (1) surface proposals from a normal field (mmNorm-style integral f(v), Eq. 5); (2) a transformer that completes the shape, trained only on synthetic ShapeNet-type point clouds with a mirror-visibility bias; (3) pick the candidate with the lowest local entropy lambda3/lambda1, flagged "high uncertainty" when the vertical spread ratio > 0.6.
- Result (measured, MITO dataset, 61 YCB objects): recall 72%, precision 85%, Chamfer 0.069 vs 0.18 for the best baseline. Fully hidden 0.080 vs line of sight 0.058. By coverage: Moderate 0.033, Challenging 0.048, Extreme (<18% of surface seen) 0.126. Plain mmNorm + PoinTr: precision 81%, recall 53%.
- Assumes: radar scans over the object, many positions around the top of the box; objects 5 to 50 cm; thin occluder; the object is the only thing in the scene.
- Hole for us: the "Extreme" row is our case (a sofa seen from one side through two walls). Chamfer there is 0.126, nearly 4 times worse than Moderate, on a unit-sphere scale. The only uncertainty signal is a selector between candidates, not a map.

## Read in part
**3. GenComplete, Chi, Dai, Niessner et al., arXiv 2612.09978 [part: abstract, method 3, Tables 1, limits 4.4]**. Not radar. It feeds a generative model the scan plus "occupied, free, and unknown space", then puts hard constraints back: scanned voxels added, observed free space removed after generation. Scores are split by region (Table 1, laser scan with the first 10% of stations): Scanned F@2cm 96.7%, Unscanned and unseen 49.2%, all 85.6%. The authors write: "In unscanned regions that no input image sees, the completion comes from the prior and can differ from the real scene." This is the scoring split we need.
**4. Single-Radar Bilateral 3D Near-Field Imaging, Wang et al., arXiv 2611.11296 [part: abstract, intro, method headings]**. A forward radar on a robot imaging furniture on both sides of its path in the same room, SAR along the path, height from the array and MVDR. Abstract says peak errors 4.65 to 5.98 cm on three scenes. In-room, short range, no wall. Shows that straight-line motion gives horizontal aperture only and height comes from the antenna rows.

## What transfers and what does not
| Assumption in the paper | Our villa |
|---|---|
| Radar is in the room, near the objects (RISE, bilateral) | fails: 3 to 12 m away behind two block walls |
| Echo is above noise (all) | unknown: inner walls were 19 to 47 dB under noise in villa B; no furniture echo has been measured yet with the corrected simulator |
| Aperture around or above the object (Wave-Former) | fails: one straight line, 1 side |
| A person moves and makes ghost paths (RISE) | unknown: people gave none in our corrected simulator |
| Output 2D top-down (RISE) | holds as a first step; our score is 3D pixels with depth |
| Training data is simulated floor plans and boxes (RISE, Wave-Former) | holds: we have a simulator and 20 villas, but must train on true Sionna, not mesh mirrors |
| Furniture is a box or a mesh with strong echoes | fails if meshes are used: facets echo like mirrors, 20 to 50 dB too strong. Point bodies only |
| Specular faces point at the radar | partly: vertical fronts facing the garden (wardrobe front +18 dBsm modelled, D_objects) show; table tops are edge-on (-18 dBsm) |
| Many views from several sides (mmNorm, GeRaF, NeRF-type fields) | fails: one side only |

## Leads I judged without a full paper
| Lead | Views and sides the paper needed | Verdict for us |
|---|---|---|
| mmNorm surface normals (cited and described inside Wave-Former) | a 2D scan over the object | gives only the faces turned to us; no shape behind. [summary via Wave-Former] |
| Radar NeRF and Gaussian splatting (Radar Fields 2405.04662, 3D Point Splatting 2609.11894) | many poses, several sides | needs a dense walk around; one line gives a ridge, not a body [summary] |
| Shadow tomography (what a sofa hides) | links across the room | needs a receiver on the far side; with one side we only know "no echo behind the wall" which is unknown and must not be drawn as empty. No source opened |
| Room-layout priors from furniture sets (3D-FRONT, ATISS-type) | none; prior only | useful only as a labelled fill. Named from memory, not opened |
| Elevation from several antenna rows | one array | fits the pole; gives height of a front face, not depth |

Chinese search (穿墙雷达 室内 家具 成像): the engine found only the `radars.ac.cn` single-sided human localisation paper (DETR, 2 Tx 4 Rx) and SiWa (wall structure), both people or walls, no furniture. Not read.

## Measure versus fill: how to draw and score
Three states per pixel, always, never merged:
1. **Measured surface** (solid colour, same as walls): an echo cell above the detector threshold, with the range and bearing it came from. Furniture kind only as "size of a furniture front" or "metal" (D_objects: metal is the one trusted label).
2. **Seen empty** (white): only where rays through that cell had enough power to have shown a wall-sized echo, and showed none. Dead zones behind metal or a thick block wall are not empty.
3. **Unknown** (hatched grey-free pattern, one ink): everything else. A learned fill, if shown at all, sits inside this layer as a faint outline with the words "guess", never in solid colour.
Rule from GenComplete: after any generation, put measured surfaces back and delete anything inside seen-empty space.
Score three numbers, never one:
- measured pixels right (what the radar showed);
- invented pixels = drawn furniture where truth has none, as a share of drawn furniture pixels (the officer's risk);
- missed furniture and false "empty" = truth furniture pixels drawn as seen-empty. This is the worst error; target 0.
RISE-style IoU hides invented objects. Count them per room too.

## Gain with arithmetic (estimate; not measured)
- Ceiling: furniture is 13.1% of pixels (calculation above). Perfect furniture: 61.4 + 13.1 = 74.5%.
- If a RISE-like result transferred (IoU 0.58, so precision = recall = 0.73): right furniture 0.73 x 13.1 = 9.6 points; invented area 9.6 x 0.27 / 0.73 = 3.5 points, each taking a wall pixel that was right about 75% of the time, so -2.6. Net about +7 points, to about 68%. After the 10 cm depth rule and no in-room view, I expect 0 to +3. Wave-Former-style completion on a sofa seen as "Extreme" coverage (Chamfer 0.126) would not pass a 10 cm test.
- Honest gain from a three-state picture: furniture stays at 0% right but the false-confidence cost is zero, and "furniture-sized echo, metal" can appear as a marker. The score change is small. The safety gain is that nothing invented is drawn as fact.

## Where it breaks
- Echo level: 2 block walls cost 2 x (10.7 to 19) x 2 = 43 to 76 dB two way (arithmetic from the brief). Furniture RCS (wardrobe front +18 dBsm, bed and sofa weak, tables edge-on, all modelled) is unproven against that. If it is under noise, no method helps.
- Other echoes up to 40 dB stronger than the wall echo in villa B: furniture sits inside that clutter.
- A learned prior trained on RISE-type rooms will place a sofa against a wall every time. It would score well and be wrong in a villa with the sofa floating.
- Polished walls and floors make mirror ghosts that look like furniture.

## Test: first half already run (calculation, 20 views of villa A, one random draw per setting)
Model = true walls without furniture, plus the 19 true furniture boxes each moved by a random error sigma, plus 0 or 2 invented boxes (1 x 0.8 x 0.9 m). Script: `/tmp/claude-1000/s/314614984985/scratchpad/papers/furniture/jit.py`.
| Case | All right pixels | Furniture pixels right | Invented furniture pixels |
|---|---|---|---|
| walls only (today's kind of model) | 84.8% | 0% | 0% |
| sigma 0, no invented | 97.9% | 100% | 0.4% |
| sigma 0.25 m | 87.3% | 50% | 2.6% |
| sigma 0.5 m | 83.4% | 22% | 4.2% |
| sigma 1.0 m | 80.6% | 11% | 5.4% |
| sigma 0.5 m, half the boxes missing | 87.4% | 39% | 2.8% |
| sigma 0.25 m + 2 invented boxes | 88.4% | 46% | 1.9% |
Reading: with perfect walls, drawing furniture pays only if it lands within about 0.4 m. At 0.5 m it already loses 1.4 points (83.4 vs 84.8); at 1 m it loses 4.2 points. One random draw each, so differences of 1 point are noise. The invented boxes hardly changed the score because the random box often sits in the open where it covers little; the score does not punish invented objects enough. That is why the separate invented-pixel count is needed.
So the number the radar must reach is a placement error under 0.4 m for each piece, and 0.25 m to gain 2.5 points. Radar range cell is 7.5 cm deep (D_objects), so range is fine; the side-to-side error (about 12 cm cell) and picking the right blob in clutter are the risk.

## Test for tonight (second half, needs a scan)
One corrected-simulator scan of villa A with furniture as point bodies, then the same without, and subtract. Run on the lab PC only with the user's word. Pass: a furniture-sized difference at least 10 dB over noise at the walker, and its centre within 0.4 m of the true piece for at least half of the pieces. Fail: under noise or off by more than 0.4 m, so furniture is shown only as unknown-layer markers, never as solid shapes.

## Sources
- [full] RISE, arXiv 2511.14019, https://arxiv.org/abs/2511.14019
- [full] Wave-Former, arXiv 2511.14152, https://arxiv.org/abs/2511.14152
- [part] GenComplete, arXiv 2612.09978, https://arxiv.org/abs/2612.09978
- [part] Single-Radar Bilateral 3D Near-Field Imaging, arXiv 2611.11296
- [summary] Seeing through boxes (2605.29097/2605.29098), GeRaF (2605.29097), Radar Fields (2405.04662), 3D Point Splatting (2609.11894), RFconstruct (2504.12348): abstracts only
- [summary] Chinese search, radars.ac.cn JR26053 (human localisation)
- Our files: `docs/research/one-side/D_objects.md`, `results/oneside/inside_A_first.json`, `sim/lab/inside_view.py`

## Links I could not open
- mmNorm (Dodds, Boroushaki, Adib, MobiCom 2025): no arXiv copy found by my search; read only through Wave-Former's description. Needed for exact view count.
- MITO dataset paper (arXiv 2502.10259): not opened; needed for the scan geometry behind Wave-Former's numbers.
- `radars.ac.cn/cn/article/pdf/preview/10.12000/JR26053.pdf`: not opened.
