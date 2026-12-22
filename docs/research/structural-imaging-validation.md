# Clew structural imaging and hardware funding

## Funding decision

Fund a controlled bench study for structural mapping. First establish whether the proposed instrument can repeatably resolve a known reflector and partition behind a representative hollow-block wall. Then test how much of a surveyed interior layout can be recovered with one exterior view and how much a second view adds. A complete live 3D map of an unfamiliar building is a research objective. The current evidence supports a bench proposal.

## Pipeline to validate

1. Record complex frequency sweeps with measured antenna pose and timestamps. Measure repeatability with an empty scene and known reflectors. Preserve raw data and calibration independently of the reconstruction.
2. Make a free-space reference image, then estimate wall delay from independently measured calibration data. Use wall-aware backprojection as the baseline. For path travel time τ and frequency f, the expected phase term under the negative-exponential convention is exp(−i2πfτ). Backprojection sums the measurements after applying its conjugate. At normal incidence, a lossless uniform slab of thickness d and relative permittivity εr adds approximately d(√εr−1)/c to the one-way travel time. Treat oblique and layered walls as separate validation cases.
3. Extract candidate partitions from the image. Compare a one-view reconstruction with the same baseline given an additional view, using matched acquisition time as a second comparison. Account for the possibility that samples from some wall orientations are absent or too weak to support recovery.
4. Render directly supported features, plausible inferred features and unknown regions with explicit evidence and uncertainty. Evaluate direct recovery before applying layout priors so the display cannot inflate measured coverage.
5. Compare with independently surveyed plans. Report recovered wall length, extra wall length, localization error, internal-wall recall by orientation and floor, and end-to-end latency from scan start. Keep held-out layouts isolated from tuning, including the wall parameters known to the simulator.

## Evidence and gates

- Existing one-sided block-loss, walking baseline, and motion compensation checks pass. The diffraction-aware mapping test fails, and there is no result for the 20-held-out-villa or live latency check. [One-sided gates](../../GATES_oneside.md)
- In the existing single-side corner experiment, the method recovered 28.4% of perpendicular wall length in villa A and 0% in villa B. Use A and B as regression cases because both results have already been examined. Reserve fresh layouts for a blind comparison. [Villa A](../../results/oneside/pauli_A.json) · [Villa B](../../results/oneside/pauli_B.json)
- Before trusting a simulated improvement, freeze the baseline and thresholds, log the scene and seed, and stress wall uncertainty, noise, diffraction and position error. Examine worst cases by layout and wall orientation. Use the simulator only for claims about the tested model.
- In the controlled physical study, collect repeated empty and target-present scans on separate sessions, with positions blinded for scoring. Measure phase and delay repeatability and evaluate wall recovery against the survey. Record the material, distance, scan time and measurement settings for every run.
- Expand to an authorized, surveyed building after the bench study. Compare one and two views on held-out areas with the same scoring. Before proposing real-time use, report measured capture-to-display latency and results with ordinary clutter present.

## First GPU comparison

Use static structural scenes for the first comparison. Verify the device and available memory, then reproduce the established baseline. On a fresh layout, hold the processing pipeline fixed and compare a one-view scan with a matched two-view scan. Score parallel and perpendicular wall length separately. Test once with the simulator's wall parameters as a diagnostic and once with independently estimated parameters to quantify the cost of imperfect calibration. Save acquisition settings, runtime, scores and reconstruction images for each run. The hypothesis is that the second view increases perpendicular-wall recall at comparable false-wall length. Apply the same comparison to additional fresh layouts before generalizing.

The first GPU run completed a depth-4, 20,000-rays-per-source structural scan with 22 windows, 7,512 pairs and 646,493 paths in 23 seconds. It reused the first machine's existing Sionna 2.2.1 environment and OptiX library. This is a timing baseline for generating echoes. The second host passed a CUDA memory-write test and lacks the Ubuntu environment used on the first host.

The scan code now computes the eligible antenna pairs once and batches direct-coupling leakage in bounded blocks. On a local synthetic input with 7,512 pairs and 401 frequencies, the isolated calculation went from 153 ms to 97 ms (median of three runs). Three complex64 values differed by rounding, with a maximum absolute difference of 2.3e−13. Both hosts timed out over SSH before the optimized scan could be timed end to end. For subsequent experiments, store each trace once and reuse it for changes to the reconstruction or scoring. Assign independent traces to separate hosts once each host passes the same Sionna smoke test.

## Research checked

- Published single-side two-location imaging shows corner-based layout inference on a 3 m by 3 m electromagnetic simulation. [Primary paper](https://pmc.ncbi.nlm.nih.gov/articles/PMC5038719/)
- Published multi-view literature documents building field measurements using two perpendicular sides. That makes two-view acquisition a useful comparison for measuring the cost of the one-side constraint. [Layout reconstruction paper](https://link.springer.com/article/10.1186/1687-6180-2014-31)
- The 2026 review identifies acquisition geometry, wall variability and multipath as continuing limitations and distinguishes simulation, lab and building-field evidence. [2026 review](https://www.mdpi.com/2079-9292/15/22/5374)

## Suggested wording for the professor

> I’m seeking funding for a bench prototype to test how much interior structure radar can recover from outside a building. The first milestone is a blinded reconstruction through a representative block wall. If that succeeds, we’ll compare one and two exterior views against a surveyed floor plan and quantify coverage, error and latency. The long-term goal is an uncertainty-aware live 3D map.
