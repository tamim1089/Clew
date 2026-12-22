# Clew overnight structural experiments · 16 December 2026, Dubai

## Evidence at 19:03–19:10

- [x] Check local GPU availability. The NVIDIA driver was unavailable.
- [x] Check the four tailnet nodes. Two Windows peers are online and the two Linux peers are offline.
- [x] Run the Sionna single-slab calibration locally on the LLVM CPU backend. The inferred group-delay distance is 10.0000 m at 1.5, 2.0 and 2.5 GHz. The material model predicts 10.3223 m. Preserve this discrepancy when interpreting raw simulated travel times. [Measured output](../results/structural/2026-12-16/slabcheck.json)
- [x] Run the one-side verifier self-test.
- [x] Recheck stored M0-WALL, M1 and M1b results. All pass.
- [x] Recheck M2. The stored diffraction result misses its requirement.
- [x] Check M3. The aggregate result file is missing.

## GPU work in dependency order

- [ ] Verify each online Windows host's public SSH fingerprint against its trusted console and authenticate. [Host details and commands](clew-ssh-checklist.md)
- [ ] Identify the actual CUDA device, available VRAM, driver, available disk and running workloads in the environment that will execute the jobs.
- [ ] Record simulator version, local modifications, scene, seed and parameters with each job. The current worktree contains uncommitted simulation changes.
- [ ] Repeat the CPU slab case on each candidate GPU and compare the numerical results.
- [ ] Time one representative static-layout job end to end. Separate initialization, ray tracing, reconstruction, and disk writes. Record peak VRAM.
- [ ] Repeat with a warm cache. Record completed layouts per hour. Compare one worker with two only if there is memory headroom and independent inputs.
- [ ] Reject a concurrency setting if it changes the results beyond the established numerical tolerance, exhausts memory, or lowers throughput.
- [ ] Give each qualified GPU different layout seeds and its own output directory. Cache each trace and reuse it for scoring.
- [ ] Reproduce the existing diffraction failure on a regression layout before spending the held-out budget.
- [ ] Freeze the structural pipeline and score thresholds. Compare one-view and matched two-view recovery on fresh static layouts.
- [ ] Forecast the finish time from measured throughput on each available host, remaining layouts and final scoring time.
- [ ] Save results after each layout. Record failed seeds and retry only the incomplete jobs.
- [ ] Evaluate the complete held-out set against M3. Retain per-layout wall recall, false walls and localization errors.
- [ ] Report passing, failing and unrun gates, total wall time and measured throughput.
