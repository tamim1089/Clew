# Blind Ideas — Helium 4 (Hardware, Geometry, Multi-Agent Acquisition & Radical Reframing)
Generated strictly from Section 1 and Section 3 before reading any project files.

1. **Opposite-Wall Bistatic Transmission Tomography (Paired Agents)** — *Medical CT / cross-well seismic tomography*
   - Core mechanism: TX on one side, RX opposite; one-way straight-through attenuation + phase delay cuts outer-wall loss in half (13-18 dB saved), doubles unambiguous path length to 37.47 m, removes specular back-reflection requirement.
   - Sharp prediction: Lying/sitting people recover 10-15 dB and G502's 4% east-side blind spot vanishes.
   - Breaks / kill test: Tall garden walls, edge diffraction around roof/sides. Kill test: 20 opposite-side TX-RX pairs across G502 east-west axis.

2. **Dielectric-Matched Contact Antenna Array (Wall-Coupled Harness)** — *Medical ultrasound gel coupling / contact GPR*
   - Core mechanism: Compliant high-permittivity (eps_r 4-9) elastomer-loaded antenna backed by thick RF absorber pressed directly onto exterior concrete wall kills first-surface reflection and rear-hemisphere echoes.
   - Sharp prediction: Hardware coupling + back-shielding suppresses the 30 strongest exterior clutter echoes by >35-45 dB before any algorithm runs.
   - Breaks / kill test: Rough stucco, stone cladding, access risk.

3. **Sub-GHz / VHF Dual-Band Penetration Suite (150-700 MHz)** — *Subsurface geophysics / FOPEN*
   - Core mechanism: Lower frequency drops concrete attenuation sharply and wavelengths >20 cm stop resonant trapping inside hollow concrete block cells.
   - Sharp prediction: Damp-wall penalty and east-west asymmetry compress sharply below 600 MHz.
   - Breaks / kill test: 0.3-1 m resolution too coarse alone for cats/shoes/doors; bulky antennas.

4. **Overhead Drone Nadir Roof-Aperture Geometry** — *Airborne SAR / bathymetric mapping*
   - Core mechanism: Drones 2-5 m above flat roof looking straight down; room walls crisp in plan view, lying people at max cross-section (0.6-0.8 m^2), range wrap folds into empty sky.
   - Sharp prediction: Inverts posture ranking: lying becomes easiest (+12-18 dB swing).
   - Breaks / kill test: Steel rebar mesh in concrete roof slab (20-40+ dB loss).

5. **Trojan Roof-Drain, Vent-Stack & AC-Sleeve Micro-Endoscope [Absurd #1]** — *Surgical robotics / pipe inspection*
   - Core mechanism: Route 10-15 mm micro-snake through roof vents, AC sleeves, condensate lines, or under-door gaps for 0 dB wall loss and direct optical/thermal imaging.
   - Sharp prediction: UAE villas have interconnected AC sleeves, false-ceiling plenums, and wet-room chases.
   - Breaks / kill test: Sealed rooms without shared plenums; operationally intrusive.

6. **Structural Acoustic & Infrasound Room-Resonance Tomography ("The Stethoscope Knock")** — *Architectural acoustics / modal seismology*
   - Core mechanism: Contact shakers + geophones on exterior walls/slabs read 40-200 Hz room eigenmodes and decay shifts.
   - Sharp prediction: Open vs shut hollow-core wooden door shifts coupled Helmholtz resonance far more sharply than 1.6-4.8 GHz RF.
   - Breaks / kill test: Concrete damping, traffic noise, blind to furniture types and still lying people.

7. **Passive Ambient RF Exploitation (Inside-Out Wi-Fi, 5G, BLE & Smart-Home CSI)** — *Passive wireless CSI tomography*
   - Core mechanism: Exploit 10-1000 mW indoor emitters (40-60 dB above 1 uW, one-way wall loss, no 18.74 m comb alias).
   - Sharp prediction: Single indoor router outperforms legal 1 uW active radar on damp villas and anchors floor level.
   - Breaks / kill test: Unpowered buildings; narrow Wi-Fi bandwidth lacks 4.7 cm furniture sharpness.

8. **Exterior Power-Line / Coax TDR & Switching-Harmonic Side-Channel Mapping [Absurd #2]** — *Electrical fault location / TEMPEST*
   - Core mechanism: Clamp current probe or TDR pulse onto exterior meter/AC disconnect to trace room wiring tree and floor-segregated breaker circuits.
   - Sharp prediction: Copper wiring bypasses walls and cleanly separates ground vs first floor electrical zones.
   - Breaks / kill test: Blind to passive furniture, doors, and still people; breaker filtering.

9. **Window-Glass Laser Doppler Vibrometry & Cross-Polarized SWIR** — *Optical metrology / photonics*
   - Core mechanism: 1550 nm LDV on exterior windows reads interior acoustic/pressure transients + cross-pol SWIR cuts sun glare.
   - Sharp prediction: Double-glazed windows act as pressure diaphragms revealing interior door open/shut behind blackout curtains.
   - Breaks / kill test: Heavy drapes, blind interior rooms.

10. **Thermal Infrared (LWIR) Temporal Differential & HVAC-Plume Mapping** — *Building thermography*
    - Core mechanism: 8-14 um LWIR exploits 21C AC vs 45C UAE sun to locate slabs, columns, stairwells, and damp wall zones (moisture amplifies thermal inertia!).
    - Sharp prediction: $250 thermal pass hands the RF solver a per-wall dampness/attenuation map before reconstruction.
    - Breaks / kill test: Blind to interior uncoupled partitions and deep furniture/people.

11. **Cosmic-Ray Muon Transmission Tomography [Absurd #3]** — *Particle physics*
    - Core mechanism: Portable scintillator mats map mass thickness; damp walls become easier.
    - Breaks / kill test: Fails minutes-scale clock by Poisson counting physics (hours to days needed).

12. **Barometric Pressure-Pulse & Airflow Tomography ("Blower-Door Trick") [Absurd #4]** — *Building science / fluid pneumatics*
    - Core mechanism: 0.5-5 Pa step/sweep at exterior crack/vent + <0.05 Pa micro-barometers measure connected room volume and door open/shut orifices.
    - Sharp prediction: Pressure flows around concrete corners and through 1 cm under-door gaps where RF dies.
    - Breaks / kill test: Sealed rooms, furniture/people invisible, wind noise >1-10 Pa.

13. **Mobile Half-Anechoic Perimeter Curtain (Pop-Up Absorber Hood)** — *EMC / anechoic chamber engineering*
    - Core mechanism: Lightweight carbon-loaded RF absorber rear hood + ground runner mat behind each moving antenna.
    - Sharp prediction: 20 dB one-way absorber gives 40 dB two-way rear clutter suppression in hardware — hitting the 40 dB jump without touching code.
    - Breaks / kill test: Wind, bulk, front-hemisphere garden wall reflections. Kill test: add absorber backing box behind TX/RX in Sionna.

14. **Non-Uniform Co-Prime Tone Comb (Zero-Cost De-Aliasing)** — *Sparse array / compressed-sensing waveform*
    - Core mechanism: Re-space the 401 tones non-uniformly across 1.6-4.8 GHz to push unambiguous range past 150-300 m at zero extra compute.
    - Sharp prediction: Unfolds coherent street/neighbour ghosts out of the living room at zero hardware cost.
    - Breaks / kill test: Needs sparse solver (OMP/CLEAN/L1) to keep sidelobes down.

15. **Multi-Agent Adaptive Next-Best-View + Quad-Pol / Multi-Elevation Acquisition** — *Active robotics / polarimetric imaging*
    - Core mechanism: Quad-pol (HH, VV, HV, VH), 3 elevations (0.25, 1.2, 3.5-5 m), bistatic angle diversity targeting missing wall normals + Lorentz reciprocity caching.
    - Sharp prediction: G502's 70% west vs 4% east gap is a specular-incidence failure; bistatic angle + HH pol at knee/high elevation recovers east walls and sitting/lying people.
    - Breaks / kill test: Compute incidence-angle histogram of undetected 43% wall metres in G502 in pure Python (5 min, zero GPU).
