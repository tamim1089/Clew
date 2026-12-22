# Clew engineering handoff and idea bank

## Decision and evidence

The desired experience is one person outside a building viewing its actual interior with near-camera detail and live updates. Preserve that as the acceptance question. Three deliverables have different evidence requirements: a measured structural outline from outside, a camera-quality model captured on a previous interior survey, and a current image from an interior camera. The current exterior prototype has demonstrated none of the latter two. A beautiful historical model can still show yesterday's wall where a door stands today.

Both RTX 5060s completed arithmetic calibration. One generated two empty-of-people building regressions in 7 and 6 seconds. Each trace contains 7,512 antenna pairs and 401 frequencies. After cleanup the moving configuration recovered each facade and zero interior facing walls. Each fixed central footprint produced zero accepted segments. A separate seven-position receiver-subset experiment returned a small interior hit in one case, alongside 90.2% false detections. The detector optimization preserved its ordered outputs and sped up fixed-map detection about 70×, with an estimated 4.36–4.60× gain for mapping plus detection. Walking map plus detection gained about 1.07×. These regression layouts have already been inspected. Never label them a blind test. [Purchase review](structural-imaging-purchase-review.md) · [Evidence directory](../results/structural/2026-12-16)

**First decision for the successor:** choose the claim being tested before choosing a sensor. A dated survey is acceptable for virtual navigation. A current visual claim requires a fresh observation. An exterior-only structural claim must be scored without access to the interior reference until predictions are frozen.

## Hardware decisions

| Item | Lowest-cost useful configuration | Test before upgrading |
|---|---|---|
| RGB capture | One existing phone, original-resolution stills and video, consistent focal setting | Revisit a marked viewpoint; compare exposure, motion blur, repeatability and coverage. |
| Depth reference | Borrow a depth-capable phone for one session | Compare measured wall widths and corner errors against the same RGB-only capture. |
| Geometry truth | Tape or borrowed laser measure, paper sketch, marked endpoints | Independently remeasure three dimensions and close the room perimeter. Preserve both readings. |
| Pose repeatability | Numbered floor marks and a tripod with marked height | Remount the phone and measure how closely a repeat image aligns. |
| Lighting | Existing ambient light plus one movable diffuse lamp | Capture the same surface under both settings; reject geometry that moves with highlights. |
| Current imagery | One existing interior camera for a vacant-room trial | Log visible area, clock offset, frame age and blind areas. |
| Exterior structural bench | Borrow the calibrated instrument, leads, calibration standards and repeatable fixture together | Require a receipt of calibration, empty controls and an independently positioned partition before expanding the hardware order. |
| Compute | Retain the two existing RTX machines | Measure completed valid scenes per hour including transfers and scoring. |
| Storage | Local SSD for active captures and separate backup storage for raw data | Time a restore and verify hashes before removing a working copy. |
| Display | Existing laptop browser or monitor | Check viewpoint navigation, age labels and uncertainty at normal viewing distance. |

Procurement scorecard: record delivered AED price, rental/return terms, accessories, calibration, setup minutes, repeat visits and useful lifetime. Divide total trial cost by independently verified metres of interior wall only when the denominator is positive. A faster renderer does not change this denominator.

## Software and reconstruction techniques

| Technique | Concrete implementation or experiment | Failure signal |
|---|---|---|
| Reference-photo baseline | Show the closest original image to a requested viewpoint and log camera separation. | A more expensive renderer loses to this baseline on held-out views. |
| Textured mesh | Estimate poses, triangulate, construct surfaces and project source photographs onto them. Retain observation counts per face. | Texture crosses openings or stretches over unobserved corners. |
| RGB-D fusion | Align depth reads to calibrated camera pixels; compare reconstructed planes to survey marks. | Walls duplicate when the operator returns to the first viewpoint. |
| Point cloud | Preserve raw depth samples with pose and timestamp. Display holes at unsupported locations. | Interpolation hides a gap that is obvious among the original points. |
| Gaussian splats | Compare novel-view appearance against a mesh with the same training frames. Test geometry separately. | Attractive renders coexist with displaced walls or floating details. |
| Multiroom registration | Build each room separately and align at shared doorway landmarks. Reserve landmarks for checking. | Shared doors shift or corridors accumulate scale error. |
| Floor-plan prior | Keep the supplied plan versioned; deliberately move one partition in the test scene. | The reconstruction retains the obsolete partition and reports it as observed. |
| Plane fitting | Fit dominant planes on training observations and measure residuals on independent depth samples. | Parallel walls collapse to a single plane. |
| Photometric calibration | Record exposure and white balance where available; compare repeated captures of a neutral patch. | Apparent surface changes follow exposure changes. |
| Lens calibration | Record lens, zoom and resolution; test straight lines near the frame edges. | Residual bending systematically shifts room corners. |
| Scene versioning | Assign persistent IDs to walls and openings with first-seen and last-confirmed timestamps. | A moved partition remains current in two places. |
| Evidence-aware display | Distinguish surveyed, currently observed, inferred and unknown regions. Provide the source frame for a selected surface. | A viewer cannot tell whether the surface was ever measured. |
| Stale-data behavior | Disconnect a stream during a timed test. Preserve its last timestamp while the interface remains responsive. | A frozen frame appears live. |
| Repeatability | Repeat the same room after remounting equipment on a different day. | Performance depends on one favorable installation. |
| Negative controls | Score an empty location and an unchanged wall alongside every changed-wall trial. | The change detector repeatedly reports motionless architecture as changed. |
| Blinding | One person randomizes partition positions; freeze prediction files before revealing survey labels. | Thresholds are adjusted after inspection of hidden truth. |

## Optimization sequence

1. Timestamp capture, decoding, host-to-device transfer, reconstruction, scoring, rendering and display against a monotonic clock. Record queue age as well as service time.
2. Preserve the raw capture once. Cache derived data using input hashes, camera calibration, code revision and parameters. Confirm that a calibration change invalidates the cache.
3. Profile one representative room before parallelizing. Compare cold start, warm run and repeated-frame update. Publish sample count and median and p95 times.
4. Assign independent rooms or trials to separate GPUs. Use unique output directories. Keep each job's input and output local until it completes.
5. Overlap input decoding with GPU computation only after measuring idle gaps. Use bounded queues; mark evicted frames explicitly.
6. Sweep batch size under fixed memory limits. Track validated scenes/hour, peak memory and worst frame age. A larger batch can harm interactive latency.
7. Compare reduced precision against a trusted reference on the weakest measurements. Verify the ordered detections or report any changed decisions.
8. Use coarse previews for navigation and full resolution for scoring. Label approximate outputs while refinement is pending.
9. Recompute changed spatial blocks on updates. Compare incremental and from-scratch output after moving the partition.
10. Compare compression and downsampling with the original capture. Evaluate small openings and low-texture surfaces separately.
11. Keep a fixed adverse-scene suite. Optimize on development rooms and report blind results only once per frozen candidate.
12. Use checkpoints and atomic result writes. Interrupt a job halfway, resume it and compare its final artifact with an uninterrupted run.
13. Stop parameter sweeps when a measurement lacks the desired information. The simulator has no visible color or illumination input; extra GPU time cannot validate camera appearance from those echoes.
14. Give the renderer a fixed latency budget and track source age separately. A fast display can still show an old building state.

## 3,072 proposed optical evaluations

[Machine-readable test bank](research/empty-room-test-bank.csv). Each row identifies a scene, capture input, lighting condition, operator route, representation, repeat session and the physical question to answer. All rows are **planned**. The count describes combinations of eight challenge scenes, three inputs, four lighting conditions, four routes, four representations and two sessions. It does not count thousands of independent inventions. Scope is optical validation of empty rooms; these rows cannot establish exterior-only performance.

Start with a plain wall, doorway, mirror and moved partition, using one available phone and the existing room light. Reuse each capture across representations and score original viewpoints reserved before training. Run a second session before expanding. For RGB-only point clouds, reconstruct points from multiple calibrated views; for RGB-D, preserve measured depths separately from fills. The reference-photo baseline uses the RGB channels of either capture. Report unavailable configurations explicitly.

For each executed row, store input checksum, capture duration, dimensions, software revision, parameter record, device, peak memory, energy if measured, wall-time breakdown, failures, and links to prediction and truth. For geometry use surveyed wall coverage, false-wall length, dimension error and opening width. For images use withheld-view error, coverage and an overlay showing where the model failed. For changes use missed changes, false changes on unchanged regions, and time from physical change to displayed correction. Compare methods on the same capture and report results by room; frames from one room are correlated.

## Purchase milestones

- **First physical result:** one fixed-station blind trial series on a movable partition, with empty trials, raw records, repeat sessions and position errors. Independent survey labels stay outside the reconstruction pipeline.
- **First visual result:** a textured empty-room walkthrough with held-back photographs, scale checks and visible unknown areas. Store the acquisition date.
- **First live result:** a timestamped physical change followed through acquisition to display. Report missed changes and stale frames.
- **Full structural purchase:** frozen requirements passed on independent sites, acceptable physical latency and cost, sufficient incremental benefit over the borrowed baseline. Existing M3 requirements include at least 20 held-out simulated layouts; the physical evidence is a separate milestone.
- **Successor's first hour:** inspect the two result JSON files and the review, select one claim, freeze a score sheet, run the cheapest baseline, and save the failures. A future result must state what was measured, on which scene and with which hardware.

[Structural validation notes](research/structural-imaging-validation.md) · [Existing project gates](../GATES_oneside.md) · [394-record literature screen](../results/structural/2026-12-16/literature-screen.csv)
