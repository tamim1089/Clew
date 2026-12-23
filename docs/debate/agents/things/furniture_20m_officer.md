# Furniture from 20 m at 25 mW: what an officer can expect

**Answer: one piece may show, a big wall mirror that faces your side of the street. Plan on seeing no other furniture.**

These numbers come from a computer model of one house. Nothing was measured, and no new run was made.

Radio power is not what stops you. At 25 mW the receiver's own hiss is about 127 dB under the echo of the house front (calculated by Fox, after one full walk). What hides a piece is the other echoes: walls, floor and other objects.

10 dB weaker means 10 times less power, and 20 dB means 100 times less.

| piece | echo, dB under the house front | against the loudest other echo on the same spot | verdict |
|---|---|---|---|
| wall mirror, 1.2 by 1.7 m, 8.7 m inside | 42 | 9 dB louder; about equal once the wall behind it is counted | may show |
| water-heater tank upstairs, 1.6 m inside | 52 | 10 dB weaker | hidden |
| bed upstairs, just behind the front wall | 56 | 28 dB weaker | hidden |
| second bed upstairs, 4 m inside | 64 | 6 dB weaker | hidden |
| kitchen wall cupboards, 6 m inside | 67 | 34 dB weaker | hidden |
| shoe cabinet, just behind the front wall | 87 | 56 dB weaker | hidden |
| oven, wardrobes, downstairs bed, TV unit, sofas, chairs, fridge, desk, table, bookshelf | 95 to 183 | 20 to 149 dB weaker | gone |

The mirror hangs 9 cm in front of an inner wall. In the picture it would look like a brighter stretch of that wall, so do not expect to know it is a mirror.

Hawk's correction for small flat faces leaves the mirror as it was. It takes 54 dB off the desk and 11 to 32 dB off stairs, air-conditioners and kitchen base units, so those are gone.

Three things that are not furniture also stand out in the model: the metal garden gate outside the house, the front door, and an air-conditioning duct in the ceiling 5 m inside.

## Limits

- One house (G502), seen from the west, from a 0.85 m stretch of the walk. A piece off to one side of that stretch was not tried from straight ahead. For a sofa, bed, fridge, wardrobe, shelf or table seen straight on, Fox's hand sum (calculated) gives 60 to 80 dB under the front wall.
- The model draws each piece as plain boxes, and their flat faces echo like mirrors.
- Real walls may stop far more radio than the model's walls. That would push the mirror down too.
- The run that can settle it is written and waits for a machine (`sim/lab/beaver_furn_card.py`): every piece from two sides and two heights, with empty spots as a check against luck. In a laptop check it confirmed planted echoes down to about 40 dB under the house front, which is where the mirror sits, so even that run may leave the mirror open.

## Guess written before the numbers (2026-12-23 03:55)

At most one piece stays above the clutter: a large flat metal face turned to the street (a mirror, or a fridge close behind the front wall). Small or soft pieces are gone. Result: the mirror matched the guess, the fridge did not (130 dB under).

Numbers: `sim/lab/beaver_furn_paths.py` on Badger's stored paths (`results/neon/badger_far_paths.npz`, G502 west from 22.5 m, aimed rays, seed 42), with `sim/small_faces.py` applied.
