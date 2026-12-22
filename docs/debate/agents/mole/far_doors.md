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

## G502 west pole score: to be redone with aimed rays
The scan is in doubt behind 6 m (Badger's ray check), so the DEAD result of mole_far.py on it is not final evidence.

## Which part of a shut door answers the pole rows (sim/lab/mole_far_part.py, calculated, 27 m, dB against whole wall)
| row | lintel alone | wood leaf alone | steel top bar | shut door | open doorway |
|---|---|---|---|---|---|
| 2.3 m | -3.7 | -12.3 | -19.6 | -3.1 | -3.7 |
| 2.8 m | 0.8 | -16.8 | -19.3 | 1.8 | 0.8 |
The lintel answers. Open and shut differ by 1 dB or less, so a pole line over a doorway means "a wall runs here, the door under it is not known".
"Wall or shut door" is the wrong label: an open doorway draws the same line. "Wall with a door in it" cannot be said from the pole either.
(Corrected: the first run of this table had every dB doubled.)

## Low rows, frozen: sim/lab/mole_far_door.py, sha256 4b06bc604ed14a22, 23:25, before any far20_low file
Labels, kill line and prediction are in the script's first lines. Dry run with the pole file standing in for the low file (code check only, nothing changed): no open call.
Can an officer get 9 right of 10? I predict no: right share 0.2, chance 5 %. Even a perfect run needs about 29 open calls with none wrong to show it (95 % bound), and one house side has one or two open doorways.

## Low rows, new freeze 5020f004f1c14179
The 14 dB limit came from doubled numbers; it is now 9 dB. Changed before any far20_low file existed. Prediction and kill line unchanged.

What an officer may be told about doors from 20 m today: "there is a wall here"; never "this door is open" or "shut".
