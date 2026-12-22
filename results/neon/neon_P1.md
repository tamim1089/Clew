# Gemini (Neon) Sealed Answer — P1: Is the Inside of the House in the Echoes at All?

**Mode:** Explorer (cross-field synthesis + quantitative audit). All numbers are marked `measured`, `simulated`, `calculated`, or `guessed`. `G401-G440` untouched.

---

## 1. The Real Obstacle in One Sentence

The answer to P1 splits sharply by target: on four-side scans, **88–95% of ground-floor inner wall metres are physically present $+20$ to $+48\text{ dB}$ above receiver noise, but buried $-7$ to $-21\text{ dB}$ beneath exterior yard clutter and thrown away by subband/aliasing processing**; in contrast, **upper-floor walls from ground antennas ($0\%$ specular path) and stationary sitting/lying humans at $1\,\mu\text{W}$ monostatic ($-12$ to $-17\text{ dB}$ short of detection) are physically missing from the current measurements and cannot be recovered by any algorithm without changing the measurement geometry or link budget.**

---

## 2. Quantitative Proof on Repaired G502 (Solving P1.8 and P1.10.1–P1.10.4)

### 2.1 Solving the G502 West (70%) vs East (4%) Riddle (`P1.8`)
The handover number ($57\%$ overall, west $70\%$, east $4\%$) came from `sim/lab/bare_house_heard.py`, line 13: `loud = peaks(M) & (M - S >= 10)`, which requires an **incoherent magnitude excess of $\ge +10\text{ dB}$** over the un-suppressed exterior shell $S$. Running an exact coherent complex difference $|S_{\text{real}} - S_{\text{shell}}|$ on the identical repaired `profile_shell` files (`sim/lab/neon_p1_audit.py`, all `simulated`, `HOLLOW=1`) proves why east read $4\%$:

| Wall (`G502`, GF) | Best `ord=0` Side | Depth (m) | Coherent $|S_r - S_s|$ (dB rel outer) | Shell $|S_s|$ (dB) | Raw SINR (dB) | Incoherent $|S_r|-|S_s|$ (dB) | Metres $>-55\text{ dB}$ (`mv25` ctrl) |
|---|---|---:|---:|---:|---:|---:|---:|
| `g_y_street0` | east (west) | 1.63 (13.37) | **$-37.4$** ($-47.3$) | $-45.4$ ($-86.1$) | $+6.4$ ($+34.8$) | $+7.2$ ($+34.8$) | **1.00** (0.00) |
| `g_y_back0` | east (west) | 3.66 (11.34) | **$-38.3$** ($-44.6$) | $-37.6$ ($-62.2$) | **$+0.1$** ($+19.2$) | $+1.7$ ($+18.6$) | **1.00** (0.00) |
| `g_y_step` | west (east `ord=1`) | 8.75 (6.25) | **$-40.3$** ($-59.3$) | $-51.9$ ($-52.8$) | $+12.3$ ($-10.9$) | $+12.7$ ($+0.2$) | **0.88** (0.00) |
| `g_x_cross1` | back (front) | 5.88 (5.55) | **$-39.4$** ($-45.9$) | $-27.6$ ($-66.2$) | **$-11.0$** ($+18.1$) | **$0.0$** ($+18.1$) | **1.00** (0.00) |
| `g_x_cross2` | front (back `ord=1`) | 8.03 (3.40) | **$-51.7$** ($-53.2$) | $-76.6$ ($-32.0$) | $+23.7$ ($-20.5$) | $+23.7$ ($+0.1$) | **0.97** (0.00) |
| `g_x_closet0` | back (front `ord=1`) | 0.97 (10.46) | **$-34.5$** ($-74.0$) | $-27.1$ ($-63.7$) | **$-6.8$** ($-10.6$) | **$+0.7$** ($+0.2$) | **1.00** (0.00) |

**Three conclusions forced by this table (`simulated`, `G502`, complex-diff noise floor $-64$ to $-83\text{ dB}$):**
1. **East was not deaf; it was buried.** Both east `ord=0` walls (`g_y_street0` at $-37.4\text{ dB}$, `g_y_back0` at $-38.3\text{ dB}$) are $+45\text{ dB}$ above the $-83.3\text{ dB}$ floor and `1.00` heard coherently (`mv25 = 0.00`). They failed `bare_house_heard`'s $+10\text{ dB}$ incoherent test solely because the east garden wall ($g = 2.08\text{ m}$) and neighbour ($n = 4.15\text{ m}$) put shell clutter ($-45.4$ and $-37.6\text{ dB}$) right on top of them, whereas on west the walls sit deep ($8.75\text{--}13.37\text{ m}$) where west yard clutter has decayed to $-52$ to $-86\text{ dB}$.
2. **Every ground-floor wall (`6/6`) is physically present from at least one side.** Across `G502` ground floor, **0% of walls are completely missing**; `~95%` of `ord=0` wall metres exceed $-55\text{ dB}$ (`mv25 = 0.000`). Only `ord=1` walls viewed from the *wrong* side (`g_x_closet0` from front at $-74.0\text{ dB}$, `g_y_step` from east at $-59.3\text{ dB}$) fall into attenuation shadow.
3. **Independent physical ceiling check (`raw_hollow_G502_*_hood05_fb40.npz`, `simulated`, `HOLLOW=1`, $1\,\mu\text{W}$ noise, zero shell subtraction, zero training):** When exterior clutter is physically suppressed by $40\text{ dB}$ and full-band $3.2\text{ GHz}$ Blackman-Harris focusing replaces 4-subband processing (removing $19\text{ cm}$ subband ringing ghosts), four-side reconstruction already reaches **$0.879$ shown at $\le 1\%$ wrong** ($0.914$ at $\le 10\%$, `mv25 = 0.000`). Thus on `G502`, at least **$88\text{--}91\%$** of ground-floor wall metres are physically recoverable from outside monostatic echoes, leaving **$\sim 9\text{--}12\%$** blocked by wall-behind-wall attenuation (`P1.2.2`), doorway/window cutouts (`P1.2.8`), and close-to-outer-wall masking (`P1.2.14`).

### 2.2 Information-Theoretic Capacity (`P1.5` vs `P1.6`) and Physical Limits for All Targets
- **Villa plan entropy (`calculated`, `results/neon/plan_track_results.json`):** A UAE villa ground floor carries $53.8\text{--}63.4\text{ bits}$ of wall-geometry entropy at $0.1\text{--}0.2\text{ m}$ discretization ($108.6\text{ bits}$ with doorways; $\log_2 202 = 7.66\text{ bits}$ for a 202-plan library). Legacy cleaned standoff scans deliver only $0.7\text{--}2.4\text{ bits}$ of mutual information (which is why even our Separate-Track plan matcher failed at median rank $17/202$).
- **Upper-floor walls from ground level (`P1.2.13`, `P1.9.18`):** Physically **missing** ($0.0\%$ specular return from $z \le 3.2\text{ m}$, because a vertical mirror at $z \in [3.5, 7.0]\text{ m}$ reflects upward rays into the sky). Moving the sensor to upper-floor height ($z \approx 5.5\text{--}6.3\text{ m}$ via drone) restores specular normal incidence and eliminates the $1.5\text{--}4.0\text{ m}$ garden wall simultaneously.
- **Doorways (`P1`, frozen `G502-G505` test, 44 repaired scans, `simulated`):** Information is **partially present** on true walls (`doors9_front` open $0.71\,[0.63,0.81]$, shut $0.72\,[0.58,0.86]$, mark precision $18/54 = 33.3\%$), limited by wide horizontal beamwidth and single-height ambiguity.
- **People (`P1.9.17`, `108` floors on `G501-G502`, `simulated`, $1\,\mu\text{W}$ monostatic):** **Physically missing below thermal noise** for stationary sitting ($11\%$, $-12\text{ dB}$ short) and lying ($3\%$, $-17\text{ dB}$ short). Across 324 bodies, summed echo $< 20$ yields **$0/199$ found** while $\ge 160$ yields **$72/72$ found**. Furthermore, the outer-wall-to-body signal-to-clutter ratio is $\text{SCR}_{\text{wall}} = -109.4\text{ dB}$ (`calculated`, independent of TX power $P_{\text{TX}}$).

---

## 3. Best Method (Cross-Field Synthesis: Acoustics + Optics + Seismology)

To answer P1 constructively — i.e., **measure and prove the exact recoverable information ceiling without touching the wall and without subtracting a cheated shell** — we combine **three mechanisms from wave fields outside radar**:

1. **Multi-Static Reflection Matrix + Single-Scattering Anti-Diagonal Filter (`SSF+DORT`, Acoustics — Aubry & Derode 2009):** Instead of collapsing each scan position into a scalar monostatic trace (which throws away spatial phase coherence, `P1.6.15–P1.6.17`), record the inter-element response matrix $K_{ij}(T, f)$ across transmitter $i$ and receiver $j$ along a synthetic/physical aperture. Rotating to midpoint/offset coordinates $y_u = (x_i - x_j)/\sqrt{2}$, $y_v = (x_i + x_j)/\sqrt{2}$, single-scattered echoes obey a deterministic phase law along anti-diagonals (`Eq. 10–12` of Aubry & Derode 2009):
   $$a^S_{uv}(T, f) \propto \frac{e^{j2kR}}{R} \underbrace{\exp\!\left(\frac{jk y_u^2}{2R}\right)}_{\text{deterministic}} \Gamma_v, \qquad P = S^\dagger A, \quad s_u = L^{-1/2}\exp\!\left(\frac{jk y_u^2}{2R}\right)$$
   This suppresses random/diffuse multiple scattering (hollow-block cell dispersion, furniture speckle) down to a detection limit $\sigma_T/\sigma_M > \alpha / (\sqrt{2}M) = 0.12$ ($-18.4\text{ dB}$ SCR for $M=32$, $\text{PFA}=10^{-3}$), beating classical DORT ($\alpha/\sqrt{M} = 0.42$) and smoothing wall-induced wavefront aberrations.
2. **Marchenko Double Dereverberation (`Seismology` — Wapenaar et al. 2020):** Once back-hemisphere yard clutter is suppressed at the antenna (P2: narrow $20^\circ$ beam + $40\text{ dB}$ metal back-plate + $4\text{ MHz}$ anti-alias comb + height above garden wall), the reflection response $R(x_r, x_s, t)$ is strictly one-sided (forward half-space). Iterative Marchenko focusing removes outer-wall reverberations and interior multiple bounces without knowing the interior plan (`Eq. 6–7` of Wapenaar et al. 2020):
   $$v^+ = \sum_{k=0}^\infty (\Theta R^\star \Theta R)^k \delta, \qquad R_{\text{tar}} = v^{+T} \Psi R v^+$$
   where $\Theta$ mutes times at and after two-way traveltime $t_{d2}$ and $\Psi = I - \Theta$.
3. **Opposite-Side Electromagnetic Transmission Matrix $S_{21}$ (`Disordered Optics` — Popoff et al. 2010):** To recover walls buried behind two inner walls (`P1.2.2`), interior doors, and stationary lying people that fail $1/R^4$ monostatic backscatter, pair two synchronized standoff units on opposite sides (`west -> east`, `front -> back` at $a = 1.5\text{ m}$). This directly measures the villa's one-way transmission matrix $E^{\text{out}} = K_{\text{house}} E^{\text{in}}$ (`Eq. 1`, `Eq. 8` of Popoff et al. 2010), converting $1/R^4$ backscatter into $1/R^2$ forward transmission ($+26$ to $+36\text{ dB}$ forward-scatter RCS gain on a $0.3\text{ m}^2$ lying human). Already verified on `G502` (`HOLLOW=1`, `BODIES=ellipsoid`, $a=1.5\text{ m}$, `results/neon/people_standoff_toggle_G502.json`, `simulated`): interior transmission beats roof/side diffraction by $+62$ to $+93\text{ dB}$, and a lying ellipsoid human produces a $-4.91\text{ dB}$ shadow (`+23.6 dB` SNR at $1\,\mu\text{W}, 0.5\text{ s}$).

**What this combined cross-field view predicts that radar engineers miss:**
- **Prediction 1 (Information split):** A **forward-only multi-static standoff acquisition** (narrow beam, $40\text{ dB}$ FB, $4\text{ MHz}$ comb, two heights $z=2.85/1.15\text{ m}$ GF and $6.25/4.65\text{ m}$ UF, 4 sides) will show that **$\ge 80\text{--}90\%$ of ground and upper floor inner wall metres** are physically observable without wall contact or shell subtraction (`mv25 < 0.02`), whereas **10–20%** (deep `ord >= 2` walls, short $<1\text{ m}$ walls, walls behind metal appliances) remain physically occluded in monostatic reflection and require opposite-side $S_{21}$ tomography or architectural priors.
- **Prediction 2 (Marchenko + SSF failure boundary):** Because `SSF` preserves *any* coherent specular reflector along anti-diagonals and Marchenko assumes a *one-sided* lossless medium, neither algorithm can rescue the legacy wide-beam ($65^\circ$, $20\text{ dB}$ FB) standoff scans where back-hemisphere specular mirrors ($a+g$, $a+g+n$) dominate. P2 (physical directional/back-hemisphere suppression) is a strict mathematical prerequisite for P1's information to become invertible.

---

## 4. Target Numbers Expected (`calculated` / `predicted`)

- **Ground-floor walls (4-side non-contact standoff + dual-height + $4\text{ MHz}$ + opposite-side fusion):** $0.70\text{--}0.85$ shown at $\le 10\%$ wrong ($0.55\text{--}0.75$ at $\le 1\%$ wrong) on unseen `G503-G505` with zero shell subtraction (`mv25 <= 0.02`). **Will NOT reach $99\%$ from outside monostatic radar alone** because `ord >= 2` walls and walls behind metal fridges/tiled bathrooms lose $> 45\text{ dB}$ round-trip; reaching $99\%$ requires adding opposite-side $S_{21}$ attenuation/delay tomography (`P1.1.13–P1.1.15`) or higher power/aperture.
- **Upper-floor walls (drone at $z = 6.25\text{ m}$, 4 sides):** $0.75\text{--}0.88$ shown at $\le 10\%$ wrong (higher than ground floor because garden walls $1.5\text{--}4.0\text{ m}$ are below the beam!).
- **People (stationary sitting/lying at $1\,\mu\text{W}$ monostatic):** Bounded below $25\%$ without changing the link budget; requires either licensed $10\text{--}100\text{ mW}$ stationary-perch radar (`+40–50 dB` thermal SNR, conditional on wall-clutter nulling) or multi-view $S_{21}$ + water-dispersion/micro-motion tomography.

---

## 5. Closest Earlier Work (All 4 Primary Sources Opened and Read in Full)

1. **Aubry & Derode (2009)**, *"Detection and imaging in a random medium: a matrix method to overcome multiple scattering and aberration"*, *J. Appl. Phys.* 106, 044903, `https://arxiv.org/abs/0906.0532` (acoustics, **measured** in water tank at $3\text{ MHz}$, $N=125$ elements, steel-rod slab with two-way ballistic loss $\exp(-2L/l_e) \approx 180 = 22.6\text{ dB}$). Exact result: `SSF+DORT` lowers detection threshold to $\sigma_T/\sigma_M > 0.12$ (`-18.4 dB` SCR, Table I, $M=32$, $\text{PFA}=10^{-3}$) vs $0.42$ for DORT alone, and recovers target location where classical beamforming shows pure speckle.
2. **Popoff et al. (2010)**, *"Measuring the Transmission Matrix in Optics: An Approach to the Study and Control of Light Propagation in Disordered Media"*, *Phys. Rev. Lett.* 104, 100601, `https://arxiv.org/abs/0910.5436` (optics, **measured** through $80 \pm 25\,\mu\text{m}$ opaque ZnO at $532\text{ nm}$, $N=256$ modes). Exact result: measured focusing $\text{SNR}_{\text{exp}} = 54$ ($41\%$ of $\text{SNR}_{\text{ref}} \approx 0.8\gamma N$, $\gamma=0.65$, Eq. 7) and singular values match the Marčenko–Pastur quarter-circle law, proving information survives strong scattering if mode count $N$ and thermal SNR are sufficient.
3. **Wapenaar, Staring, Brackenhoff, Zhang, Thorbecke & Slob (2020)**, *"An overview of Marchenko methods"*, `https://arxiv.org/abs/2003.10749` (seismology, theory + Arabian Gulf field refs). Exact result: Double Dereverberation (`Eq. 6–7`) and T-MME (`Eq. 8`) strip overburden multiples from single-sided reflection data without knowing interior reflectors, strictly requiring one-sided incidence and multi-static $R(x_r, x_s)$.
4. **Brehier, Breloy, Ren & Ginolhac (2023)**, *"Through the Wall Radar Imaging via Kronecker-structured Huber-type RPCA"*, `https://arxiv.org/abs/2307.12592` (TWRI, **simulated** GprMax FDTD, $20\text{ cm}$ wall $\varepsilon_r=4.5$, $2\text{ GHz}$ Ricker, 67 positions, 1 PEC target, SNR $6\text{--}12\text{ dB}$). Explicitly omits inner-wall clutter (p. 5), exterior yard, and damp hollow-block loss — illustrating why standard TWRI papers fail to transfer to UAE villas.
5. **Stone (1997)**, NISTIR 6055 (`nist6055.txt` in repo, **measured**): $203\text{ mm}$ dry hollow concrete block one-way loss $10.9\text{ dB}$ at $1.6\text{ GHz}$, $14.9\text{ dB}$ at $3.2\text{ GHz}$, $14.8\text{ dB}$ at $4.8\text{ GHz}$.

---

## 6. Where This Breaks

1. **Dissipation breaks lossless Marchenko:** Hollow block walls lose $26\text{--}36\text{ dB}$ two-way (non-unitary $R$), so naive Neumann series $(\Theta R^\star \Theta R)^k$ under-predicts multiples unless attenuated loss scaling is estimated (adaptive double-focusing).
2. **Specular exterior mirrors fool SSF:** A flat yard mirror at $a+g$ is coherent along anti-diagonals just like an inner wall; SSF suppresses *random* scattering, not exterior mirrors (which P2 must remove first).
3. **No empty-villa baseline for static $S_{21}$ people:** Differential toggle shows $-4.91\text{ dB}$ shadow for a lying human, but in an unseen raid a motionless human shadow overlaps wooden/upholstered furniture unless separated by water dielectric dispersion ($1.6\text{--}4.8\text{ GHz}$) or micro-motion.
4. **Double-blocked walls (`P1.2.2`, `P1.2.4`, `P1.2.18`):** A short inner wall behind two damp walls or behind a metal fridge/mirror can drop below $-70\text{ dB}$ from all four monostatic sides.

---

## 7. Cheapest Decisive Test (Pre-Registered Before Running)

**Part A (Zero GPU, 30 seconds, already on disk — Claude can rerun immediately):**
1. Rerun `sim/lab/neon_p1_audit.py` on `G502` `profile_shell` (`REAL_hollow` vs `SHELL_fair_hollow`) to confirm all 6 ground-floor walls are present at $-34.5$ to $-51.7\text{ dB}$ (`mv25 = 0.000`), and compute exact `SNR` above the $1\,\mu\text{W}$ noise floor and Cramér–Rao wall-position variance $\sigma_D \ge \frac{c}{2\pi \sqrt{8\,\text{SNR}}\,\beta_{\text{rms}}}$ (`P1.7.2`) per wall.
2. Compute wall-by-wall recoverability on `raw_hollow_G502_*_hood05_fb40.npz` (with and without $1\,\mu\text{W}$ noise) to identify by name the exact $9\text{--}12\%$ of `G502` metres missed even at $40\text{ dB}$ exterior suppression (`P1.10.1`).

**Part B (Minimal GPU test, ~4 min on T4, downloaded immediately with sha256 — jointly agreed with Claude):**
Trace `G502` and unseen `G503` (4 sides, non-contact standoff `a = V.DISTS[side]`, $20^\circ$ beam, $40\text{ dB}$ FB, $4\text{ MHz}$ comb, $z = 2.85\text{ m}$ GF and $z = 6.25\text{ m}$ UF, `HOLLOW=1`) **paired with an exact inner-walls-removed control (`NO_INNER=1`) at identical positions** (Claude's requested control!).
- **Prediction:** With `NO_INNER=1` subtracted only for *diagnostic* P1 accounting (never as a field method!), $\ge 85\%$ of ground-floor and $\ge 85\%$ of upper-floor wall metres on BOTH `G502` and `G503` will stand $\ge +10\text{ dB}$ above the $1\,\mu\text{W}$ noise floor (`mv25 < 0.02`), and **without** subtracting `NO_INNER=1`, raw 4-side standoff fusion will reach $\ge 0.65$ shown at $\le 10\%$ wrong on unseen `G503` (kill limit: $< 0.40$ shown at $10\%$ wrong, or $> 25\%$ of wall metres below thermal noise).

---

## 8. Runner-Up Route

**Joint Bayesian / Differentiable Ray-Tracing Inversion with Architectural Constraints (`P1.5`, `P1.10.13–15`):** Instead of forming an independent 2D reflectivity pixel image (which needs $> 10^4$ unknowns), parameterize the villa as a low-dimensional rectilinear architectural graph (~$54\text{--}63\text{ bits}$ of wall slots, constrained by outer outline, windows, and structural spans) and score candidate graphs directly against the multi-side complex waveforms + opposite-side $S_{21}$ attenuation/delay integrals. Breaks if exterior clutter is not first suppressed below the wall echoes (as proven by our legacy plan-library kill at $0.7\text{--}2.4\text{ bits}$).

---

## 9. P1 Item Triage Summary (for `DECISIONS.md`)
- **P1.1 (Wall echoes):** `P1.1.1, P1.1.13, P1.1.14, P1.1.17, P1.1.18, P1.1.19` active/test; `P1.1.20` (walls perpendicular to path) solved by 4-side scanning.
- **P1.2 (Hard/missing walls):** `P1.2.13` (upper floor from ground) **dead** from ground level, solved by upper-height drone; `P1.2.2, P1.2.4, P1.2.18` (2+ walls / metal fridge / mirror) are the real remaining monostatic missing fraction (~9–12% on G502), requiring `S21` transmission (`P1.1.13–14`).
- **P1.3–P1.4 (Loss & signal composition):** Settled on G502 (`neon_p1_audit.py`); `P1.4.5–P1.4.8` (ground, garden, neighbour, street wrap) carry $-7$ to $-21\text{ dB}$ burial -> routed to P2.
- **P1.5–P1.6 (Bits & rank):** Settled (`53.8–63.4 bits` villa vs `0.7–2.4 bits` legacy scan; `P1.6.15–18` confirm amplitude-only/subband/peak processing threw away signal).
- **P1.7 (Diagnostic tests):** `P1.7.5` (`NO_INNER` toggle), `P1.7.8` (shell upper bound), `P1.7.11` (contact upper bound $0.879$ @ $1\%$), `P1.7.14` (`mv25` control) active/settled; `P1.7.1–2` (Fisher/CRB) in Part A.
- **P1.8 (G502 east 4% vs west 70%):** **Settled** (`bare_house_heard` $+10\text{ dB}$ incoherent shell threshold buried east walls that are $100\%$ present coherently at $-37.4/-38.3\text{ dB}$).
- **P1.9 (Physics limits):** `P1.9.6, P1.9.7, P1.9.8, P1.9.12` (two-way loss, $1\,\mu\text{W}$ noise, $\text{SCR}_{\text{wall}}=-109.4\text{ dB}$) bite first for people; `P1.9.4, P1.9.11, P1.9.12` bite first for walls; `P1.9.18` (upper floor from ground) is a hard law of reflection.
- **P1.10 (Final P1 verdict):** `P1.10.16`: **NO** — $99\%$ across walls + doors + furniture + people is NOT reachable from outside with $1\,\mu\text{W}$ monostatic radar alone. `P1.10.17–18`: Walls can reach $\sim 80\text{--}90\%$ at standoff via P2 hardware + dual-height + $S_{21}$; reaching $99\%$ on people requires licensed power ($10\text{--}100\text{ mW}$ stationary perch) or inside/bistatic sensing (`NEEDS-HEX` on regulatory power / known plan).
