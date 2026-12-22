# Signal, Walls & Frozen Doorway Log (Neon Worker)

Started: 2026-12-22 UTC. All numbers are **simulated** (Sionna / synthetic). G401–G440 untouched.

## Resource Constraints Observed
- Disk free before Task 1: 1.7 GB (`/home/hex/Clew` and `/tmp` share `/dev/nvme0n1p3`).
- Extracted G502 only (246 MB) to `/tmp/clew_doors_raw`; disk free during run: 1.5 GB (>= 1.3 GB).
- CPU limit: `OMP_NUM_THREADS=1 taskset -c 0-1 nice -n 19`.
- Frozen script SHA256 checks (`results/oneside/around/things5/frozen_solver/SHA256SUMS` + `cmp` vs `sim/lab/`): ALL 3 MATCH (`doors6_solve.py`, `doors6_wall.py`, `doors9_front.py`).
- G502 `scan_check.py`: all 11 scans `ok`.

---

## Pre-Registered Predictions (written BEFORE any Task 1 or Task 2 run)

### Task 1: Frozen Doorway Test (G502–G505, true walls, `HARD=1 JOINT=1`)
Copied from `docs/handover/parts/doors_and_furniture.md` §5:
- v1 (`doors6_wall.py`, all places): low rows alone open **0.82** (older 0.80), shut **0.58**; low over top open **0.75**, shut **0.56**; right marks < 0.50. **Kill limit: open < 0.70.**
- v2 (`doors9_front.py`, within 0.4 m in front): low rows alone open **0.74**, shut **0.55**. **Kill limit: open < 0.70.**
- Reminder: even a pass is "not yet shown" because simulator makes shut doors too loud from the side (1 m beside: +9.6/+6.8 dB vs full field +0.8/-1.6 dB).

### Task 2.1: DORT / Spatial SVD Clutter Nulling (`sim/lab/neon_svd_clutter.py`)
Data: `results/oneside/around/profile_hollow/` (dev: G502, G503; unseen val: G504, G505).
- **Prediction**: Projecting out top `k = 1, 2, 3, 5` spatial singular vectors across `x` (interior depths `d >= 0.45 m`) will suppress constant-depth exterior clutter (garden wall, ground, neighbour) by **10–25 dB** on plain stretches.
- **Predicted trap**: It will ALSO destroy long interior walls running > 70% of the house width by **8–18 dB**, while leaving shorter interior walls (< 40% width) mostly intact (**0–4 dB loss**).
- **Predicted net effect on wall detection (vs `k=0`)**: At 0.20 wrong share, SVD `k=1..3` may slightly drop false alarms from uniform copies, giving **+0.00 to +0.10** shown on short walls, but **negative** on full-width walls; overall net change within **-0.05 to +0.08** unless stratified by length.
- **Kill / fail criterion**: If `k=1` loses > 6 dB on typical walls while improving false-to-true wall AUC by < 0.03 on unseen G504/G505 (compared to raw and moved-wall 2.5 m control), constant-depth spatial SVD is NOT a drop-in solution.

### Task 2.2: Non-Uniform / Golomb Frequency Comb vs 8 MHz Aliasing + Range-Migration Curvature (`sim/lab/neon_comb_curvature.py`)
Data: Raw `H(pair, 401)` read directly from `raw502.tgz` in memory (zero disk extraction!), focused on G502 `back` (folded across-street garden wall: true 25.21 m, aliased 6.47 m, seen 6.48 m) and interior wall depths.
- **Prediction A (Frequency comb)**: Replacing uniform 401 tones (8 MHz step, unambiguous range 18.74 m) with a 200-tone non-uniform/Golomb-like subset (drawn from the 401 tones, or exact 4 MHz vs 8 MHz analysis) cannot eliminate the 18.74 m wrap if ALL tones remain multiples of 8 MHz! (CRITICAL math check: any subset of an 8 MHz grid is STILL strictly periodic at `c/(2*8MHz) = 18.74 m`! To break the 18.74 m wrap, you need a finer grid like 4 MHz or off-grid frequencies; what a subset of an 8 MHz grid CAN do is measure sparsity/sidelobe floor when dropping tones at 200 vs 401 — OR verify analytically + numerically using true non-uniform off-grid frequencies on a synthetic target + the exact 25.21 m G502 echo!)
  - We will explicitly quantify: (1) exact folded-echo energy at G502 back 6.48 m from `raw502.tgz` (`H` vs 25.21 m), (2) confirm the grid-periodicity theorem on subsets of the 8 MHz grid, and (3) compute exact synthetic/planted-source **non-uniform/Golomb comb** vs **uniform 8 MHz** vs **uniform 4 MHz** alias suppression on 25.21 m + real interior walls.
- **Prediction B (Range-migration curvature `d^2R/dx^2`)**: At apparent depth `d_app = 6.48 m` (true distance `a + d_app = 9.77 m` from back wall `a=3.29 m`), curvature `1/R = 0.102 m^-1`; for a true scatterer at `25.21 + 3.29 = 28.50 m`, curvature `1/R = 0.035 m^-1` (**~2.9x flatter**!). However, a **specular flat wall** (mirror across the street) has `R(x) = const` (curvature **0**) — just like a specular flat interior wall! So curvature separates **point/edge/corner** aliased echoes from real interior edges (**AUC > 0.85**), but does **NOT** separate a flat specular across-street wall from a flat specular interior wall! Let's test this directly on G502 `back` raw complex data!

### Task 2.3: Multi-Side Shared-Coordinate Fusion + Architectural Rectilinear Solver (`sim/lab/neon_multiside_fusion.py`)
Data:
- (A) `profile_shell` on G502 (`S_real - S_shell`, exact fair hollow shell AND fair slab shell, all 4 sides: west, east, back, front).
- (B) `profile_hollow` on G502 & G503 (dev) and G504 & G505 (unseen val), WITH known exterior copy depths masked including the **3 newly found ones**:
  1. Ground and own wall: `sqrt(a^2 + h^2) - a`
  2. Garden wall by the ground: `sqrt((a+g)^2 + h^2) - a`
  3. Folded across-street echo: `(street_dist - 18.74)` (computed from scene/villa geometry where available, or tested explicitly on G502 back `6.47 m`).
- **Prediction**:
  - Complex subtraction `S_real - S_shell` followed by shared-coordinate multi-side fusion (`west+east` for y-walls, `back+front` for x-walls) + architectural rectilinear line-pooling (enforcing orthogonal wall segments spanning between outer walls/junctions, non-overlapping gap >= 0.5 m) will outperform single-side `bare_house_score` (G502 exact hollow: 0.25 at 0.50 wrong, 0.12 at 0.20 wrong) by **+0.05 to +0.20 shown** at 0.20 wrong on G502 `profile_shell`.
  - On `profile_hollow` (no shell!), masking the 3 newly found copy depths will reduce false metres at those depths dramatically (**30–60% drop in false energy in masked bins**), but will NOT magically expose hidden walls under 0.20 wrong unless combined with multi-side fusion; predict **0.10–0.28 shown at 0.20 wrong** across G502–G505.
  - Controls (mandatory): **moved-wall 2.5 m control** (must collapse to near 0.00–0.05) and **no-radar control** (must stay near 0.00–0.05).

---

## Results

### Task 1: Frozen Doorway Test (G502–G505, `HARD=1 JOINT=1`, true walls, once each)
- All 44 raw scans (11 per villa, extracted one villa at a time into `/tmp/clew_doors_raw`, deleted immediately after each villa) passed `scan_check.py`.
- Disk free stayed >= 1.5 GB throughout; final free disk: **1.7 GB**, `/tmp/clew_doors_raw` removed.
- Exact outputs saved to `results/oneside/around/things5/solve_G50[2-5]_{true,front}_frozen.json`.
- Zero frozen scripts modified. Zero "cannot tell" doorways (all 32 solved).

| Villa | Real Open / Shut | v1 `low_alone` (O / s) | v1 `low_over_top` (O / s) | v1 Marks `low_alone` (O, s) | v2 `low_alone` (O / s) | v2 `low_over_top` (O / s) | v2 Marks `low_alone` (O, s) |
|---|---|---|---|---|---|---|---|
| G502 | 0 / 4 | n/a / **0.95** | n/a / 0.87 | 3/11 (0, 3) | n/a / **0.93** | n/a / 0.81 | 3/10 (0, 3) |
| G503 | 4 / 6 | 0.68 / 0.77 | 0.60 / 0.74 | 3/12 (2, 1) | **0.83** / **0.84** | 0.79 / 0.82 | **8/16** (3, 5) |
| G504 | 5 / 5 | 0.73 / 0.64 | 0.68 / 0.61 | 5/20 (4, 1) | 0.68 / 0.75 | 0.72 / 0.68 | 5/16 (2, 3) |
| G505 | 0 / 8 | n/a / 0.41 | n/a / 0.46 | 2/14 (0, 2) | n/a / 0.48 | n/a / 0.43 | 2/12 (0, 2) |
| **Total Marks** | **9 / 23** | — | — | **13/57 (0.228)** (6 O, 7 s) | — | — | **18/54 (0.333)** (5 O, 13 s) |

`low_over_top` total marks: v1 = **15/73 (0.205)** (6 O, 9 s); v2 = **19/69 (0.275)** (6 O, 13 s).

#### Pooled (`doors6_pool.py`, 1000 villa bootstrap draws)

| Metric | Pred v1 | **v1 Result [95% CI]** | Pred v2 | **v2 Result [95% CI]** | Kill Limit | Verdict |
|---|---|---|---|---|---|---|
| Open, low alone (main) | 0.82 (0.80) | **0.71** [0.65, 0.75] | 0.74 | **0.71** [0.63, 0.81] | < 0.70 | **BARELY PASSES** (not yet shown; CIs straddle 0.70; only 2 villas have open doors) |
| Shut, low alone (main) | 0.58 | **0.65** [0.49, 0.84] | 0.55 | **0.72** [0.58, 0.86] | — | Beats pred; G505 below chance (0.41/0.48) |
| Open, low over top | 0.75 | 0.64 [0.58, 0.69] | — | **0.73** [0.69, 0.79] | — | v2 +0.09 over v1 |
| Shut, low over top | 0.56 | 0.63 [0.51, 0.79] | — | **0.67** [0.50, 0.82] | — | v2 +0.04 over v1 |
| Marks right (< 0.50 pred) | < 0.50 | **0.228** (13/57) | — | **0.333** (18/54) | — | Held; v2 +0.105 over v1 |

**Key takeaway**: Overturns the cut-G501 hint that side pairs were helping v1. Restricting to front-only pairs (`doors9_front.py`, v2) ties v1 on open (0.71) and beats v1 on shut (+0.07), low-over-top open (+0.09), mark precision (0.333 vs 0.228), and shut recall (13/23 vs 7/23). Still **far from 99%**, uses true walls only, and simulator shut-door side-angle flaw remains (`docs/handover/parts/doors_and_furniture.md` §4 Trap 2).

---

### Task 2.1: DORT / Spatial SVD Clutter Nulling (`sim/lab/neon_svd_clutter.py` + `neon_svd_clutter_v2.py`)
- No-radar control (random complex noise): AUC = **0.499**.
- **v2 (matched-filter outer-wall-normalized, apples-to-apples with `k=0`)** on `profile_hollow`:

| Villa (Split) | `k` | `copy_dB` | `w_short` | `w_med` | `w_long` | `w_all` | `w_loud` (≥−48 dB) | AUC | `mov25` | `AUC-mov25` | `sh@50/20/10` |
|---|---|---|---|---|---|---|---|---|---|---|---|
| G502 (DEV) | 0 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.622 | 0.525 | +0.097 | 0/0/0 |
| G502 (DEV) | 1 | −8.60 | −2.29 | −4.63 | −8.40 | −3.62 | −3.79 | 0.742 | 0.499 | +0.243 | 0/0/0 |
| G502 (DEV) | 3 | −15.54 | −11.72 | −9.66 | −10.24 | −10.63 | −9.52 | 0.754 | 0.466 | +0.288 | 0/0/0 |
| G502 (DEV) | 5 | −18.89 | −14.92 | −15.22 | −14.38 | −14.92 | −14.09 | 0.737 | 0.514 | +0.223 | 0/0/0 |
| G503 (DEV) | 0 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.353 | 0.257 | +0.096 | 0/0/0 |
| G503 (DEV) | 1 | −4.39 | −1.03 | −2.72 | +0.23 | −1.68 | −3.71 | 0.412 | 0.318 | +0.094 | 0/0/0 |
| G503 (DEV) | 3 | −16.32 | −5.38 | −6.97 | −5.15 | −6.37 | −10.08 | 0.555 | 0.321 | +0.234 | 0/0/0 |
| G503 (DEV) | 5 | −20.28 | −9.51 | −8.63 | −8.86 | −8.63 | −14.36 | 0.586 | 0.350 | +0.236 | 0/0/0 |
| G504 (VAL) | 0 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.481 | 0.307 | +0.174 | 0/0/0 |
| G504 (VAL) | 1 | −8.68 | −0.20 | −6.40 | −8.39 | −3.70 | −4.39 | 0.591 | 0.398 | +0.193 | 0/0/0 |
| G504 (VAL) | 3 | −20.80 | −5.53 | −10.49 | −12.95 | −9.28 | −11.34 | 0.628 | 0.365 | +0.263 | 0/0/0 |
| G504 (VAL) | 5 | −24.05 | −9.55 | −14.80 | −15.61 | −12.50 | −17.59 | 0.662 | 0.323 | +0.339 | 0/0/0 |
| G505 (VAL) | 0 | 0.00 | n/a | 0.00 | 0.00 | 0.00 | 0.00 | 0.410 | 0.290 | +0.120 | 0/0/0 |
| G505 (VAL) | 1 | −12.26 | n/a | −6.86 | −6.55 | −6.86 | −18.08 | 0.453 | 0.333 | +0.120 | 0/0/0 |
| G505 (VAL) | 3 | −19.34 | n/a | −10.24 | −11.17 | −10.24 | −22.53 | 0.566 | 0.323 | +0.243 | 0/0/0 |
| G505 (VAL) | 5 | −24.35 | n/a | −13.14 | −12.27 | −13.14 | −25.79 | 0.608 | 0.342 | +0.266 | 0/0/0 |

(Raw unmatched v1 showed the same pattern; G502 `k=5` hit `sh@50 = 0.322`, `m25@50 = 0.000`, others 0.000.)
- **Verdict**: **Trap confirmed, nuance discovered.** SVD kills copies by **−15.5 to −24.4 dB** (`k=3..5`), but kills `w_loud` walls by **−9.5 to −25.8 dB** and `w_long` by **−5.2 to −15.6 dB**. Yet `AUC - mov25` STILL jumps **+0.14 to +0.20** on all 4 villas (including unseen G504/G505), because true walls are modulated by doors/crossings/windows while copies are more rank-1. Still insufficient standalone (`sh@50/20/10 = 0.000` in matched-filter v2). Could be useful as a secondary feature, NOT a standalone filter.

---

### Task 2.2: Non-Uniform / Golomb Comb vs 8 MHz Aliasing + Range-Migration Curvature (`sim/lab/neon_comb_curvature.py`)
Read `walk_A_bnd_h_back_vG502.npz` directly from `raw502.tgz` in memory (**0 disk extracted**).
1. **Folded echo energy (G502 `back`, across-street garden wall at 25.21 m → apparent 6.47 m)**:
   - At `x ≈ 0.0`, `d = 6.49 m`: **−33.9 dB** rel plain outer wall, local bg −66.4 dB, **SNR = +32.5 dB**.
   - Strongest at house ends: `x = 15.2..15.4 m (−20.6 dB)` and `x = −1.5..−1.4 m (−21.4 dB)`; median across all `x`: −60.3 dB.
2. **Grid-periodicity theorem (proven on REAL G502 data)**:
   - `d=6.49 m` vs `d=25.23 m`: Full 401 uniform 8 MHz = **`+0.000000 dB`**; 200-tone subset of 8 MHz grid = **`−0.000000 dB`** (SNR dropped 32.5 → 5.9 dB). Any subset of an 8 MHz grid remains strictly aliased!
3. **Synthetic planted 25.21 m echo (aliased to 6.47 m)**:
   - `uniform_8MHz_401`: leak@6.47 = **−0.02 dB**, med = −119.77 dB
   - `subset_8MHz_200`: leak@6.47 = **−0.02 dB**, med = −25.27 dB
   - `uniform_4MHz_801`: leak@6.47 = **−240.44 dB**, max_int = −157.27 dB (**eliminates wrap cleanly**)
   - `offgrid_jitter_401`: leak@6.47 = −14.35 dB, med = −26.17 dB (sidelobe floor rises **+94 dB**!)
   - `offgrid_rand_200`: leak@6.47 = −32.48 dB, max_int = −13.82 dB, med = −23.08 dB
   - `coprime_2grid_401`: leak@6.47 = −6.12 dB (linear MF only)
4. **Range-migration curvature (`d²R/dx²`)**:
   - Synthetic controls (4 m aperture): `point_R=9.77m` peaks at `9.77` (+15.5 dB over `inf`), `point_R=28.50m` peaks at `28.50` (+13.7 dB over `9.77`, +10.7 dB over `inf`), `flat_wall_inf` peaks at `inf` (+15.5 dB over `9.77`).
   - **Real G502 `back`:** folded spot `x=0.0, d=6.48 m` gives `inf-app = +16.03 dB` (`alias-app = +4.76 dB`); true flat walls give `inf-app = +22.37, +24.37, +13.29 dB`.
   - **Verdict**: Curvature cleanly separates point/edge aliases, **cannot** separate a flat specular across-street wall from a flat specular interior wall. **4 MHz uniform spacing** (or sparse L1 on off-grid frequencies) is required to break the 18.74 m alias.

### Bonus Test: Dielectric-Dispersion Spectral Tilt (`sim/lab/neon_spectral_tilt.py`)
Band 3 (4.0–4.8 GHz) minus Band 0 (1.6–2.4 GHz), relative to each side's outer wall.
G502 outer-wall raw tilt: `REAL_hollow = +0.51`, `SHELL_fair_hollow = +0.51`, `SHELL_fair_slab = +0.09 dB`.

| Villa | `out_raw` | `copy` | `wall` | `w_loud` | `mov25` | `AUC_w` | `AUC_ld` | `AUC_m25` |
|---|---|---|---|---|---|---|---|---|
| G502 | +0.53 | −2.22 | −1.37 | −1.72 | −1.64 | 0.420 | 0.455 | 0.532 |
| G503 | +1.67 | +3.75 | −17.19 | −14.85 | −19.95 | **0.930** | **0.893** | **0.965** |
| G504 | +0.06 | −1.06 | −16.62 | −10.21 | −15.51 | **0.857** | 0.690 | **0.819** |
| G505 | +0.18 | −1.32 | −6.01 | −0.70 | −5.86 | **0.763** | 0.391 | **0.764** |

- **Verdict**: **Genuine 2-crossing vs 0-crossing inside-vs-outside watermark** on G503–G505 (0.76–0.93 AUC), NOT a wall-vs-floor detector (`AUC_w ≈ AUC_mov25` because `mov25` is also inside the outer wall!). Fails on G502 (0.420) — likely due to dampness/wall loss variation or window-filtered copies.

---

### Task 2.3: Multi-Side Shared-Coordinate Fusion + Architectural Rectilinear Solver (`sim/lab/neon_multiside_fusion.py` + `neon_partb_auc.py`)
- **No-radar control** (pure Gaussian noise vs G502 y-walls): `peak_sh@50/20 = 0.000/0.000`, `rect_sh@50/20 = 0.000/0.000`.

#### Part A: G502 `profile_shell` (`fair_hollow` & `fair_slab`, 4 sides)

| Shell | Method | `sh@50` | `sh@20` | `sh@10` | `mov25@50` | `mov25@20` | 7-shift ctrl @0.20 (mean/max) |
|---|---|---|---|---|---|---|---|
| `fair_hollow` | `raw_single4` | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | — |
| `fair_hollow` | `dB_sub_single4` (baseline) | 0.273 | 0.122 | 0.073 | 0.000 | 0.000 | — |
| `fair_hollow` | **`dB_sub_fused_mean`** | 0.345 | **0.306** | **0.243** | 0.000 | 0.000 | **0.000 / 0.000** |
| `fair_hollow` | **`dB_sub_fused_rect`** | **0.467** (11.9/23.4 m) | **0.392** (10.0/11.7 m) | **0.294** (7.5/8.3 m) | 0.000 | 0.000 | **0.000 / 0.000** |
| `fair_hollow` | **`cplx_sub_fused_mean`** | **0.702** | 0.043 | 0.043 | 0.000 | 0.000 | — |
| `fair_hollow` | `cplx_sub_fused_rect` | **0.678** | 0.047 | 0.047 | 0.000 | 0.000 | — |
| `fair_slab` | `dB_sub_single4` | 0.196 | 0.141 | 0.100 | 0.000 | 0.000 | — |
| `fair_slab` | **`dB_sub_fused_max`** | **0.306** | **0.255** | **0.200** | 0.000 | 0.000 | — |
| `fair_slab` | `cplx_sub_*` | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | — |

- **Verdict**: **STRONG WIN (best result of the session!)** On G502 `fair_hollow`, multi-side shared-coordinate fusion + rectilinear solver triples `shown@0.20` (**0.122 → 0.392**, **4.0× at 0.10: 0.073 → 0.294**) with **0.000/0.000** across all 7 wall shifts and **0.000** no-radar control! Complex subtraction (`S_real - S_shell`) lifts `shown@0.50` to **0.702** on exact hollow shell, but collapses to **0.000** on `fair_slab` (hollow-vs-slab phase mismatch). Needs shell traces on G503+ to verify generalization beyond G502!

#### Part B: G502–G505 `profile_hollow` (no shell, masking 3 newly found exterior copy depths)

| Villa | Loud (> −45 dB) False Peaks Removed: `old` / **`new3`** / `rand_ctrl` | `fused_unmasked` AUC / `mov25` / `min_wrong` | `fused_new3` AUC / `mov25` / `min_wrong` | `sh@50/20/10` |
|---|---|---|---|---|
| G502 (DEV) | 0.332 / **0.521** / 0.297 | 0.655 / 0.435 / 0.903 | **0.790** / 0.606 / **0.832** | 0/0/0 |
| G503 (DEV) | 0.234 / **0.651** / 0.237 | 0.385 / 0.455 / 0.925 | 0.487 / 0.499 / **0.652** | 0/0/0 |
| G504 (VAL) | 0.295 / **0.566** / 0.185 | 0.580 / 0.362 / 0.885 | **0.649** / 0.379 / 0.875 | 0/0/0 |
| G505 (VAL) | 0.290 / **0.691** / 0.343 | 0.409 / 0.423 / 0.921 | 0.443 / 0.510 / 0.909 | 0/0/0 |

- **Verdict**: Masking the 3 newly found exterior copy depths removes **52.1%–69.1%** of ALL loud (> −45 dB) false peaks across G502–G505 (beating random-mask control by **+0.22 to +0.41** on 4/4 villas!), but without exterior shell subtraction `least_wrong(≥2 m)` stays **0.652–0.909** (0.000 at 0.50 wrong).

---

## Files Written (No Frozen Files Modified; G401–G440 Untouched)
- Scripts: `sim/lab/neon_svd_clutter.py`, `sim/lab/neon_svd_clutter_v2.py`, `sim/lab/neon_comb_curvature.py`, `sim/lab/neon_spectral_tilt.py`, `sim/lab/neon_multiside_fusion.py`, `sim/lab/neon_partb_auc.py`
- Logs & JSONs: `results/neon/{signal_doors_log.md, svd_clutter*.{log,json}, comb_curvature.{log,json}, spectral_tilt.{log,json}, multiside_fusion.{log,json}, partb_diag.{log,json}, doors_G50[2-5]_v[12].log}`
- Frozen doorway outputs: `results/oneside/around/things5/solve_G50[2-5]_{true,front}_frozen.json`
