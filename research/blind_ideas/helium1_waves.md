# Blind Ideas — Helium 1 (Wave Physics, Geophysics, Astronomy & Acoustics)
Generated strictly from Section 1 and Section 3 before reading any project files.

1. **Cross-Villa Transmission Tomography** — *Geophysics (Crosshole Seismic Tomography)*
   - Core mechanism: Uses the two people or two drones as TX on one side and RX on the opposite side, reconstructing the villa from first-arriving transmitted chords instead of reflections. Wall loss is comparable (two outer walls one-way vs one outer wall two-way), but spreading loss drops from 1/r^4 to 1/r^2 — gaining ~pi*r^2/sigma (~+29 to 38 dB for a lying person of sigma~0.05-0.1 m^2 at r=5-10 m). Outside echoes arrive after the direct chord and are windowed out; 18.74 m aliases fail to track the straight-line TX-RX path length as the pair orbits.
   - Sharp prediction: A lying human who loses 17 dB in backscatter casts nearly the same phase-delay and absorption shadow in forward transmission, and an open vs closed interior door creates a crisp multi-dB / sub-nanosecond step shift even across the 4% east side.
   - Where it breaks / kill test: Late interior multipath and concrete columns bend rays around soft furniture, limiting sharpness unless paired with Fresnel-volume diffraction. Kill test: simulate one TX-RX line across a single damp-block room with door open vs closed and lying human slab vs cat.

2. **Seismic Interferometry (Virtual-Source Cross-Correlation)** — *Geophysics (Exploration Seismology)*
   - Core mechanism: Stops treating the 30 outside echoes as enemies and turns them into free illuminators. Cross-correlating complex fields between perimeter antenna pairs C_AB(w) = E_A(w) E_B*(w) cancels unknown exterior phase/delay path and synthesizes the Green's function from multiple reflected angles.
   - Sharp prediction: Adding a tall neighbour wall behind the scanner increases interior illumination diversity and raises east-side inner-wall coherence beyond 4%, while subtracting common exterior segments cancels part of the 18.74 m wrap.
   - Where it breaks / kill test: Needs dense perimeter sampling for stationary-phase cancellation. Kill test: run E(r_i, w) E*(r_j, w) on existing G502 simulated data.

3. **Damped Marchenko Redatuming** — *Geophysics (Reflection Seismology)*
   - Core mechanism: Solves the overburden problem (26-36 dB outer block wall + 1.5-4 m garden wall). Given measured perimeter reflection matrix R and only the smooth direct traveltime through the outer shell, iterative Marchenko equations synthesize a focusing wavefield that cancels every multiple reverberation between garden wall and outer wall, creating a virtual source just inside the inner face of the outer wall.
   - Sharp prediction: Suppresses outer-wall reverberations 30-40 dB louder than indoor walls using only outer-wall traveltime.
   - Where it breaks / kill test: Heavy damp-block absorption (36 dB) requires damped Marchenko and dense aperture. Kill test: 1D/2D layered-slab toy model before/after 5 damped Marchenko iterations.

4. **DORT (Decomposition of the Time-Reversal Operator)** — *Wave Physics / Medical Ultrasound*
   - Core mechanism: SVD of multi-static transfer matrix K(w) = U Sigma V^H; back-propagate orthogonal singular vectors ranked by brightness. Loud garden wall, ground, and neighbour occupy top singular values and are projected out, exposing weaker interior walls and sitting/lying humans (-12/-17 dB) in sub-dominant vectors.
   - Sharp prediction: Moderate room reverberation sharpens selective focusing onto a hidden corner or lying human once top exterior singular vectors are nulled.
   - Where it breaks / kill test: Noise floor at 1 uW buries sub-dominant singular values or degenerate scatterers mix. Kill test: SVD of an existing G502 TX/RX matrix patch; null top 10-30 singular vectors.

5. **Closure Phase & Closure Amplitude Self-Calibration** — *Astronomy (VLBI / Event Horizon Telescope)*
   - Core mechanism: Interferometric invariants around triangles (Phi_123 = phi_12 + phi_23 + phi_31) and quads cancel all station-local antenna phase errors, moving-radar jitter, and uniform damp-wall screens.
   - Sharp prediction: Under random moving-radar jitter and dampness variations, closure invariants preserve exact relative geometry of interior wall corners with zero prior wall calibration.
   - Where it breaks / kill test: Cancels only direction-independent errors; low SNR causes phase-wrapping noise. Kill test: inject random +/-10 dB gain and +/-pi phase perturbations into G502 and check triangle invariance.

6. **Visibility-Domain Cotton-Schwab CLEAN with W-Projection** — *Astronomy (Radio Aperture Synthesis)*
   - Core mechanism: Fits and subtracts exterior sources in unwrapped complex visibility/aperture space (x,y,f) using exact 3D position-dependent dirty beam before imaging the interior residual.
   - Sharp prediction: Across a 6 m perimeter leg, a real target at 6.26 m has range-migration curvature ~0.72 m (15 range cells), whereas its 18.74 m-aliased neighbour twin at 25.0 m curves by only 0.18 m (3.8 cells) — a 4x curvature separation.
   - Where it breaks / kill test: Short straight legs shrink curvature separation; diffuse street clutter resists sparse CLEAN. Kill test: fit curvature radius R_curv vs aliased range R_alias on the 30 traced false echoes in G502.

7. **LEO/GNSS Roof-Down Radio Occultation & Fresnel Diffraction** — *Space Geodesy / Radio Astronomy*
   - Core mechanism: Receive-only overhead satellites (GPS 1.17-1.57 GHz, Iridium 1.6 GHz, Starlink 10.7-12.7 GHz) bypass 1 uW limit, garden walls, and horizontal clutter.
   - Sharp prediction: Zenith illumination inverts posture difficulty: lying human has ~5x larger projected cross-section than standing.
   - Where it breaks / kill test: Roof rebar attenuates 12 GHz; GNSS bandwidth gives coarse range. Kill test: measure GPS C/N0 drop through UAE concrete ceiling/window with standing vs lying human.

8. **Passive Ambient Wi-Fi / 5G / FM Backlit Tomography** — *Ambient / Passive Radio Physics*
   - Core mechanism: Listen passively to indoor Wi-Fi routers (100 mW-1 W, +50-60 dB over 1 uW, one-way outer wall loss = +61-78 dB total advantage) and outdoor FM/TV (88-600 MHz, 2-5 dB loss).
   - Sharp prediction: Indoor 2.4 GHz router backlights a damp villa so a lying person occluding an indoor-AP-to-drone chord perturbs CSI amplitude/phase far above 1 uW monostatic radar.
   - Where it breaks / kill test: Cut power kills indoor Wi-Fi; 20-80 MHz bandwidth lacks 4.7 cm precision alone. Kill test: passive SDR outside a concrete room with active indoor AP.

9. **Villa-as-a-Musical-Instrument (Exterior-Excited Modal Analysis) [ABSURD #1]** — *Acoustics / Structural Mechanics*
   - Core mechanism: Strike/sweep exterior wall at 20-300 Hz and record ring-down with perimeter geophones/mics to read room cavity modes (~43 Hz for 4 m room) and structural wall resonances.
   - Sharp prediction: Opening an interior door couples two acoustic cavities and splits/shifts a high-Q resonance pole by several Hz even on the 4% east side.
   - Where it breaks / kill test: Long wavelengths cannot resolve cat vs shoe or 144p furniture. Kill test: rubber mallet tap on outer wall with interior door open vs closed.

10. **Windowpane Laser Doppler Vibrometry** — *Optics / Acoustics*
    - Core mechanism: Coded 200-2000 Hz exterior sweep + eye-safe IR LDV on exterior windowpanes reads room impulse response and RT60 with zero RF wall loss.
    - Sharp prediction: A human adds ~0.5-0.8 Sabins sound absorption regardless of posture; open interior door doubles coupled RT60 volume.
    - Where it breaks / kill test: Double-glazed acoustic windows, shutters, wind gusts. Kill test: chirp outside closed window with LDV/contact mic, person absent vs lying.

11. **Exterior Facade Thermal-Fin Diffusivity Tomography** — *Building Physics / Heat Transfer*
    - Core mechanism: Passive LWIR (8-14 um) of exterior facade at dusk/dawn reads thermal-fin stripes where perpendicular interior masonry walls conduct heat laterally to the outer stucco.
    - Sharp prediction: On the 4% east side, sunset LWIR reveals attached interior partition junctions as vertical temperature stripes immune to RF clutter.
    - Where it breaks / kill test: EIFS foam cladding smears stripes; blind to furniture and still people. Kill test: $200 thermal phone camera on shaded UAE villa wall at sunset.

12. **Magnetoquasistatic (10 kHz-5 MHz) Inductive Tomography** — *Geophysics (Electromagnetic Induction)*
    - Core mechanism: At 1 MHz damp block skin depth is ~3.6 m (~0.5 dB loss), zero multipath/aliasing. Quadrature eddy currents see conductive saline human bodies (sigma~0.5-1 S/m), metal frames, pipes.
    - Sharp prediction: Dry shoes/wood are magnetically invisible at 1 MHz while lying human torso produces strong quadrature shift regardless of posture.
    - Where it breaks / kill test: 1/r^3 near-field decay, coarse resolution, steel rebar screening. Kill test: two 1 m coils 6 m apart at 1 MHz.

13. **Window-Reveal NLOS Corner-Camera Optics** — *Optics / Computational Photography*
    - Core mechanism: Passive corner-camera or 3-bounce IR transient via window jambs/balcony sliders sees albedo/geometry directly with zero block-wall loss.
    - Sharp prediction: Unobstructed window reveals separate human vs cat/shoe and see open/closed far doorways.
    - Where it breaks / kill test: Windowless rooms, blackout curtains, midday sun. Kill test: photograph interior wall edge inside half-curtained window at dusk.

14. **Cosmic-Ray Muon Tomography [ABSURD #2]** — *Particle Astrophysics / Volcanology*
    - Core mechanism: Natural GeV muons map integrated density and multiple Coulomb scattering with zero RF loss/aliasing.
    - Sharp prediction: Damp walls and lying posture cannot hide mass density.
    - Where it breaks / kill test: Integration time kills 3-minute raids (~14 muons across a lying human in 3 min = 27% shot noise).

15. **Mobile Gravity Gradiometry [ABSURD #3]** — *Geophysics / Precision Metrology*
    - Core mechanism: Newtonian gravity gradient tensor Gamma_ij weighs walls and 80 kg humans through any wall or Faraday cage.
    - Sharp prediction: Scanning parallel to a flat outer wall subtracts it and leaves mass anomalies independent of posture.
    - Where it breaks / kill test: 0.17 Eotvos for an 80 kg human at 4 m is 10-100x below portable noise floors and buried by vibration.
