# Blind Ideas — Helium 3 (Inverse Problems, Information Theory, Priors & Architecture)
Generated strictly from Section 1 and Section 3 before reading any project files.

1. **Golomb / Costas Non-Uniform Frequency Comb (Alias Unwrapping)** — *Cryptography / Number Theory / Compressed Sensing*
   - Core mechanism: Replace uniform 8 MHz spacing with randomized/coprime/Golomb tones across 1.6-4.8 GHz to destroy periodic 18.74 m aliases and recover exterior clutter at true ranges via sparse L1/OMP.
   - Sharp prediction: Can drop tone count below 401 while eliminating 18.74 m aliasing completely.
   - Breaks / kill test: Dense exterior clutter lifting CS sidelobe floor above -36 dB.

2. **Dielectric-Dispersion Blind Source Separation ("Wall-Pass Watermarking")** — *Information Theory / Optical Spectroscopy*
   - Core mechanism: Outer block loses 10.9 dB at 1.6 GHz vs 14.9 dB at 3.2 GHz (8 dB round-trip tilt + Fabry-Perot ringing). True interior echoes carry H_wall^2(f); exterior clutter carries H_wall^0(f). Project complex spectra onto 0-crossing vs 2-crossing dispersion manifolds before imaging.
   - Sharp prediction: Spectral slope across 1.6-3.2 GHz separates interior from exterior harder than any amplitude threshold; naive matched filter throws this away.
   - Breaks / kill test: Dispersive exterior scatterers or antenna roll-off mimicking -4 dB/octave. Kill test: compare 1.6-3.2 GHz spectral slope of the 30 traced false echoes vs true interior wall echoes in G502.

3. **Architectural-Grammar Max-SAT / Wave-Function-Collapse Solver** — *Architecture / Constraint Satisfaction*
   - Core mechanism: Encode UAE villa rules (watertight outer shell, vertically stacked columns/walls, bounded spans, stairs, wet-room stacks, 0.8-1.0 m doorways) as factor graph / Max-SAT over radar soft potentials.
   - Sharp prediction: 57% audible walls uniquely pin the silent 43%, and an absent echo on an inferred wall flips from missing data to evidence of an open doorway.
   - Breaks / kill test: Non-standard layouts and hallucination risk >1%. Kill test: erase 43% of ground-truth walls on 20 plans and measure CSP recovery.

4. **Shadow-Only Silencing Tomography [Absurd]** — *Medical CT / Astronomy Occultation*
   - Core mechanism: Use opposite walls / opposite drone as bright backlight and invert missing energy (absorption/phase-delay shadows).
   - Sharp prediction: Damp walls and lying humans in floor nulls are easier to see in occultation than direct reflection.
   - Breaks / kill test: Thermal noise at 1 uW and Fresnel diffraction filling shadows.

5. **Room-as-a-Musical-Instrument (Cavity Eigenmode Inversion) [Absurd]** — *Spectral Geometry / Acoustics*
   - Core mechanism: Fit the 401 complex tones as coupled lossy EM cavity poles (f, Q). Door open/shut shifts coupled eigenmodes; lying human loads cavity dielectric/loss regardless of specular angle.
   - Sharp prediction: Specular nulls (-17 dB lying, 4% east side) vanish in modal space.
   - Breaks / kill test: Low-Q leaky walls and dense modal overlap (N ~ V f^3/c^3) above 2 GHz. Kill test: toggle 1 interior door at 1.6-1.8 GHz.

6. **Exterior Kinematic Null-Space Projection** — *Linear Algebra / Seismology / Adaptive Subspace Filtering*
   - Core mechanism: Every interior scatterer obeys hard bounds on range-migration slope (dR/dx) and curvature (d^2R/dx^2) inside the villa hull. Oblique projection onto the orthogonal complement of exterior parallax annihilates all 30 outside echoes in raw data space without knowing exterior geometry.
   - Sharp prediction: 40+ dB clutter suppression without mapping garden walls or neighbours.
   - Breaks / kill test: Wrapped exterior scatterers with matching local curvature, or multi-bounce rays. Kill test: compute principal angle between curvature subspaces of the 30 false echoes vs interior pixels in G502.

7. **Active Bayesian D-Optimal Scan Planning** — *Optimal Experiment Design / Information Theory*
   - Core mechanism: Fast coarse pass -> Fisher-info / mutual-info gain -> steer two operators to exact elevations/tilts/corners hitting silent interior normals.
   - Sharp prediction: Shifting antenna vertically 0.5-1.5 m or laterally 1-2 m recovers 20-30 dB more than dwelling 100x longer.
   - Breaks / kill test: Opaque continuous east-side barrier. Kill test: diagnose G502 east-side 4% cause first.

8. **Virtual-Mirror Unfolding (Recruit Multipath as Extra Cameras) [Absurd]** — *Computational Imaging / Room Acoustics (Image-Source)*
   - Core mechanism: Treat garden walls, neighbours, floor, and ceiling as mirrors housing virtual cameras. Unfold 2nd/3rd-order bounces.
   - Sharp prediction: Floor bounce causing -17 dB lying null becomes an interferometric height sensor separating shoe/cat from 25-35 cm torso.
   - Breaks / kill test: 2-bounce SNR below thermal noise or rough surface incoherence.

9. **Differentiable Inverse Ray Tracing (Joint Scene-Graph Fitting)** — *Differentiable Rendering / PDE-Constrained Optimization*
   - Core mechanism: Fit low-dimensional scene (wall slabs, door flags, furniture boxes, humans, nuisance exterior shell) directly to complex S(f).
   - Sharp prediction: Fitting outer wall once cancels refractive offsets and Fabry-Perot ringing across the whole house.
   - Breaks / kill test: Phase wrapping at 4.8 GHz (3.1 cm cycles) and compute cost.

10. **Causal Micro-Interventions (Polarization Swap, Standoff Perturbation & Hardware Back-Shield)** — *Causal Inference / Experimental Physics*
    - Core mechanism: (a) HH/VV/HV polarization switching (horizontal lying humans keep strong HH/HV), (b) standoff translation (refraction shift differs for interior vs exterior), (c) cheap metallic/absorber back-baffle (20-30 dB hardware rear rejection).
    - Sharp prediction: HH/HV recovers much of the -17 dB lying deficit; 0.5 m back-baffle beats 30 dB software clutter suppression.
    - Breaks / kill test: Wall depolarization; drone payload limits.

11. **Multi-Scale Frequency Continuation (Seismic FWI Homotopy)** — *Numerical Optimization / Geophysics*
    - Core mechanism: Start strictly at 1.6-1.9 GHz (8 dB lower round-trip wall loss, lambda~18 cm, no phase wrapping) to lock structure, then march up to 4.8 GHz.
    - Sharp prediction: Using 1.6-2.4 GHz first yields higher wall recall and lower false rate than full-band coherent imaging.
    - Breaks / kill test: 50 cm resolution blurring closely spaced walls. Kill test: rerun G502 using 1.6-2.4 GHz only.

12. **Non-Coherent Multi-View Coincidence Gating [Absurd]** — *Particle Physics (Coincidence Counting)*
    - Core mechanism: Require strict multi-way travel-time triangle coincidence (t1, t2, t_bistatic) without requiring sub-cm phase coherence across moving antennas.
    - Sharp prediction: Under antenna jitter, coherent summing erases -36 dB walls, while non-coherent coincidence suppresses false alarms multiplicatively (p^k).
    - Breaks / kill test: Specular walls visible to only one operator.

13. **Topological Persistence & Dielectric-Volume Integration (Weighing Humans by Water) [Absurd]** — *Algebraic Topology / Biomechanics*
    - Core mechanism: Posture kills peak RCS (-17 dB lying) but preserves total integrated 1.6 GHz dielectric volume (~60-80 L saline water over a ~1.7 m connected floor-resting manifold vs cat/shoe).
    - Sharp prediction: Integrating scattered energy over human-scale connected manifolds removes posture collapse.
    - Breaks / kill test: Large dog, wet laundry, water tank. Kill test: integrate low-freq energy inside ground-truth 3D boxes of standing/sitting/lying humans vs cats/shoes in Sionna.

14. **Rational Pade Frequency Interpolation + Path-Reuse Surrogate & SPRT** — *Numerical Analysis / Sequential Quality Control*
    - Core mechanism: Trace geometric ray paths once at center frequency and evaluate 401 dispersive Fresnel tones analytically (or Pade interpolate 40-60 solves), plus Wald SPRT to kill bad ideas after 2-3 villas.
    - Sharp prediction: Decoupling spatial ray-tracing from spectral Fresnel evaluation cuts 55 min/villa to ~1-5 min with sub-dB error.
    - Breaks / kill test: Frequency-dependent UTD diffraction jumps. Kill test: compare active path lists at 1.6, 3.2, 4.8 GHz on one villa.

15. **Zero-Sum Game & Dual Cramer-Rao Ceiling Proof** — *Game Theory / Estimation Theory*
    - Core mechanism: Compute unconstrained voxel CRLB vs constrained architectural scene-graph CRLB at 1 uW and k_B T B_IF before heuristic tuning.
    - Sharp prediction: Exposes exactly what portion of 99% can come from software vs architectural priors vs mandatory hardware/geometry changes.
    - Breaks / kill test: Write 30-line Python link-budget + CRLB calculator for a lying human behind a 36 dB damp wall at 1 uW.
