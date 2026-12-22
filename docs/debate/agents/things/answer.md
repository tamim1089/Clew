# Beaver answer: doors, stairs, furniture (P5) and house knowledge (P7)

S = simulated, C = calculated, G = guess. Nothing was measured by us.

## Best solution

1. Count heights from the indoor floor: laser to the door sill, or count the entrance steps.
2. Get the wall line first (ceiling corner or a high row).
3. Read low rows within 6 cm of that depth. A doorway is a weak stretch; call its state "unknown" unless proven.
4. Furniture: mark loud spots "something here"; no names or boxes from one side.
5. Stairs: scan from the side facing the steps. Each riser echoes at antenna height, deeper by 1.1 m per metre of height for 0.25 m steps (1.6 for 0.175 m) (C).
6. House habits may rank two readings of one echo; they draw nothing.

## Expected numbers

- Open doorway: 3 to 21 dB weaker than wall; shut wood: 0 to 9 dB, often like wall (C).
- Shut doorways, low rows alone (S, frozen scorer, one house): 59 and 100 of 100 solid places beaten from the west, 54 and 100 from the east (chance 50).
- Taking the 2.3 m row off lifts the two weak ones to 100; the 2.0 m row, just under the door head, gives 59 and 38, so the row above the door does the work (S). Not in the build: Mole's near-same rule saw no gain on 4 houses (open doors, 0.73 against 0.71).
- Open against shut is a coin toss (Mole, S).
- Furniture: 2 of 18 within 0.4 m, one side or two pooled; luck is about 2, I had predicted 5 (S). Furniture dimmed one wall patch 8 to 9 dB, as deep as a shut wooden door (S).
- Person, cat, shoe: not by echo size (shoes -64 dB, cats -70, lying person -55, S). By breathing: a 2019 test behind 28 cm of brick split 8 still people from 5 beagles with AUC 0.999 (Remote Sens. 11:2571, summary only); cats untested through walls.

## Results that would sink it

- Open-door east scan (queued): the near open doorway beats under 75 of 100 solid places.
- G503, doors shut and open: the subtraction loses a doorway, or a wall falls under 8 in 10 places within 6 dB. Check depth first: G503 block echoes sit 0.25 m behind the plan (Badger).

## Cheapest test

Score both with the frozen `sim/lab/things_score.py` and `things_join.py`.

## Runner-up

Low rows minus the 2.3 m row: fails on a raised floor; one deep wall got noisier.

## GPU WANTED

1. `neon_p5p6_lowrows.py G503 west v1_base` and `... v3_doors_open`, about 20 minutes. Settles the subtraction. Prediction (G): shut doorways rise, at least one wall fails.
2. Queue Q7, floor 0.9 m above the yard: `things_plinth.py G502 west v1_base 0.9`, about 10 minutes (Mole's floor run may cover it). Prediction: rows 0.5 and 0.8 m lose the inner walls.
3. `neon_p5p6_lowrows.py G502 back v1_base`, about 10 minutes (Fox: west and back share 7). Prediction: a blind rule finds 4 of 18 or fewer.

## NEEDS-HEX

1. How high is the ground floor above the yard (or how many entrance steps)?
2. Does a piece count when its box centre is within 0.4 m, or when a mark lies on its front face?
3. May a known plan of the house be used, as a separate track?
4. May we buy a LibreVNA (379.91 EUR, saved shop page) and one amplifier to test a real block wall with a doorway?

## Not checked

Open doors, repeat scan, any real wall, repair stamps (2 million rays), stairs in a scan, furniture type and size, most of P7.
