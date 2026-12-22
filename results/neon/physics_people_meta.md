# Cross-Field Physics, People & Literature Meta-Analysis (`neon`)

Date: 2026-12-22. Scope: zero-GPU, single-core (`OMP_NUM_THREADS=1 taskset -c 2 nice -n 19`), G401–G440 untouched, `.tgz` archives read strictly in memory (`tarfile` + `io.BytesIO`, 1.7 GB disk free). Scripts: [`neon_router_exact.py`](file:///home/hex/Clew/sim/lab/neon_router_exact.py), [`neon_router_corrected.py`](file:///home/hex/Clew/sim/lab/neon_router_corrected.py), [`neon_mechanisms.py`](file:///home/hex/Clew/sim/lab/neon_mechanisms.py), [`neon_physics_modalities.py`](file:///home/hex/Clew/sim/lab/neon_physics_modalities.py). Data outputs: [`router_corrected.json`](file:///home/hex/Clew/results/neon/router_corrected.json), [`physics_modalities.json`](file:///home/hex/Clew/results/neon/physics_modalities.json), [`oneway_G501_0.npz`](file:///home/hex/Clew/results/neon/oneway_G501_0.npz)–[`oneway_G502_1.npz`](file:///home/hex/Clew/results/neon/oneway_G502_1.npz).

---

## Executive Verdict

1. **Passive indoor Wi-Fi router (Task 1 — exact `p4s3.tgz` one-way paths):**
   - **Critical audit catch in the unchecked draft [`people_v4_router.py`](file:///home/hex/Clew/sim/lab/people_v4_router.py):** Its `np.median((own / (g0^2 * A0))[g0 > q60])` collapses to **exact `0.0`** on **91%** of lying bodies, **65%** of sitting bodies, and **60%** of cats because `people_v4_run.py` saves `round(own, 1)`, truncating stops with `own < 0.05` to `0.0`. Replacing `median` with the unbiased ratio-of-sums `m = sum(own) / sum(g0^2 * A0)` recovers the actual 108-floor radar detection rates to within 0.03 (`PF(own)`: standing **0.699** vs **0.670**, sitting **0.080** vs **0.112**, lying **0.031** vs **0.028**).
   - **The sole binding physics parameter is irreducible direct-signal cancellation (`CANCEL`), NOT packet rate, bandwidth, or CSI error (`EPS`).** Direct-link per-subcarrier SNR at 5.2 GHz (0.2 W, 100 µs, 52 SC, NF 6 dB, 0 dBi RX) is **+45.4 dB median `[+28.4, +60.6]` dB**, and 2.86 million packet-subcarrier-antenna averages crush even `-20 dB` CSI error down to **`-84.6 dB`**.
   - At 5.2 GHz, 8 dB/inner wall, 32 stops × 2 min:
     - `CANCEL = -50 dB` (uncalibrated): standing **0.558**, sitting **0.026**, lying **0.010** (**−3.8 to −4.9 dB worse** than 1 µW monostatic radar).
     - `CANCEL = -60 dB` (typical practical DSI suppression): standing **0.905**, sitting **0.225**, lying **0.104** (**+5.1 to +6.2 dB**).
     - `CANCEL = -70 dB` (high-end ECA/NLMS cancellation): standing **0.987**, sitting **0.671**, lying **0.474** (**+15.0 to +16.1 dB** — **bridges the +12 dB sitting gap and nearly bridges the +17 dB lying gap!**).
     - `CANCEL = -80 dB` (lab-grade cancellation): standing **1.000**, sitting **0.898**, lying **0.830** (**+24.4 to +25.5 dB**).
     - **Thermal-noise ceiling (`CANCEL → −∞`):** **+51.1 to +52.6 dB** over 1 µW radar (standing **1.000**, sitting **0.988**, lying **0.946**). Note: cat detection also jumps to **0.601** at `-70 dB` and **0.856** at `-80 dB`, so height discrimination remains mandatory.
2. **Pair-test check (`people_v4_echoscore.py`):**
   - **G502 holdout kept sealed** (NOT opened with `show` or `count`): `G501 same` has **0 scored floors** (only 7/12 unfinished draws in `part_line_unfinished.jsonl`), and `people.md §3.16` requires setting the threshold from both `own` and `same` on G501 before opening G502 once.
   - `G501 own` (48 floors, 144 people, 30 found, 11 false, 1 cat): limits `0.6–0.8` cut false marks **11 → 5** (**0.46 → 0.21** per 2-floor house) with **0 lost people** (30 → 30); limit `0.5` cuts **11 → 4** (**0.17/house**), still far from 0.01/house.
3. **Thermal-fin facade tomography (Task 2A — 2D transient Crank-Nicolson PDE, grid-converged to `0.0004 K`):**
   - **Bare 20 cm hollow concrete + 20 cm interior wall (28–46 °C summer + 600 W/m² east sun vs 22 °C AC):** peak **`+0.093 K` @ 07:18** (1.9× `0.05 K` NETD; FWHM **33 cm**). Shaded north: **`+0.074 K`**; west sun: **`+0.104 K`**; dry block (`k=0.5`): **`+0.116 K`**; solid concrete (`k=1.4`): **`−0.152 K` @ 20:42**.
   - **KILLED** on: 10 cm interior partition (**`−0.048 K`**, `< 0.05 K`), AC OFF (`T_in=35 °C`: **`+0.050 K`**), winter night (**`−0.020 K`**), and **ANY 5 cm EIFS foam facade (`+0.002 to +0.008 K`, 6×–25× below NETD)**. Even on bare 20 cm walls, a `Δε = 0.02` stucco emissivity patch (`T_wall=40 °C, T_bg=28 °C`) creates **`0.25 K`** apparent clutter (**2.7×** larger than the signal) unless differential night-vs-morning subtraction cancels static emissivity.
4. **Coupled-cavity acoustic eigenmodes + double-glazed windowpane LDV (Task 2B):**
   - **PASSES `Δf ≥ 2 Hz` shift criterion:** For two 4×4×3 m concrete rooms joined by a 0.9×2.1 m doorway in a 0.20 m wall, the **3D Galerkin coupled-cavity solver** gives:
     - Mode 1 (Helmholtz sloshing): **`9.93 Hz`** (open) vs **`4.68 Hz`** (hollow-core wood door, 10 kg/m²) vs **`3.18 Hz`** (solid wood, 25 kg/m²) vs **`0.00 Hz`** (rigid). *(Exact 2D FD Helmholtz: `14.60 Hz` vs `0.00 Hz`.)*
     - Mode 5 (`(1,0,0)` axial split): **`45.78 Hz`** (open) vs **`43.49 Hz`** (hollow wood, **`+2.29 Hz`**) vs **`43.15 Hz`** (solid wood, **`+2.63 Hz`**) vs **`42.88 Hz`** (rigid, **`+2.91 Hz`**). *(Exact 2D FD: `49.86` vs `42.87 Hz`, **`+6.99 Hz`**.)*
     - **Linewidth constraint:** Furnished room (`RT60=0.6 s`) has `Δf_3dB = 3.67 Hz` (blurs Mode 5); sparse (`1.2 s` → `1.83 Hz`) or bare concrete (`2.0 s` → `1.10 Hz`) resolves it.
   - **6–12–6 mm UAE double-glazed windowpane (exact 2-pane TMM):** mass-air-mass resonance at **`199.3 Hz` (air) / `218.0 Hz` (argon)** creates an acoustic peephole where normal-incidence `TL_igu` collapses to **`0.5 dB`** (field-incidence `13.4 dB`). Indoor `60 dB SPL` moves the outer pane **`3.56–54.1 nm`** (25–200 Hz; **`36.7 nm` @ 200 Hz**), beating both a tactical 15–30 m LDV floor (**`0.16–0.64 nm`**, 1 Hz bin) and `40 dB` outdoor ambient (**`0.08–5.24 nm`**, `SNR(in60/out40) = +19.9 to +33.4 dB`!). **However, `60 dB` street traffic (`0.8–52 nm`) matches or swamps `60 dB` indoor speech**, and low-E specular coatings hurt off-axis 1550 nm LDV return.

---

## Task 1: Exact Inside-Out Passive Wi-Fi Router & Multi-Modal People Physics

### 1.1 Exact One-Way Channel Gains from `p4s3.tgz` (in memory, 11.3 s)

Exact NumPy replica of [`people_v4_oneway.py`](file:///home/hex/Clew/sim/lab/people_v4_oneway.py) + [`people_v4.py`](file:///home/hex/Clew/sim/lab/people_v4.py) (`Field.fill` mirror-point antenna interpolation + `Field.g` with 17-tone edge factor `fac`). All four path files verified (`P=8` spots each, 32 exterior stops, 16 antennas in 2 rows, heights 1.2 m & 0.2 m, all five edge repairs present; corners of edges missing, free wood edges unfixed).

| Villa / Floor | Best-stop `G_all` 1.2 m (dB, 10/50/90%) | Best-stop `G_all` 0.2 m (dB, 10/50/90%) | Best-stop `G_hi` 1.2 m (dB, 10/50/90%) | All-stop med 1.2 / 0.2 m (dB) | Excess loss vs FSPL (3.2 / 4.6 GHz med) | Inner walls between spots (med / max) |
|---|---|---|---|---|---|---|
| G501 floor 0 | −72.0 / −68.8 / −62.6 | −72.9 / −69.2 / −63.8 | −72.9 / −69.6 / −60.9 | −88.7 / −90.0 | 24.9 / 23.7 dB | 1.0 / 5 |
| G501 floor 1 | −72.2 / −68.1 / −65.5 | −73.2 / −68.2 / −66.6 | −75.0 / −69.9 / −66.6 | −90.3 / −91.3 | 28.0 / 27.0 dB | 2.0 / 5 |
| G502 floor 0 | −68.8 / −64.0 / −60.4 | −69.4 / −66.1 / −60.2 | −71.2 / −66.3 / −60.7 | −82.0 / −83.1 | 19.5 / 17.9 dB | 1.0 / 3 |
| G502 floor 1 | −68.1 / −66.2 / −65.2 | −69.3 / −66.1 / −65.3 | −70.2 / −67.8 / −66.3 | −86.4 / −87.1 | 24.9 / 23.2 dB | 2.0 / 4 |

### 1.2 Audit & Unbiased Estimator Check (Why `people_v4_router.py` Draft Breaks)

`own_{v}_{fl}.jsonl` stores 108 floors (324 people: 109 standing, 107 sitting, 108 lying; 108 cats). Because `people_v4_run.py:108` writes `round(own, 1)`:
- Fraction of stops equal to exact `0.0`: standing **64%**, sitting **82%**, lying **88%**.
- Draft `median((own / (g0^2 * A0))[g0 > q60])`: exact `0.0` for **15%** standing, **65%** sitting, **91%** lying, **60%** cat.
- Unbiased `sum(own) / sum(g0^2 * A0)`: exact `0.0` for **0%** standing, **1%** sitting, **5%** lying, **2%** cat. *(Remaining 5% zeroed lying bodies slightly cap the `-100/-110 dB` asymptote at 0.92 instead of ~0.97.)*
- **Empirical `m` (10/50/90% dB, `sum/sum`)** and **self-consistency check**:
  - Standing: **`[-0.2, +7.5, +15.1] dB`** (implied 1-axis LOS `δr_rms = 1.65 mm` @ −11 dBsm) | `PF(own) = 0.699` vs actual **0.670**.
  - Sitting: **`[-16.9, -9.9, -4.3] dB`** (`−17.4 dB` vs standing; `0.22 mm`) | `PF(own) = 0.080` vs actual **0.112**.
  - Lying: **`[-21.9, -14.2, -7.9] dB`** (`−21.6 dB` vs standing; `0.14 mm`) | `PF(own) = 0.031` vs actual **0.028**.
  - Cat: **`[-21.3, -10.6, +0.4] dB`** (`0.33 mm` @ −15 dBsm) | `PF(own) = 0.081` vs actual **0.000** (suppressed by height rule).
- Empirical `P(found | summed echo)` bins `[0,10,20,40,80,160,∞]`: `[0.000, 0.000, 0.059, 0.304, 0.615, 1.000]`.
- Side-by-side bug impact (5.2 GHz idle 28.6 pps, 20 MHz, 32p × 2 min, `WALL = 8 dB`):
  - `(-25, -60)`: draft median `S=0.739, Si=0.073, L=0.014, C=0.153` → unbiased `S=0.905, Si=0.225, L=0.104, C=0.253`.
  - `(-30, -80)`: draft median `S=0.852, Si=0.328, L=0.081, C=0.375` → unbiased `S=1.000, Si=0.898, L=0.830, C=0.856`.
  - Thermal limit: draft median `S=0.853, Si=0.346, L=0.093, C=0.398` → unbiased `S=1.000, Si=0.988, L=0.946, C=0.971`.

### 1.3 Complete Unbiased Passive Wi-Fi Router Results (G501 & G502, both floors, `WALL = 8 dB`)

Pre-stated predictions (from `people.md §3.20`): Lead predicted sitting **0.45**, lying **0.25**; P24 predicted standing **0.85**, sitting **0.40**, lying **0.25** (100 pps), sitting **0.20** (beacons). **Result:** packet rate (9.8 vs 28.6 vs 257 pps) changes rates by **≤ 0.003**! Both predictions match **`CANCEL ≈ −65 dB`** (standing `0.963`, sitting `0.457`, lying `0.250`).

| Profile | `(EPS, CANCEL)` dB | 32p × 2m: S / Si / L / C | Still (−6 dB): S / Si / L | 8u × 4ant × 60m: S / Si / L | Top-3 `mo/di` med (dB): S / Si / L |
|---|---|---|---|---|---|
| **5.2 GHz, idle 28.6 pps, 20 MHz, 0.2 W** | (−20, −50) | 0.558 / 0.026 / 0.010 / 0.062 | 0.295 / 0.005 / 0.002 | 0.285 / 0.006 / 0.002 | −37.0 / −53.9 / −58.7 |
| | (−25, −60) | 0.905 / 0.225 / 0.104 / 0.253 | 0.731 / 0.066 / 0.030 | 0.665 / 0.056 / 0.026 | |
| | (−30, −70) | 0.987 / 0.671 / 0.474 / 0.601 | 0.953 / 0.406 / 0.215 | 0.923 / 0.371 / 0.203 | |
| | (−30, −80) | 1.000 / 0.898 / 0.830 / 0.856 | 0.997 / 0.782 / 0.635 | 0.989 / 0.737 / 0.605 | |
| **5.2 GHz, beacons 9.8 pps, 20 MHz, 0.2 W** | (−20, −50) | 0.558 / 0.026 / 0.010 / 0.062 | 0.295 / 0.005 / 0.002 | 0.285 / 0.006 / 0.002 | −37.0 / −53.9 / −58.7 |
| | (−25, −60) | 0.904 / 0.225 / 0.104 / 0.253 | 0.731 / 0.066 / 0.030 | 0.665 / 0.056 / 0.026 | |
| | (−30, −70) | 0.987 / 0.670 / 0.472 / 0.600 | 0.953 / 0.404 / 0.214 | 0.923 / 0.371 / 0.203 | |
| | (−30, −80) | 1.000 / 0.895 / 0.827 / 0.852 | 0.997 / 0.777 / 0.624 | 0.989 / 0.737 / 0.603 | |
| **5.2 GHz, steady 257 pps, 80 MHz, 0.2 W** | (−20, −50) | 0.558 / 0.026 / 0.010 / 0.062 | 0.295 / 0.005 / 0.002 | 0.285 / 0.006 / 0.002 | −37.0 / −53.9 / −58.7 |
| | (−25, −60) | 0.906 / 0.226 / 0.105 / 0.253 | 0.731 / 0.066 / 0.030 | 0.665 / 0.056 / 0.026 | |
| | (−30, −70) | 0.987 / 0.673 / 0.475 / 0.602 | 0.954 / 0.409 / 0.218 | 0.924 / 0.371 / 0.203 | |
| | (−30, −80) | 1.000 / 0.906 / 0.837 / 0.869 | 0.997 / 0.796 / 0.652 | 0.990 / 0.741 / 0.607 | |
| **2.44 GHz, idle 28.6 pps, 20 MHz, 0.1 W** | (−20, −50) | 0.258 / 0.002 / 0.002 / 0.012 | 0.105 / 0.000 / 0.000 | 0.110 / 0.000 / 0.001 | −44.2 / −61.2 / −66.1 |
| | (−25, −60) | 0.677 / 0.047 / 0.023 / 0.098 | 0.420 / 0.010 / 0.004 | 0.387 / 0.011 / 0.005 | |
| | (−30, −70) | 0.942 / 0.349 / 0.167 / 0.334 | 0.823 / 0.121 / 0.054 | 0.759 / 0.110 / 0.053 | |
| | (−30, −80) | 0.994 / 0.746 / 0.572 / 0.678 | 0.969 / 0.525 / 0.299 | 0.949 / 0.492 / 0.303 | |

*2.44 GHz is **~7 dB worse** than 5.2 GHz because `(λ₀/λ)⁴` phase-modulation + RCS scaling favors 5.2 GHz (note: `people_v4_router.py` uses `G_all` at 3.2 GHz as proxy for 2.44 GHz, matching our run).*

**Sensitivity checks (5.2 GHz idle, 32p × 2 min):**
- **Floor 0 vs Floor 1:** nearly identical (`−25/−60`: fl0 `0.893/0.211/0.098`, fl1 `0.920/0.245/0.111`).
- **Inner-wall loss (`WALL` dB, at `−25/−60`):** `0 dB` → `0.998/0.706/0.527` | `4 dB` → `0.987/0.481/0.280` | `8 dB` → `0.905/0.225/0.104` | `12 dB` → `0.698/0.124/0.063`.
- **Realistic −3 dB bistatic `cos²(β/2)` factor:** `−25/−60` drops to `0.833/0.126/0.058`; `−30/−80` drops to `0.999/0.844/0.752`.
- **Exact ΔS vs 1 µW monostatic radar (5.2 GHz idle, dB med `[10%, 90%]`):**
  - `(-20,-50)`: standing **−3.8**, sitting **−4.9**, lying **−3.9 dB**.
  - `(-25,-60)`: standing **+6.2**, sitting **+5.1**, lying **+6.1 dB**.
  - `(-30,-70)`: standing **+16.1**, sitting **+15.0**, lying **+16.1 dB**.
  - `(-30,-80)`: standing **+25.5**, sitting **+24.4**, lying **+25.5 dB**.
  - Thermal limit: standing **+52.6**, sitting **+51.1**, lying **+52.1 dB**.
- **Required cancellation floor sweep (`EPS = −25 dB`, 5.2 GHz idle, 32p × 2 min):**
  `-65 dB`: S `0.963`, Si `0.457`, L `0.250` | `-70 dB`: S `0.987`, Si `0.670`, L `0.472` | `-75 dB`: S `0.998`, Si `0.811`, L `0.682` | `-80 dB`: S `1.000`, Si `0.895`, L `0.827` | `-90 dB`: S `1.000`, Si `0.959`, L `0.904`.
- **Key caveat / kill criterion for passive Wi-Fi:** Requires `CANCEL ≤ −70 dB` across **both** direct path and static multipath (and router powered on, same floor, clock/CFO coherence). With 20 MHz bandwidth, range resolution is `c/B = 15 m` (no wall-clutter separation by range!).

### 1.4 Pair-Test Check (`people_v4_echoscore.py`)

- `G501 own`: 48 floors, 144 people, **30 found**, **11 false** (`0.46/house`), **1 cat**.
  - `false` match distribution (10/50/90%): **`[0.14, 0.53, 0.88]`** (5 of 11 are the ghost at `(12.8, 8.6)` matching the standing person at `(12.94, 2.7)` with `0.809–0.897`).
  - `person` match distribution (10/50/90%): **`[0.00, 0.00, 0.00]`**.
  - Limits `0.6 / 0.7 / 0.8`: false **11 → 5** (**0.46 → 0.21/house**), people **30 → 30** (0 lost). Limit `0.5`: false **11 → 4** (**0.17/house**), 0 lost.
- `G501 same`: **0 scored floors** (only 7/12 unfinished draws in `colab_copy/partial/part_line_unfinished.jsonl`).
- `G502 own`: 60 floors, 180 people, 58 found, 10 false, 0 cat (`n` only). **MATCH NOT INSPECTED** (holdout preserved until `G501 same` completes).

### 1.5 Comparison of All 7 Physical Mechanisms to Bridge +12 dB (Sit) / +17 dB (Lie) / +30 dB (99%)

Baseline: 1 µW monostatic UWB (1.6–4.8 GHz, 32 stops × 120 s, measured motion, −11 dBsm). Sitting `0.11`, lying `0.03`, standing `0.67` (overall `0.27`). Thermal floor @ 60 s coherent dwell (NF=6 dB): **`−185.8 dBm`**. Best-stop 1-way gain `G ≈ −68 dB`, giving static echo `−115.4 dB` and lying moving echo `−129.4 dB` below `P_TX`, vs exterior-wall reflection `−20 dB` below `P_TX` → **`SCR_wall = −109.4 dB`**.

| Mechanism | Link Gain vs 1 µW Baseline | Bridges +12 Sit / +17 Lie / +30 (99%)? | Exact Physical Limit / Kill Criterion |
|---|---|---|---|
| **1. 1 µW monostatic (current)** | `0 dB` | No / No / No (`0.67/0.11/0.03`) | Legal TDRA UWB EIRP cap (`−30 dBm`/tone). |
| **2. Flush-wall contact + 2×2 RX panel** | **`+5.7 dB`** (2×2 RX panel @ 3.2 GHz; `+2.1–6.1 dB` band) + **`+9.7 dB`** standoff `(7/4)⁴` (if garden wall bypassed: **`+20–24 dB`** more!) = **`+15 to +39 dB`** *(modeled)* | **Yes / Marginal–Yes / Only if garden wall bypassed** | Needs physical access onto exterior facade (loses covert standoff); contact gel cuts Fresnel loss by `+2–4 dB`; 2×2 panel tested only at coverage level (`0.84→0.94` sum). |
| **3. Licensed tactical power (10 / 100 mW)** | **`+40 dB`** (10 mW) / **`+50 dB`** (100 mW) *(thermal SNR)* | **Yes on thermal SNR**, **NO if phase-noise/DR-limited** | **`SCR_wall` stays fixed at `−109.4 dB`** at ALL powers (`P_wall = −10 / 0 dBm`, `P_mov = −119.4 / −109.4 dBm`)! Requires **109 dB** instantaneous DR + LO phase-noise suppression at 0.25 Hz offset (or hardware RF wall-nulling) + regulatory permit. |
| **4. Passive indoor Wi-Fi router (5.2 GHz, 0.2 W)** | **`−4 dB`** (`−50 dB` can) / **`+6 dB`** (`−60`) / **`+16 dB`** (`−70`) / **`+25 dB`** (`−80`) / **`+52 dB`** (thermal) | **At `−70 dB` can: Yes (0.67) / Almost (0.47) / No (at `−90 dB`: 0.90 lie)** | Bound by irreducible **DSI/multipath cancellation** (`≤ −70 dB`), NOT CSI error or packet rate. Fails on power cut/router off; 20 MHz gives 15 m range cell (no spatial resolution). |
| **5. Opposite-side forward-scatter shadow (10–15 m span)** | Lying `0.3 m²` silhouette vs `−11 dBsm` mono: **`+26.1 to +35.6 dB`** RCS gain (`σ_fwd = 4πA²/λ²`). Fresnel `r_F1 = 0.40–0.84 m` (`πr_F1² = 0.49–2.21 m²`). `\|ΔE/E₀\| = 0.43–1.92` (`−7.4 to +5.7 dB` shadow) | **Gross presence/walking: YES**. **Still breathing: NO** (`ΔA_br = 0.01 m²` → **`−23.9 to −36.9 dB`** below direct wave!) | Same 2 outer-wall crossings as monostatic 1-wall round trip! Orthogonal breathing moves parallel to wall → 2nd-order path shift only; needs two-sided access & coherent direct-wave nulling. |
| **6. Overhead roof-down nadir aperture** | Range `(10/3)⁴ = +20.9 dB` + lying RCS **`+8–10 dB`** + breathing LOS projection **`+4 dB`** + rebar (s=15–20 cm, `λ_c=4 cm @ 3.2 GHz` in concrete → **0.5–1.5 dB** 1-way; 1.6 GHz single/double mat → **5–10 dB**). **Upper floor:** **`+20.9 to +49.9 dB`** (12–20 dB slab 1-way). **Ground floor:** **`−31.1 to +24.9 dB`** | **Upper floor: YES / YES / YES (dry slab)**. **Ground floor: Marginal (dry) / NO (damp or double rebar)** | Requires flying/placing sensor directly over roof; fails on ground floor through 2 reinforced concrete slabs (`40–52 dB` 2-way). Note: NIST IR 6055 tested 1%/2% rebar at 140/70 mm spacing (`RC881/RC882`), confirming steel spacing controls transmission. |
| **7. Passive 1.6 GHz Dicke microwave radiometry** | One-way wall loss only (`τ = 10^(−L/10)`). 0.5 m dish (`HPBW=25.8°`, footprint `4.1 m² @ 5 m`, lying fill **`0.122`**). `ΔT_int = 10 K`. `NETD(10 s, 27 MHz) = 42.6 mK`. Signal: **`122 mK`** (1 dry wall, SNR 2.9), **`19 mK`** (+1 inner, SNR 0.45), **`12 mK`** (damp 20 dB, SNR 0.29), **`3.1 mK`** (2 inner, SNR 0.07) | **NO / NO / NO** (passes only through clear uncoated glass: `768 mK`, SNR 18) | **HARD KILL by thermal/reflection clutter:** 1 K wall temperature variation = **`900–997 mK`** clutter (`7–320×` signal); 1% exterior reflectivity variation (`R=0.25`) reflecting 330 K UAE asphalt = **`3,300 mK`** (sky 6 K = `60 mK`). |

---

## Task 2: Cross-Field Non-Radar Modalities (Doors & Hidden Walls)

### 2A. 2D Transient Heat-Transfer PDE (Thermal-Fin Facade Tomography)

Exact 2D finite-volume Crank-Nicolson solver (`dx=dy=10 mm`, `dt=10 min`, 5 diurnal cycles to periodic steady state `drift ≤ 4×10⁻⁴ K`; **grid-convergence check at `dx=5 mm, dt=5 min`:** bare `+0.0928 → +0.0924 K` [`Δ = 0.0004 K`], EIFS `+0.0038 → +0.0038 K`). UAE summer diurnal cycle: `T_amb = 28–46 °C` (peak 15:00), `T_in = 22 °C` AC, `h_ext = 15 W/m²K`, `h_int = 8 W/m²K`, stucco `2 cm` (`α_s = 0.45`). **Kill criterion: `|ΔT_peak| < 0.05 K`** ($250 LWIR camera NETD).

| Case | Peak `ΔT` (K) | Peak Hour | 24 h Range (K) | FWHM (cm) | Verdict vs 0.05 K NETD |
|---|---|---|---|---|---|
| Bare 20 cm hollow (`k=0.72`) + **20 cm int**, east sun 600 W/m² | **+0.093** | 07:18 | `[+0.026, +0.093]` | 33 | PASS (1.9×) |
| Bare 20 cm hollow + **10 cm int**, east sun | **−0.048** | 18:48 | `[−0.048, −0.017]` | 33 | **KILL** |
| Bare 20 cm hollow + 20 cm int, **shaded north** (0 solar) | **+0.074** | 08:30 | `[+0.026, +0.074]` | 33 | PASS (1.5×) |
| Bare 20 cm hollow + 20 cm **dense solid int** (`k=1.4`), east sun | **−0.109** | 19:18 | `[−0.109, +0.007]` | 37 | PASS (2.2×) |
| Bare 20 cm hollow + 20 cm int, **west sun** 650 W/m² @ 16:00 | **+0.104** | 08:12 | `[+0.014, +0.104]` | 33 | PASS (2.1×) |
| Bare 20 cm hollow + 20 cm int, calm night (`h_ext=8`), shaded | **+0.097** | 09:18 | `[+0.044, +0.097]` | 35 | PASS (1.9×) |
| Bare 20 cm hollow + 20 cm int, **AC OFF** (`T_in=35 °C`) | **+0.050** | 07:18 | `[−0.017, +0.050]` | 33 | **KILL** |
| **5 cm EIFS EPS foam** (`k=0.036`) + 20 cm int, east sun | **+0.004** | 10:42 | `[+0.003, +0.004]` | 43 | **HARD KILL** (12.5× below) |
| **5 cm EIFS EPS foam** + 10 cm int, east sun | **−0.002** | 00:12 | `[−0.002, −0.001]` | 43 | **HARD KILL** (25× below) |
| **5 cm EIFS EPS foam** + 20 cm int, shaded / calm (`h=8`) | **+0.003 / +0.008** | 12:00 / 10:48 | `[+0.002, +0.008]` | 43 | **HARD KILL** (6–17× below) |
| Bare dry block (`k=0.50`) + 20 cm int, east sun | **+0.116** | 04:30 | `[+0.065, +0.116]` | 33 | PASS (2.3×) |
| Bare solid concrete (`k=1.40`) + 20 cm int, east sun | **−0.152** | 20:42 | `[−0.152, −0.025]` | 41 | PASS (3.0×) |
| Bare winter night (14–24 °C, 0 solar, `T_in=21 °C`) | **−0.020** | 20:30 | `[−0.020, +0.007]` | 33 | **KILL** |

**Field-clutter check:** A `Δε = 0.02` stucco emissivity variation at `T_wall = 40 °C, T_bg = 28 °C` yields **`0.25 K`** apparent temperature error (**2.7×** larger than the `+0.093 K` bare signal!). So single-shot LWIR fails even on bare walls; only **multi-hour diurnal-differential LWIR** (morning minus evening, removing static `Δε`) on **uninsulated 20 cm masonry walls with AC ON** can detect the 33 cm-wide hidden-wall stripe. Modern UAE Estidama/Al-Safat villas with 5 cm EIFS are **completely invisible (`0.004 K`)**.

### 2B. Coupled-Cavity Acoustic Eigenmodes & Double-Glazed Windowpane LDV

Two `4.0 × 4.0 × 3.0 m` concrete rooms (`V = 48 m³` each) connected by a `0.9 × 2.1 m` doorway (`S_d = 1.89 m²`, `r_eq = 0.78 m`, `L_eff = 0.20 + 1.7·r_eq = 1.52 m`) in a `0.20 m` concrete wall (`c = 343 m/s`, `ρ = 1.20 kg/m³`). **Kill criteria: `Δf < 2 Hz` OR glass displacement `< LDV noise floor` under 40 dB outdoor ambient.**

**Eigenfrequencies (Hz) — Open vs Shut Door:**
- *Lumped Helmholtz mode:* `f_H = 12.43 Hz`.
- *Exact 2D FD Helmholtz (`dx = 5 cm`, `N = 12,872` open / `12,800` shut):* Mode 1 **`14.60` vs `0.00 Hz` (`+14.60 Hz`)**; Mode 5 `(1,0)` **`49.86` vs `42.87 Hz` (`+6.99 Hz`)**; Mode 7 **`63.54` vs `60.63 Hz` (`+2.91 Hz`)**; Mode 11 **`89.43` vs `85.73 Hz` (`+3.70 Hz`)**; Mode 15 **`101.13` vs `95.85 Hz` (`+5.28 Hz`)**.
- *3D Coupled Galerkin (`0.9 × 2.1 m` aperture, door mass-law impedance `L_eff = L_eff_open + m_s/ρ`):*

| Mode | Open Door | Shut Hollow Wood (10 kg/m²) | Shut Solid Wood (25 kg/m²) | Rigid Wall (∞) | Open − Shut (Rigid / Hollow) |
|---|---|---|---|---|---|
| 1 (Helmholtz) | **9.93 Hz** | 4.68 Hz | 3.18 Hz | 0.00 Hz | **+9.93 / +5.25 Hz** |
| 5 (`(1,0,0)` split) | **45.78 Hz** | 43.49 Hz | 43.15 Hz | 42.88 Hz | **+2.91 / +2.29 Hz** |
| 7 (`(0,0,1)` split) | 57.86 Hz | 57.32 Hz | 57.24 Hz | 57.17 Hz | +0.69 / +0.54 Hz |
| 13 (`(1,1,0)` split) | 72.92 Hz | 71.75 Hz | 71.59 Hz | 71.46 Hz | +1.46 / +1.17 Hz |
| 19 (`(2,0,0)` split) | 87.53 Hz | 86.11 Hz | 85.92 Hz | 85.75 Hz | +1.78 / +1.42 Hz |

*Modal 3-dB linewidth (`Δf_3dB = 2.2 / RT60`):* furnished (`0.6 s`) **`3.67 Hz`** | sparse (`1.2 s`) **`1.83 Hz`** | bare concrete (`2.0 s`) **`1.10 Hz`**. **Verdict:** **PASSES `Δf ≥ 2 Hz`** on Mode 1 (`+5.25 to +9.93 Hz`) and Mode 5 (`+2.29 to +2.91 Hz`), resolvable in sparse/bare concrete rooms (`RT60 ≥ 1.2 s`) or with a low-frequency impulse/sweep fit.

**Double-Glazed UAE Windowpane (6–12–6 mm IGU, exact 2-pane Transfer Matrix Method):** `m₁ = m₂ = 15.0 kg/m²`, `f_mam = 199.3 Hz` (air) / `218.0 Hz` (argon), coincidence `f_c = 1993 Hz`. Outer-glass normal displacement (`nm`):

| `f` (Hz) | `TL_igu` (0°, dB) | `u_in` 40 dB (nm) | `u_in` 60 dB (nm) | `u_in` 75 dB (nm) | `u_out` 40 dB (nm) | `u_out` 60 dB (nm) | `SNR(in60/out40)` |
|---|---|---|---|---|---|---|---|
| 25.0 | 15.2 | 5.41 | 54.06 | 304.0 | 5.24 | 52.36 | +20.3 dB |
| 42.9 | 19.5 | 1.91 | 19.13 | 107.6 | 1.74 | 17.36 | +20.8 dB |
| 50.0 | 20.6 | 1.44 | 14.36 | 80.7 | 1.26 | 12.55 | +21.2 dB |
| 80.0 | 23.7 | 0.63 | 6.28 | 35.3 | 0.43 | 4.26 | +23.4 dB |
| 100.0 | 24.7 | 0.45 | 4.51 | 25.3 | 0.22 | 2.24 | +26.1 dB |
| 125.0 | 24.8 | 0.36 | 3.56 | 20.0 | 0.08 | 0.77 | +33.4 dB |
| 160.0 | 22.3 | 0.37 | 3.70 | 20.8 | 0.11 | 1.08 | +30.7 dB |
| **200.0** | **0.5** | **3.67** | **36.66** | **206.2** | **3.72** | **37.20** | **+19.9 dB** |
| 250.0 | 30.3 | 0.09 | 0.94 | 5.29 | 0.20 | 2.02 | +13.4 dB |

*LDV displacement noise floors (1 Hz bin / 1 s dwell):* lab commercial (`0.02 µm/s/√Hz`) **`0.064 / 0.032 / 0.016 nm`** @ 50/100/200 Hz | tactical 15–30 m outdoor (`0.2 µm/s/√Hz`) **`0.64 / 0.32 / 0.16 nm`** | handheld/windy (`2.0 µm/s/√Hz`) **`6.4 / 3.2 / 1.6 nm`**.
**Verdict:** **PASSES** against tactical LDV noise floor and 40 dB quiet ambient (`u_in 60 dB = 3.6–54 nm`, `+20 to +33 dB` over `u_out 40 dB`). **FAILS / LIMITED** when outdoor traffic hits `60 dB` (`0.8–52 nm`, swamping indoor speech), requires indoor sound excitation (speech, TV, chirp), and low-E IR coatings restrict off-axis laser return.

---

## Task 3: Meta-Analysis Table of Published Through-Wall & Room-Mapping Literature

Every row below is verified directly from primary PDFs/texts opened in this workspace (plus [`docs/research/problems/`](file:///home/hex/Clew/docs/research/problems/README.md) primary-text notes where noted).

| Paper | Measured / Sim | Wall type & loss (dB) | Band (GHz) | Power | Aperture & sides | Target | Recall / Precision / Error | Key variable explaining success | Empty corner vs Clew |
|---|---|---|---|---|---|---|---|---|---|
| **Lagunas, Amin, Ahmad, Nájar 2013** ([`DEFINITIU.pdf`](file:///home/hex/Clew/DEFINITIU.pdf), *J. Electron. Imaging* 22(2):021003) | Sim + Lab measured | Sim: solid concrete 30 dB / adobe 0.15 m (`ε_r=3.2`) 15 dB reverb. Lab: 2 parallel plywood walls (2.25 cm thick) | 1.0–2.0 (335 tones) | N/R (lab VNA) | 71-el monostatic SAR, 2.2 cm step (1.54 m), 2.42 m standoff, **1 side** | Interior walls + 1 pt target | 4 walls + pt target recovered with **6.4%** data (qualitative; **misses back wall** when front reverb = 15 dB!) | Designated wall/corner CS dictionary + high wall loss suppressing reverb | Empty simple lab room, plywood, 1 side, no garden wall, no furniture |
| **Lagunas et al. 2013** ([`SPIE_CS_paper.pdf`](file:///home/hex/Clew/SPIE_CS_paper.pdf)) | Sim | Front wall attenuation **10 dB** (prior-known `ε_r`, thickness) | 1.0–2.0 (335 tones) | N/A | 71-el SAR, 2.2 cm step (1.54 m), 2.42 m standoff, **1 side** | Interior parallel walls | Qualitative recovery (snaps 1.5-block wall to 2 blocks) | Block-sparse CS dictionary assuming **known front wall** + zero-aspect walls | Empty 2D scene, known wall `ε_r`, walls only inside array extent |
| **Rambika et al. 2022** ([`s13634-022-00894-z.pdf`](file:///home/hex/Clew/s13634-022-00894-z.pdf), *EURASIP J. Adv. Signal Process.* 2022:63) | **Sim only** | 20 cm nonreinforced concrete (`ε_r=7.6`), 1st-order multipath | N/R in extracted pp. 1–12 | N/A | Duo sub-apertures, **1 side** (2D) | Extended rectangular/irregular target (not full room) | At SNR=20 dB: **+8.8% SCR, +23.8% RCP** vs point-target AD | Aspect-dependent ghost shift between two sub-apertures | Single-room 2D sim; parallel street ghosts in Clew stay fixed in depth |
| **Deng, Xu, Liu, Zhang 2019** ([`s13638-019-1530-1.pdf`](file:///home/hex/Clew/s13638-019-1530-1.pdf), *EURASIP JWCN* 2019:231) | Sim (GprMax) + Real lab | Sim: solid concrete (`ε_r=4.5`, 0.1 m walls, 2×2 m box). Real: 0.20 m wall (`ε_r=6.4`), 2.45×2.40 m corner | 1.0–2.0 (201 tones, 5 MHz/10 MHz) | N/R | Oblique SAR (45° tilt), 10 cm step, 1.0–2.0 m standoff, **1 corner** | Walls & dihedral corners | Measured: **SCR −8.26 → −4.96 dB**, ENT 0.48 → 0.22, TCR 1.03 → 2.20 dB | Double-reflection corner dictionary + oblique 45° corner view | Empty 2.4 m corner box, 1 m standoff, no furniture/garden wall |
| **Manfredi et al. 2020** ([`326038355.pdf`](file:///home/hex/Clew/326038355.pdf), *PIER C* 100:145–159) | Sim + JRC validation | Free space (no wall) | 23–28 GHz | N/A | Near-field pedestrian model | Standing human RCS | Simulated matches JRC measured (`−15 to −30 dBsm` curve) | Near-field spherical-wave RCS modeling | Free space, mmWave — not directly 1.6–4.8 GHz |
| **WIPL-D App Note RCS_005** ([`RCS_005_...pdf`](file:///home/hex/Clew/RCS_005_WIPL-D_Single_Human_Body_and_Human_Crowds_RCS.pdf)) | Sim (MoM) | Free space (no wall) | 2–10 GHz | N/A | Plane wave, V-pol | Single human & crowds | Dielectric vs metallic skin-depth model (60 mm @ 2 GHz, 2 mm @ 10 GHz) | Full-wave MoM body modeling (no numeric RCS table in note) | Free space reference only |
| **Zakrzewski 2015** ([`250166802.pdf`](file:///home/hex/Clew/250166802.pdf), TUT PhD Thesis 1315) | Measured (lab) | Free space / thin barrier review (modules MDU4220/1000) | 10.41–10.59 GHz CW | Commercial module | Single TX/RX CW Doppler | Breathing & heartbeat waveform | High-precision displacement (cardiorespiratory, close range) | High frequency (`10.5 GHz`) + quadrature imbalance calibration | Close-range free space; 10.5 GHz dies in 20 cm concrete |
| **Zhu et al. 2019 "Et Tu Alexa?"** ([`alexa.txt`](file:///home/hex/Clew/results/oneside/around/people/colab_copy/paper_texts/alexa.txt), arXiv 1810.10109) | **Measured** (11 buildings) | Exterior residential/office walls (mixed, N/R dB) | 2.4 GHz (also tested 5 GHz) | Commodity Wi-Fi routers (28.6 idle / 257 busy pps) | **Inside TX** (1–4 routers/IoT), **1 phone RX outside ≤ 2 m** | **Moving** humans only (NOT still!) | **86.82%** (1 TX) → **95.03%** → **99.85%** → **99.99%** (4 TX) | **1-way wall crossing** + inside illuminator + gross motion | Fails on still/breathing people; authors note cats/dogs hard to separate |
| **Chen, Chetty, Woodbridge, Tan 2016 / 2020** ([`chen16.txt`](file:///home/hex/Clew/results/oneside/around/people/colab_copy/paper_texts/chen16.txt), [`chetty20.txt`](file:///home/hex/Clew/results/oneside/around/people/colab_copy/paper_texts/chetty20.txt), *IEEE Access* 2020) | **Measured** | **33 cm brick & block cavity wall** (house) | 2.42 / 2.462 GHz (802.11 Wi-Fi) | Commodity AP (data mode) | **Inside AP** + 2 USRP N210 RX antennas (ref + surv) 10/40 cm outside | Breathing + standing/sitting/falling | Breathing seen at **61 cm & 101 cm** from wall (qualitative, no Pd%) | Dedicated reference channel + CAF; 17 m range resolution | Inside TX, subject **≤ 1 m** behind wall, no deep-room Pd/FAR |
| **Li et al. 2020** ([`li20.txt`](file:///home/hex/Clew/results/oneside/around/people/colab_copy/paper_texts/li20.txt), UCL passive Wi-Fi) | **Measured** | **16 cm brick + plasterboard** wall | 2.4 GHz (DWL-2000AP+) | Commodity AP (full traffic vs beacons) | **Inside AP** in 4.3×4.6 m room + Yagi/USRP outside | Breathing & walking | Full traffic: 1, 2, 4 m breathing seen; **beacons fail > 2 m** | Probe-response traffic boost + CAF | Inside TX, thin 16 cm wall, 1 person, no clutter/pets |
| **Peabody et al. 2012** ([`5_people.md`](file:///home/hex/Clew/docs/research/problems/5_people.md), *Lincoln Lab J.* 19(1)) | **Measured** | 10 cm concrete, cinder block, 20 cm concrete (**90 dB 2-way** budget) | 2.0–4.0 GHz FMCW | **1 W peak** (**+60 dB** vs Clew!) | 44 virtual elements, 10.8 fps, 6 m standoff, **1 side** (fixed!) | Walking / standing / sitting breath-hold | 10 cm: stand still OK, sit breath-hold NO. 20 cm: walk OK, stand *sometimes*, breath-hold NO (no Pd%) | **+60 dB power** + fixed radar + 10-frame (0.93 s) coherent diff | Test walls, fixed radar, no cats/fans/multiple rooms |
| **Zhekov et al. 2018** ([`vbn.txt`](file:///home/hex/Clew/results/oneside/around/people/colab_copy/paper_texts/vbn.txt), *IEEE AWPL*) | **Measured** (chamber) | 99 mm solid 4.3 dB, **212 mm cavity block 13.2 V / 12.4 H dB**, low-E glass **23.6 V / 26.3 H dB** (up to 50 dB) | 0.4–2.7 GHz | VNA | 2 horns, 5.1 m, normal inc, 1×1 m sample | Attenuation only | Dry mean losses above | Direct VNA chamber transmission | Dry normal-inc baseline; UAE dampness + oblique rays are worse |
| **NIST IR 6055 (Stone 1997)** ([`nist6055.txt`](file:///home/hex/Clew/results/oneside/around/people/colab_copy/paper_texts/nist6055.txt), [`2_weak_signal.md`](file:///home/hex/Clew/docs/research/problems/2_weak_signal.md)) | **Measured** | 203 mm dry hollow block **8.2–14.9 dB** (10.9 @ 1.6, 14.9 @ 3.2, 14.8 @ 4.8 GHz); RC 203 mm (1%/2% rebar, 140/70 mm) | 0.5–2.0 & 3.0–8.0 GHz | Spread-spectrum | 2 horns, 2 m apart, screened window | Attenuation only | Polynomial fits per material | Dry material library (only wood soaked, not block!) | Defines dry baseline; **missing wet UAE block/slab** |
| **Liu 2015** ([`3_doors.md`](file:///home/hex/Clew/docs/research/problems/3_doors.md), NTU MEng Thesis) | **Measured** | Single uncluttered wall, open door (no front wall) | 2.0 GHz (10 MHz BW) | USRP | Robot parallel scan, 0.7–3.1 m range, **1 side** | Open doorway (1.5–3.9 m) | Edge RMSE **14.3 cm** (TV denoised), midpoint ±10 cm | Amplitude dip facing hole at close range | No front wall, no garden wall, 3× closer than Clew |
| **Clew current baseline** ([`people.md`](file:///home/hex/Clew/docs/handover/parts/people.md), G501/G502) | **Simulated** (Sionna RT, repaired) | 20 cm hollow block + 1–5 inner walls + garden wall (`19.5–28.0 dB` med excess 1-way loss) | 1.6–4.8 GHz (401 tones) | **1 µW** (−30 dBm/tone) | 32 stops × 16 ant (2 rows), **4 sides**, 120 s/stop (64 min) | Standing / sitting / lying + cat | **27% total** (S **67%**, Si **11%**, L **3%**), **0.39 false/house**, cat **1/96 fl** | Signal-limited (`echo ≥ 160` → 72/72 found; `< 20` → 0/199) | **Realistically brutal**: full 2-floor villas, measured sway, −11 dBsm, 1 µW |

### One-Line Meta-Analysis Takeaway
Every published through-wall **success** (>85% recall) changes at least one of three physical levers that Clew's current 1 µW monostatic baseline lacks: **(1) inside transmitter / 1-way crossing** (Alexa, Chen/Chetty, Li — *gains +16 to +52 dB if DSI cancellation reaches −70 dB or better*), **(2) +40 to +60 dB transmit power** (Peabody 2012 — *leaves `SCR_wall = −109.4 dB` unchanged!*), or **(3) benign geometry** (single dry/plywood wall, 1–3 m standoff, no garden wall, no furniture, moving targets only — Lagunas, Deng, Liu). **No published study** maps deep multi-room masonry interiors *and* detects stationary lying humans at 1 µW from outside a residential villa.
