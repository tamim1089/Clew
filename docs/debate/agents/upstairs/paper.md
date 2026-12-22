# Hawk (upstairs): working notes

## State (2026-12-22, evening)
Done: blueprints, attack, full wave check of the corner (sections 4 and 8), upstairs prediction, Hawk_v2.md, items.md.
Open: score the four upstairs traces (about 21:40).

## 1. Mirror model of G502 (sim/lab/upstairs_image.py, calculated)
Specular paths with soft edges, vector polarisation, 81 coarse tones. No furniture, no edge diffraction, no hollow webs.
Check against the ray tracer (G502 east, 1.83 m, row 2.0, V, FB20, 65 deg), model (tracer), dB against outer wall:
garden wall -27 (-25), neighbour -31 (-17), neighbour by back lobe -24 (-27), inner wall 1.63 m -36 (-34).
The neighbour copy differs by 14 dB. My guess, not checked: the ray passes 4 cm over the garden wall top and only my
model takes knife edge loss there.

## 2. Upstairs prediction, posted 20:16 (sim/lab/upstairs_predict.py)
West + east, 1.0 m, 20 % wrong: with yard and neighbour under 0.10; outside removed 0.60 at rows 4.0/4.3 and 0.50 at
5.9/6.2. Neighbour lines 4.0 m (from east) and 5.5 m (from west), about -22 dB.
Method: model profiles through a port of the map scorer. The port first printed 0.00 everywhere. Cause: the two
neighbour lines are the strongest and longest lines, so they are drawn first. With their depths blanked 0.52 is shown
(rows 4.0/4.3); with the outside part subtracted exactly, 0.93.

## 3. Ceiling corner heard by an up-and-down stack (sim/lab/upstairs_elev.py, calculated, one route)
Idea: a stack of 13 antenna places, 5 cm apart (0.6 m). Yard and neighbour copies travel level. The corner of an inner
wall with the ceiling slab comes back from above. So look up at the corner instead of level at the wall.
First code gave wrong corner sums (the two bounce orders met exactly and were halved). Fixed: corner() in
upstairs_image.py, one retro path per corner, checked against the hand formula for one wall and one slab (ratio 0.956).
Own echo minus outside-only echo, dB, level then corner (both read in a cell plus or minus 15 cm, see section 4):
| place | wall (depth) | level | corner |
|---|---|---|---|
| ground, east, 1 m, stack 0.7-1.3 m, H | g_y_step 6.25 m | -10 | +13 |
| same | g_y_street0 1.63 m | -17 | +25 |
| same | g_y_back0 3.66 m | +34 | +11 |
| upper, east, 1 m, stack 3.9-4.5 m, H | f_y_street1 2.98 m | -19 | +12 |
| same | f_y_back2 3.65 m | +26 | +15 |
| same | f_y_bath0a 2.07 m | -11 | -3 |
| same | f_y_street2 5.58 m | +17 | +24 |
| same | f_y_back1 6.22 m | +4 | +30 |
| upper, front, from 4 m, stack 1.3-1.9 m, H | f_x_cross 5.81 m | -56 | +23 |
| same | f_x_bath0b 8.18 m (behind f_x_cross) | -65 | -15 |
Corner beats outside echoes on 8 of 10 walls (+11 to +30 dB). Corner own echo against the outer wall: -48 to -61 dB.
Not checked: full-wave solver, hollow slab, suspended ceiling with a metal grid, beams, noise at the 4 m place,
whether a second inner wall can be mistaken for the first in the corner cell.

## Dropped
Tracer scans at rows 2.0/2.3 cannot test idea 3: a 0.3 m stack with two places lets the yard leak into upward cells
(yard part -13 dB at the back0 slab cell).

## 4. Full wave check of the corner, ground floor (sim/lab/upstairs_fdtd2d.py and _image.py, simulated, 2D)
Slice of G502 at y = 3 m from the east: ground, garden wall (1.96 m), neighbour (7 m), 20 cm house wall with ring
beams, slabs, hung ceilings, inner wall. Line source 1.0 m out at 13 heights 0.7 to 1.3 m, band about 1.5 to 3.4 GHz,
6 mm cells, horizontal polarisation, no antenna pattern (the yard behind gets full power). Kernel: claude_fdtd.c.
Images: delay and sum over all 13 by 13 pairs, on corner paths and on flat upright planes, house wall delay taken out.
Wall = image with the inner wall minus image without it; clutter = image without it, both in the same cell.
Wall at 1.63 m, yard-only run subtracted (section 8): level look +41.6 dB; corner with slab +9.3 dB; corner with hung
ceiling +12.3 dB. Kill line was 6 dB.
The mirror model had the level look 17 dB under the outside echoes here. Its cell was 15 cm wide either way and a
0.6 m stick only resolves about 12 degrees in height, so outside echoes leaked into it. I trust the full wave.

## 5. Sources opened tonight
- TNO, US 9851439 B2 (priority 2009-02-20, granted 2017, fee paid 2025): van with a tilted mast, elevation beamforming
  plus SAR; finds wall and ceiling corners, both floors; horizontal corners fade in vertical polarisation at grazing
  angles. So the corner idea is not new. https://patents.google.com/patent/US9851439 (summary of the page read)
- Deng et al. 2019, wall to wall corners, measured with a VNA through concrete walls at 1 to 2 GHz.
  https://link.springer.com/article/10.1186/s13638-019-1530-1 (summary read)
- Kit prices from shop pages: Vivaldi 1.2 to 9 GHz GBP 38.05 (DigiKey); Mini-Circuits ZX60-83LN-S+ GBP 202.13, none in
  stock (DigiKey); LibreVNA EUR 379.91 (saved eleshop page). Mast (lead, page not opened, shop refused the fetch):
  Manfrotto 1004BAC 3.66 m, 9 kg load, about USD 180.


## 6. Walking plan for one villa (two officers; times are guesses)
1. Laser metre from each walk line to every garden wall and neighbour face behind it: these give the depths where
   copies will appear inside: the reading plus the 1 m standoff (mirror), and the reading itself (back lobe, weaker), each
   less about 0.15 m. 2 minutes.
2. Walls, each side: trolley 1.0 m out with the 0.7 to 1.3 m stick, pushed by a 1.5 m handle from the side, to keep the
   officer out from straight behind the antennas (a body behind shows up inside, Owl). About 1 minute a side.
3. Upstairs, each side: heads at 4.0 and 4.3 m on a pole, same handle rule. About 1 minute a side.
4. People: two tripods on opposite sides, officers round the corner, 2 to 8 minutes, then swap sides.
About 20 minutes a house. Position: walls 2 to 5 cm (Badger: 5 cm sway keeps 0.74, simulated), read from strength,
not phase; people need millimetres, so they are read only from still tripods (Raven).

## 7. Weight and price (pages opened, prices without tax)
Weights: not stated on any page I opened (LibreVNA is 122 x 98 x 16 mm, 5 V 1.5 A, saved shop page; a 3.66 m
Manfrotto mast weighs 2.4 kg in a search result, page not opened). Prices: LibreVNA EUR 379.91; Vivaldi GBP 38.05;
amplifier GBP 202.13. UAE rules checked in the part I read (TDRA V5.0 section 4.5): wall radar must meet EN 302 066.

## 8. Copy depth and worst ceiling, ground floor (full wave 2D, yard-only run subtracted; 7 of 13 sources unless said)
Fix first: the line sources hear the direct wave and the echo from straight behind, which a real antenna suppresses.
A run with only ground, garden wall and neighbour is now taken off the clutter and the signal.
| case | level look | corner, slab | corner, hung ceiling |
|---|---|---|---|
| wall at 1.63 m, clean ceiling (13 sources) | +41.6 dB | +9.3 dB | +12.3 dB |
| metal ceiling grid only | +40.3 dB | +4.1 dB | +12.4 dB |
| wall at 2.08 m, the garden wall's copy depth (13 sources) | -16.6 dB | +12.7 dB | +11.5 dB |
| worst ceiling: metal grid, AC duct, pipe, cable tray, balcony (13 sources) | +35.4 dB | -28.1 dB | -18.5 dB |
At ceiling height the strongest false peak elsewhere is as strong as the wall on a clean ceiling (-2.8 to
+1.3 dB against it) and 24 to 34 dB stronger under the worst ceiling. So the corner cannot search for walls. At most it confirms a
wall at a depth already known, the copy depth, and only if nothing metal stands beside that wall.
In 2D the duct and pipe run the whole length of the wall, which is the hardest way they can stand.
Sending heights matter: with 7 of the 13 (10 cm apart) the worst-ceiling level look read +11.6 dB, with all 13 (5 cm
apart) +35.4 dB. Keep all 13 places on the stick (one case, 2D).
Upper floor, 2D run (stick 3.9 to 4.5 m, wall at 2.98 m): not usable. The level cell reads -9 dB of clutter because of
a path with one leg backwards (to the neighbour, then off our house wall), 3.15 m equivalent depth, which a real antenna
suppresses with its back lobe; my line source has none. The yard-only run cannot remove it, since it also uses our wall.
So the upper corner rests on the image model alone.
The grid alone changes nothing material (compare +40.4, +4.5 and +13.1 dB on a clean ceiling with the same 7 sources),
so the kill comes from the duct, pipe, tray and balcony slab; I did not separate them.

Copy I had not looked for. Read at every depth, the level look's strongest peak without any inner wall is at 0.94 m and
35 dB over the wall. It is the bounce antenna, garden wall behind, house wall, antenna, with one leg backwards (by hand:
0.93 m). A 40 dB front to back antenna would hold it about 5 dB under the wall (calculated). So a laser metre gives two
copy depths for each outside wall: its own distance, and that distance minus the standoff (40 dB weaker).

## 9. Frozen upstairs scorer (sim/lab/upstairs_score.py, 2026-12-22 22:51, sha256 in upstairs_score.sha256)
Claude's wall rule unchanged, upstairs rows, upstairs walls, ground walls as a control. Checks before the freeze: on the
G502 ground scans it gives claude's 0.74 shown, 0.13 wrong; the same ground scans scored as upstairs draw 0.91 of the
ground-only wall (control fails, as it must) and still 0.16 of the upper walls, so about 0.16 upstairs means nothing.
Before any data, my image model through this rule: low rows 0.59 shown, 0.05 wrong, ALIVE; high rows 0.46, 0.51, DEAD,
with two 5.5 m false lines at the first depth searched, 0.45 m behind the west and east walls (calculated).
If upstairs fails the picture should say NOT KNOWN, hatched, with no lines. Today it shows a hatched UPSTAIRS NOT SEARCHED
strip when no upstairs marks file exists (sim/lab/lynx_assemble.py).
