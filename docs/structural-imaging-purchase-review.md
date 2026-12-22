# Clew structural imaging purchase review

16 December 2026 · Decision for a single operator at a fixed exterior position

**Hold the full imaging-system purchase.** The current reconstruction recovered the exterior façade during a simulated walk but recovered none of the scored interior walls after cleanup. The fixed footprint yielded no accepted wall segments in either regression layout. A borrowed instrument and a surveyed, movable partition can answer the next purchase question at substantially smaller commitment.

## What ran

Both RTX 5060 hosts ran a double-precision normal-incidence slab calculation. Each evaluated 1,048,576 permittivity values. For slab thicknesses of 0.20 m and 0.25 m, the excess one-way paths spanned 0.0828–0.2899 m and 0.1036–0.3624 m, respectively. Both matched the CPU evaluation of the same equation. This establishes that both devices executed the arithmetic. Physical validation requires independent measurements.

On the Ubuntu-equipped host, the Sionna slab simulation on CUDA reproduced the CPU result of 10.0000 m group-delay distance at three frequencies. The material calculation predicted 10.3223 m. The building simulator explicitly adds a slab delay term. Applying that correction a second time would bias the reconstruction. The material’s effective propagation delay still needs confirmation on a real specimen. [CPU result](../results/structural/2026-12-16/slabcheck.json) · [GPU result](../results/structural/2026-12-16/slabcheck-gpu.json)

The same host generated unoccupied layout A and B traces in 7 s and 6 s respectively, each with 7,512 antenna pairs. Those are rounded simulation-loop times. The second card ran calibration only. The analysis reused the traces and the repository's existing scoring thresholds. [Run log](../results/structural/2026-12-16/layout-runs.log) · [Input hashes](../results/structural/2026-12-16/input-checksums.txt)

| Simulated acquisition and metric | Layout A | Layout B |
|---|---:|---:|
| Fixed footprint, antenna pairs | 80 | 80 |
| Fixed footprint, raw detections / accepted segments | 155 / 0 | 167 / 0 |
| Walking, façade coverage after cleanup | 100% | 100% |
| Walking, interior facing-wall coverage after cleanup | 0% | 0% |
| Walking, false fraction among cleaned detection bins | 84.4% | 84.2% |

The fixed case crops the walking trace to one lateral position and retains measurements at multiple heights. It uses the walking reconstruction without the walk's façade calibration. Its failure applies to this instrument model and scoring pipeline. The 2 cm raw median error during the walks is conditional on a correct hit and mostly describes façade matches. It would be misleading as a whole-building accuracy specification. Neither layout is blind. [A scores](../results/structural/2026-12-16/layout-A.json) · [B scores](../results/structural/2026-12-16/layout-B.json)

## Engineering priorities and purchase gates

| Question | Next test | Evidence required to advance |
|---|---|---|
| Does a fixed station observe a hidden partition? | Randomize one surveyed partition among several positions, including empty trials. Hide the labels until scoring is complete. | Report presence, missed partitions, false partitions, distance error and interval estimates on independent physical trials. |
| Is a measurement repeatable? | Repeat acquisition on another day after remounting and recalibrating the instrument. | Show raw complex sweeps, drift and reconstruction differences with the same processing parameters. |
| Does the receiver have sufficient usable range? | Measure the direct signal, empty-scene background and partition return with the intended cables and representative wall specimens. | The weakest relevant return remains distinguishable across repeated captures without clipping. |
| Can one operator perform the measurement? | Record setup, calibration, capture, reconstruction and display times separately during an actual trial. | Report time to first correct map and median and 95th-percentile update latency. Count stale frames and failed captures. |
| Is the displayed structure supported? | Compare each reported segment against an independent survey and mark regions without sufficient evidence as unknown. | Meet frozen interior coverage and false-wall requirements on blind sites. Score the façade separately. |
| Is there a tenfold gain? | Compare versions on identical saved inputs, then on an identical acquisition and display task. | Report speedup per stage and end to end. Require equal results for computational changes. Track recall and false walls separately. |
| What equipment should be purchased first? | Borrow or rent a calibrated two-port instrument, matched antennas, phase-stable leads, connector calibration standards and a repeatable fixture. Use a surveyed wall sample, movable partition and independent distance reference. | Buy only the items whose bench performance and setup burden meet the agreed use case. Obtain quotations after establishing the required sensitivity, repeatability and acquisition time. |

The existing structural M3 gate calls for at least 20 held-out layouts, at least 80% wall coverage and under 10% ghosts, plus separate error and inference requirements. Agree on a physical update-latency requirement before the first blind test. Keep simulation, bench and real-building scores in separate rows of the acceptance record. [Project gates](../GATES_oneside.md)

## Prior work and claim boundary

NIST measured transmission loss across construction materials and thicknesses under controlled conditions. Its measurements support testing multiple physical specimens. They do not supply the calibration for this instrument or this particular building. [NIST material study](https://www.nist.gov/publications/electromagnetic-signal-attenuation-construction-materials)

ThruMapper reported 25–57 cm RMS error for obscured walls with a corridor trolley. Its operator moved, and the study used physical office measurements. A fixed exterior station reaching a predeclared interior accuracy and latency on surveyed sites would be a distinct demonstration. Novelty remains open. [ThruMapper experiment](https://discovery.ucl.ac.uk/id/eprint/1534611/1/Chetty_hotmobile17-paper21.pdf)

The bibliographic screen has 394 distinct records, 368 with indexed abstracts. The screening flag is a keyword match. It cannot establish that an experiment was physical, successful, or comparable. [Screening records](../results/structural/2026-12-16/literature-screen.csv)

## Measured reconstruction optimization

The wall detector now rejects below-threshold candidates before calculating their local reference medians and skips empty columns. Five alternating runs per version produced exactly the same ordered detection tuples on each of four input maps. Times are local CPU medians. The combined speedup estimates map plus detector time using one shared map timing and excludes capture, cleanup and display.

| Input | Before | After | Detector speedup | Estimated map + detector speedup |
|---|---:|---:|---:|---:|
| A_fixed | 1.097 s | 0.016 s | 70.47× | 4.36× |
| A_walk | 0.296 s | 0.150 s | 1.97× | 1.07× |
| B_fixed | 1.081 s | 0.015 s | 71.28× | 4.60× |
| B_walk | 0.291 s | 0.150 s | 1.94× | 1.07× |

[Raw timings](../results/structural/2026-12-16/detector-benchmark.json) · [Implementation](../sim/oneside.py)

## Lower-cost configurations and what each buys

**Exterior-only, unfamiliar building.** Use the two existing RTX hosts and borrow a calibrated two-port instrument, cables, calibration standards, antennas and fixture for one blinded partition study. Obtain a bundled rental or loan quote including calibration and accessories. A catalog bandwidth or a GPU timing cannot establish usable sensitivity through the actual specimen. No validated full-system price or accuracy is available yet.

**Building with an owner-supplied plan.** Import the dated plan as a prior. Mark each wall as plan-sourced, independently surveyed, observed or unknown. Include rooms with deliberately moved partitions during evaluation. Score changes and previously unseen walls separately. Otherwise a system that simply redraws the plan can achieve a high apparent accuracy while missing every change. This approach can deliver an inexpensive reference map on day one. Current interior conditions remain unknown until independently measured.

**Building with authorized interior access before deployment.** Borrow a compatible LiDAR iPhone or iPad and capture the rooms using a RoomPlan-based app. Apple documents wall, door, window and opening capture as well as multiroom merging. Verify dimensions independently with an existing tape or laser measure. For a UAE price reference, Misar lists a Bosch GLM 20 at AED 220 and a GLM 40 at AED 375. These are optional reference instruments. Incremental hardware cost can be zero if the compatible device and measure are already available. App costs, survey labor and device availability must be priced separately. The operator has to enter during the survey and the resulting model is dated. [Apple RoomPlan](https://developer.apple.com/documentation/roomplan.md) · [UAE instrument prices](https://shop.misar.ae/category/laser-distance-meters-wwgjv?page=2)

For procurement, compare the cost per **independently verified metre of interior wall** at the required latency and false-wall rate. Include acquisition time, setup, calibration, compute, field labor and repeat visits. If a configuration recovers zero true interior length, its cost per verified metre is undefined. A lower parts count alone cannot win that comparison.

### Fixed-position receiver-cost experiment

Replayed both unoccupied-building traces at seven exterior positions per layout, using the full receiver-column set and every other column. The 28 evaluations used the same detector, noise seed and existing integration-time model. The reduced configuration used 32–40 antenna pairs versus 64–80. This is software subsampling. Physical channel count, receiver cost and hardware sensitivity were not measured. Each crop is a separate stationary case and retains multiple measurement heights.

Full sampling produced no raw detection on a scored interior facing wall at any of the 14 layout-position combinations. Reduced sampling produced one positive combination. At x = 9.4 m in layout B it recovered 1.7% of one interior wall's scored bins, with 90.2% of all detections classified as ghosts. These are raw, pre-cleanup results from two existing layouts. That isolated hit does not warrant a purchase. The next discriminating test is a blinded physical partition trial using borrowed equipment. [Layout A](../results/structural/2026-12-16/cost-check-A.json) · [Layout B](../results/structural/2026-12-16/cost-check-B.json) · [Scoring script](../results/structural/2026-12-16/score_receiver_subsets.py)

## Target experience: a view from inside the building

A user standing outside wants to look around from a virtual camera inside. Two different engineering claims matter: navigating a model from that viewpoint, and verifying what is physically there now. A renderer can supply the viewpoint. Current observations determine which details it can truthfully display.

Both saved structural traces contain 7,512 antenna pairs by 401 frequencies. Their inputs describe scene geometry, radio materials and thickness. The material assignment does not consume visible paint color, printed texture or illumination. Two rooms with identical modeled geometry and RF properties but different visible wall art therefore have the same model input and different camera images. Increasing compute cannot disambiguate that pair. This is a property of the present forward model. It sets no universal bound on other instruments. [Material assignment](../sim/walk.py)

For a cooperating building, the shortest path to the desired visual experience is an owner-authorized optical walkthrough. Reconstruct a navigable textured model from overlapping views, keep the original images for inspection, and test novel viewpoints against withheld photographs. Store capture times; report geometry error and image coverage. For live viewing, use an authorized interior video feed wherever current appearance matters. Show uncovered and stale regions explicitly. An exterior-only, previously unseen site remains a separate structural-sensing research claim. Its current evidence does not support buying hardware for camera-equivalent output.
