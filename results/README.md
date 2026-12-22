# Results

Everything here is simulated or calculated. No radar has been built.

## Folders

| Folder | What it holds (simulated) | Made by |
|---|---|---|
| `e1/` | one concrete wall, target behind it | `sim/e1_wall.py` |
| `e2/` | breathing person behind a wall | `sim/e2_breath.py` |
| `e3/` | the two-floor test building | `sim/e3_scene.py`, `sim/e3_plan_figure.py`, `sim/e3_slabcheck.py` |
| `e4/`, `e7/`, `e8/`, `e9/` | wall maps, truck sides, clocks, shadows | `sim/e4_image.py`, `sim/e4_figure.py` |
| `e5/`, `e5_from_e10/` | wall positions fitted to the data | `sim/e5_fit.py`, `sim/e5_from_e10.py` |
| `e6/` | path to a person | `sim/e6_path.py` |
| `e10/` | walls imaged as mirrors | `sim/e10_specular.py` |
| `people/` | first people layer | `sim/e4_image.py` |
| `people2/` | second people detector | `sim/people2.py` |
| `chain/` | map, plan and flight in one run | `sim/chain.py` |
| `drone/` | drone flight tests | `drone/d0.py` to `d3.py` |
| `oneside/` | one person walking outside a villa: scores, maps, logs. `oneside/around/` is all four sides | `sim/oneside.py`, `sim/lab/` |
| `neon/` | standoff, hood and antenna studies | `sim/lab/neon_*.py` and other `sim/lab/` scripts |
| `structural/` | layout and receiver benchmarks of 16 December | the two `score_*.py` scripts inside the folder |
| `cpu_logs/` | logs of laptop runs | `sim/lab/` |
| `figures/` | figures and captions; `figures/progress/` keeps every trial picture | `sim/figs/` (`bash sim/figs/make_all.sh`) |

`oneside/around/table99.py` prints scores made before the simulator was repaired on 22 December. Don't quote them.

## Raw scans are not on GitHub

The raw scans are too large. They stay on the owner's computer under `data/`, which git ignores. To make them again:

1. Set up Python: see the first line of `tools/requirements.txt`. Tracing needs an NVIDIA graphics card.
2. Set the scan settings listed in `docs/handover/parts/simulator_and_realism.md`, section 2.1. The defaults in the code are different.
3. Street side: `sim/walk.py run`. Other sides: `VILLA=G502 SIDE=west python3 sim/lab/around_hollow.py trace west`.
4. Make the small copies: `VILLA=G502 HARD=1 python sim/lab/scan_small.py west`.

One villa took about 55 minutes on a rented card (measured run time). For the first two-truck experiments: `python sim/e3_scene.py people`, `python sim/e3_scene.py emptyD`, then `CLEW_DET=1 python sim/e10_specular.py fused` (they write under `~/clew/`).

A new scan will not match an old one echo for echo, because the ray tracer is not exactly repeatable.
