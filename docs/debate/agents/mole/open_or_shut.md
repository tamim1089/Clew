# Open or shut (Mole, 2026-12-22, written before any east scan was downloaded)

**The one question.** From one walk, with no earlier visit, can a place outside name the angle of an inner door? If no, the app says "cannot see the door state".

**A case of** reading the angle of a hidden flat reflector. Solved relatives: a glint from a tilted mirror (optics), and seeing what is behind a part by what passes through it (CT).

## A. The leaf's flash (mirror optics), one look
A flat leaf throws its echo back only along its own normal. Swing it by an angle and the flash moves along the walk by (depth + 1 m) x tan(angle). Calculated, 0.9 m leaf, walk 1 m from the wall:

| Angle | Flash from doorway middle, leaf toward walker / away, door 1.63 m deep | Sideways shift, 1.63 m / 3.66 m deep | Against the shut flash |
|---|---|---|---|
| 30 | 1.45 m before / 1.6 m after | 1.4 / 2.6 m | -6 dB (antenna 5, distance 1) |
| 60 | 4.1 m before / 5.0 m after | 3.9 / 7.4 m | -26 dB (antenna 20, distance 6) |
| 90 | none, the leaf is edge-on | none | none |

- "Before" means toward smaller house y on G502 east, hinge at the low end. The side of the flash tells which way the leaf swung.
- A solid 35 mm wood leaf reflects 2.6 dB under a 20 cm block wall; a hollow leaf is far weaker. Slanted passage through the outer wall costs more; not computed.
- At 30 degrees the path to the flash is 2.78 m against 2.63 m to the wall plane beside it, a 15 cm difference, and the band resolves about 5 cm (calculated).

## B. What passes the opening (tomography), two looks
| Angle | Clear part of 0.9 m | Seen behind the door? |
|---|---|---|
| 30 | 0.12 m | no, narrower than the beam (first Fresnel radius about 0.33 m) |
| 60 | 0.45 m | partly |
| 90 | 0.86 m or more | yes |

Where the 4 cm wood leaf leaves the path, echoes from behind arrive 3.3 cm earlier (2.2 rad at 3.2 GHz) and about 1.8 dB stronger. Seen from straight in front of the doorway. It needs a before and an after.

## Kill lines and tests
West has no v3 and faces the wrong way for these doors (11 m deep). The east pair is the one.

**B, on the files already queued.** v3 takes the leaves out, which stands in for 90 degrees.
`/home/hex/ai-bridge/slot.sh env PYTHONPATH=sim:sim/lab .venv/bin/python sim/lab/mole_open_shut.py gone results/neon/raw_hollow_G502_east_low_v1_base.npz results/neon/raw_hollow_G502_east_low_v3_doors_open.npz`
Dead if the change 0.5 to 2 m behind the doorway is under 10 dB above the change along the rest of the wall.

**A, needs a swung leaf (no such scan exists).** Upload `sim/lab/mole_swing_scan.py`. Same card as v1:
```
swing_e_30 | 15 | /content/clew | python3 -u sim/lab/mole_swing_scan.py G502 east v1_base 1 --deg=30
swing_e_60 | 15 | /content/clew | python3 -u sim/lab/mole_swing_scan.py G502 east v1_base 1 --deg=60
```
Then `/home/hex/ai-bridge/slot.sh env PYTHONPATH=sim:sim/lab .venv/bin/python sim/lab/mole_open_shut.py flash results/neon/raw_hollow_G502_east_swing30_v1_base.npz 30`, and the same on `raw_hollow_G502_east_low_v1_base.npz 30`.
Dead if more than 10 % of fake hinge places beat the true one, or if the same test on v1_base (leaf shut) ranks that place as high. 60 degrees is expected to fail.

Checked so far: on a made-up mirror echo built independently (shortest path by way of the leaf) the flash test finds the hinge at 4.3 m, true 4.31. On the west files, which hold no such door, it gives 51 % beaten, and the "gone" code reads +6.7 dB, so chance alone can come near the 10 dB line. The G502 leaf is 1.39 m wide, not 0.9.

## Strongest case against
The flash is weaker than a shut leaf, which already hides among block ringing and furniture, and any slanted flat thing (open wardrobe door, mirror) flashes the same way. Check: the v1_base control above, and a scan with furniture near the walk position.

## Weakest claims before this (step-back, worst first)
1. Raised floor "cannot be told from wall": calculated, never traced.
2. "Open and shut cannot be told apart": one solver, 29 doorways, dip only.
3. Stair from low rows: the same search failed once.

## Rules
1. A dip says how much came back, not where the rest went: AUC 0.50 for open against shut (simulated, frozen solver). Look beside the door too.
2. A flat leaf at angle a flashes at (depth + 1 m) x tan(a); past about 43 degrees the antenna loses over 10 dB (calculated).
3. Anything that needs "before and after" does not serve the officer's first look.
