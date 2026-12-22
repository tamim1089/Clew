# Scan requests (Mole). All simulated; nothing here has been traced yet.

Upload first: `sim/lab/mole_raised_scan.py` into `/content/clew/sim/lab/`, next to `neon_p5p6_lowrows.py`. It reads that file and swaps a few lines in memory. The original is not edited.

## 1. G502 with the floor 0.9 m above the yard

Queue lines, same lane, back to back:

```
raise_e_v1 | 15 | /content/clew | python3 -u sim/lab/mole_raised_scan.py G502 east v1_base 1
raise_e_v3 | 15 | /content/clew | python3 -u sim/lab/mole_raised_scan.py G502 east v3_doors_open 1
```

Results, in `/content/neon_out/p5p6/`: `raw_hollow_G502_east_raised09_v1_base.npz` and `..._v3_doors_open.npz`.

- Same side, distance, walk positions, tones and settings as `low_e_v1` (short bounces on, one pass).
- Rows above the yard: 0.5, 0.8, 1.4, 1.7 m. The upper two are 0.5 and 0.8 m above the indoor floor, so they compare one to one with the level house.
- Up by 0.9 m: walls, windows, doors, furniture, columns, slabs, stair. On the yard: ground and the three outdoor AC units. New: a solid plinth and the indoor floor at 0.9 m.

Laptop check without tracing (`raised_check_v1_base.txt`, `raised_check_v3_doors_open.txt`, calculated from the meshes): floor 0.9 m, door leaves 0.91 to 2.99 m, windows from 1.9 m (front and back) and 2.5 m (sides), outer wall 0.9 to 7.36 m, yard 0 m. All four faces are covered up to the plinth top, with no overlap. The wall plane is open at the plinth top only in the two outer doorways (their leaves sit 2 cm off the plane, as on the level house).

**Expected (calculated).**
- Rows 1.4 and 1.7: inner walls within 3 dB of level rows 0.5 and 0.8, and the two east doorways (1.63 m deep, 1.41 m wide; 3.66 m deep, 0.70 m wide) score as on the level house.
- Rows 0.5 and 0.8: the inner wall echo drops by 15 dB or more, and the doorways cannot be told from wall.

**Kills "steps x 17 cm plus 1 m".** Rows 1.4 and 1.7 lose more than 6 dB of inner wall echo against level rows 0.5 and 0.8, or row 0.5 above the yard loses less than 10 dB.

Not checked: how the tracer treats the joint between plinth and wall. The plinth is one 1 m concrete sheet standing in for earth fill.

## 2. Stair from the front, low rows

Queue lines, same lane, back to back:

```
low_f_v1 | 15 | /content/clew | python3 -u sim/lab/neon_p5p6_lowrows.py G502 front v1_base 1
low_f_v6 | 15 | /content/clew | python3 -u sim/lab/mole_raised_scan.py G502 front v1_base 1 --no-stairs
```

Results: `raw_hollow_G502_front_low_v1_base.npz` and `raw_hollow_G502_front_low_v6_no_stairs.npz`. Rows 0.5, 0.8, 1.2, 1.5 m, 1.0 m from the front wall. The second is the same house with the stair taken out (`nostairs_check.txt`).

Then on the laptop, after both files are in `results/neon/`:

```
/home/hex/ai-bridge/slot.sh env PYTHONPATH=sim:sim/lab .venv/bin/python sim/lab/mole_stair_find.py results/neon/raw_hollow_G502_front_low_v1_base.npz results/neon/raw_hollow_G502_front_low_v6_no_stairs.npz
```

**Prediction, written before the scan.** The true stair position (x = 7.78 m) ranks in the best 10 % of front positions, on the plain scan (`raw` or `same-everywhere part removed`).

**Kill line.** Dead if the true position is outside the best 20 %, or if a wrong comb (wrong start, run or rise) does as well or better.

**Reading the third case.** "Stair alone" (first scan minus second) cannot be had at a real house. If the search finds the stair there and not on the plain scan, the echo exists and the rest of the house hides it. If it fails there too, the low rows do not get enough from the steps.

Against it: the same search failed on the high front rows, my calculation puts step corners 10 to 20 dB under a block wall at rows 1.2 and 1.5, and a coated window (x 6.12 to 8.12 m, 1.0 to 2.2 m high) covers part of the stair front.
