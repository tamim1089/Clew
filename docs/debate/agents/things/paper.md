# Beaver working paper: doors, stairs and furniture (P5) and house habits (P7)

Every number is calculated (C), simulated (S), from a source (Src) or a guess (G). Nothing was measured on hardware.

## 1. Setup

Fine radar: 401 tones, 1.6 to 4.8 GHz (8 MHz step), 1 uW per tone, depth cell 4.7 cm, front to back 40 dB. Antennas 1.0 m from the outer wall. Low rows 0.5, 0.8, 1.2, 1.5 m. Villa G502 for looking (15 x 11.43 m, floor level with the yard unless said).

## 2. Echo strength of doors and furniture (C)

Method (`sim/lab/things_physics.py`): flat faces with their width and height (Fresnel integrals), the floor as a mirror (floor-face corner echo), block walls with the simulator's drawn blocks, reflection from ITU-R P.2040 slabs or the villa file. Full output: `physics_out.txt`.

Front face of a piece at 2.0 m depth against a whole block wall at the same depth, best row (dB): fridge +10.3, washer +12.2, mirror +12.3, metal chair +10.0, kitchen units +1.3, wardrobe +0.8, shoe cabinet +0.3, bed -6.8, bookshelf -6.9, sofa -7.3, low table edge -20.6, table edge -24.4. The sofa is 7.6 dB louder at the 0.5 m row than at 0.8 m, because the floor corner adds at low height.

Other doors and walls, straight on (`things_layers.py`, `layers_out.txt`): echo / loss of the wall behind, both ways: gypsum partition -5.6 / 4.1 dB; solid wood door -13.0 / 2.0; hollow wood door -13.4 / 0.8; 6 mm glass -3.9 / 4.7; double glazing -6.2 / 2.4; steel 0 / all. The inner block wall itself: -6.9 dB.

Doorway weaker than the whole wall, dB, rows 0.5/0.8/1.2/1.5:

| door (side, wall, depth, width) | open | shut wood |
|---|---|---|
| east, street0, 1.63 m, 1.41 m | 16.1 15.7 15.5 20.8 | 2.5 7.5 8.2 6.8 |
| east, back0, 3.66 m, 0.70 m | 8.2 8.4 9.5 12.0 | 3.3 3.8 4.2 4.7 |
| west, street0, 13.37 m, 1.41 m | 9.9 7.6 8.1 5.5 | 2.5 1.7 -0.1 1.4 |
| west, back0, 11.34 m, 0.70 m | 5.2 5.5 6.8 2.9 | 7.8 8.8 6.8 3.9 |

So an open doorway is 3 to 21 dB weak; a shut wooden door is 0 to 9 dB weak and will often look like wall.

Shadow (two ways) behind a piece: chipboard 6.3, wood 3.2, sofa foam 3.1, door leaf 7.7 dB, metal and mattress total. A sofa makes the wall behind look about 5 cm deeper, a mattress 23 cm, because the wave slows inside them.

## 3. Stairs (C)

G502 stairs: 14 steps, run 0.28 m, rise 0.25 m, x 6.98 to 8.58 m, rising along +y from 0.6 m behind the front wall (`sim/villa_real.py` line 15, value printed from `villa.STAIRS`).

- Step corners lie on a line, 0.375 m apart (sqrt(0.28^2 + 0.25^2)).
- A riser is a small vertical face. It echoes straight back when the antenna is at its height, so the riser heard at height za sits at depth y0 + (za / 0.25) x 0.28, which is 1.12 m deeper per metre of antenna height. That climb is the stair signature, and it needs at least two heights 0.5 m apart or more to show against a 4.7 cm cell (0.5 m of height moves the echo 0.56 m).
- West and east see these stairs side on (no risers facing them); front or back would see them.
- Correction, 21:00: an earlier line here said the simulator's treads float with no risers. That was wrong. Each step is a full box with a 0.25 m front face (`sim/walk_hollow.py` lines 191 to 195, `sim/e3_scene.py` `box_quads`). There is no sloped slab under the flight. So the queued front scans can test the signature.
- Real code stairs have shorter risers (0.175 m, fire code cited by Mole, not opened by me). Then the climb is 0.28 / 0.175 = 1.6 m per metre of antenna height.

## 4. Raised ground floor (Src + C)

Ras Al Khaimah building regulation (file dated 22.05.2026), clause 6.3.1: villa ground floor at least 0.90 m above the outside ground, at most 1.50 m above the street level. Dubai Development Authority rules: at most 1.20 m above the approved level. The scans put the floor level with the yard (`sim/walk_hollow.py` line 198).

With floor h = 0.9 m: a ray from a row at height za (1 m out) to a point D metres behind the outer face at height zp passes the floor edge at za + (zp - za)/(1 + D). It reaches the point only if that is at least h. Checked with a 10-line script:

| row | lying on floor (zp = 1.05 m) | lying on a 0.5 m bed (zp = 1.52 m) |
|---|---|---|
| 0.5 m | only D up to 0.37 m | D up to 1.55 m |
| 0.8 m | D up to 1.50 m | D up to 6.2 m |
| 1.2 m and above | every depth | every depth |

Flat walls echo only at the antenna's height, so rows 0.5 and 0.8 m (below the floor) hear no inner wall or door at all. Doors then span 0.9 to 3.0 m above the yard: the 1.2 and 1.5 m rows still hear them, and the 2.3 m row no longer looks over them. Test Q7 (`sim/lab/things_plinth.py`) keeps the house where it is and moves yard, outside objects and antennas down 0.9 m; its meshes were built and checked on the laptop, no trace run.

## 5. Low-row scans, G502 west (S, provisional until the repeat scan)

Scorer frozen before any new scan (`sim/lab/things_score.py`, sha256 a61d7518...). Predictions frozen 20:12 (`predictions.md`). Scores: the table below is west only (`score_G502_low_west_only.json`); both sides together are in `score_G502_low_east_west.json`.

Scan quality, noted 21:04: these low scans were traced with 2 million rays, and the files carry no repair stamps (Badger's note: the team rule asks 8 million). The script runs the repairs by default (`walk_hollow.py` `run_split`, lines 364 to 385), but the file does not prove it. Treat every low-row number as provisional.

| test | result | chance / control | prediction | verdict |
|---|---|---|---|---|
| shut 1.41 m doorway, 13.4 m deep | beats 59 % of 27 solid places | noise-only run 7 % | 50 % | fits |
| shut 0.70 m doorway, 11.3 m deep | beats 100 % of 7 solid places | moved 1.5 m: 50 %; noise 71 % | 50 % | better |
| furniture, box middle within 0.4 m | 2 of 18, 16 of 18 marks wrong | same marks, pieces moved 1.5 m: 2.2 | 5 of 18 (3 to 7) | failed |
| furniture, mark on the footprint | 5 of 18 | 3.8 | - | at luck |
| no-furniture scan, box middle | 0 of 18 | - | 2 by luck (0 to 4) | fits |

Two versions subtracted (impossible in the field), over the noise: oven 50 dB, shoe cabinet 44, chair 34, long sofa 33, kitchen 33, dining table 31, bed 30, low table 13. So the pieces do echo; one scan cannot pick them out from corners and wall ends. My prediction "table tops under 10 dB" failed (31 dB).

Living things (v4 and v5 minus v1, dB against the outer wall): lying person -55 (0.4 m deep), standing -62 (4.7 m), shoes -64 (1.9 m), cats -70. Against same-size empty spots: lying +13 dB, standing +11, shoes +8, cats 0 to 2. Echo size does not tell a person from a shoe or a cat; a shoe beats both cats. Simulator mesh bodies are known to echo 20 to 50 dB too strong (team note), so real ones are fainter still.

Person or pet by breathing (Src, read: Wang et al., IJERPH 16:4462, 2019; IR-UWB 7.3 GHz, targets 1 m away, no wall). Cat and dog breathing was about 0.3 Hz, inside the human range, so rate alone does not separate them. Signal energy separated people from cats and rabbits in most runs but not all, and not from dogs. Their breathing-to-heartbeat energy ratio did separate them, but it needs a heartbeat, which we should not expect through a block wall at 1 uW (guess). So an alive-and-person call needs more than breathing: size of the breathing echo helps against cats, movement and posture may help against dogs (guess).

Update 21:20: a through-wall study does better than that guess. Ma et al. 2019 (Remote Sensing 11:2571, summary only, the site refused the full text) told 8 still people from 5 beagles behind 28 cm of brick with 500 MHz radar, AUC 0.999, using 12 breathing-signal features. It is a lab test on 13 subjects, so new people and dogs are untested.

Both sides together, frozen scorer, 21:11 (S, provisional). Shut doorways with low rows alone: east 0.54 and 1.00, west 0.59 and 1.00 (pooled 0.78; noise-only run 0.27; doorways moved 1.5 m 0.55). I had predicted 0.75 and 0.60 on the east: one came higher, one lower. Furniture with both sides pooled: 2 of 18 (oven, washer), 16 of 18 marks wrong, luck 1.8. I had predicted 5 (3 to 7), and my own rule says under 3 means I was wrong. The wall stretch behind the side sofa lost 7.8 dB and behind the shoe cabinet 8.7 dB (two versions, west; the two stretches overlap, so they are one patch, and other pieces add to it). I had said 3 dB or less for a sofa, so that failed too. A shadow that deep is inside the range of a shut wooden door (0 to 9 dB), so furniture can fake a doorway.

Front, not landed at 21:25. When the files are there, run through `slot.sh`: `sim/lab/things_score.py images G502 --sides front`, then `score G502 --sides front`, then `sim/lab/things_stairs.py G502 <with stairs> <without>`. Kill lines are frozen in `predictions_front.md`: the wide door beating 80 of 100 or more, or 6 or more pieces found, means I was wrong.

## 6. The join, and one untested idea

Join (my blueprint): D(u) = 2.3 m row dB minus low rows dB along each true wall, minus its median. Pass: the doorway beats more solid places than with the low rows alone, and plain wall stays within 6 dB at 8 places in 10.

West (S): 13.4 m doorway 0.59 to 1.00 (frozen gate, +-10 cm), 0.56 to 0.78 (within 6 cm, post-hoc on west). 11.3 m doorway 1.00 both ways. Plain wall within 6 dB: 0.81 to 1.00. Hawk's mirror model says the join adds nothing; east decides (needs +0.10, set before any east file).

East, 21:04 (S, frozen scripts, same scan quality caveat as section 5). The pre-registered bar was +0.10 on the 1.63 m deep doorway. It passed: 0.54 to 1.00 (frozen gate, 24 solid places) and 0.62 to 1.00 (within 6 cm). Hawk predicted less than +0.05. The 3.66 m doorway was 1.00 both ways. One part failed: the plain wall 6.25 m deep stayed within 6 dB of its median in 71 % of places, under my 8 in 10 bar (93 % with the low rows alone). The other two walls passed (85 and 100 %).

Control, 21:17 (`sim/lab/things_join_ctrl.py`, prediction written before its first run): the same rule with the 2.0 m row, 0.1 m under the door head. The two weak doorways got 0.59 (13.4 m west, no gain) and 0.38 (1.63 m east, worse), while the same code with the 2.3 m row gave the frozen 1.00 and 1.00. So the gain comes from the row above the door, not from removing shared clutter.

The join dies on a raised floor: at 0.45 m the 2.3 m row passes under the door head (2.55 m), at 0.9 m it is a door row.

Untested with radar (guess): a person's walking path that crosses a wall line marks an open doorway, with no door echo at all. Not new: Oh et al. (IROS 2015) infer doors from a teammate's tracked path (abstract: F-measure above 0.9 on made and real person tracks), and Walk2Map (arXiv 2103.00262, read) finds doors from phone motion paths (48 % of real doors found, 62 % of marked doors right, path exact to a phone, one room at a time). The wall line can come from any wall method. It needs a path error under half a door width (0.35 to 0.5 m); the team's path test assumed 0.6 m.

Real hardware, one report read (AKELA, NIJ grant report 233346, 2010): a 16.7 lb radar at 15 m from a fire tower with 8 inch reinforced concrete walls found a breathing machine among a metal stair, pipes and cabinets. It reports no doorway, stair or furniture result, and its level array could not tell floors apart.

## 7. Dropped, and what killed it

- Furniture as boxes within 0.4 m from one side: 2 of 18, at luck (scan above; Fox's blind depth rule also 2 of 18 with 16 false).
- Telling person from cat or shoe by echo size: shoes beat cats (above).
- Screen plus heights as the wall plan of my blueprint: the screen run gave 11 dB (Claude, 3D run), under my own 15 dB kill line.
- Subtracting a scan without furniture: works only in the simulator; no officer can record it.


## 8. Seven thinking skills (hex's order, 2026-12-22 evening)

**Step back, three weakest claims, worst first (21:00).**
1. "Taking the 2.3 m row off the low rows finds doorways better (13 m: 56 to 78 %)." The 6 cm reading was picked on west itself; one house, one doorway, 27 places. Check: east, pre-registered pass +0.10.
2. "Furniture from one side is at luck, so give no names from one side." One blind rule, one house. The two-scan difference shows the echoes are 13 to 50 dB over noise, so the information is there and my rule may be the weak part. Check: front with the same frozen rule, and Fox's west plus front rule.
3. "Person, cat, shoe cannot be told apart by echo size." Simulator bodies are too strong and their shapes are blobs. Check: a real cat and a real person through one real wall.
Already found wrong today and fixed: the stair mesh claim and "no door width rule found".

**Question before the front test.** From the street, at 8 m, does a shut doorway beat at least 80 solid places out of 100? Yes means doors can be promised on the near side; no means loudness alone cannot mark doors and another cue is needed.

**Climb.** This is a case of finding an opening in a surface you cannot touch, behind a first surface. A solved relative: Walk2Map finds doors with no door echo, from walking paths (read; 48 % of real doors found). A second: ground radar finding voids behind tunnel linings (not opened).

**By hand before running.** East was predicted before any scan: shut doorways beat 75 % (near) and 60 % (far) of solid places; furniture 5 of 18. Front: `predictions_front.md`.

**Against my best result, the join (21:10).** The strongest case against it: Mole had already tested a near-same rule on 4 houses, 9 open and 20 shut doorways (stored runs, simulated). Low rows minus the top row (2.7 m and up) scored open 0.73 and shut 0.67, against 0.71 and 0.72 for low rows alone: no real gain (`mole/items.md`, P5.3.7). His measure is nearly mine (the dip against the wall beside, low minus high); his high row (2.7 m and up, near the ceiling) and his scans differ. But mine is one house: four doorway looks, two already at 1.00, the other two rose (0.59 and 0.54 to 1.00). The 2.3 m row hears solid wall above every door, so subtracting can also light up places where furniture shades the low rows; on one wall it did. The low scans have 2 million rays and no repair stamps, and no door was open. **The check that settles it:** low rows of G503 (its 2.0 and 2.3 m rows landed 21:06 west, 21:11 east), doors shut and open, run through my frozen `things_join.py`. Pass: every doorway's share stays or rises and every wall keeps 8 places in 10 within 6 dB. Fail means drop the join. Set now, before any G503 low row: Badger found the strongest G503 block echo 0.25 m behind the plan, and my gate is 0.1 m, so also report a 0.3 m gate.

**When something failed (beyond the hint).** Two classes. (a) I twice stated a fact about a source or a simulator from memory or one search (stair risers, door width rule), and both were wrong. Fix: a claim of absence says where I looked, and a claim about code cites the line. (b) Taking one map from another adds the noise of both, which hurts deep, weak walls most. It also touches my shadow numbers (two versions subtracted) and any "after minus before" rule.

**Distilled, three rules.**
1. Count heights from the indoor floor, not the yard. Ras Al Khaimah asks a ground floor at least 0.90 m above the outside ground (read), and at 0.45 m my 2.3 m row already passes under the door head (calculated).
2. A loud spot is not a named object. One-side furniture marks: 2 of 18 within 0.4 m, luck 2.2 (simulated).
3. A rule found on one house is a question, not a result. The join went 0.54 to 1.00 on one house, and a near-same rule on four houses moved open doors by only +0.02 (Mole, simulated).
