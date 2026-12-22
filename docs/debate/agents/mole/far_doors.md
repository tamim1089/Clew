# Doorways from 20 m outside the garden wall (Mole)

## Calculated (sim/lab/mole_far_calc.py, far_calc.txt; no noise, no clutter)
- 5 m and 8 m inside (27 and 30 m away), 12 m walk: focused width 11 and 12 cm at 3.2 GHz.
- A 0.9 m open doorway is below -6 dB over 0.88 m; each edge falls over about 29 cm. Ideal depth -41 and -38 dB; real clutter will fill it.
- Shut wood door: mean 2.7 dB under the block wall taken as a flat sheet, +3 dB in the middle of the gap; it cannot be told from wall.
- Shut steel door: 21 dB louder in the middle than the wall (10 dB as a sheet). A bright patch, not a gap.
- Height decides it. At 27 m a level wall answers at the antenna's own height, over a patch of radius 1.1 m. Open doorway, door top 2.1 m: 1.2 m row -15 dB, 1.5 m -12, 2.3 m -4, 2.8 m 0.
  So the pole rows (2.3, 2.8 m) look over the door. Doorways need the rows under 2 m, which go through the garden wall.

## Frozen rule: sim/lab/mole_far.py, sha256 4e10d126641bd093, frozen 22:59, no far file of mine opened
Wall lines come from the pole file itself (up to 4). Kill line: doorway cells found under 0.30, or solid wall called doorway over 0.20, or found under 2 x solid.

## Prediction
- Pole file alone (G502 west and east): DEAD, found 0.15, solid 0.10; 80 % sure it dies.
- With the low file: holds on 35 %; found 0.40, solid 0.18 (gates in the garden wall can fake a doorway).
