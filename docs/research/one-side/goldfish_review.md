# Goldfish review: one-side Clew concept brief

* **Target:** `/home/hex/Clew/concepts_brief.md` (lines 1-131), not edited
* **Date:** 2026-12-11
* **Mode:** BRAINSTORM, seven lenses, each in a fresh context
* **Read by the reviewers:** the brief, the eight research files in `docs/research/one-side/`, `GATES_oneside.md`, `tools/verify_oneside.py`, the sim code in `sim/`, `results/`, and plan section 20.

Short names used below: **brief** = `concepts_brief.md`; **plan** = `through-wall-rescue-plan.md`; research files by name (`E_people`, `B_motion` and so on, all in `docs/research/one-side/`); code by path under `sim/` or `tools/`. Severity uses the three labels the task asked for: **blocking**, **important**, **minor**. "[checked]" means the synthesizer opened the cited lines and confirmed the quote.

## Reviewer status

| Reviewer | Role title | Status |
|---|---|---|
| `egm-design` | Skeptical Architect Brainstormer | completed |
| `egm-codebase-details` | Codebase Reality Brainstormer | completed |
| `egm-zoom-out` | Contrarian Scope Brainstormer | completed |
| `egm-comprehension` | Naive Reader and Field User Brainstormer | completed |
| `egm-implementation-readiness` | Implementation Readiness Brainstormer | completed |
| `egm-structural` | Evidence and Structure Brainstormer | completed |
| `egm-inventive-catalyst` | Inventive Catalyst Brainstormer | completed |

Count after merging duplicates: 10 blocking, 22 important, 12 minor.

---

## The five most serious objections

### 1. The brief misstates the one-side wall result and leaves out today's baseline (blocking; raised by all seven lenses)

- brief:19 says facing walls come out at "about 3 cm error | simulated: E10, one side".
- The only one-side run (one truck, south) gives "0.3 cm / 77% / 0%" on the ground floor and "37 cm / 74% / 46%" on the first floor (plan:1526) [checked]. The 0.3 cm comes from the outer wall alone (61 predicted cubes, `results/figures/inputs/e10/final/e10_sides_phys.json:2-9`). Inner facing walls have not been shown from one side.
- The 3 cm figure comes from two trucks moved round all four sides (plan:1523, :1530, :1534) [checked].
- Goal 1 requires edge diffraction on (brief:92). With diffraction on, the same imager gives 22 to 72% ghosts (plan:1539, :1541) [checked].
- The brief does not state the one-side starting point (about 23 to 26% of wall found) anywhere, so a reader cannot see the gap to the 80% goal. The two-truck "77 to 92%" (brief:119) is mostly outer wall: inner walls were 71 to 88% missed even then (plan:1531, :1534), and the result breaks once diffraction is on.
- **Do:** correct line 19, add a baseline row, and score Goal 1 on inner walls and doors only, since outer walls come free from a camera or the plan.

### 2. Walking is called the hardest part, yet the milestones and gates leave it untested (blocking; design, codebase, readiness, structural, zoom-out, inventive)

- Goal 5 (brief:96) lacks a milestone row (brief:104-113) and a gate (GATES_oneside.md:15-51, verify_oneside.py:34-62). M1 only logs numbers, and its checker passes whatever numbers it is given (verify_oneside.py:34-37) [checked].
- M7, the only real-world step, uses a stepped-frequency bladeRF at about 8 frames per second, which the brief itself calls too slow for walking (brief:45, :123). So the walking aperture is not tested in simulation or on hardware.
- The fix for sway, reading it from the front-wall echo phase (brief:35, :50), has not been simulated. B_motion:175 says that test "decides whether the design above holds" [checked].
- The same front-wall echo carries five jobs: motion (brief:50), permittivity (brief:55), removing the wearer's breathing (E_people:20), field calibration (A_hardware:159) and tilt (B_motion:70). One window or column breaks all five at once.
- Outside the boundary wall, the strongest and nearest echo is the boundary wall, not the house (B_motion:151) [checked]. Columns, windows and steps show up as fake motion (B_motion:70), and the concrete frame can be 53% of the facade (F_product:8). "Drop and re-walk" (brief:52) fixes random tracker slips but not a fault the facade causes, which recurs at the same spot.
- M1 walks at 1.2 m/s, the easy case. At a tactical 0.5 m/s the sway is about 9 cm (B_motion:7). The sway source measures the body's centre of mass; chest sway is unsourced (B_motion:56, :183). ARKit's worst cases are night, blank render and glare (B_motion:47), and raids often happen at night.
- **Do:** run the wall-ruler test before M0, with sway, a window, a 10 cm column step and the boundary wall. Add a walking gate that fails when sway and drift are off.

### 3. The people claims rest on the wrong experiments, and the physics argues against still people at depth (blocking; all seven lenses)

- **People have only been simulated from two or more sides.** `sim/people2.py:39` defines only "S+N", "S+E" and "all4" [checked]. The "100 of 100 scans within 0.16 m" at brief:23 is a breathing box shifted once by 5 mm, seen by two parked trucks on opposite sides, with the detection radius chosen knowing the truth (plan:1549, :1552) [checked]. With S+E or all four sides, the first-floor blob was 3.5 to 7.9 m off (plan:1550).
- **Moving people while walking.** "10 updates per second" is labelled source at brief:23; E_people:18 says "10 Hz assumed" [checked]. Image subtraction while walking needs about 1.9 cm co-registration (E_people:52); ARKit errs by about 2 cm per second (B_motion:9).
- **Still people at 10 s stops.** E_people:8 says "assume a chest panel needs to be braced" until a simulation shows otherwise [checked]; the brief says "yes" (brief:24). Peer-reviewed breathing detection through concrete stops at about 3.3 m behind the wall (E_people:34) [checked]. The house is about 17 m deep with 3 to 5 partitions behind two walls (F_product:9) [checked]. The best fielded unit in NIJ tests found people 47% of the time at standoff (F_product:161-162). Goal 2 asks for 95% and does not mention depth (brief:93).
- **Power.** brief:38 says detail is limited "not by power", but the research has no link budget for this geometry. people2 used the US level, -41.3 dBm/MHz, through one wall (`sim/people2.py:48`). UAE V4.0 allows -51.3 dBm/MHz at 1.6 to 3.4 GHz (A_hardware:9) [checked], and the boundary wall adds about 23 dB two-way (A_hardware:180).
- **Ghost filter.** brief:68 says the 12 dB rule removes all ground-floor ghosts. The code warns that rule "can drop a true person" (`sim/people2.py:296`) [checked]. Scoring assumes one person per floor (`sim/people2.py:209-211`), so a moving captor 12 dB brighter could hide a breathing hostage.
- **Floor and posture.** Both need at least 1 m of vertical aperture (E_people:22) [checked]; standing against sitting "will not" work from a chest panel (E_people:60). Yet Goal 2 asks for "floor right in 95%" without a height milestone, and a known wrong-floor ghost sits at 23.4 dB (plan:1551).
- **Do:** run the one-side people test and the link budget (experiments 1 and 5 below) before any new scene work.

### 4. Inferred walls can produce a confident wrong map, and the test of them is circular (blocking; all seven lenses)

- The plan library, the villa generator, the learned prior and the 20 "held-out" test villas would be drawn from the same 50 to 100 brochures (brief:61-62, :92, :109). M3 could pass by memorising them. The checker reads only a self-reported villa count (verify_oneside.py:47) [checked].
- Propose-and-check cannot reject a misplaced perpendicular wall: such a wall returns no single-bounce echo (C_layout:10). Moving an inner wall 15 cm changed the E5 fit loss in the fourth digit, while leaving the people out left 0.14 of mismatch (plan:1462) [checked]. The check is blind exactly where the prior fills in.
- As written at brief:61, the plan-library step keeps "the one that best explains the echoes" and lacks a "no match" result, so it returns a plan even for a villa outside the library. Community villas share facades and are often mirrored; custom, renovated and citizen-housing villas are missing from the libraries (levers:74) [checked], and they are likely raid targets.
- The project's own drone chain shows the cost: 980 of 1000 flights hit an inner wall the map labelled free (plan:1557) [checked].
- The display lacks a "not observed" state. The brief gives four reasons for inferred walls but three labels (brief:62), and plan-library walls are left unlabelled. Scoring per label (C_layout:163) and calibrated confidence (C_layout:200) are missing from both Goal 1 and gate M3.
- Walls and people feed each other. A blob on a predicted mirror image is deleted (brief:67), and that test "depends on the wall map being right" (E_people:101). A guessed wall can therefore delete a real hostage.
- **Do:** drop the learned prior; get the plan from municipal permit drawings through police channels (levers:34, absent from the brief) or a library match with a "no match" result; draw everything else as "not observed"; predict mirror ghosts only from walls labelled seen, and downgrade a masked blob instead of deleting it. Hold out whole developers plus at least five custom villas, built by a second person, with frozen file hashes.

### 5. The gates can pass on work that proves nothing about the product (blocking; readiness, codebase, structural)

- The M0 selftest's negative control, the old solid slab (8, 13, 17 dB), is within 2 dB of NIST at 2 GHz (1.7 dB off) and 3 GHz (exactly 2.0 dB, which `<= 2.0` accepts); only 1 GHz rejects it (verify_oneside.py:11, :22, :72) [checked]. 1 GHz is below the 1.6 GHz band floor (brief:43). The slab's worst error, 25 against 14.9 dB at 5 GHz (brief:36), is not checked. NIST did not measure between 2 and 3 GHz, and its walls were bare, dry 203 mm block from 1997 (A_hardware:44, :47), while M0 tunes a 300 mm rendered, insulated wall to that.
- The checker trusts typed-in numbers: it does not recompute metrics from prediction and truth arrays or check ranges. The `edge_diffraction` flag is set by the run itself (verify_oneside.py:42), and the same setting was once silently void (plan:1544). Readiness reports that the code writes `wall_error_cm` and `missed_frac` while the checker reads `facing_err_m` and `shown` (not re-checked).
- The goal metrics are undefined: ghosts under 10% of what, 80% of which wall measure, what counts as a correct inferred wall, how many object classes and what chance level. The current scorer works in 20 cm cubes with 0.30 m tolerance (`sim/e4_image.py:185-195`), so it cannot test the 5 cm facing-wall goal (brief:92) or see the 4.3 cm permittivity shift (brief:55). Today's false-alarm rate already carries a 2.2 to 7.4% interval (plan:1548), so the 5% target needs one too.
- The only real-world check (M7) comes after six simulation milestones. The research order is Sionna, then FDTD, then a real wall (C_layout:207), with wall coupons first (F_product:167). The M7 gate says only "phase noise measured" (GATES_oneside.md:50), so a run passes whatever number it reports. The brief does not name a fallback for a failed gate.
- **Do:** add 4 and 4.8 GHz to the M0 gate; recompute each metric from saved arrays; define each metric per floor and per villa with a worst-case or 10th-percentile figure; require a measured signal change for diffraction instead of a flag; give M7 a pass number (see experiment 8).

---

## Cheapest experiments that would kill or confirm the plan

The table runs from cheapest to dearest; the first six need no money and reuse existing data or code.

| # | Test | Cost | Kill if | Lenses |
|---|---|---|---|---|
| 1 | One-side people: add `"S": ((0,), "intra")` to `LAYOUTS` (`sim/people2.py:39`), rerun on the existing bldgD and breathD data; then add the UAE power level and the wearer's own motion (E_people:38) | hours, no new ray tracing | hit rate within 0.5 m well below 95%, or false alarms above 5% of empty scans | codebase, zoom-out, design |
| 2 | Corner imager plus CLEAN on existing south-only data, smooth and with diffraction; use building 2's corners at (3.5, 3.0) and (8.5, 3.0) | hours | no corner peak 6 dB or more above the line, even with the perfect 18 m truck aperture | codebase, inventive |
| 3 | Plan-match discrimination: score south-only pairs of building 1 against forward models of building 1, building 1 minus one inner wall, and building 2's interior in building 1's shell (reuse the E5 setup) | about an hour | score gap smaller than the 0.14 mismatch from the missing people (plan:1462); levers:72 asks for the right plan first in 9 of 10 variants | design, zoom-out |
| 4 | Wall-ruler test (B_motion:175): 9 cm sway at 0.5 Hz, a window, a 10 cm column step, the boundary wall | hours | corrected position error above about 6 mm at 3 GHz (4 mm at 4.8 GHz) | most lenses |
| 5 | Link budget (A_hardware:69) with UAE V4.0 per sub-band, boundary wall, 300 mm outer wall, 2 to 3 partitions, 5 to 17 m range, 4 to 12 mm breathing | minutes | back rooms below detection after a 10 s stop | structural |
| 6 | Ground bounce as a free height aperture: 3D back-projection of the z = 1.5 m south pairs with mirrored antennas added (the ground echo is only 13.6 dB below the wall echo, plan:1510) | hours | the ground-floor person's 23.4 dB ghost on the first floor (plan:1551) drops by less than 10 dB | inventive |
| 7 | Walk test without radar: an officer in full kit with a 2.5 kg dummy panel and a chest-strapped iPhone logging ARKit, at night, outside a real boundary wall, with stops (B_motion:179) | one evening, no radar | tracking drops out, or the pass takes longer than the team will accept | comprehension |
| 8 | Bench phase test: bladeRF at 2.4 GHz low power, two PCB Vivaldis, a ±1 mm laser rangefinder, a chest iPhone; 10 passes of 15 m along a rendered villa wall; measure real wall loss the same day | about $700, one day; check short-range-device limits first | echo-phase motion disagrees with the laser by more than 6.6 mm rms (the 3 dB bar at 3 GHz, B_motion:31). Pass: within 3 mm rms over each 2.5 m stretch in 9 of 10 passes | readiness |
| 9 | Paper test: 6 to 8 entry officers, gloves, dim red light, 60 s per static screen of a simulated villa with known truth; vary dashed against "unknown", age stamps, head count | one day, no radar | officers route through dashed walls, read blank rooms as empty, or reject 10 s stops | comprehension |

Inventive and codebase disagree on which corner to test in experiment 2: inventive picks building 1's corner at (5.0, 3.5), while codebase notes it sits 0.6 m from the door jamb at x = 4.4 m (`sim/building.py:25, 27`), inside one Fresnel zone, so a jamb echo could pass for a corner. Run building 2 first.

---

## All findings, deduplicated

### Blocking

| ID | Finding | Where | Lenses |
|---|---|---|---|
| B1 | One-side facing-wall result misstated (objection 1) | brief:19; plan:1523, :1526, :1534 | all |
| B2 | The brief omits the one-side baseline; the two-truck figure is mostly outer wall and breaks with diffraction (objection 1) | brief:92, :119; plan:1531, :1539 | comprehension, structural, zoom-out, design |
| B3 | Walking lacks a milestone and a gate; M7 cannot walk (objection 2) | brief:45, :96, :107, :123; GATES_oneside.md:15-51 | readiness, codebase, structural, zoom-out, design |
| B4 | Front-wall echo is a single point of failure, and outside the boundary wall the ruler is the wrong wall (objection 2) | brief:35, :50, :52, :55; B_motion:70, :151; F_product:8 | design, structural, inventive, zoom-out |
| B5 | Still people from a chest panel at 10 s stops, 5 to 17 m deep behind two walls, are not backed (objection 3) | brief:24, :66, :93; E_people:8, :34; F_product:9, :161-162 | all |
| B6 | People have only been simulated from two or more sides; the moving-people evidence is a still breathing box seen from two parked trucks (objection 3) | brief:23; plan:1549, :1552; people2.py:39 | codebase, design, comprehension, structural, zoom-out |
| B7 | Inferred walls: confident wrong map, circular test, missing "not observed" state, plan-library step without a "no match" result (objection 4) | brief:61-62, :73, :92, :109; C_layout:10; plan:1462, :1557; levers:74 | all |
| B8 | Wall map and people feed each other: a guessed wall can delete a hostage, and the 12 dB rule can drop a weaker person (objections 3 and 4) | brief:60, :67-68; E_people:101; people2.py:209-211, :296 | design, codebase |
| B9 | Gates pass without proof: M0 cannot reject the old slab inside the band, numbers are self-reported, metrics undefined, held-out protocol missing (objection 5) | verify_oneside.py:22, :34-48, :72; e4_image.py:185-195 | readiness, codebase |
| B10 | "Not by power" lacks a link budget under UAE limits with two walls (objection 3) | brief:38; A_hardware:9, :67, :180; D_objects:32, :92 | structural, codebase |

### Important

| ID | Finding | Where | Lenses |
|---|---|---|---|
| I1 | Floor and posture from a 45 cm panel: needs at least 1 m of vertical aperture; height passes must line up to 6 to 10 mm or fall back to the panel's own resolution | brief:22, :25, :67, :93; E_people:22, :60; B_motion:160 | zoom-out, structural, readiness, codebase, design |
| I2 | Echoes bouncing between the boundary wall and the facade place a fake facing wall one gap behind the front face, at a fixed position. Inventive estimates it near -22 dB against about -33 dB for a real partition (reviewer arithmetic, unchecked). B_motion:150 covers this only for the walk inside the plot. Fix proposed: predict the multiple from the two measured wall echoes and subtract it | brief:37, :56, :106; B_motion:150 | inventive, design, structural |
| I3 | max_depth 8 is too low. Refractions sit in the depth-indexed interaction array (`sim/e3_scene.py:111-113`) [checked], so they use up depth; the boundary wall adds 2 and each furniture box crossed adds 2. C_layout:78 worked out depth without the boundary wall | brief:107; C_layout:78, :213 | codebase, readiness, design, inventive |
| I4 | The sim code is hard-wired to the 12 by 8 m building, two materials and one frequency (2 GHz; band stops at 3 GHz). M0 is a rewrite, not an extension; a new boundary wall would silently get a brick wall delay. Real villas are about 17 m deep | building.py:6, :12-35; e3_scene.py:21, :99-123, :177; e10_specular.py:81; e4_image.py:25, :33; bp_gpu.py:17-18 | codebase, readiness, inventive |
| I5 | The simulation removes clutter for free: it subtracts a ground-only run and uses isotropic point antennas, so antenna coupling and receiver dynamic range do not appear. Imaging uses the true permittivity, thickness and footprint, which one side cannot know | e4_image.py:23, :81-82, :234-236; e3_scene.py:181-182; e10_specular.py:81 | codebase, design |
| I6 | All results come from a static 18 m truck row (Tx every 1 m, Rx every 5 cm, at 1.5 and 4.5 m), not a 45 cm panel. First-floor numbers need an antenna at 4.5 m | e3_scene.py:23-24, :85-96 | codebase |
| I7 | E8 did not test adding along-track stretches by power; it compared per-truck and cross-truck images (best run 20.5 cm, 47% missed, 33% ghosts). 4 cm detail needs a full 10 m coherent walk, while the design uses 2 to 3 m stretches that give 15 cm | brief:38, :51; plan:1199; B_motion:110-113; A_hardware:25; results/e8/e8.json:2-9 | codebase, structural |
| I8 | One permittivity per wall is assumed, but real walls are layered; M0's single equivalent slab tests step 1 on a wall that matches its own assumption. The brief skips the FDTD check | brief:55, :106; F_product:76; C_layout:96, :207 | design, readiness, structural |
| I9 | CLEAN's gain is assumed. Concrete columns give the same corner echo as a wall junction, so they create false implied walls and use up the 20 to 50 point budget | brief:57, :60; C_layout:20, :23 | design, inventive |
| I10 | Corner echoes peak near 45 degrees, so the walk must extend about one corner depth past each house end, which neighbours often block; corners also need vertical polarisation (horizontal loses 17 to 21 dB) | C_layout:11, :39, :77 | design, structural, inventive, comprehension |
| I11 | Where the processing runs is undecided: Jetson (brief:46), iPad (brief:72) or laptop (brief:95). The two compute estimates differ about tenfold; Sionna propose-and-check takes seconds to a minute per run and cannot meet the 2 s goal live | C_layout:185, :191; B_motion:103 | design, comprehension, structural, readiness |
| I12 | The display lacks a "not searched" state, so an unsearched room looks the same as an empty one; it also lacks shadow zones behind metal and an "at least N" head count. "Seen 3 s ago" is wrong for a breathing find from a stop two minutes earlier; tap-for-reason fails with gloves at night; the walker's guidance bar and the team's map share one screen; screen glow at night; walls listed before people | brief:72-76; D_objects:120; E_people:23, :116; B_motion:168; F_product:138 | comprehension, design, structural |
| I13 | The milestones leave officers out; M6-LOOK is judged by the project team against its own rules | GATES_oneside.md:47-48; E_people:118 | comprehension, zoom-out |
| I14 | The car mount or mast is accepted (brief:11) but not weighed. It removes walking sway, gives 0.25 m vertical cells on a 1.5 m mast, removes the wearer's breathing and can look over a 2 to 4 m wall. It does not fix finding 1 | brief:11, :117-123; A_hardware:180; B_motion:152; E_people:8 | zoom-out, structural, inventive |
| I15 | Municipal permit drawings through police channels are in the research and absent from the brief | levers:34 [checked] | zoom-out, comprehension, design, inventive |
| I16 | TDRA: the wall-probing class is written for radar touching the wall. If a standoff imager falls under generic UWB, only 6 to 8.5 GHz is allowed and the band fails. M7 also needs test permission. A letter costs nothing; send it at M0 | brief:44, :88, :130; A_hardware:64, :66; F_product:172 | readiness |
| I17 | Status labels stronger than the research: 10 Hz labelled source (assumed); "no published equal" against "novelty not shown, RFMap unread" (F_product:114 [checked]); present tense for a system without hardware; wall build-ups labelled source (search summary); 16.5 kg labelled source (search summary); "no dataset exists" against "not found" | brief:9, :23, :37, :46, :62, :80, :82; E_people:18; F_product:8, :114; A_hardware:11; C_layout:155 | structural, comprehension, zoom-out |
| I18 | Table and chair legs are promised, but a wood leg returns -21.4 dBsm, weaker than the -18 dBsm spoon the brief rules out, and legs fall under the 20 cm non-goal | brief:28, :29, :100; D_objects:15-16, :87, :165 | structural |
| I19 | Moving people while walking may be out of reach with image subtraction. Design proposes tracking movers at stops only; inventive proposes displaced-phase-centre clutter cancellation along the walk, testable by finding the residual position error at which the person drops below threshold | brief:65; E_people:52; B_motion:74 | design, inventive |
| I20 | The brief lacks a Risks section; risks are scattered across brief:35, :44, :82, :86-88. The v1 gaps table with baseline numbers and the builder-against-skeptic section were dropped | concepts_brief_v1.md:17-29, :58-63 | structural |
| I21 | The brief does not name a fallback for a failed gate (braced stops, a car mast, people-only) | brief:102-115 | readiness |
| I22 | Open decisions block milestones: M4 depends on decision 2 (stops), the goals do not say inside or outside the boundary wall (decision 1), M7 depends on money and TDRA (decisions 3 and 4) | brief:125-130 | readiness |

### Minor

| ID | Finding | Where | Lenses |
|---|---|---|---|
| m1 | Vertical cells "0.5 to 1 m at 5 to 8 m" hold only near band centre: λR/(2L) for a 45 cm panel gives 0.83 m at 8 m at 3.2 GHz and 1.33 m at 2 GHz (synthesizer arithmetic from E_people:9) | brief:22 | zoom-out, inventive |
| m2 | The 6 mm tolerance is for 3 GHz; at 4.8 GHz it is about 4 mm | brief:35; B_motion:31 | structural, inventive |
| m3 | The export note and F_product still say 1 to 3 GHz; the design band is 1.6 to 4.8 GHz | brief:43, :87; F_product:16 | zoom-out, structural |
| m4 | Lagunas corner papers dated 2013 and 2014 in the brief, 2012 in the research | brief:82; F_product:11 [checked] | zoom-out, comprehension |
| m5 | Panel 45 cm tall in the brief, 40 cm in D_objects | brief:22; D_objects:7 | comprehension |
| m6 | The 5 to 8 GHz add-on meets the same -65 dBm/MHz limit above 6 GHz that the brief uses to reject the band below 1.6 GHz, and hollow-block cells add ghosts there | brief:44, :70; A_hardware:64; D_objects:165 | structural |
| m7 | The ground-bounce cut exists but only for the old four walls and a window sized for 25 cm concrete | brief:56; e10_specular.py:66-92 | codebase |
| m8 | Goal 4 lacks the 95th percentile that the gate adds; brief:112 judges a latency "from screenshots", which the gate splits into two | brief:95, :112; GATES_oneside.md:43, :47 | readiness, structural |
| m9 | Person error is a constant 0.125 m or 0.16 m in every scan, the grid offset, not a measured spread | results/people2/people2.json:7749, :17270 | codebase |
| m10 | The plan does not ask for logging of raw frames, pose and per-stretch sharpness for replay, or of scans for warrant cases | F_product:148 | codebase, comprehension |
| m11 | Swinging air-conditioner louvres can look like breathing; the LMX2595 synthesiser may not sweep across its divider boundaries | E_people:92; A_hardware:148 | structural |
| m12 | Jargon used before it is explained (FMCW, TDM-MIMO, Ruze rule, CLEAN, dBsm, sub-aperture, E8, E10, max_depth, low-e) and numbers without a status label (stops every 3 to 4 m, 2 of 3 sub-apertures, 20 to 50 points, 50 to 100 plans, $20,000) | brief:35, :45, :51, :57, :62, :66-67, :80 | comprehension |

---

## Cuts the reviewers propose

Agreement count is the number of lenses, out of seven, that proposed the cut.

| Cut | Saves | Agreement |
|---|---|---|
| Learned prior and villa generator (M3 step 8). Replace with permit drawings or a library match that can return "no match", plus "not observed" | digitising 50 to 100 plans, writing the generator, training and days of GPU time (C_layout:150); also removes the circular test | 7 |
| Object classes (M5) except the metal flag and a "large obstacle" label; the table and chair row | one milestone, a 500-room training set (D_objects:63), dual-polarised hardware (D_objects:112). Entry teams rank furniture last (F_product:138) | 6 |
| Posture on the chest panel, until a mast or a 1 m tall panel exists | a goal that the gates do not measure and the physics argues against | 6 |
| RealityKit port, until officers have tried the web view | app work that adds no evidence the radar works; research says floor plan by default, 3D on demand (F_product:129) | 4 |
| Sionna propose-and-check in the live loop (run it offline) | the 2 s goal | 1 (design) |
| 5 to 8 GHz add-on | a band TDRA V4.0 limits as hard as the one already rejected | 1 (structural) |

Zoom-out's larger proposal: ship a people-only product first (where people are, which floor, moving or still, "at least N"), with the layout taken from a plan and only checked by the radar. Its argument is that this order matches F_product:138 and needs no walking aperture, because braced 3 to 5 s stops do the job.

---

## Contradictions the plan accepts, and ways round them (inventive lens, each with a test)

| Contradiction | Way round | Test | Trade-off |
|---|---|---|---|
| One side cannot see perpendicular walls (brief:34) | Concrete columns that fake motion in the wall ruler (B_motion:70) may mark where partitions meet the facade | Count perpendicular partitions within 0.3 m of a facade column on the brochure plans; drop if under 50% | Columns and partitions often do not line up |
| Walking builds the aperture but sway ruins phase (brief:35) | A wheeled roller kept against the boundary wall, or a pavement trolley, fixing standoff to about 1 mm and allowing a fixed range gate | Image existing south-only data with true path plus sway, then with 1 mm error | No longer chest-worn; kerbs, pillars and gates interrupt it |
| Light panel against vertical detail (brief:38) | (a) Use the ground bounce as a mirrored antenna row (about 2.8 m span, est.), currently deleted by `gate_ground`; (b) transmitters on the chest, a receive-only column on a monopod that also braces the stops | Experiment 6 above | Ground reflectivity unknown; monopod fails over 4 m walls |
| Still people need 10 s stops against a fast walk (brief:66) | A parked car or 1 to 3 small staring nodes on the boundary wall integrate for 60 s or more while the officer walks | E_people:38 synthesis with 5 mm against 0.2 mm wearer motion, 10 s against 60 s | Each node must be located and certified; placing them exposes someone |
| Boundary wall adds loss and a ghost (brief:37) | Predict the boundary-to-facade multiple from the two measured echoes and subtract it | M1 with the boundary wall: look for a line one gap behind the facade | Residue where walls are not parallel |
| Plan prior fills gaps but can draw a wrong wall (brief:61-62) | Plan routes only on positive evidence of free space, such as people tracks (C_layout:162); label prior-only walls "untestable" | M3 with whole developers held out, custom villas added, precision per label | A sparser picture |

Ruled out by the research and not worth retesting: beam steering for perpendicular walls (C_layout:64), UWB tags for coherence (B_motion:125), super-resolution for height (D_objects:103), comparing repeat passes without millimetre registration (B_motion:33).

---

## Notes from the synthesizer

- The EGM persona writes BRAINSTORM output to `concepts_brief.md`. The task forbade editing that file, so this report went to `docs/research/one-side/goldfish_review.md` instead.
- Severity labels follow the task (blocking, important, minor), without the persona's emoji markers, following the user's no-emoji rule.
- Quotes confirmed directly: plan:1462, :1523, :1526, :1534, :1539, :1541, :1549-1552, :1557; verify_oneside.py:11, :22, :34-48, :72; people2.py:39, :296; E_people:8-9, :18, :22, :34; e3_scene.py:111-113; A_hardware:9; F_product:9, :11, :114, :138; levers:34, :74; B_motion:150-151, :160, :175; GATES_oneside.md:15-51. Other line references are the reviewers' and were not re-opened.
- Reviewer estimates not checked: the -22 dB against -33 dB boundary-wall ghost (I2), the 2.8 m ground-mirror span (C3 resolution), and the checker field-name mismatch (objection 5).
