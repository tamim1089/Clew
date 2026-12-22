# Fox: can furniture be drawn from one west scan of G502?

## Prediction, written 20:36 before the per piece sums
- 2 to 4 of the 18 pieces stand above everything else at their depth. They will be close to the west wall (side sofa, bookshelf, long sofa) or metal near that side.
- Nothing behind an inner wall stands out.
- Verdict: at best "something solid stands here", for near pieces. No kind can be named.
- Seen before predicting: my earlier band totals (removing furniture changes the west scan by -46 dB at 1.3 to 2 m), and Beaver's 2 of 18.

## Result
**Only "something solid stands here" can be drawn, and only for some pieces with no inner wall in front. No kind can be named.** All levels are dB against the outer wall echo. Simulated, G502 west, one scan, rows 0.5 to 1.5 m, 1 microwatt noise. Provisional until the repeat scan (low_e_again).

A piece counts as seen when its own echo (v1 minus v2) is what makes the bright spot, and that spot beats every same-size patch at the same depth that holds no furniture.

| piece | material | wide x high, m | behind outer wall, m | inner wall in front | own echo | spot in one scan | loudest other patch there | verdict |
|---|---|---|---|---|---|---|---|---|
| sofa_long | sofa | 0.9 x 0.8 | 1.3 | no | -41 | -41 | -53 | clear, 12 dB over |
| bookshelf | wood | 0.3 x 2.0 | 5.9 | no | -46 | -46 | -58 | clear, 12 dB over |
| dining_table | wood | 1.1 x 0.8 | 1.4 | no | -42 | -43 | -52 | clear, 9 dB over |
| mirror_4 | metal | 1.2 x 2.0 | 8.7 | no | -32 | -33 | -38 | thin, 5 dB |
| oven | metal | 0.6 x 0.9 | 0.5 | no | -24 | -24 | -28 | thin, 4 dB |
| chair_1 | wood | 0.4 x 0.85 | 1.7 | no | -42 | -43 | -45 | thin, 2 dB |
| kitchen base and wall units (one spot) | chipboard | 0.6 x 2.15 | 6.2 | no | -45 | -44 | -46 | thin, 2 dB |
| shoe_cabinet | chipboard | 0.9 x 1.1 | 0.2 | no | -33 | -33 | -27 | no, lost in outer wall leftovers |
| bed_down | mattress | 1.4 x 0.5 | 0.2 | no | -44 | -45 | -27 | no, same |
| tv_unit | wood | 1.7 x 0.5 | 0.1 | no | -48 | -44 | -27 | no, same |
| chair_0 | wood | 0.4 x 0.85 | 2.6 | no | -47 | -46 | -11 | no, something far louder at that depth |
| low_table | wood | 1.3 x 0.45 | 5.2 | no | -63 | -21 | -23 | no, the spot is a wall, not the table |
| fridge | metal | 0.8 x 1.8 | 13.5 | g_y_street0 | -44 | -43 | -35 | no |
| wardrobe | chipboard | 1.5 x 2.2 | 14.3 | g_y_street0 | -62 | -63 | -64 | no, the empty house is as bright there (-61) |
| sofa_side | sofa | 0.9 x 0.8 | 11.0 | g_y_step | -71 | -54 | -46 | no |
| chair_metal | metal | 0.4 x 0.9 | 12.2 | g_y_step | -74 | -69 | -60 | no |
| washer | metal | 0.6 x 0.85 | 14.3 | g_y_back0 | -93 | -65 | -64 | no |

- 18 boxes: 3 clear, 5 thin (4 spots), 10 not. All 5 behind an inner wall fail.
- Why no kind: the levels overlap. Wood -42 and -46, sofa -41, chipboard -45. Metal is louder (-24, -32) but both metal winners could also be a wall leftover of that strength.
- My prediction: count about right (3 clear). "Near the west wall" was wrong: pieces within 0.5 m of it mostly drown in the outer wall's own leftovers.
- This is kinder than the field. The test knows where each piece is and compares only at that depth. A finder that must choose over the whole picture gets 2 of 18 (Beaver, luck 2.2). The gap says the next gain is in choosing marks depth by depth, not in more signal.
- Scatter: v4 minus v1 away from the people is -58 to -123 by depth, under the winners' own echoes.
- One villa, one side, not tuned on a second one. East side not done here.

Scripts: sim/lab/fox_furnpix.py (focusing, Beaver's focuser unchanged), sim/lab/fox_furnstat.py (table).

## Blind rule, depth by depth

### Rule and prediction, written 20:41 before the first run
- Input: Beaver's cached picture of v1_base with the same-everywhere part removed. No list of places, no empty house.
- At each depth, lift = patch power over the median of all patches at that depth. A mark is a local peak (0.5 m along, 0.35 m deep) with lift of 15 dB or more, at least 0.4 m behind the outer face.
- A mark whose bright run along the wall (within 6 dB of its peak) is longer than 1.5 m is dropped as a wall. At most 18 marks, strongest lift first.
- Prediction: 3 of 18 found (range 2 to 5), more false marks than found pieces. It fails the kill line.
- Not blind in design: I saw the per piece table of this same scan before writing the rule. Only the east side scans would be a fair test.

### Result of the single run: fails, not frozen for the east side
Scored with Beaver's frozen matching (sim/lab/things_score.py), G502 west, v1_base, simulated.

| measure | found of 18 | false marks of 18 | luck |
|---|---|---|---|
| box middle within 0.4 m (the headline score) | 2 | 16 | 1.5 |
| face on the footprint (looser) | 6 | 12 | 3.5 |

- Kill line (under 5 found, or more false than found): failed on both counts. Beaver's rule also scores 2 of 18.
- My "next gain" claim did not hold.
- Where the false marks sit: the strongest ones are at the two ends of the house (0.0 and 11.4 m along), and several at 5.4 to 5.5 m depth. Corners and wall ends make short bright spots, so the long-mark filter lets them through. That is a reading of this one run; I did not retune.
- Script: sim/lab/fox_furnblind.py, sha256 30e4ed307dfa36c7807dfd796a77e4f1c6de2a2dc992081c8cb600bb8f18ba28.

### The 5 pieces behind an inner wall
Yes, each has a side with no inner wall in front (scene geometry): wardrobe from east (0.2 m) and front (1.6 m); fridge from east (0.8 m) and front (1.9 m); washer from back (0.1 m) and east (0.2 m); side sofa and metal chair from the front (7.0 and 6.3 m, deep, so likely faint).

## Two sides that must agree, west and east

### Geometry first (before any east data), 20:46
No piece of the 18 is open to both west and east. Each has an inner wall in front from one of the two. So the kill line (fewer than 4 of the pieces open to both sides) cannot be met on G502: there are none. A block wall costs 10 to 15 dB each way, and on the west scan no piece behind one stood out.

### Rule and prediction, written before the proof run
- Marks on each side: the depth by depth rule above (lift 15 dB, 0.4 m or more behind the face, runs over 1.5 m dropped), plus marks within 0.5 m of the house ends along the wall are dropped as corners.
- Pair: the two marks are within 0.4 m of each other along the wall, and size = house width minus west depth minus east depth is 0.2 to 3.0 m. Strongest pairs first, each mark used once.
- Found: the middle of the pair within 0.4 m of a piece's middle. Luck: same pairs, pieces moved 1.5 m, four ways.
- Prediction on the real east scan: 0 or 1 piece found, more false pairs than true. It fails.

### Proof run of the scorer (simulated and made up)
| input | marks west+east | pairs | true | false | luck |
|---|---|---|---|---|---|
| both sides made up, walls ignored (does the code work) | 17+19 | 11 | 8 | 3 | 0.2 |
| both sides made up, inner walls hide | 13+6 | 3 | 0 | 3 | 0.2 |
| real west scan + made-up east | 19+6 | 1 | 0 | 1 | 0.0 |

- East marks placed at random against the real west marks give 1.3 pairs on average, 0.23 of them on a piece (200 draws).
- The code pairs and measures size (median error 0.02 m on made-up data). Even with nothing hidden it finds only 8 of 18.
- The made-up east is built from the answer, so it says nothing about the real east scan.

### Verdict: west plus east is dead on G502 before the data lands
0 pieces are open to both, so the kill line is already hit. Do not wait for the east scan for this rule.

Pieces open to two sides, by pair (scene geometry, inner walls only): west+east 0, front+back 0, west+front 6 (bed, bookshelf, dining table, two chairs, oven), west+back 7 (two kitchen units, long sofa, tv unit, low table, shoe cabinet, mirror), east+front 2 (wardrobe, fridge), east+back 1 (washer). 16 of 18 are open to some pair; side sofa and metal chair only to the front.

Opposite sides fail because an inner wall crosses each line through the house. Two neighbouring sides do share pieces. There the two marks sit on two different faces, so width and depth of the piece could both be read. That needs a new rule and a front or back low-row scan; neither exists yet.
6a4c6f345167fbb782aad6e87bd515f5c62769ff388a4884f8128f87f4f12806  sim/lab/fox_furnpair.py

## Two neighbouring sides, west and front

### Rule, prediction and kill line, written 20:49, before any front low scan is on this laptop
- West gives a depth x, front gives a depth y. They cross at (x, y), which should be the near corner of the piece.

| piece | crossing should be at (from west wall, from front wall), m | width x by depth y, m |
|---|---|---|
| bed_down | 0.19, 3.12 | 2.06 x 1.37 |
| bookshelf | 5.88, 5.08 | 1.75 x 0.35 |
| dining_table | 1.39, 1.44 | 2.00 x 1.07 |
| chair_0 | 2.61, 1.14 | 0.44 x 0.45 |
| chair_1 | 1.73, 1.14 | 0.44 x 0.45 |
| oven | 0.53, 4.86 | 0.59 x 0.60 |

- Marks per side: the depth by depth rule (lift 15 dB, 0.4 m or more behind the face, runs over 1.5 m dropped), nothing within 0.5 m of a house corner, at most 18.
- A piece shows each face at its middle, so each mark sits half a size past the other side's depth. Pair only if both of these offsets are 0.1 to 1.5 m. A wall end, a pole or a corner is one point, both offsets are zero, so it is thrown out. This needs no inner wall plan, only the outline.
- Strongest pairs first, each mark once. Found: crossing within 0.4 m of the true near corner.
- Kill line: fewer than 3 of the 6 found, or more false crossings than true ones.
- Prediction: 1 found (range 0 to 2), 5 or more false. It fails. The bed starts 0.19 m from the west wall, under the 0.4 m floor, so it is lost already.

### Proof on made-up scans and chance, then frozen at 20:49
| input | marks west+front | crossings | true (of the six) | false |
|---|---|---|---|---|
| both made up, walls ignored | 17+12 | 6 | 5 (3) | 1 |
| both made up, inner walls hide | 13+10 | 3 | 3 (3) | 0 |

- Chance with 18 random marks per side (2000 draws): 3.0 crossings, 0.10 on any piece, 0.05 on one of the six.
- Even on clean made-up data the rule reaches only 3 of the 6, the kill line itself: the bed is under the 0.4 m floor, and the dining table and bookshelf faces are longer than 1.5 m, so they are dropped as walls. I did not change the rule.
- Frozen: sim/lab/fox_furncross.py, sha256 535af312e00e4161d79b130c5f9d9664d6ccf0b2e8fef07ff8c7710b905b93bc.
- The real front file is not here yet, so no real run. When it lands, run once:

```
d=$(mktemp -d); for s in west front; do for k in 0 1 2 3; do /home/hex/ai-bridge/slot.sh .venv/bin/python sim/lab/fox_furncross.py focus $s $k $d; done; done; /home/hex/ai-bridge/slot.sh .venv/bin/python sim/lab/fox_furncross.py pair $d
```

## The question after "where is it bright?": how high does the bright spot go?

### Hand calculation and kill line, written 20:56, before reading any row level
- A standing face sends the echo straight back only to a row whose height lies on the face. Above the top it fades. Depth cannot say where the top is.
- The fade is a knife edge: v = (row height - top) x 2 / sqrt(wavelength x distance). For the long sofa (top 0.8 m, distance 2.3 m, 3.2 GHz) the rows 0.5, 0.8, 1.2, 1.5, 2.0, 2.3 give about +1, -6, -18, -23, -28, -30 dB against a full face.
- So a top is readable to about one Fresnel step, sqrt(wavelength x distance / 4) = 0.23 m here. A table at 0.76 m and a sofa at 0.8 m cannot be told apart by height. A table is a thin edge, so it should only be weaker.
- Rule: for each spot, level per row (same-height pairs only, against the outer wall in that row). Fit the top height H that best matches the knife edge shape (free strength, floor at -25 dB). H under 1.3 m: low. 1.3 to 2.6 m: tall. Over 2.6 m: wall.
- Named beforehand, all with no inner wall in front from the west: low: long sofa, oven, chair_1. Tall: bookshelf, mirror_4. Wall: the free piece of g_y_step, 7.45 to 7.95 m along. Table (reported apart): dining table.
- Rows 0.5 to 1.5 from west_low_v1_base, rows 2.0 and 2.3 from west_d100_noext (same house, traced earlier, yard removed). The places are known to the test. This asks only whether height carries the class.
- Kill line: fewer than 5 of the 6 in the right class.
- Prediction: 3 of 6. It fails, mostly because other echoes share the spot.

### Result, one run: fails the kill line (4 of 6, needed 5)
Level per row against the outer wall in that row, dB, simulated. Script: sim/lab/fox_furnheight.py.

| spot | true top, m | 0.5 | 0.8 | 1.2 | 1.5 | 2.0 | 2.3 | fitted top, m | read as |
|---|---|---|---|---|---|---|---|---|---|
| long sofa | 0.80 | -37 | -39 | -51 | -57 | -56 | -47 | 0.50 | low, right |
| chair_1 | 0.85 | -39 | -40 | -49 | -52 | -61 | -65 | 1.15 | low, right |
| oven | 0.90 | -19 | -17 | -20 | -24 | -24 | -25 | 2.35 | tall, wrong |
| bookshelf | 2.00 | -59 | -59 | -45 | -46 | -55 | -64 | 2.10 | tall, right but poor fit (5.3 dB) |
| mirror on a wall | 2.00 | -39 | -34 | -34 | -29 | -37 | -36 | 3.00 | wall, wrong |
| wall piece | 3.50 | -40 | -39 | -35 | -36 | -37 | -37 | 2.65 | wall, right |
| dining table | 0.76 | -43 | -39 | -46 | -53 | -56 | -46 | 0.40 | low |

- What height says that depth cannot: whether the thing stops. Sofa and chair fall 17 to 21 dB from the 0.8 row to the 2.0 row (the hand figure was 22). The wall stays within 5 dB over all six rows.
- Where it fails: 0.5 m behind the outer wall the profile is the outer wall's leftovers (oven). A mirror hanging on a wall reads as the wall.
- Strongest case against even the 4: the places were given, one villa, the two high rows come from another scan, and the bookshelf profile does not look like a 2 m face. Settle it with a second villa and all six rows in one scan.

### The thinking, short
- Three weakest claims before this: "something solid can be drawn" (needed the place); the three clear pieces (11 to 24 comparison patches, one villa); the front rule (its ceiling is 3 of 6).
- The question that changes the build: does a spot's level fall with row height? If yes on a second villa, keep high rows and never average rows.
- A case of: finding the top edge of a reflector from antennas at several heights. Relative: radar tomography does this with a height aperture (from memory, not opened).
- Class of mistake: we averaged or took the best over rows before asking anything. Beaver's scorer and my three rules all did.
- Rules, from one villa: (1) keep rows apart: low things fall 17 to 21 dB, the wall 5 at most; (2) height step is about 0.23 m at 2.3 m, so table and sofa stay the same; (3) within 0.5 m of the outer wall do not read a class (oven flat at -17 to -25).
- Front rule: the front low file is not here yet. Not run.

## Frozen smaller claim: "goes up to 2 m" or "stops below 2 m" (G503 west)

Frozen 20:57. Code: sim/lab/fox_furnstop.py, sha256 a2e2230ad495ab2facca39f9c67a06af3d237fb4ea82a6050fcd75f97ed1cef6. No G503 scan has been read (only the scene geometry).
- Places are given. Rows stay apart. drop = the stronger of rows 0.5 and 0.8 minus row 2.0, each against the outer wall in its row. One threshold: 10 dB or more means "stops below 2 m".
- The threshold was picked after seeing G502 (it gets 6 of 7 spots there, oven wrong). Only G503 tests it.
- Read: open to the west and 0.6 m or more behind the outer wall (the G502 oven rule).

| open to west on G503 | top, m | true class |
|---|---|---|
| walls g_y_street2 (x 5.3), g_y_street1 (7.15), g_y_back2 (4.1), g_y_bath0a (8.3) | full | goes up |
| wardrobe (x 0.9) | 2.20 | goes up |
| bed_down (x 0.8), sofa_long (1.0), tv_unit (1.8), chair_metal (4.0) | 0.5 to 0.9 | stops |
| fridge (x 3.25) | 1.80 | stops (close call) |
| tv_5 (x 4.0) | 1.65 | stops |

Not open or not read: the other 14 pieces (behind inner walls) and walls g_y_hallend, g_y_back0, g_y_street0, g_y_back1.

- Prediction: 8 of 11 right. Walls and wardrobe 4 of 5, the rest 4 of 6. Fridge and the bed near the outer wall are the likely misses.
- Kill line: the mean of the two class shares is under 0.75, or either class is at half or less.
- Run when both files exist: /home/hex/ai-bridge/slot.sh .venv/bin/python sim/lab/fox_furnstop.py run G503
- Limit: both scans are traced without the yard. A field scan has the yard in the same spots.

## Could the same sign clean the wall map? (hand calculation, for Crane)
Partly, and it needs a row well above the thing that fades.
- Mirrored garden wall (1.96 m high, seen as a wall 2.08 m inside on G502 east): it stops at its real top. By knife edge it is about -7 dB at the 2.0 row and -16 dB at the 2.3 row. So 2.0 m is not enough, 2.3 m or higher is. Otter measured 12 dB from 2.0 to 2.3 (simulated); my hand figure for that step is 9 dB.
- Mirrored neighbour (7 m high): goes up like a real wall (-36 to -30 dB, Otter). The sign cannot remove it.
- Furniture that draws a wall mark: stops, so it goes.
- A doorway is the reverse: quiet low, loud above 2.1 m. Crane saw this. Do not delete those.

## Blind flat boxes for low furniture (sim/lab/fox_box.py)

### Rule, written 21:06 before the first practice run
- Rows 0.5 and 0.8 m propose a spot: local peak above one limit, against the outer wall in its row, at least 0.6 m behind it.
- A fall of 10 dB or more to the 2.0 m row confirms "stops below 2 m".
- A spot within 0.3 m along and 0.25 m in depth of a wall mark of Crane's (crane_factory.py, frozen limit -32.5 dB, high rows) is a wall.
- A box is a front edge and a width, no name. Right: front within 0.3 m of a true piece's near face and the box middle within the piece's width (0.2 m spare). One piece counts once.
- Practice: G502 west and east. The limit is chosen there. High rows come from the d100 scans with the yard removed.

### Practice on G502 west and east (simulated, blind, places not given)
| limit, dB | peaks only: right / wrong | with the fall: right / wrong |
|---|---|---|
| -55 | 11 / 45 | 5 / 12 |
| -50 | 10 / 35 | 5 / 11 |
| -45 | 9 / 27 | 4 / 9 |
| -40 | 6 / 20 | 3 / 6 |

- The fall throws out most of the wrong boxes: 67 to 73 percent of them. It also throws out about half of the right ones.
- At no limit are right boxes more than wrong ones. At -40 dB: 9 boxes, 3 right (long sofa, one metal chair by the table, oven), 6 wrong. Same count by luck: 0.5.
- Crane's wall marks changed nothing: no confirmed spot sat on one.
- Not to be set beside the earlier 2 of 18: this run has two sides, rows kept apart, and a looser match (front within 0.3 m).

### Frozen 21:17: limit -40 dB, before any G503 low row is on this laptop
- sim/lab/fox_box.py, sha256 767ade864a3085bcbb9446e72f3d8e7ead0ae06ac627d651d8bd0d3d7b17780e. It calls sim/lab/crane_factory.py (limit -32.5 dB) for the wall marks.
- Prediction for G503 west and east together: 8 boxes (range 5 to 14), 2 right, 6 wrong. It fails.
- Kill line: more wrong boxes than right ones.
- Run when the four files exist (G503 west and east, low_v1_base and d100_noext_fb40):

```
d=$(mktemp -d); for s in west east; do /home/hex/ai-bridge/slot.sh .venv/bin/python sim/lab/fox_box.py pict G503 $s $d; done; /home/hex/ai-bridge/slot.sh .venv/bin/python -W ignore sim/lab/fox_box.py run G503 $d
```

## Verdicts on G503, run once each (22:50, all simulated, no yard)

Frozen hashes checked before the runs (fox_furnstop.py a2e2230a..., fox_box.py 767ade86...).

| rule | my line | result | verdict | my prediction |
|---|---|---|---|---|
| goes up to 2 m or stops below 2 m, places given | mean of the two class shares 0.75 or more, each class over half | walls and wardrobe 5 of 5, pieces 4 of 6, mean 0.83 | passes | 8 of 11; got 9 |
| blind flat boxes, G503 west and east | more right boxes than wrong | 11 boxes, 7 right, 4 wrong, 7 of 20 pieces, shifted-house luck 0.8 | passes | 2 right, 6 wrong, fails; I was wrong |

- Missed in the first rule: bed_down (flat at -33 to -34 dB in all three rows) and tv_5 (drop 7 dB, line is 10). I had named bed and fridge; the fridge was right.
- Right boxes: bed_down, sofa_long, dining_table, chair_3, tv_unit, fridge, chair_metal. A box is a front edge and a width. It has no name and no back edge.
- Two of the 4 wrong boxes are 0.00 to 0.08 m wide at the very start of the side, at -10 dB (the side wall's own corner, my reading). The other two are not diagnosed.
- This is one house. On practice G502 the same rule gave 3 right of 6, so 7 of 11 is not yet a rate to quote.

PRACTICE, not a score (sim/lab/fox_box_marks.py): with the wall marks of claude_wall_rule.py (169 marks, -34.0 dB) the result is the same, 11 boxes, 7 right, 4 wrong. With no wall marks at all, 12 boxes, 7 right, 5 wrong.

## Furniture that could pass for a doorway (geometry only, not measured)

A piece under 2.1 m against an inner wall, on the radar's side, can weaken that wall in the low rows while the high rows still draw it. Metal ones matter most.

| house | piece | wall line x (m) | along (m) | top (m) | heard from |
|---|---|---|---|---|---|
| G502 | fridge | 13.37 | 1.89-2.73 | 1.80 | east |
| G502 | mirror_4 | 8.75 | 6.13-7.33 | 2.00 | west |
| G503 | fridge | 4.09 | 9.03-9.91 | 1.80 | west |
| G503 | tv_5 (0.9 to 1.65 m high) | 4.09 | 7.11-8.41 | 1.65 | west |
| G503 | tv_2 (0.9 to 1.65 m high) | 8.30 | 5.43-6.73 | 1.65 | east |
| G503 | shoe_cabinet | 12.21 | 9.69-10.52 | 1.10 | west |

None of these has a true door within 0.5 m. Falsifier: at these stretches the low rows are no weaker than along the rest of the same wall.

## Predictions for G504 and G501, written 22:51, before any 1.0 m low scan of either exists

From G502 (3 of 6 right) and G503 (7 of 11 right) together. fox_box.py and fox_furnstop.py stay frozen. I saw a short list of G504 pieces near walls tonight while listing door look-alikes; it changes no rule.

| test | G504 | G501 |
|---|---|---|
| fox_box.py, west and east | 10 boxes (6 to 14), 5 right, 5 wrong; passes with 45 % | 10 boxes (6 to 14), 5 right, 5 wrong; passes with 45 % |
| fox_furnstop.py, west | mean of class shares 0.78; passes with 60 % | 0.78; passes with 60 % |

Correction 22:52, still before any G504 or G501 low scan: the frozen rule on today's G502 files gives 3 right of 9, not 3 of 6 (the east low file was written again at 20:58, after my practice). With G503 that is 10 of 20. So for version 1 on G504 and on G501: 10 boxes, 4 right, 6 wrong, passes with 35 %.

## Wrong boxes on G503, diagnosed 22:53 (practice)

| box | what is there | cause |
|---|---|---|
| west, 0.00 m along, -10 dB | nothing | end of the side, where the other outer wall stands (my reading) |
| east, 0.00 to 0.08 m along, -10 dB | nothing | same |
| east, 7.28-7.84 m, 2.00 m deep, -35 dB | dining table and chair_3 | a second box on furniture already boxed, 0.37 m behind its face |
| east, 1.44-1.68 m, 2.55 m deep, -38 dB | nothing within 2 m | not explained; 2 dB over the limit |

## Version 2 (sim/lab/fox_box2.py, sha256 deecdcf0acefc2c6...), frozen before any G504 or G501 low scan

Drops a box under 0.2 m wide or reaching within 0.1 m of either end of the side. Set on G502 and G503, so these are practice numbers: G502 3 right of 5 (was 3 of 9), G503 7 of 9 (was 7 of 11). No right box lost. Both versions run side by side.

## What a box is (sim/lab/fox_name.py, sha256 1956df3dac7deb46..., rule made on these boxes, so practice)

Three classes: tall (lit up to 1.2 m or higher), low and 0.7 m or wider, low and narrower. No names: bed, sofa and wardrobe cannot be told apart (one bed, no wardrobe boxed; a sofa seen from its end is under 1 m wide).

| right boxes on G502 and G503 | 10 |
|---|---|
| class right | 7 (calling all "low and wide" gets 5) |
| two narrow boxes scored as dining table; chairs stand there | 2 |
| wrong: oven called tall | 1 |
| width within 0.17 m of the true width along the wall | 8 (the other 2 are the table or chair pair) |
| highest lit row at the true height (nearest of 0.5 or 0.8 m) on low pieces | 8 of 9, oven wrong |

"Tall" is weak: 3 of the 5 tall boxes on both houses are wrong or misread (nothing 3, oven 1, fridge right).

## Version 2 and class predictions for G504 and G501, written 22:53, neither low scan home

fox_box2.py: 8 boxes (5 to 12), 4 right, 4 wrong; more right than wrong with 50 %. fox_name.py: class right on 6 of 10 right boxes.

## Furniture from 20 m (FAR.md), written 22:58, no far file landed

By hand (sim/lab/fox_farsums.py, calculated; 1 microwatt; piece 5 m inside the house; through the outer block and the 2 m garden wall):

| piece | over noise, antenna 2.5 m / 5.25 m | against the outer wall |
|---|---|---|
| fridge | 16 / 23 dB | -66 / -60 dB |
| bed, sofa | 13 / 20 dB | -70 / -63 dB |
| open metal shelf | 11 / 17 dB | -72 / -65 dB |
| wooden wardrobe | 7 / 14 dB | -76 / -69 dB |
| table on metal legs | 3 / 10 dB | -80 / -73 dB |

My box rule keeps spots within 40 dB of the outer wall, so all of these are 20 to 40 dB under it. The garden wall is in the line to the foot of each piece even from 6.0 m (the line is 1.65 m high there). A face lower than the antenna gives no mirror echo back; it answers by its corner with the floor, or by edges. The sum assumes 1 m of free floor in front of the piece and takes no account of clutter.

## Frozen for the far files: sim/lab/fox_far.py, sha256 06b0ccf7f5209d38...

Predictions, G502 west and east:

| file | boxes | right | wrong | verdict |
|---|---|---|---|---|
| far20_pole | 8 (0 to 25) | 0 (0 to 2) | the rest | fails, 95 % |
| far20_drone | 8 (0 to 25) | 0 (0 to 2) | the rest | fails, 90 % |
| far20_low | 8 (0 to 25) | 0 (0 to 2) | the rest | fails, 95 % |

## From 8 and 10 m the answer changes (floor corners), 23:02, no high file landed

The level-look table above counts only what a face sends straight back or by a weak corner at 5 degrees. From 8 to 10 m the floor-and-face corner is much stronger (sim/lab/fox_highsums.py, calculated, 1 microwatt, piece 5 m inside, outer block in the way, clutter not counted):

| from 10 m, tile floor, dB over noise | vertical polarisation (as simulated) | horizontal |
|---|---|---|
| fridge front | 26 | 47 |
| washer | 22 | 44 |
| wooden wardrobe | 15 | 38 |
| bed or sofa front | 6 | 29 |
| inner wall with its floor | 29 | 51 |
| second inner wall | 12 | 30 |

- 25 milliwatts adds 44 dB to every number.
- The facade's corner with the garden floor is 9 to 30 dB stronger than the pieces (vertical), but it sits 4.6 m nearer in slant range, where the window's side lobes are far below the noise.
- From 8 m the garden wall still stands in the floor leg (12 dB); from 10 m it does not.
- Vertical polarisation on tile is near the angle where the floor reflects least. Horizontal polarisation gains 17 to 23 dB at 10 m. The sim uses vertical.

sim/lab/fox_drone.py frozen, sha256 578875fd8db43c72... Predictions, G502 west and east, far20_high: 15 boxes (3 to 40), 3 right (0 to 6); more right than wrong with 15 %; at least one true inner wall drawn as a corner line within 0.3 m with 70 %.

## fox_far.py on G502 west pole, 23:06, run once (east not home)

368 boxes, 8 right, 360 wrong; the same count on a shifted house is 9.8. It finds nothing: predicted 0 right (0 to 2) by skill, and 8 is chance. The level-look reference (the outer wall at antenna height) is so weak from 20 m that almost every spot passes; spots behind the wall reach 18 dB above it.

## fox_drone.py on G502 front, far20_high, run once (23:27; west not home at 23:26)

0 boxes of 18 pieces and no wall corner line. Predicted 15 boxes, 3 right: wrong. The rule asks a spot to stand 10 dB above the middle level of its own depth; the most any spot does is 4.4 dB (practice look, after the score). The picture is lines along the side at 3.0, 4.8, 6.5 and 9.7 m, which are not the true walls at 5.55, 8.03 and 10.46 m. So from one side the sum (corners above noise) does not turn into pieces: the noise was never the limit, the other echoes are.

Horizontal twin, not run, not tested: no file changes, only POL=H in front of the command (sim/walk_hollow.py line 277 reads it). Queue line:
far_502_w_high_h | 60 | /content/clew | POL=H ROWS=8,10 NEON_RAYS=8000000 python3 -u sim/lab/claude_far_card.py G502 west 20 far20_high_h
Why: looking down 20 degrees is close to the floor's Brewster angle (23 degrees above the floor for concrete), where vertical polarisation hardly reflects off the floor.

## New road from 20 m: a shadow on the wall line, written 23:40 before looking

A wall echo runs level at the antenna height. A piece in front of the wall can only dim it if the piece reaches that height. So:
- from a pole (2.3 to 2.8 m) no piece under 2.2 m can throw a shadow;
- from 1.2 to 1.5 m, through the garden wall, a fridge, wardrobe or bookshelf could, but a shut or open door dips the same way; only a shadow that slides along the wall as the walk moves is furniture.

Test now, G502 front pole, the wall at 5.55 m (x 0 to 8.75, no doors), bookshelf 2.0 m high standing 0.12 m in front of it at x 5.88 to 7.63.
Predictions: the wall line stands 6 dB or more over the levels at 4.3 and 6.8 m: 35 %. If it does, the bookshelf stretch is within 3 dB of the rest (no shadow from above): 80 %.

## Bug found 23:41: my 20 m scores before this line are void

things_score.focus_column does not wrap the 18.74 m range repeat. From 20 m the round trip is over 37.5 m, so every pixel read the same last bin. Void: fox_far on west pole (368 boxes) and fox_drone on front high (0 boxes). Fixed copies with only that change: fox_far_w.py, fox_drone_w.py, fox_drone_side_w.py, fox_shadow_w.py. The frozen originals are unchanged. 1.0 m results are not affected (paths under 37.5 m). The reruns below are not blind first runs, but no rule or prediction changed.

| rerun (G502, simulated) | result | prediction | 
|---|---|---|
| fox_far_w, west pole | 184 boxes, 11 right, shifted house 6.5 | 0 right; no use as a detector |
| fox_drone_w, front, 8 and 10 m | 25 boxes, 1 right, shifted house 1.2, no wall corner line | 15 boxes, 3 right: fails |
| shadow test, front pole: wall at 5.55 m over its neighbours | +18 dB (2.3 m), +15 dB (2.8 m) | 35 % chance, it happened |
| bookshelf stretch against the rest of that wall | -5.2 dB (2.3 m), -1.5 dB (2.8 m); the rest runs -3 to +4 | within 3 dB at 80 %: missed at 2.3 m |
| same wall from 8 and 10 m | not seen (-10 to -1 dB against its neighbours) | |

Reading: from a pole the wall line is readable at 5.55 m. A 2.0 m bookshelf dims it by 5 dB from 2.3 m and hardly from 2.8 m, which fits a ray just skimming the top, but it is one piece and barely outside the wall's own ups and downs. Next test on aimed or low files (1.2 to 1.5 m, through the garden wall): the fridge and bookshelf must dim the line, and the dim patch must slide along the wall when only the left or only the right half of the walk is used (a door's patch does not slide).

Rows: the twelve Gecko flagged are corrected in items.md. H against V: I accept Lynx's sum (no H scan).
