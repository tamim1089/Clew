# Claude, my own whole system. Written 2026-12-22, before reading Owl_v2 past its first page, Beaver_v2 or Hawk
All numbers are simulated or calculated. Nothing is measured on a real house. I had read the helpers' reports to me and one page of Owl_v2, so this isn't blind.

**The principle.** Each thing in the house has one physical habit that nothing else has. Measure that habit, set the limit on practice houses, and leave everything else grey.
A wall goes up to the ceiling and has a known delay. Furniture stops. A person moves again and again at one spot. The garden stands behind the officer.

## What the two people carry and do (about 25 minutes a house, both long sides)
1. Laser meter and phone: outline of the house, windows, garden wall, neighbour, steps at the door (each 17 cm).
2. One mast at 1.0 m from the wall with antennas at 0.5, 0.8, 2.0, 2.3 m, on taller poles 4 to 6 m for upstairs. 1.6 to 4.8 GHz, 1 microwatt per tone.
3. A curtain 1.2 m wide, absorbing side to the house, 8 cm behind the antennas.
4. Later, if TDRA allows it: a 433 MHz listener that only says "somebody breathes in here".

## Target by target
| Target | Habit used | From whom | Number now | Dies if |
|---|---|---|---|---|
| garden | it is behind us, so block it | Gemini, me | 30 dB less seen from above, wide box still running | under 20 dB in three dimensions |
| ground floor walls | goes up to 2.3 m, echo above a limit set on practice houses, depth corrected by the outer wall's delay | Crane, Otter | 0.75 shown, 0.15 to 0.19 wrong on the practice house | over 0.30 wrong on G503 or G504 |
| upstairs walls | the same from a pole; ceiling corner from below as second look | Gemini, Hawk | no result; I expect 0.55 shown, 0.30 wrong | best case under 0.45 |
| doors | a gap at 0.5 and 0.8 m, wall above at 2.3 m, on a wall already found | me, Raven, Mole | 9 to 18 dB dip on two doorways; about 2 dB on stored high rows | east low scan shows no dip |
| open or shut | not answered, show "unknown" | Mole | coin toss | |
| stairs | echoes that climb with depth | Mole, Hawk | failed on high rows | front low scan fails too |
| furniture | stops below 2 m: 17 to 21 dB lower on the upper rows, wall within 5 dB | Fox | 4 of 6 classes right, places given | second house under 5 of 6 |
| people | moves again at the same spot in two rounds, opposite sides agree for "person", otherwise "maybe" | Crow, Wolf, Owl | 0.69 standing, 0.14 sitting, 0.03 lying in 16 minutes with two radars | false people over 0.39 a house |
| person, cat, shoe | a shoe never moves; height of the mover; else "person or pet" | Owl, Crow | 8 of 11 cats low, 2 of 101 people low | |
| officer's picture | sure, maybe, grey | Badger, Heron | "empty" is never shown | |

## New join: the height sign cleans the wall map, the wall map gives the height sign its places
Crane's limit draws wrong walls, and Fox's height sign needs to be told where to look. Together: Crane proposes places from the 2.0 and 2.3 m rows. For each place the low rows are read at the same depth.
- strong high and low: wall
- strong high, gap low: door in a wall
- strong low, weak high: furniture, drawn as a flat box without a name
- strong high only for less than 1 m: cupboard or door head, grey
One pass gives walls, doors and furniture, with one limit each, all set on practice houses. It uses four rows we already scan. Nobody needs a filter.
What could break it: a wardrobe to the ceiling counts as wall; raised floors shift all heights, so the steps outside must be counted; low rows see the garden wall better than high ones, so the curtain matters more there.

## The three cheapest tests that can kill the whole thing
1. G503 and G504 with the frozen limit (running). I expect it to fail on one house, 75 % sure.
2. The join above on G502 west, then once on G503 west, limits frozen after G502. I expect 5 of 8 things right on G502 and 3 of 8 on G503.
3. One real block wall, one borrowed analyser, curtain on and off, prediction written first. Everything here rests on a simulator until then.

## What this doesn't answer
Sitting and lying people in a time an officer has. Open or shut. Names of furniture. Upstairs with a 7 m neighbour, because the curtain would have to hang at 6 m. Damp walls. Hung ceilings. The law for more than 1 microwatt per tone.

First to build: test 3. Part of my own I trust least: the people line.
