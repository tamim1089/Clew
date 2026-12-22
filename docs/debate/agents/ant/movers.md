# Movers from 20 m, 83 rows (group 1)

Calculated on the old trace (Wolf's slim_G501 and G503, not converged). Nothing measured. 25 mW, two opposite units, 8 min each. Mover sizes and motions are assumed (the `mover` function in `sim/lab/ant_movers.py`). Raw records: `movers.jsonl`. Predictions: `movers_prediction.md`.

Rerun on a new trace: `python -B sim/lab/ant_movers.py <folder with slim_G501.npz, slim_G503.npz> <new out.jsonl>` through slot.sh until it prints DONE, then `... ant_movers.py table <out.jsonl>`.

## Against the predictions
1. Curtain most mistaken: right (0.94 at 6 m against 0.62 for a sitting person).
2. Walker over 0.9: right. Cat 0.2 to 0.5: wrong (0.06). Dog about as often as a sitting person: wrong at 6 m (0.31 against 0.62). Toy under 0.3: wrong at 6 m (0.38). Fan under 0.5: right.
3. Car, tree, passer-by draw marks inside: right.
4. The rhythm gate fails: right, and worse than guessed.

## Table
```
CALCULATED on the old trace, 2.8 m, 25 mW, two opposite units 8 min each, 16 placements a kind
thing | marked where it is | breathing-like among those | other marks a run | runs with any mark | sitting person beside it found
person | 0.12 | 0/2 | 0.44 | 0.25 | nan
standing | 0.44 | 0/7 | 1.12 | 0.50 | 0.19
fan | 0.06 | 0/1 | 0.06 | 0.12 | 0.06
curtain | 1.00 | 10/16 | 1.94 | 1.00 | 0.12
lamp | 0.00 | 0/0 | 0.12 | 0.12 | 0.12
washer | 0.06 | 0/1 | 0.12 | 0.12 | 0.12
cat | 0.06 | 1/1 | 0.31 | 0.06 | 0.12
dog | 0.12 | 1/2 | 0.38 | 0.19 | 0.12
toy | 0.25 | 0/4 | 0.69 | 0.31 | 0.19
chair | 0.69 | 4/11 | 1.19 | 0.81 | 0.19
walking person | nan | 0/0 | 6.00 | 1.00 | 0.25
car | nan | 0/0 | 6.00 | 1.00 | 0.31
tree | nan | 0/0 | 6.00 | 1.00 | 0.31
passer-by | nan | 0/0 | 6.00 | 1.00 | 0.19

CALCULATED on the old trace, 6 m, 25 mW, two opposite units 8 min each, 16 placements a kind
thing | marked where it is | breathing-like among those | other marks a run | runs with any mark | sitting person beside it found
person | 0.62 | 1/10 | 1.69 | 0.62 | nan
standing | 0.81 | 0/13 | 2.81 | 0.88 | 0.50
fan | 0.38 | 0/6 | 1.38 | 0.38 | 0.62
curtain | 0.94 | 14/15 | 4.62 | 1.00 | 0.50
lamp | 0.38 | 0/6 | 0.75 | 0.38 | 0.56
washer | 0.06 | 0/1 | 0.06 | 0.12 | 0.62
cat | 0.06 | 1/1 | 0.31 | 0.06 | 0.56
dog | 0.31 | 4/5 | 0.81 | 0.31 | 0.56
toy | 0.38 | 0/6 | 1.44 | 0.50 | 0.62
chair | 0.88 | 8/14 | 4.69 | 1.00 | 0.50
walking person | nan | 0/0 | 6.00 | 1.00 | 0.38
car | nan | 0/0 | 6.00 | 1.00 | 0.12
tree | nan | 0/0 | 6.00 | 1.00 | 0.19
passer-by | nan | 0/0 | 6.00 | 1.00 | 0.06
```
The found rates beside a car, tree, passer-by or walker are no better than chance, because six marks land anywhere.

## Rows
| id | verdict | text |
|---|---|---|
| P2.2.18 | open | 20 m: not settled by the movers run: an outside cat was not run. |
| P4.11.7 | open | 20 m: not settled by the movers run: the run does not test what this row asks. |
| P5.2.9 | open | 20 m: not settled by the movers run: a moving door leaf was not run. |
| P5.5.1 | open | 20 m: not settled by the movers run: the run does not test what this row asks. |
| P5.5.2 | open | 20 m: not settled by the movers run: the run does not test what this row asks. |
| P5.10.17 | solved | 20 m: calculated on the old trace. A hanging lamp that does not move gives nothing (the detector drops the steady part). One swinging 3 cm at 0.5 Hz is marked in 0.38 of places at 6 m and 0.00 from a 2.8 m pole; a sitting person 0.62 and 0.12. |
| P5.10.18 | open | 20 m: not settled by the movers run: antenna sway not modelled. |
| P6.4.17 | open | 20 m: not settled by the movers run: the run does not test what this row asks. |
| P6.5.18 | open | 20 m: not settled by the movers run: the run does not test what this row asks. |
| P6.6.1 | solved | 20 m: calculated on the old trace. A 3-blade fan (0.4 m radius, 250 rpm, placed 1.2 m high, not at ceiling height) is marked where it is in 0.38 of places at 6 m, 0.06 at 2.8 m. So it can be mistaken for a mover. At 6 m it is found in 6 places with 8 marks, and 0 of the 8 pass the rhythm test. Whether the blade rate folds into the breathing band was not tested. |
| P6.6.2 | open | 20 m: not settled by the movers run: only one fan speed run. |
| P6.6.3 | open | 20 m: not settled by the movers run: the louvre was not run here (wolf_fanreal.py has it at -2 dB against a person). |
| P6.6.4 | open | 20 m: not settled by the movers run: the run does not test what this row asks. |
| P6.6.5 | solved | 20 m: calculated on the old trace. A 3 cm swing at 0.5 Hz (hanging lamp) is marked in 0.38 of places at 6 m, although it is above the 0.4 Hz search edge; 0.00 at 2.8 m. |
| P6.6.6 | open | 20 m: not settled by the movers run: the run does not test what this row asks. |
| P6.6.8 | open | 20 m: not settled by the movers run: the run does not test what this row asks. |
| P6.6.10 | open | 20 m: not settled by the movers run: the run does not test what this row asks. |
| P6.6.11 | open | 20 m: not settled by the movers run: the run does not test what this row asks. |
| P6.6.12 | open | 20 m: not settled by the movers run: plant BEHIND the radar not modelled. |
| P6.6.13 | solved | 20 m: calculated on the old trace. A tree stirring 4 to 12 m in front of the radar folds 21.5 m on into the house and fills the picture: 6 marks in every run (6 is the most the map draws). Free space, no walls. |
| P6.6.14 | open | 20 m: not settled by the movers run: the run does not test what this row asks. |
| P6.6.15 | open | 20 m: not settled by the movers run: person BEHIND the radar not modelled. |
| P6.6.16 | open | 20 m: not settled by the movers run: the run does not test what this row asks. |
| P6.6.20 | open | 20 m: not settled by the movers run: the run does not test what this row asks. |
| P6.7.1 | open | 20 m: not settled by the movers run: walking cats not run. |
| P6.7.2 | solved | 20 m: calculated on the old trace. A sleeping cat on the floor (2 mm chest, -15 dB) is marked in 0.06 of places, under the 0.10 line; a sitting person 0.62 (6 m). It is missed because it is weak, not told apart. |
| P6.7.3 | open | 20 m: not settled by the movers run: cat on a table not run. |
| P6.7.4 | solved | 20 m: calculated on the old trace. The detector gives no class: every mover over the line is one mark. The screen can only say 'something moving', not 'person or animal' by any test tried here. |
| P6.7.5 | solved | 20 m: calculated on the old trace. A sleeping dog (13 breaths a minute, -12 dB) is marked in 0.31 of places at 6 m and 0.12 at 2.8 m, half as often as a sitting person or the same, and nothing tells them apart. |
| P6.7.6 | open | 20 m: not settled by the movers run: lying people not run. |
| P6.7.7 | open | 20 m: not settled by the movers run: the run does not test what this row asks. |
| P6.7.9 | open | 20 m: not settled by the movers run: the run does not test what this row asks. |
| P6.7.11 | solved | 20 m: calculated on the old trace. A small toy moving at random (-20 dB) is marked in 0.38 of places at 6 m, 0.25 at 2.8 m. |
| P6.7.15 | open | 20 m: not settled by the movers run: the run does not test what this row asks. |
| P6.7.17 | solved | 20 m: calculated on the old trace. A cloth swaying 3 cm at 0.25 Hz (-8 dB, the curtain case) is marked in 0.94 of places at 6 m and 1.00 at 2.8 m, more often than a sitting person. |
| P6.7.18 | open | 20 m: not settled by the movers run: the run does not test what this row asks. |
| P6.7.19 | open | 20 m: not settled by the movers run: the run does not test what this row asks. |
| P6.7.20 | open | 20 m: not settled by the movers run: the run does not test what this row asks. |
| P6.8.1 | open | 20 m: not settled by the movers run: height was not read in this run. |
| P6.8.2 | open | 20 m: not settled by the movers run: the run does not test what this row asks. |
| P6.8.6 | open | 20 m: not settled by the movers run: the run does not test what this row asks. |
| P6.8.7 | open | 20 m: not settled by the movers run: the run does not test what this row asks. |
| P6.8.8 | solved | 20 m: calculated on the old trace. Walking is now modelled (the walker jumps to a new traced spot every 4 s; continuous walking is not modelled): it fills the picture with 6 marks in every run, so one walker hides where anyone is. |
| P6.8.9 | open | 20 m: not settled by the movers run: the run does not test what this row asks. |
| P6.8.10 | open | 20 m: not settled by the movers run: the run does not test what this row asks. |
| P6.8.11 | open | 20 m: not settled by the movers run: the run does not test what this row asks. |
| P6.8.12 | open | 20 m: not settled by the movers run: the run does not test what this row asks. |
| P6.8.17 | open | 20 m: not settled by the movers run: the run does not test what this row asks. |
| P6.8.19 | open | 20 m: not settled by the movers run: the run does not test what this row asks. |
| P6.9.1 | open | 20 m: not settled by the movers run: the run does not test what this row asks. |
| P6.9.2 | open | 20 m: not settled by the movers run: the run does not test what this row asks. |
| P6.9.3 | open | 20 m: not settled by the movers run: the run does not test what this row asks. |
| P6.9.4 | solved | 20 m: calculated on the old trace. Confirmed: a car, a tree or a person walking 4 to 12 m in front of the radar (modelled as free space, no garden or house wall between) each put 6 marks in every run. The 13 tones repeat every 21.5 m, so outside things land at inside depths. |
| P6.9.6 | open | 20 m: not settled by the movers run: the run does not test what this row asks. |
| P6.9.10 | open | 20 m: not settled by the movers run: the run does not test what this row asks. |
| P6.9.14 | open | 20 m: not settled by the movers run: G502 stays sealed. |
| P6.9.15 | open | 20 m: not settled by the movers run: the run does not test what this row asks. |
| P6.9.16 | open | 20 m: not settled by the movers run: the run does not test what this row asks. |
| P6.9.18 | open | 20 m: not settled by the movers run: the run does not test what this row asks. |
| P6.9.19 | open | 20 m: not settled by the movers run: the run does not test what this row asks. |
| P6.9.20 | open | 20 m: not settled by the movers run: the run does not test what this row asks. |
| P6.10.10 | open | 20 m: not settled by the movers run: the run does not test what this row asks. |
| P6.11.6 | open | 20 m: not settled by the movers run: the run does not test what this row asks. |
| P6.11.13 | open | 20 m: not settled by the movers run: the run does not test what this row asks. |
| P6.11.14 | open | 20 m: not settled by the movers run: the run does not test what this row asks. |
| P6.11.15 | open | 20 m: not settled by the movers run: the run does not test what this row asks. |
| P6.12.8 | open | 20 m: not settled by the movers run: the run does not test what this row asks. |
| P6.12.9 | solved | 20 m: calculated on the old trace. A lone floor cat with chest movement is marked in 1 of 16 places (6 m and 2.8 m). |
| P6.12.17 | open | 20 m: not settled by the movers run: neighbours behind the radar not modelled. |
| P6.12.18 | solved | 20 m: calculated on the old trace. Fans are now simulated as three turning points: marked 0.38 at 6 m, 0.06 at 2.8 m, none looks like breathing under the rhythm test. |
| P8.7.8 | test | 20 m: calculated on the old trace. A person walking 4 to 12 m IN FRONT of the radar fills the picture (6 marks every run). A walker behind the radar needs the antenna's back side, which was not modelled. |
| P8.7.14 | test | 20 m: calculated on the old trace. A dog is marked 5 times in 16 and 4 of those 5 pass the rhythm test, so rhythm does not reject it. The height and size gate the row asks about was not tried. |
| P9.8.17 | open | 20 m: not settled by the movers run: the run does not test what this row asks. |
| P9.10.7 | open | 20 m: not settled by the movers run: the run does not test what this row asks. |
| P9.10.20 | solved | 20 m: calculated on the old trace. Rhythm can't separate people from things here: the fixed breathing test passes 14 of 15 curtain marks, 8 of 14 turning-chair marks, and 1 of 10 sitting-person marks (their slow sway spreads the energy). |
| P10.1.9 | open | 20 m: not settled by the movers run: the run does not test what this row asks. |
| P10.1.10 | open | 20 m: not settled by the movers run: the run does not test what this row asks. |
| P10.3.13 | open | 20 m: not settled by the movers run: the run does not test what this row asks. |
| P10.3.14 | open | 20 m: not settled by the movers run: the run does not test what this row asks. |
| P10.3.15 | open | 20 m: not settled by the movers run: the run does not test what this row asks. |
| P11.1.7 | open | 20 m: not settled by the movers run: needs a 30 minute tracking run. |
| P11.2.2 | open | 20 m: not settled by the movers run: needs a 10 s answer; this run uses 120 s. |
| P11.4.16 | open | 20 m: not settled by the movers run: the run does not test what this row asks. |
