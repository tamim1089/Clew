# Yard objects on the card (ten_tests.md run 2), G502 east, 1.0 m

Seal, 2026-12-22. Script sim/lab/seal_yard_card.py. Simulated.

## Prediction, written before any run
Levels against the outer wall echo; depth = path / 2 - 1.0 m.
- Tiny check: the plate 0.9 m behind the antennas shows at path 5.80 m (depth 1.90 m), about -20 to -30 dB (hand: spreading -9 dB, two block reflections about -16 dB).
- Full run: the worst false wall is the **officer's own body**: it moves with the antenna, so it draws a line along the whole walk, about -20 to -30 dB at 1.2 to 1.4 m depth.
- Parked cars, shade roofs, palms, shed, team: only near the ends or one stretch, -25 to -40 dB. Pipes, ledge, posts, gas, pilasters: under -35 dB.
- Curtain run: the officer and the garden wall copy drop by 15 dB or more; the curtain itself paints a line at about 1.15 m depth, -15 to -25 dB.

## Kill line
An object or the curtain gives a map spot at 1 to 8 m depth within 35 dB of the outer wall (about the level of the east inner wall used in P2) over 1 m of walk or more: it is a false wall and must be handled. Under that: not seen, row closed for this object (this simulator is too loud for small things, so "not seen" counts and "seen" stays open).

## Object ids
Kept. The tracer returns the touched object, kind of bounce and bounce point for every path (walk_hollow.run_window), and hands them to hollow.sums. The script hooks that call and sums each labelled part from the same trace. No rerun per object. A path on two objects counts for both.

## Laptop checks (simulated, plain slab walls, not results)
- One plate 0.9 m behind the antennas: predicted depth 1.90 m and -20 to -30 dB; got 1.91 m and -21.5 dB. Labels work.
- Two-sender test of both versions ran to the end: moving officer, curtain, groups, map focusing. Its levels are not to be quoted.

## Curtain
It can be drawn: a sheet with eps 1.15, 0.06 S/m, 0.4 m slab (guess; by hand it reflects about -16 to -25 dB and passes about -35 dB). The sheet and the officer move with the antennas. The officer stands behind the sheet.

## What is guessed
All sizes and places, except: date palm trunk 40 to 60 cm and car shade clearance 2.3 m (both from search summaries, not opened). G502's front yard is 1.8 m deep, so the front car is squeezed; the second car stands in the back yard. Not drawn: roof tank and dish (above the walls), cloth shade, bushes.

## Run on the card
From the repo root: `OUT=/content/neon_out/yard python sim/lab/seal_yard_card.py full && OUT=/content/neon_out/yard python sim/lab/seal_yard_card.py curtain`
Card memory about 6 GB (a side scan held 5.2 GB). Time about 25 minutes for both (guess: 155 senders at 3.2 s, plus tables and focusing). Needs sim/ and sim/lab/neon_hood_reconstruct.py. Files under 2 MB, plus one raw file per version under 25 MB.
