# sim: the simulator

A made-up UAE villa, a radar walked around the outside, and the echoes traced with Sionna RT 2.2.1. Everything here is simulated. No radar has been built.

Read `docs/handover/parts/simulator_and_realism.md` (section 2) before running a scan: the code defaults are not the settings that count.

## Order of use

| Step | Script | What you get |
|---|---|---|
| 1. Scene | `villa.py` (with `villa_real.py` for villas G401 and up) | walls, materials, furniture, people |
| 2. Scan | street side: `walk.py run`. Other sides: `lab/around_hollow.py trace <side>` | raw echoes (large `.npz` files) |
| 3. Picture | `lab/scan_small.py`, then `lab/garden_sub.py` and `lab/up_subtract.py` to remove echoes from outside | echo by place along the wall and depth |
| 4. Score | wall rule `lab/claude_wall_rule.py` (the older learned one is `lab/lines4_echo.py`); the true plan is used only to score | share of wall shown, share of drawn metres wrong (simulated) |

Scans from 20 m outside the garden wall are made with `lab/claude_far_card.py`.

The older street-side picture and score is `oneside.py`.

## Scripts that still matter

Scene
- `villa.py`: furnished UAE villa; one source of truth for geometry, materials, furniture, people, a cat and shoes.
- `villa_gen.py`: random furnished villas for held-out tests.
- `villa_hard.py`: adds what a real Gulf villa has (switched on with `HARD=1`).
- `villa_real.py`: villas G401 and up, with closed rooms, windows, neighbours and garden walls.
- `villa_wide.py`: second set of villas with other proportions. Plans only, not ready for scans.
- `hard_numbers.json`: the numbers behind `villa_hard.py`, each with a source or marked as an estimate.

Scan
- `walk.py`: one person walking one side of the villa.
- `walk_hollow.py`: copy of `walk.py` with hollow blocks, written by `lab/make_hollow.py`. Don't edit it by hand.
- `walk_slab.py`: copy of `walk.py` kept for the wall slab check.
- `fast_sum.py`: faster version of the two slow loops of a scan window.

Repairs to the ray tracer
- `ray_share.py`: more rays go through walls, so echoes from inside are not lost.
- `s_fix.py`: corrects an edge distance in the library.
- `edge_fix.py`: corrects the sign of an edge echo.
- `edge_mix.py`: edge echo of sheets that let waves through.
- `edge_tab.py`: free end of a sheet, strength taken from a full-wave solver.
- `seams.py`, `seam_rays.py`: no edge echo where a wall only has a seam.
- `joints.py`: where two sheets meet in one plane (pane or shut door in a wall).
- `rim_pairs.py`: keeps both edges at a box corner.
- `hollow.py`, `hollow_rims.py`: hollow block walls and their edges.

Picture and analysis
- `oneside.py`: imaging of the villa from the street-side walk.
- `bp_gpu.py`: back-projection on the graphics card.
- `live.py`: live replay for the tablet view.
- `wifi_inside.py`: test that uses the villa's own Wi-Fi router as a source.
- `bench_librevna.py`: bench check to run before buying hardware.
- `figstyle.py`, `figcheck.py`, `figs/`: figure style, overlap check, figure scripts (`bash sim/figs/make_all.sh`).

Test scripts, one question each, are in `lab/` (see `lab/README.md`).

## Earlier trials, kept as a record

These are the first version, with two trucks and a simple two-floor building: `building.py`, `e1_wall.py`, `e2_breath.py`, `e3_scene.py`, `e3_plan_figure.py`, `e3_slabcheck.py`, `e4_image.py`, `e4_figure.py`, `e5_fit.py`, `e5_from_e10.py`, `e6_path.py`, `e10_specular.py`, `chain.py`, `people2.py`, `dfquick.py`.

`walk.py` and `lab/` still import helpers from some of these (for example `e3_scene.py`), so don't move them on their own.
