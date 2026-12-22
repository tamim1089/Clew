# P6 — People, and a person against a cat or a shoe (Gemini Neon — Sealed Answer)

## 1. The real obstacle in one sentence

Legacy breathing-only monostatic radar throws away `-17.5 dB` on the `2 mm` chest Bessel sideband, loses another `-12` to `-17 dB` viewing horizontal sitting/lying torsos edge-on from `z = 2.0–2.3 m` with horizontal beams, and cannot kill its `0.39` false people per house because wall-bounce multipath copies of a real breathing person scale up 1-for-1 with transmit power.

## 2. Primary method, physics, and equations

Join **two mechanisms from fields that have never met** — **(A) Oblique Elevation + Two-Unit Bistatic Forward-Scatter/Variance Tomography** (`Wilson & Patwari 2009`, `arXiv:0909.5417v2`, + Optical Theorem) and **(B) Biomedical Hilbert-Envelope Ballistocardiography (`Xie et al. 2018`, `arXiv:1809.03174v1`) + Multi-Side Ghost-Veto & Allometric Gate**:

### Stage 1: Recover the missing `12–20 dB` on sitting and lying bodies (Geometry + Two-Unit Link)
1. **Low-row + oblique elevated illumination (monostatic & bistatic):**
   - Lowering the walk aperture to $z \in \{0.5, 0.8, 1.2, 1.5\}\text{ m}$ hits sitting torsos (`z = 0.5–1.2 m`) and beds (`z = 0.5–0.75 m`) at near-normal incidence rather than grazing past above them.
   - Adding a pitched-down elevated pass (drone or mast at $z = 3.2\text{–}4.0\text{ m}$, $\theta_{\text{el}} \approx 30^\circ\text{–}45^\circ$) exposes the full horizontal torso area of a lying person ($A_{\text{lying}} \approx 0.70\text{ m}^2$ vs $0.20\text{ m}^2$ edge-on, $+5.4\text{ dB}$ geometric gain) and couples vertical chest/cardiac recoil $\Delta z$ into radial phase by $\sin\theta_{\text{el}} \approx 0.5\text{–}0.7$ instead of $\sin 10^\circ = 0.17$ ($+9\text{ to }+12\text{ dB}$ sideband gain).
   - Focused aperture + coherent dwell: narrow receive beam (gain $+8\text{ to }+10\text{ dB}$ on the targeted room) + coherent dwell $T = 60\text{–}120\text{ s}$ per side ($+10\log_{10}(T/T_0)$) lifts SNR before any detection decision.
2. **Two-unit through-house bistatic $S_{21}$ (using the two officers / two drones already in the mission):**
   - Path loss falls as $1/R^2$ instead of $1/R^4$ (Wilson & Patwari 2009, Sec. II) while outer-wall penetration stays two single-wall crossings (`~26 dB`, identical to monostatic round-trip!), giving a net link advantage of $+15\text{ to }+20\text{ dB}$ at $R \approx 10\text{ m}$ minus $1\text{–}2$ inner walls (`~8–14 dB`).
   - By the **Optical Theorem** and Babinet diffraction, forward-scatter cross-section is
     $$\sigma_{\text{FS}} = \frac{4\pi A^2}{\lambda^2}$$
     At $f = 3.2\text{ GHz}$ ($\lambda = 0.094\text{ m}$), a human silhouette ($A = 0.35\text{–}0.70\text{ m}^2$) gives $\sigma_{\text{FS}} = +22\text{ to }+28\text{ dBsm}$, independent of body tilt angle and $+20\text{ to }+30\text{ dB}$ above lying backscatter.
   - Because mean RSS shadowing is corrupted by wall multipath (can even rise $+4\text{ dB}$, Wilson & Patwari 2009 Fig. 3), we use **UWB range-gated complex phase/amplitude variance** (`VRTI`, Eq. 10–13) and slow-time micro-Doppler on the first-arriving transmission links, where Ricean $K_{\text{dB}} \in [-2, +10]\text{ dB}$ maps linearly to motion variance.

### Stage 2: Detect non-breathing / unconscious humans via Hilbert-Envelope Cardiac Recoil
- For a range-azimuth-elevation voxel $\mathbf{r} = (x,y,z)$ with focused complex slow-time series $u(\mathbf{r}, t)$:
  1. Static clutter cancellation (mean/median subtraction across dwell $T$): $\tilde{u}(\mathbf{r},t) = u(\mathbf{r},t) - \bar{u}(\mathbf{r})$.
  2. Dual-band physiological extraction:
     - **Respiration + postural sway band** $f \in [0.10, 0.50]\text{ Hz}$ (catches breathing + involuntary standing/sitting sway).
     - **Cardiac recoil (BCG) band** $f \in [0.70, 10.0]\text{ Hz}$ (for breath-holding or unconscious people): apply zero-phase bandpass, compute analytic signal $h(t) = s'(t) + j\,\mathcal{H}\{s'(t)\}$, take envelope power $p(t) = |h(t)|^2$, and refine fundamental frequency $\hat{f}_H$ via FFT + Phase Vocoder (`Xie et al. 2018`, Eq. 3–8):
       $$\hat{f}(n) = \frac{1}{2\pi}\,\frac{\phi_2 - \phi_1 + 2\pi n}{t_2 - t_1}$$
     Even when raw radial FFT fails because higher cardiac harmonics dominate over the fundamental (Xie et al. Fig. 2), the Hilbert envelope locks onto the J-peak repetition rate with `0.90 BPM` MAE (`r = 0.98`, measured).

### Stage 3: Kill multipath ghosts (`0.39 -> <= 0.01 / house`) and reject cats/shoes (`<= 1 / 100 houses`)
1. **Multi-side + P4-wall multipath ghost veto:**
   - Every candidate voxel $\mathbf{r}_k$ detected from side $s$ with vital/motion spectrum $S_k(f)$ is mirrored across every inner/outer wall from P4 to predict its 1-bounce ghost coordinates $\mathbf{r}_k^{\text{ghost}}(s)$.
   - A **real person** appears at the same $(x,y,z)$ from $\ge 2$ non-collinear sides (or matches a transmission $S_{21}$ Fresnel ellipse) with the **same** cardiac/respiratory frequency $(f_R, f_H)$ within $\pm 0.03\text{ Hz}$, whereas a wall-bounce ghost shifts to different coordinates per side and sits strictly behind a P4 wall at mirrored range $2d_w - d_p$. Vetoing single-side mirrored-wall replicas kills the `0.39/house` multipath false alarms.
2. **Three-gate human vs cat/shoe classifier:**
   - **Gate 1 (Height & 3D volume):** Shoe: $z \le 0.20\text{ m}$, static RCS $> 20\text{ dB}$ below adult, $0\text{ Hz}$ motion $\to$ rejected. Cat: $z \le 0.30\text{ m}$, extent $< 0.5\text{ m}$, static RCS `13–21 dB` below adult (`people_standoff_toggle_G502.json`, simulated), forward-scatter $\sigma_{\text{FS}} \propto A^2$ is `-18 dB` below adult.
   - **Gate 2 (Allometric vital-band separation):** Mammalian scaling ($f_H \propto M^{-0.25}$, $f_R \propto M^{-0.26}$, $V_T \propto M^{1.04}$) separates a `3–5 kg` cat ($f_H \in 2.3\text{–}3.7\text{ Hz}$, $f_R \in 0.35\text{–}0.70\text{ Hz}$, tiny tidal displacement) from a `15–100 kg` human ($f_H \in 0.80\text{–}2.20\text{ Hz}$, $f_R \in 0.15\text{–}0.45\text{ Hz}$).
   - **Gate 3 (Static body dielectric/size backup for motionless targets):** Static differential / multi-aspect 3D blob extent (`0.4–1.8 m`) + water-rich strong scatterer (`eps_r ~ 50, sigma ~ 1.5 S/m`) on a mapped furniture surface (bed/sofa/floor from P5), flagged as `likely` when zero micro-motion is detected.

## 3. Numbers it should reach (calculated / predicted before test)

- **At `1 uW` UWB limit, `1.0 m` standoff, `z = 0.5..1.5 m` + elevated `3.5 m` pass, `120 s/side` + focused array (`+10 dB`):**
  - Standing: `95–99%`
  - Sitting: `75–90%` (monostatic low-row + array) $\to$ `92–99%` with two-unit oblique $S_{21}$ forward scatter
  - Lying (breathing or heartbeat): `60–80%` (monostatic low-row + pitched-down `3.5 m`) $\to$ `90–98%` with oblique $S_{21}$ + `180–240 s` dwell
  - Lying (100% dead / zero micro-motion, unseen furnished villa): **honestly `< 60%` at `<= 1%` FA by monostatic radar alone** (static furniture clutter ceiling; see Wang et al. 2024 Hard AP `46.6%`).
  - False people per house: `<= 0.01` (`<= 1 / 100 houses`) via multi-side + P4-wall ghost veto.
  - Cat/shoe called human: `<= 0.01` (`<= 1 / 100 houses`) via height + RCS + allometric frequency gate.

## 4. Closest earlier work (all opened & read in full)

1. **Wilson & Patwari (2009)**, *Through-Wall Motion Tracking Using Variance-Based Radio Tomography Networks*, `arXiv:0909.5417v2` (measured, 34 nodes at `2.4 GHz` around a 780 sq ft furnished home, 3 exterior + 1 brick interior wall): path MAE `3.37 ft` (`1.03 m`), spot MAE `1.46 ft` (`0.45 m`); proves $1/d^2$ transmission advantage and why RSS variance beats mean attenuation through walls.
2. **Xie, Wang & Lian (2018)**, *Heart Rate Estimation from Ballistocardiography Based on Hilbert Transform and Phase Vocoder*, `arXiv:1809.03174v1` (non-radar biomedical, measured on 7 seated subjects vs ECG): `0.7–10 Hz` Hilbert envelope + `30 s` Phase Vocoder yields MAE `0.90 BPM`, STD `1.14 BPM`, $r = 0.98$, recovering heart rate when direct FFT fails.
3. **Wang et al. (2024)**, *Human Detection in Realistic Through-the-Wall Environments using Raw Radar ADC Data and Parametric Neural Networks*, `arXiv:2403.15468v1` (measured, `1.8–3.0 GHz`, 12 RX, flush concrete wall, `53.6k` frames): `88.24% AP` Simple, `64.18% AP` Medium, **`46.59% AP` Hard** — proves single-side static/cluttered radar is far below 99%.
4. **Gao (2025)**, *Through-the-Wall Radar Human Activity Recognition WITHOUT Using Neural Networks*, `arXiv:2506.05169` (simulated & measured, `1.5 GHz` center, `2.0 GHz` BW, `0.12 m` wall): `73.63%` sim / `52.88%` measured (non-NN) vs `94.50%` measured (`TWR-WSN-CRF`) on 12 motion activities (requires gross movement).

## 5. Where it breaks

1. **Moving radar phase noise:** Cardiac recoil (`0.2 mm`) and breathing (`2 mm`) die if operator/drone hand jitter exceeds `0.3 mm` during a `30 s` dwell — requires tripod/monopod pause (`30–60 s` per side) OR outer-wall phase-reference self-calibration (locking phase to the static outer-wall specular peak!).
2. **Zero-motion human (dead, or frozen behind a damp solid `36 dB` outer wall + steel bedframe):** Without any micro-motion (`0 Hz`), discriminating a human body from a water-filled mattress or large upholstered sofa in an unseen room cannot hit `99%` with `1 uW` radar alone.
3. **Large dog (`35 kg`) vs small child (`20 kg`):** Allometric heart/breathing rates and RCS overlap (`f_H ~ 1.3–1.8 Hz` for both) — cat vs human separates cleanly; big dog vs toddler is a real physical overlap.
4. **Two people behind one inner wall in the same $S_{21}$ Fresnel zone** or behind a metal fridge/wardrobe blocking line-of-sight: requires multi-angle views from all 4 sides.

## 6. Cheapest decisive test (pre-registered predictions & kill numbers)

1. **Test 1 (running now on Colab T4, `neon_p5p6_lowrows.py`):** `G502` `west + east`, `1.0 m`, `fb 40`, `no_ext_bound`, `HOLLOW=1`, `BODIES=ellipsoid`, rows `0.5, 0.8, 1.2, 1.5 m`, 5 matched variants (`v1_base`, `v4_people` standing/sitting/lying, `v5_cat_shoe` 2 cats + shoes).
   - **Prediction:** Differential static echo (`v4 - v1`) `>= +10 dB` over `1 uW` noise for standing (`3/3`), sitting (`1/1`), lying (`1/1`); cat `>= 10 dB` weaker than adult; shoe `>= 20 dB` weaker and `z <= 0.25 m`.
   - **Kill:** If lying or sitting static echo sits `< +5 dB` over noise even at `z = 0.5–1.5 m`, `1.0 m` standoff, monostatic low-row illumination fails and we must go straight to two-unit $S_{21}$ or elevated pitch-down.
2. **Test 2 (`claude_people_near.sh` on `G502` + `G501` at `1.0 m`):** Tests breathing/micro-motion with real multipath ghosts (`empty`, `people`, `BOOST=10`, `480 s`, `cat`).
   - **Prediction:** Adding multi-side + P4-wall ghost veto cuts `empty`/multipath false people from `~0.3/house` to `<= 0.03/house` without losing `> 5%` recall; `cat` false-positive rate `< 2%` with height+RCS+frequency gate.
   - **Kill:** If `BOOST=10` at `1.0 m` still leaves sitting `< 0.40` or lying `< 0.25`, monostatic breathing-only at `1 uW` is dead and we MUST run a two-unit $S_{21}$ + elevated pitch-down test next.

## 7. Second-best route

**Passive / opportunistic indoor-source illumination (`P9` bridge) + narrowband acoustic/seismic geophone coupling:** Exploit the house's own `2.4/5 GHz` Wi-Fi router (emitting `+20 dBm = 100 mW`, **`+50 dB` stronger than our `1 uW` UWB radar**, already *inside* the house so waves cross only ONE outer wall!) for passive bistatic micro-Doppler & cardiac/breathing sensing from outside, paired with our UWB radar for exact 3D wall/room geometry. Breaks if power/router is off (fire/raid power cut).
