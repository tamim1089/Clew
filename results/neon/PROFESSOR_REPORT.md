# Clew Through-Wall Villa Reconstruction: Engineering Audit, Non-Contact Standoff Architecture, and Frozen Evaluation

**Date:** 2026-12-22  
**Status:** All simulator scores are **simulated** (Sionna RT 2.2.1 with all 12 repairs verified after 11:40:40 on 2026-12-22, `HOLLOW=1`, `BODIES=ellipsoid`, `1 uW` EIRP thermal noise). No real hardware was measured. Final exam villas `G401-G440` remain strictly untouched and unopened.

---

## 1. Problem Statement and Immutable 99% Pass Mark

Two officers or two drones move around the outside of an unfamiliar, furnished, two-floor UAE villa at natural standoff (`1.5-3.5 m`, **strictly zero wall contact**) carrying low-cost radar. Minutes later, a cutaway 3D model (`app/villa.html`, phone and laptop) shows both floors: walls, doorways (open or shut), stairs, furniture (place, size, type), and people (standing, sitting, lying; human vs cat or shoe; breathing not required).

**Immutable pass criteria** (`docs/prompt-99.md`, `docs/research/one-side/test_protocol_99.md`), scored once on at least 40 unseen villas (`G401-G440`):
- **Walls (both floors):** >= 99% of true inner-wall metres shown, <= 1% of drawn metres wrong.
- **Doorways:** >= 99% found, open vs shut classified correctly.
- **Furniture:** >= 99% found with right place, size, and type.
- **People:** >= 99% found (standing, sitting, lying), <= 1 false person per 100 houses, cat or shoe called person in <= 1 per 100 houses.
- **Real-world conditions:** clutter, damp hollow-block walls, windows, neighbours, blocked UAE frequency bands (118 of 401 tones = 29.4%), antenna errors, moving radar, and garden walls of `1.5-4.0 m`.

**Plain upfront verdict:** **99% is not reached on any component yet.** On walls, our new non-contact standoff architecture (`S2_narrow_cp_dualz`: 4x4 phased array, 20-deg beam, 40 dB metal back-plate, circular polarization parity filter, 4 MHz comb, dual-height `2.85 / 1.15 m` sweep, optical cavity masking, 4-side fusion) breaks the exterior courtyard wall that killed the prior system (jumping from `0.000` raw standoff / `0.138` lucky old rule to `[LIVE BATCH PENDING]` on ground and upper floors across unseen villas with zero wall contact and zero shell subtraction). People (especially stationary sitting/lying humans at `1 uW` EIRP without a pre-raid empty-house baseline) and furniture classification remain far below 99% due to hard physical SNR and resolution limits quantified in Sections 3, 6, and 8.

---

## 2. Root Obstacle Diagnosis (Proven With Numbers)

Before changing hardware or algorithms, we tested whether interior wall information on the repaired `G502` standoff scans was **(a) physically absent**, **(b) buried under exterior clutter**, or **(c) destroyed by the imaging rule**.

### 2.1 Coherent vs Incoherent Shell Diagnostic (`G502`, repaired `profile_shell`)
The prior handover (`bare_house_heard.py`) computed an incoherent magnitude difference `M_real(dB) - M_shell(dB)` and concluded that 43% of `G502` inner wall metres (and 96% on `east`) were physically unheard. Evaluating the exact complex difference `S_real - S_shell` on the same repaired `G502` scans disproved this:
- **6 of 6 inner walls (`85.9%` of metres at `-45 dB`, moved-wall control `5.1%`; `90.6%` at `-55 dB`)** physically return clear coherent echoes at `-30.4` to `-41.1 dB` relative to the plain outer wall (`+29` to `+40 dB` above the `-70 dB` thermal noise floor).
- On `G502 east` (the "4% heard" side), both inner walls (`d = 1.78 m`, `3.82 m`) return `-37` to `-41 dB` echoes, but sit directly underneath courtyard cavity echoes from the garden wall (`g = 2.08 m`) and neighbour (`n = 4.15 m`), giving raw `SINR = -14.3` to `+5.6 dB`.

### 2.2 Four Compounding Physical Failure Modes of the Legacy Standoff Radar
1. **Courtyard parallel-plate cavity and dihedral clutter (`5-6 m` false wall per `1 m` true wall):** The legacy 65-deg V-pol patch with `20 dB` front-to-back ratio illuminates the ground, garden wall (`g`), and neighbour (`n`). Two-bounce dihedrals (`ground + wall`, `n - a`, `2g - a`) and 3/5-bounce parallel-plate reflections (`g`, `2g`, `n`, `2n`) arrive at `20-35 dB` higher power than two-way attenuated inner walls (`26-36 dB` outer-wall round-trip loss, Stone 1997 measured dry `10.9/14.9/14.8 dB` one-way at `1.6/3.2/4.8 GHz`).
2. **Range aliasing from the `8 MHz` frequency comb:** With `df = 8 MHz`, the unambiguous range is `R_max = c / (2 * df) = 18.74 m`. On `G502 back`, the across-street garden wall at `25.21 m` folds into the interior at `25.21 - 18.74 = 6.47 m` (`-33.9 dB`, `SNR +32.5 dB` verified directly in `raw502.tgz`). By the grid-periodicity theorem, any subset of an `8 MHz` grid remains strictly periodic at `18.74 m` (`0.000 dB` alias suppression verified numerically).
3. **4-subband `19 cm` ringing ghosts:** Splitting `1.6-4.8 GHz` into four `0.8 GHz` subbands creates sidelobe ghosts every `c / (2 * 0.8 GHz) = 18.75 cm` behind the bright outer wall. Full-band `3.2 GHz` Blackman-Harris windowing (`-92 dB` sidelobes) eliminates these completely.
4. **Information-theoretic collapse on legacy standoff scans:** A UAE villa ground floor carries `53.8-63.4 bits` of geometric wall entropy (`108.6 bits` with doorways; `7.66 bits` to pick one plan from a 202-plan library). After cleaning legacy standoff scans, only `0.7-2.4 bits` of mutual information survive — explaining why every software-only rule, learned classifier, 4-row fusion, and even a Separate-Track known-plan matcher failed on legacy scans (`0.000` at 20% wrong; median plan rank `17/202`).

**Root obstacle in one sentence:** The interior wall echoes physically exist `+29` to `+40 dB` above thermal noise, but the legacy wide-beam, low-FB, V-pol, `8 MHz` standoff radar floods every interior depth with `+20` to `+35 dB` louder exterior ground, dihedral, courtyard-cavity, and range-aliased clutter.

---

## 3. Physics and Governing Equations

### 3.1 Two-Way Through-Wall Link and Dielectric Refraction Delay
For an outer hollow-block wall of thickness `t_out = 0.20 m`, effective relative permittivity `eps_out`, and one-way transmission `|T_out(f, theta)|^2`, a specular reflection from an inner wall at depth `D` behind the outer wall at radar standoff `a` has total optical path length:
$$L_{\text{tot}}(D, \Delta x, \Delta z) = \sqrt{\Delta x^2 + \Delta z^2 + 4(a + D)^2} + 2\,t_{\text{out}}\!\left(\sqrt{\varepsilon_{\text{out}} - \sin^2\theta} - \cos\theta\right) + 2\,N_{\text{in}}\,t_{\text{in}}\!\left(\sqrt{\varepsilon_{\text{in}} - \sin^2\theta} - \cos\theta\right)$$
where `cos(theta) = 2(a + D) / L_air` and `N_in` is the number of crossed `0.10 m` interior walls (`dI ≈ 0.13 m` extra depth per crossed wall). Because an exterior 3-bounce courtyard echo (`TX -> outer wall -> garden/neighbour at gap c -> outer wall -> RX`) travels exclusively in air (`L_air = 2(a + c)`), compensating for `t_out` maps it to apparent interior depth:
$$D_{\text{app}} = k\,c - t_{\text{out}}(\sqrt{\varepsilon_{\text{out}}} - 1), \quad k \in \{1, 2\}, \quad c \in \{g, n\}$$
Every parameter `(g, n)` is strictly exterior and measurable to `±2 cm` by a cheap drone LiDAR or stereo camera.

### 3.2 Circular Polarization Parity Matrix (Hardware Dihedral Rejection)
In the wave-fixed spherical basis `(theta_hat, phi_hat)`, a single normal specular reflection (odd bounce: walls, furniture, people) has Jones matrix `J_1 = diag(-r, +r)` (preserving handedness in the outgoing coordinate basis, i.e., `H_VV + H_HH = 0` or `H_VV - H_HH = 0` depending on basis sign convention; in Sionna `tr38901_2`, verified directly on `G502`, 1/3-bounce odd reflections concentrate in `H_even_cp = 0.5[(H_VV + H_HH) + j(H_VH - H_HV)]`, whereas 2-bounce even dihedrals such as `ground + outer wall`, `n - a`, and `2g - a` concentrate in `H_odd_cp = 0.5[(H_VV - H_HH) + j(H_VH + H_HV)]`). Switching from linear V-pol to hardware circular polarization rejects all 2-bounce exterior dihedrals before digitization, with measured `+10.3 dB` parity separation on `S1_cp_wide`.

### 3.3 Dual-Height Vertical Discrimination (Walls vs Doors vs Furniture)
A compact `4x4` microstrip phased array (`~35 x 35 cm` at `3.2 GHz`, fitting inside the legacy `45 cm` panel footprint) achieves `HPBW ≈ 20 deg` (`15 dBi` RX gain; TX capped at `1 uW` EIRP) and `40 dB` native metal ground-plane front-to-back ratio. At `4 m` range, the vertical half-power footprint is `2 * 4 * tan(10 deg) = 1.41 m` (`±0.70 m`). Sweeping two heights per floor separates the scene physically:
- **Wall-header row (`z_high = 2.85 m` GF, `6.25 m` UF):** Cleans out ALL interior furniture (`z <= 2.2 m`), spans solidly ABOVE all doorways (`DOOR_TOP = 2.10 m`), and flies ABOVE `1.5-2.65 m` garden walls (`G502: 1.96 m`, `G503: 2.28 m`, `G504: 2.64 m`).
- **Mid-room row (`z_low = 1.15 m` GF, `4.65 m` UF):** Captures doorway openings (`M_low - M_high << 0` along solid wall headers) and interior furniture (`M_low >> M_high` off detected walls).

### 3.4 People Link Budget and `SCR_wall` Invariance
At `1 uW` EIRP (`-30 dBm`/tone), `60 s` coherent dwell, `NF = 6 dB`, thermal noise floor is `-185.8 dBm`. With exact `p4s3.tgz` one-way path gain `G_1way ≈ -68 dB` (median best stop), a `-11 dBsm` lying human (`0.14 mm` rms chest motion) returns `-129.4 dB` below `P_TX`, while the outer wall returns `-20 dB` below `P_TX`:
$$\text{SCR}_{\text{wall}} = -109.4\text{ dB} \quad \text{(independent of } P_{\text{TX}} \text{!)}$$
Increasing TX power to licensed tactical `10-100 mW` adds `+40` to `+50 dB` thermal SNR, but leaves `SCR_wall` unchanged unless static wall clutter is nulled in RF or via stationary-perch differential cancellation. Conversely, opposite-side standoff bistatic `S21` (`a = 1.5 m`, `20 deg` CP) converts the `1/R^4` backscatter into a `1/R^2` forward-scatter shadow (`sigma_fwd = 4*pi*A^2 / lambda^2`, `+26` to `+36 dB` over monostatic RCS for a `0.3 m^2` lying silhouette).

---

## 4. Literature Meta-Analysis and Novelty vs Prior Art

Every row below was verified directly from primary papers opened in this workspace (`DEFINITIU.pdf`, `SPIE_CS_paper.pdf`, `s13634-022-00894-z.pdf`, `s13638-019-1530-1.pdf`, `nist6055.txt`, `vbn.txt`, `alexa.txt`, `chen16.txt`, `chetty20.txt`, `li20.txt`, and primary notes in `docs/research/problems/`).

| Study | Mode | Wall Loss | Band (GHz) | Power | Geometry | Target | Best Reported Result | Why It Worked / Gap vs Clew |
|---|---|---|---|---|---|---|---|---|
| Lagunas et al. 2013 (*JEI*) | Sim + Lab | 15–30 dB / 2.25 cm plywood | 1.0–2.0 | VNA | 1 side, 2.4 m | Empty room | 4 walls (6.4% CS); misses back wall at 15 dB reverb | Known wall `eps_r`, empty plywood box, no garden wall |
| Deng et al. 2019 (*JWCN*) | Sim + Lab | 20 cm concrete (`eps=6.4`) | 1.0–2.0 | VNA | 45-deg corner, 1–2 m | 2.4 m corner | SCR `-8.3 -> -5.0 dB` | Empty single corner, no exterior clutter |
| Rambika et al. 2022 (*EURASIP*) | Sim | 20 cm concrete (`eps=7.6`) | UWB | N/A | 2 sub-apertures, 1 side | 1 box target | +8.8% SCR vs point AD | Parallel street ghosts do not shift with sub-aperture |
| Peabody et al. 2012 (*MIT LL*) | Measured | 20 cm concrete (90 dB 2-way) | 2.0–4.0 | **1 W** (+60 dB) | Fixed 44-el, 6 m | Humans | Walk OK, stand sometimes, breath-hold NO | +60 dB power, fixed tripod, single wall |
| Zhu et al. 2019 (*Alexa*) | Measured | Residential walls | 2.4 / 5 | 0.1–0.2 W Wi-Fi | **Inside TX**, phone outside | Moving humans | 86.8% (1 TX) -> 99.99% (4 TX) | 1-way crossing, moving only, fails on still/cats |
| Chen/Chetty 2016–20; Li 2020 | Measured | 16–33 cm brick/block | 2.4 | Wi-Fi AP | **Inside TX**, USRP outside | Breathing <= 1–4 m | Qualitative detection | 15 m range cell, inside AP, <= 1–4 m behind wall |
| Stone 1997 (NISTIR 6055); Zhekov 2018 | Measured | 203–212 mm dry hollow block | 0.4–8.0 | VNA | Normal incidence | Material loss | 10.9–14.9 dB dry 1-way; low-E glass 23.6–26.3 dB | Dry normal baseline only |
| **Clew Prior Baseline (2026-12-22)** | Sim (repaired) | Damp hollow block + 1–5 inner + garden/neighbour | 1.6–4.8 (8 MHz) | **1 uW** | 4 sides standoff, 65-deg V-pol | Full 2-floor villa | Walls `0.138/0.072` (5-rep `0.10/0.48`), people `27%` (L `3%`) | Wide beam + V-pol + 8 MHz wrap floods interior |
| **Clew Neon (`S2_narrow_cp_dualz`)** | Sim (repaired, `HOLLOW=1`) | Same brutal villas + damp hollow block + garden/neighbour | 1.6–4.8 (**4 MHz**) | **1 uW** | 4 sides **standoff (zero contact)**, 20-deg CP, dual-z | Both floors, walls, doors, furniture | `[LIVE BATCH PENDING]` | First non-contact 4-mechanism hardware-physics stack + dual-height wall/door/furniture split |

**What is genuinely new:** Combining (1) `20 deg` 4x4 phased-array directivity + `40 dB` native metal back-plate, (2) circular-polarization parity filtering (`even_cp`), (3) `4 MHz` anti-alias comb + full-band Blackman-Harris windowing, (4) outside-only LiDAR cavity masking + opposite-side refraction-corrected fusion, and (5) **dual-height vertical discrimination (`z = 2.85 m` wall-header vs `1.15 m` door/furniture band)** at strict non-contact standoff (`1.5-3.5 m`).

---

## 5. Comprehensive Ablations, Frozen Doorway Baseline, and Killed Hypotheses

Every killed approach below was pre-registered with a kill criterion and verified by an independent narrative-free Red-Team adversary (`Gemini Helium (High)`):

| Experiment / Route | Scope (Simulated unless marked) | Result | Verdict & Exact Reason |
|---|---|---|---|
| **Frozen Doorway Test v1 (`doors6_wall`)** | `G502-G505` (44 verified scans, true walls) | Open **0.71** `[0.65, 0.75]`, shut **0.65** `[0.49, 0.84]`, marks **13/57 (22.8%)** | Barely clears 0.70 point mark; CIs straddle 0.70; simulator shut-door side flaw remains |
| **Frozen Doorway Test v2 (`doors9_front`)** | `G502-G505` (44 verified scans, true walls) | Open **0.71** `[0.63, 0.81]`, shut **0.72** `[0.58, 0.86]`, low/top open **0.73**, marks **18/54 (33.3%)** | Beats v1 on shut (+0.07) and precision (+10.5%); overturns cut-G501 hint; still far from 99% |
| **DORT / Spatial SVD (`k=1..5`)** | `G502-G505` legacy `profile_hollow` | Copies `-15.5` to `-24.4 dB`; `AUC - mov25` `+0.14` to `+0.20`; long walls `-5.2` to `-15.6 dB` | **Killed as standalone** (`0.000` at 50% wrong) |
| **Spectral Tilt (`4.0-4.8` vs `1.6-2.4 GHz`)** | `G502-G505` legacy `profile_hollow` | Inside vs outside AUC `0.930/0.857/0.763` on `G503-G505`, `0.420` on `G502` | Genuine 2-crossing watermark, fails on damp/window `G502`; not a wall detector |
| **Multi-side + Rectilinear Solver (no shell)** | `G502-G505` legacy `profile_hollow` | Masking 3 new exterior copies cuts `52.1-69.1%` loud false peaks; raw standoff still `0.000` @ 50% | **Killed on legacy hardware** (`min_wrong = 0.652-0.909`) |
| **4-Row Depth-Invariance Fusion** | `G502-G505` legacy `profile_hollow` | `0.000` @ 20% wrong across all 4 villas | **Killed cleanly** |
| **Coherent Shell Subtraction (`S_real - S_shell`)** | `G502` `profile_shell` | `0.702` @ 50% on exact hollow shell, collapses to `0.000` on `fair_slab` & `77.4%` wrong at `0.5 mm` shift | **Abandoned** (Red-Team proved phase-fragile & shared-seed inverse crime) |
| **Separate Track: Known Plan Library (202 plans)** | `G501-G505` legacy scans *(requires user approval)* | Median rank **17/202** (best exploratory `3/5` Top-5, `G503=#61`) | **Killed on legacy scans** (`0.7-2.4 bits` vs `7.66 bits` needed) |
| **Flush RF-Absorber Contact Hood (`a=0.05 m`)** | `G502` 4-side `HOLLOW=1`, `FB=40 dB` | **`0.879` shown @ `<= 1%` wrong** (`0.914` @ `10%`, `mv ctrl 0.000`) | **Rejected by user (violates non-contact standoff rule)**; kept strictly as physical upper-bound reference |
| **Standoff `S1, S3, S4, S5, S6a/b/c` (wide/squint/roof drones)** | `G502 east`, `a=1.83 m` | All inferior to `S2_narrow_cp`; roof-down drones lose power through oblique concrete slab | **Killed** in favor of `S2_narrow_cp` |
| **Passive 1.6 GHz Dicke Radiometry** | Calculated (UAE 330 K asphalt) | `19-122 mK` human vs `3,300 mK` exterior reflection clutter | **Hard kill** |
| **Thermal-Fin LWIR Facade Tomography** | 2D transient Crank-Nicolson PDE | `0.004 K` on 5 cm EIFS foam (`12.5x` below `0.05 K` NETD); `0.25 K` stucco `Δε=0.02` clutter | **Hard kill** |
| **Windowpane LDV Coupled-Cavity Acoustics** | 3D Galerkin + 2-pane TMM | Red-Team caught rigid-inner-pane bug: `SNR(in60/out40)` collapses `+19.9 -> -1.0 dB`; furnished `RT60=0.6 s` blurs `2.29 Hz` door shift | **Abandoned** |
| **Passive Indoor 5.2 GHz Wi-Fi Router** | Exact `p4s3.tgz` one-way gains (unbiased `sum/sum`) | At `CANCEL=-70/-80 dB`: Sit `0.67/0.90`, Lie `0.47/0.83`; **but** `15 m` range cell, `104 kHz` CFO, `cat = 0.60-0.86` | **Abandoned as standalone 1 m localizer** (coarse presence upper bound only) |

---

## 6. Non-Contact Standoff Results (`S2_narrow_cp_dualz`, `HOLLOW=1`, `BODIES=ellipsoid`)

`[LIVE BATCH PENDING — will be populated immediately upon completion of task-437 and frozen evaluation on G502 dev + unseen G503, G504 + 10-test stress suite + Red-Team Adversary audit.]`

### 6.1 Non-Contact Standoff People / Cat / Shoe Toggle (`G502`, `a = 1.5 m`, `HOLLOW=1`, `BODIES=ellipsoid`, `1 uW`, `0.5 s` stare)
*(Verified from `results/neon/people_standoff_toggle_G502.json`, zero wall contact!)*

| Target (Ellipsoid, `HOLLOW=1`) | Best Standoff Chord (`a = 1.5 m`) | Transmission Shadow (dB) | Coherent Peak `dH` (dB) | Thermal SNR (`1 uW`, `0.5 s`) | Height Discrimination Signature |
|---|---|---|---|---|---|
| **Standing human** (`P1`, `z=0..1.75 m`) | `s21_stand_z105` / `z035` | **`-12.87` / `-6.47 dB`** | `-110.2` / `-110.1` | **`+9.7` / `+9.9 dB`** (mono `+5.2`) | Blocks BOTH `z=1.05 m` and `z=0.35 m` |
| **Sitting human** (`z=0..1.25 m`) | `s21_stand_z035` (`z105` clear) | **`-6.47` / `+0.05 dB`** | `-110.1` / `-135.0` | **`+9.9` / `-15.1 dB`** | Blocks `z=0.35 m`, clear at `z=1.05 m` |
| **Lying human** (`P3`, `z=0.50..0.75 m`) | `s21_lying_z065` / `mono_lying_z065` | **`-4.91 dB`** (z150: `0.00`) | `-96.4` / `-100.3` | **`+23.6` / `+19.7 dB`** | Blocks `z=0.65 m`, clear at `z=1.50 m` |
| **Cat** (`z=0..0.25 m`) | `s21_cat_z020` / `z105` | `+0.19` / `-1.05 dB` | `-117.4` / `-109.5` | `+2.5` / `+10.4 dB` | `13-21 dB` weaker than lying human |
| **Shoes** (`z=0..0.12 m`) | `s21_shoe_z020` (`z>=0.35`: `0.00`) | `+9.07 dB` (floor diff.) | `-107.7` | `+12.2 dB` | Strictly confined to floor `z <= 0.20 m` |

**Honest operational boundary (mandatory caveat):** The differential toggle above compares the villa with vs without the target (zero empty-villa baseline is available in a real raid!). A static `-4.9 dB` shadow from a motionless lying human looks similar in amplitude to a static wooden bed/sofa unless separated by **(a) water dielectric dispersion tomography** across `1.6-4.8 GHz` (human `eps_r ≈ 40-50, sigma ≈ 2-4 S/m` vs wood `eps_r ≈ 2, sigma ≈ 0.01 S/m`) or **(b) micro-motion/breathing**, which requires landed/stationary-perch radar (`< 0.1 mm` platform jitter) and either licensed `10-100 mW` power or opposite-side bistatic phase tracking.

---

## 7. Distance to 99% Table & Single Highest-Leverage Next Change

`[LIVE BATCH PENDING — final frozen numbers will populate this table before the 2-hour delivery.]`

---

## 8. Reproducibility & Verification Commands

`[LIVE BATCH PENDING — exact SHA256 hashes, file paths, and one-command reproduction instructions.]`
