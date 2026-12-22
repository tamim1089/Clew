# Raised floors: where to put the antennas

**Rule:** count the steps from where the pole stands up to the front door. Set the pole to steps x 17 cm, plus 1 m.
With two or more rows, spread them from 0.3 to 1.5 m above the indoor floor.
Five steps: the single pole goes to about 1.9 m above the ground you stand on. No steps: 1 m.

## The code
Ras Al Khaimah, Architectural Regulation 22.05.2026, section 6.3, page 22 (opened): the ground floor of a villa is at least 0.90 m above the outside ground, and at most 1.50 m above the approved street level.
https://mun.rak.ae/wp-content/uploads/Final-Updated-Architectural-Regulation-English-22.05.2026.pdf
It covers Ras Al Khaimah only. Older villas may be lower. All our simulated scans have floor level with the yard.

## What the sums say (calculated, nothing measured)
Antennas 1 m from the wall. Targets 2 and 4 m behind it. Heights here are above the yard.

| Floor | Doorway clearly heard | Lying person not cut | Antennas that lose a lot |
|---|---|---|---|
| level | 0.5 to 2.0 m | all heights | 2.3 m and up barely see the doorway (11 to 24 dB down) |
| 0.45 m | 0.8 to 2.3 m | 0.8 m and up (0.5 m: 4 to 6 dB) | 0.5 m: doorway and sofa 5 to 16 dB down |
| 0.9 m | 1.2 to 2.6 m | 1.2 m and up | 0.5 m: 21 to 46 dB down, 0.8 m: 4 to 32 dB down |

- Sofa and table, floor 0.9 m: antennas 1.2 to 2.0 m above the yard keep them within 9 dB of their strength on a level house.
- Entrance steps: they lie below the indoor floor, so antennas above that floor look over them. Their own echoes arrive before the wall's; their size was not computed.
- Ground bounce: with a 0.9 m floor the path by way of the yard to a person on the floor is cut by 20 dB or more, so those copies mostly go away.
- Method limit: the floor edge is treated as a sharp edge (ITU-R P.526). A thick plinth may cut more. A test scan of a raised villa would settle it.

Numbers: raised_floor_numbers.txt. Script: sim/lab/mole_raised.py.
