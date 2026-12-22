# Hawk: look up for walls, level for what stands under them, wait for the living

Written before opening the other three. Nothing is measured on hardware.

## Principle
A wall reaches the ceiling, furniture stops short, a door is a hole low in a wall, and only the living move.

## One instrument
A vertical stick of antennas, 0.6 m, one place every 5 cm, on a tripod or mast 1 m from the house. It looks up at ceiling corners, looks level, and holds still to listen.

## Each target
**1. Ground floor walls.** Echo from the corner of inner wall and slab, seen from below, horizontal polarisation, stick at 0.7 to 1.3 m. Idea: Hawk. All 4 views tried (3 walls, G502) beat the outside echoes by 11 to 47 dB; level look wins only 2 (calculated, mirror model). Dies if a full wave solver gives under 6 dB, a metal ceiling grid hides the corner, or partitions stop below the slab.

**2. Upstairs walls.** The roof slab corner, stick at 3.9 to 4.5 m on a mast. No drone: the wall radar class bans aircraft (Owl). Idea: Hawk. 4 of 5 east walls beat the outside by 12 to 30 dB (calculated); at 2.5 to 3.1 m only 2 of 5. Dies if sway cannot be corrected to 2 mm (a free 4 m pole moves 11 mm, Raven) or coated glass blocks the path (30 dB each way, simulator value).

**3. Doors.** Corner says "wall here"; level look below 2 m at that depth says solid or weak. Idea: Hawk. Open doorway 12 dB down, shut wood 2 to 6 dB down, steel 8 dB up (Mole, calculated); Crane simulates 5 to 6 dB. Shut wood will often be "unknown". Dies if plain wall varies over 6 dB (Beaver's rule).

**4. Stairs.** Steps are small corners, so a scan from the front should show echoes climbing with depth. Idea: Hawk; Mole found G502's stairs run front to back. No number. Dies if no climb shows.

**5. Furniture.** A level echo with no ceiling corner above it: "object", or "metal" when very loud (Bat). Idea: Hawk on Claude's low rows. Gemini predicts 92 % of tall or metal pieces over noise. Dies if furniture against a wall merges with it.

**6. People.** Change over time, stick still for 120 s. Ideas: Claude (second radio at 2400 to 2483.5 MHz with 25 mW; matching rhythms to remove copies), Wolf (random sweep timing against fans). Sitting found: 0.08 at 1 µW, 0.86 with 20 dB more (Claude, from saved echoes, simulated). Dies if flicker and sway after correction exceed about -80 dBc/Hz (Claude).

**7. Person, cat, shoe.** A shoe gives no rhythm. For a cat the stick adds height (cells near 30 cm at 3 m, calculated) to strength and rhythm. Low and breathing shows as "alive, low" (Wolf). Dies where dog and child overlap (Gemini).

**8. Officer picture.** Two floor plans. A wall only where its corner or two opposite sides agree; door as gap; object as blob; person as dot with rhythm and age; the rest hatched "not searched" (Heron). Dies if hatching is read as empty.

## New joins
1. **Stick angle + ceiling corner + flat mirrors.** A vertical mirror keeps a ray's up or down angle. So yard and neighbour copies come back level, ground copies from below, an inner corner from above. The stick sorts them with no screen, no empty house, no plan, and the angle names the floor.
2. **Corner + low level look.** The corner gives the wall line, the level look reads what sits under it. Walls, doors and furniture separate by height, without knowing materials.
3. **Stick + Claude's narrow radio.** An 83 MHz band has depth cells of 1.8 m. A stick at 2.4 GHz adds height, so each breathing mark gets a floor and a posture.

## Carry, time, price
Two officers on opposite sides, one on the screen. Each: stick, analyser (LibreVNA, 379.91 EUR without VAT, saved shop page), amplifier, two 8 way switches, about 9 antennas, 4.5 m mast. Other parts unpriced; guess 1,000 to 2,000 EUR a set. About 20 minutes a house (guess).

## Three cheapest tests that could kill it
1. Full wave 2D slice of G502 east (laptop): yard, outer wall, slabs, two inner walls, with and without inner walls. Prediction: corner beats outside by 10 to 25 dB at 1.6 and 3.7 m depth. Dead under 6 dB. Then add a metal ceiling grid.
2. GPU: one inner wall with a doorway, stick plus low rows. Prediction: corner differs under 3 dB between door and wall; level, the door is 5 to 12 dB down. Dead if the corner differs over 6 dB or the drop is under 3 dB.
3. Claude's people run with 30 dB gain and 0.1 mm sway. My prediction: sitting 0.60 to 0.80, under his 0.85. Dead under 0.60.

## Sections this system does not answer
P1.5 to P1.10; P2.7 to P2.10; P3.7, P3.10; P4.3, P4.9, P4.10, P4.11; P5.5, P5.7 to P5.11; P6.3, P6.11, P6.12; all of P7, P8, P9 and P10; P11.1, P11.2, P11.7, P11.10, P11.11. Several others only in part, above all P2.3 (balconies and sunshades also echo from above).
