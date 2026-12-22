# Clew data export and blind-guess baseline (all numbers simulated)

## 1. Make files for ordinary software

One command, on any dot file (`x y z level kind`, float32, metres):

    .venv/bin/python tools/export_model.py app/data/spray_A_oldsim_m3_cf0.3_rep.bin

Files land in `results/oneside/export/<file name>/`.

| File | Opens in | What it holds |
|---|---|---|
| `<name>.ply` | CloudCompare, MeshLab, Blender | Every dot: position, strength 0 to 1, kind, floor, wall number (-1 = on no wall), colour by strength |
| `<name>_ground.dxf`, `<name>_first.dxf` | AutoCAD, LibreCAD, QGIS | One floor plan each, metres. Layer WALLS: fitted wall lines. Layer DOTS_LOOSE: dots on no wall (motion red, corner cyan). Layer WALK: the walk line at y = -3 m |
| `<name>.glb` | Blender, any browser viewer, game engines | Fitted walls as boxes of floor height (3.5 m), plus all dots. Y is up |
| `<name>_walls.json` | any text editor, Python, Excel import | Every fitted wall: start, end, floor, length, mean error of its dots, number of dots, confidence, and "seen by radar" |
| `<name>_<floor>_256.png` | any image viewer | Top view, 256 pixels across 15 m (5.9 cm a pixel). `_x4.png` is the same picture enlarged 4 times with labels |

The tool draws nothing it guessed, so no layer INFERRED exists. Walls: a straight run of wall-echo dots, at least 1 m long, thin (mean distance to the line under 2.5 cm). The radar also shows repeat echoes of the facade at y = -0.26 m and -0.16 m, and short runs from furniture and window sills at chest height. The tool lists them as walls because the dots look like walls. Use `confidence`, `length_m` and `heights_seen` in the JSON to filter. The pole-row file (`spray_A_oldsim_m3`, 3.0 to 3.4 m) is the cleanest: 18 runs, of which the facade (y = -0.02), the wall at y = 5.0 and the back wall at y = 12.0 are real, the rest are repeats.
The GLB wall height (3.5 m) and thickness (0.10 m) were chosen for the drawing and were never measured. Each GLB wall carries a note with the heights of the dots it came from.
Side walls (along y) are not seen by the one-sided radar, so none appear. The tool can fit them if dots exist (the test room has them).
The first floor has no dots in `spray_A_oldsim_m3`, so only a ground-floor plan is written for it.

### Checked by machine

Each file is read back by a separate reader (own PLY, DXF and GLB parsers, plus the ezdxf package for DXF) and compared with the input: point count, bounds, strength, kind, wall count, wall lengths, wall height. On the test room (two floors, 8 walls, 1 cm noise, a door gap, clutter, a person) every wall came back within 0.12 cm in position and within 8 cm in length. On villa A files all read-back checks passed.
Not tested in the real programs: CloudCompare, MeshLab, Blender, AutoCAD, LibreCAD and QGIS are not on this laptop.
Run `python tools/export_model.py selftest` for the room test.

### The 144p picture: what a person can and cannot recognise (simulated)

At 5.9 cm a pixel a wall is a line one pixel thick. You can see: the facade, the wall at y = 5 m and the back wall as long lines; gaps in the y = 5 m wall where the radar saw nothing (in the pole-row file from x = 7.1 to 10.0 m, 49 pixels wide); strong echoes near the facade against weak echoes at the back; which floor has more walls.
You cannot see: furniture (it is a few scattered pixels or short stubs, not a shape); side walls; wall thickness; which line is a wall and which a repeat echo (the bands at the facade look like thick walls); doors that are closed; people. Pixels carry colour only, so a line the radar saw weakly (pale yellow) is easy to miss. A 144p camera picture shows shapes and edges at every pixel; this picture has dots only where the radar saw a flat surface facing the street.

## 2. How well does a guess without radar score?

Script: `sim/lab/blind_baseline.py`, result `results/oneside/blind_baseline.json`. It uses the scorer `sim/lab/villas20_score.py` unchanged. A guessed wall is drawn as dots every 5 cm along its length, as if the radar had shown it in full. Villa choice works through the environment: `VILLA=G7` makes `sim/villa.py` load generated villa 7 (`VILLA=A` or `B` the hand-made ones). The script sets the variable and reloads `villa`. It refuses seeds 1 to 20 (the blind test).

Test villas: seeds 2001 to 2200 (simulated). Mean over villas, spread = standard deviation over villas.

| Guess | Facing walls shown | Inner walls shown | All walls shown | Ghost share | False walls per villa |
|---|---|---|---|---|---|
| a. facade only | 0.327 (sd 0.026) | 0.000 | 0.178 (0.010) | 0.000, because no dot is drawn behind the facade | 0.0 |
| b. facade + back wall at 11.4 m | 0.360 (0.106) | 0.000 | 0.196 (0.055) | 0.848 (0.357) | 1.7 (0.7) |
| c. best fixed plan | 0.327 (0.026) | 0.000 | 0.178 (0.010) | 0.000 | 0.0 |
| d. random inner walls (generator rules) | 0.375 (0.116) | 0.050 (0.123) | 0.204 (0.059) | 0.879 (0.185) | 5.1 (1.3) |

Plan c was picked on seeds 1001 to 1200: greedy search over full-width inner walls (every 0.2 m of depth, each floor) and a back wall (every 0.2 m), objective mean(facing shown minus ghost share). No wall improved that objective, so the best fixed plan is the facade alone. A fixed wall at the right depth matches a villa by luck, about one in ten times, and every miss adds ghost dots. A plan that adds walls anyway (b, d) shows a little more of the facing walls and fills the map with ghosts.

Radar for comparison, from `docs/research/one-side/villas20_2026-12-16.md` (simulated, the tuned villas A and B, not the generated ones): facing walls shown 0.851 and 0.839, inner walls shown 0.830 and 0.761, ghost share 0.082 and 0.087, no false walls. Blind guesses on A and B score facing 0.345, inner 0.000 (in `blind_baseline.json`).
Reading: the facade is about a third of the facing wall length, so a guess already gets 0.33 for free. The radar adds the inner walls: 0.76 to 0.83 against 0.00 to 0.05. I did not read the scores of villas G1 to G20, so the comparison with the radar on unseen villas is not made here.
