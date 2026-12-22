# Blind Ideas — Helium 2 (Biology, Medicine, Molecules & Non-Radar Sensing)
Generated strictly from Section 1 and Section 3 before reading any project files.

1. **Crystallographic Solvent Flattening & Molecular Replacement** — *Structural biology (X-ray crystallography / cryo-EM)*
   - Core mechanism: Enforce (a) solvent flattening (zero scattering density outside known optical/LiDAR exterior hull), (b) secondary-structure priors (piecewise-planar vertical/horizontal walls, load-bearing spans, UAE stair/doorway dimensions), and (c) template phasing (fit sparse echoes against a parametric villa-grammar library).
   - Sharp prediction: Compact exterior support + planar continuity breaks 18.74 m wrap degeneracy because exterior ghosts violate the finite building hull once phase-constrained.
   - Breaks / kill test: Hallucinating rooms in non-standard floorplans. Kill test: apply tight hull mask + Manhattan wall-span inversion on existing G502 data.

2. **Passive Microwave Core-Body Radiometry (Dicke Thermometry)** — *Medical imaging (deep breast/brain thermometry)*
   - Core mechanism: Measure 1.6-4.8 GHz blackbody thermal emission from humans (~306 K) vs AC villa interior (~295 K). Zero TX power, zero aliasing, ONE-WAY wall loss (~10.9 dB dry at 1.6 GHz), isotropic emission (no lying penalty). Delta_T_min ~ 5.3 mK in 1 s over 3.2 GHz; after 10.9 dB wall loss and 0.08 beam fill, 10 K contrast leaves ~65 mK (12x floor).
   - Sharp prediction: One-way thermal emission beats noise by >10x with zero -17 dB lying penalty; shoes are at 0 K contrast.
   - Breaks / kill test: Sky (30 K) and sunlit asphalt (333 K) reflections off facade; angular resolution at lambda=10 cm needs >1 m dish/interferometer. Kill test: shielded 1.6 GHz horn + LNA against block wall with 70 L 37C water jug.

3. **Non-Contact Magnetic Induction & Capacitive EIT** — *Medical imaging (thorax EIT)*
   - Core mechanism: Quasistatic kHz-10 MHz magnetic induction / capacitive coupling sees 70 L saline human (0.2-0.7 S/m, beta-dispersion) through near-zero-conductivity dry block with zero wave loss or aliasing.
   - Sharp prediction: Posture-invariant bulk ionic conductivity; cat >15x smaller, shoe zero.
   - Breaks / kill test: 1/r^3 decay kills SNR past 3-5 m; rebar/damp walls induce eddy currents. Kill test: coil pair 4 m across damp rebar wall with 70 L NaCl jerrycan.

4. **Cosmic-Ray Muon Tomography [Absurd]** — *Astroparticle physics*
   - Core mechanism: Multiple Coulomb scattering & attenuation of cosmic muons maps true 3D mass density; damp walls become easier.
   - Breaks / kill test: Flux limit (~50k muons/m^2 in 5 min) kills fast human detection (SNR < 1 for 15 cm torso in 300 s).

5. **Metabolic VOC & CO2 Plume Tomography (Canine Olfaction Swarm) [Absurd]** — *Animal biology / analytical chemistry*
   - Core mechanism: Drones sample window cracks, door seams, roof vents, AC exhaust for CO2 + isoprene/acetone/6-MHO to infer room occupancy and door state (closed doors create tracer lag).
   - Sharp prediction: Metabolic stoichiometry separates humans from cats and shoes with zero posture penalty.
   - Breaks / kill test: Cannot image walls/furniture; wind and central AC mix plumes. Kill test: $100 CO2+TVOC sensor at villa AC exhaust/window seam.

6. **Quantum Gravity Gradiometry [Absurd]** — *Geophysics / atomic physics*
   - Core mechanism: Spatial gravity derivative (~3-6 Eotvos for concrete wall at 5 m) is immune to damp walls, rebar, aliasing.
   - Breaks / kill test: Human is ~0.075 Eotvos at 5 m; rotor vibration >10^6x larger.

7. **Shark-Style Passive Electrostatic Bio-Field Mapping [Absurd]** — *Marine biology (ampullae of Lorenzini)*
   - Core mechanism: Rotating electric field mills map static charge on humans in dry UAE air and 50 Hz mains field perturbation.
   - Breaks / kill test: Damp walls/rebar Faraday-screen E-fields; AC/wiring dominate 50 Hz; 1/r^3 decay.

8. **Window-Glass Laser Doppler Vibrometry & Coupled-Cavity Eigenmodes** — *Biotremology / acoustics / optics*
   - Core mechanism: LDV on exterior glass reads 20-120 Hz coupled acoustic cavity eigenmodes driven by exterior chirp or ambient sound.
   - Sharp prediction: Open vs closed interior doors shift coupled room resonance frequency sharply by tens of percent.
   - Breaks / kill test: Windowless rooms, wind/traffic noise.

9. **Non-Line-of-Sight Diffuse Optical Transient Imaging** — *Medical diffuse optical tomography & computational optics*
   - Core mechanism: Eye-safe NIR pulses + SPAD camera via windows/balcony soffits/door cracks recover 3-bounce interior geometry at cm resolution.
   - Breaks / kill test: Sealed windowless rooms, bright UAE midday sun.

10. **Time-Reversal Mirror & DORT Subspace Focusing** — *Medical acoustics (lithotripsy)*
    - Core mechanism: SVD of multi-static transfer matrix K(w) separates weak lying humans/inner walls from exterior clutter by rank/orthogonality and uses garden/neighbour walls as mirrors to illuminate blind corners.
    - Sharp prediction: Deleting garden/neighbour echoes destroys the illumination hitting G502's 4% east side; map them to use as virtual mirrors.
    - Breaks / kill test: Needs coherent multi-static phase sync; 2-bounce loss vs thermal noise. Kill test: 2-bounce path check on G502 in Sionna.

11. **Optically Pumped Magnetometer (OPM) Cardiac & Ferromagnetic Sensing** — *Medical imaging (room-temp MEG/MCG)*
    - Core mechanism: Rubidium OPMs detect ferromagnetic carried items and ~1 Hz QRS cardiac dipole (~50-100 pT at 10 cm).
    - Breaks / kill test: 1/r^3 kills deep MCG (~3.7 fT at 3 m) buried by nT-uT UAE urban/rebar noise.

12. **Slab-Coupled Shear / Lamb-Wave Elastography** — *Medical ultrasound / seismology*
    - Core mechanism: Mechanical shaker + piezo array on exterior concrete slab edge sends 200-2000 Hz Lamb/shear waves through concrete slabs/walls to locate load-bearing wall junctions and stairs.
    - Sharp prediction: Damp walls and east-side wall junctions show up clearly as mechanical impedance boundaries in the slab.
    - Breaks / kill test: Air-gapped people/furniture invisible; needs wall contact.

13. **Entorhinal Grid-Cell Coprime Frequency Spacing + CLEAN** — *Neuroscience (grid cells) & radio astronomy*
    - Core mechanism: Replace uniform 8 MHz spacing of the 401 tones with Golomb/coprime/jittered spacing across 1.6-4.8 GHz. Destroys 18.74 m grating alias into -26 dB sidelobes, then CLEAN subtracts exterior peaks at their true 20-60 m range to < -40 dB.
    - Sharp prediction: Eliminates 18.74 m aliasing in ZERO extra tones or Colab time.
    - Breaks / kill test: Sidelobes of >26 dB exterior reflectors require accurate CLEAN convergence under antenna errors.

14. **Opportunistic 5G/Wi-Fi Forward-Scatter Shadowing** — *Passive RF exploitation (Babinet's principle)*
    - Core mechanism: Cross-correlate 4G/5G towers (10-40 W) and indoor Wi-Fi routers (100 mW) across two SDR drones for one-way forward-scatter shadowing.
    - Sharp prediction: Babinet forward-scatter shadow scales with projected area, removing the -17 dB lying backscatter collapse.
    - Breaks / kill test: 20-80 MHz bandwidth lacks 4.7 cm wall precision.

15. **Foveated Saccadic Scanning & Helmholtz Adjoint Simulation** — *Visual neuroscience & computational optics*
    - Core mechanism: 10 s exterior RGB/LiDAR -> Fisher-info drone placement to eliminate specular blind spots -> freeze exterior field in Sionna and compute interior deltas via perturbation/reciprocity (20-100x speedup).
    - Sharp prediction: 2 s exterior geometry trace predicts G502's 4% east-side blind spot before emitting RF — or immediately exposes a Sionna mesh-normal/material bug!
    - Breaks / kill test: Check G502 east-side ray hit counts and XML normals/materials in 5 minutes before spending more GPU time.
