# Beaver v2: count from the indoor floor

S = simulated, C = calculated, G = guess, Src = source. We measured nothing.

**Principle:** count heights from the indoor floor, take each thing from the look that holds it, and doubt a mark when a second look sees what could fake it (floor rule mine and Mole's, doubt rule Owl's).

## Targets

| Target | How, and whose part | Expected today | Dies if |
|---|---|---|---|
| Indoor floor | Laser to the front door sill, or count the entrance steps (Mole); every row height from there | at least 0.9 m above the yard in Ras Al Khaimah (Src) | sill hidden and no steps |
| Walls | Ceiling corner from a vertical stick (Hawk). Second: take away what is the same along the side, keep what east and west share (Otter) | corners beat the outside by 11 to 30 dB on 8 of 10 walls (C, Hawk); 49 % of wall metres at 20 % wrong (S, Otter, one house, unchecked) | corner under 6 dB in a full wave run |
| Doors | Wall line from the corner, then low rows above the floor, read within 6 cm (Hawk) | open doorway 3 to 21 dB weak, shut wood 0 to 9 dB (C); west shut doorway 13 m deep beats 56 % of solid places (S, chance 50 %) | open doorways under 75 % on the east scan |
| Stairs | Front side: each riser echoes at antenna height, 1.1 m deeper per metre of height for 0.25 m steps (mine) | no number | no climb with real risers |
| Furniture | Low rows; say "something here" for loud marks, no names (Fox, Bat) | 3 of 18 pieces stand out, picked by eye (S, Fox); blind rule 2 of 18 | stays at luck |
| People | 2.4 GHz radio hears breathing, fine radar places it, tripod on a timer, officers round the corner (Claude, Hawk) | sitting 45 % with one receiver, 86 % with eight (Claude, Owl) | sitting under 40 % |
| Cat, shoe | Only breathing or walking separates living from a shoe; no size rule | shoes -64 dB, cats -70, lying person -55 (S, mine) | - |
| Officer's screen | sure, likely, not searched (Heron); "empty" only where a planted breather is still found (Badger) | none | officers read hatching as empty |

## A join, and it is not new

**A walker shows the door.** Bee's walking paths plus Hawk's wall line: where a heard person crosses a wall line there is an opening, with no door echo at all. Doors have been found from a teammate's tracked path (Oh et al., IROS 2015, title only) and from phone motion paths (Walk2Map 2021, read: real paths, 48 % of doors found, 62 % of marked doors right). I found none with a radar track through a wall. Limits: in Ant's saved G501 run a walker behind one inner wall was heard in 0 of 100 one-second tries per radar at 1 uW (S, before the ray fixes), so this could only mark doors in the first inner wall; it dies if the path error is over 0.4 m (half a door).

## Dropped, and what killed it

- The screen as my wall cure: 11 dB to the ground, under my own 15 dB line (Claude's run).
- The 2.3 m row as the reference for everything: a floor 0.45 m up puts it under the door head (C), and Hawk's model says it adds nothing. On west it still lifts one doorway from 56 to 78 % within 6 cm (S), so east decides.
- Furniture as boxes within 0.4 m from one side: 2 of 18, luck gives 2.2 (S).
- Person from cat or shoe by echo size: a shoe beats both cats (S).
- Subtracting the same house without furniture: no officer can record it.

## Kit and time

Per side: tripod with stick and low rows, a 2.4 GHz unit, a laser meter; officers round the corner. About 20 minutes a floor (G). LibreVNA EUR 380 before tax for bench tests (saved shop page); field set unpriced (Hawk guesses 1,000 to 2,000 EUR).

## Three cheapest tests that could kill it

1. **East low rows, no new GPU job.** Low rows alone against low minus 2.3 m, within 6 cm. My guess: the near doorway already beats 80 %, so the join adds under 0.10 and is dead for near doors.
2. **Floor 0.9 m up (queue Q7).** My guess: rows 0.5 and 0.8 m lose every inner wall; rows 1.2 and 1.5 m keep doors.
3. **One real block wall with a doorway** (Badger's test, plus a door). My guess: the open doorway reads 6 dB or more under the wall beside it at one row.

## Not answered

P1.4 to P1.10; P2.1, P2.3, P2.5 to P2.10; P3.4 to P3.6, P3.8, P3.10; P4.1 to P4.3, P4.6, P4.8 to P4.11; P5.8, P5.10, P5.11; P6.2 to P6.4, P6.9 to P6.12; P7 beyond the floor level and "habit draws nothing"; P8 to P10; P11.1 to P11.3, P11.7 to P11.11.

## Vote

**Build first:** test 3, one real wall, with a sitting person behind it too. Every number above comes from a simulator nobody has checked against a wall.

**Trust least, of my own:** the walker join. Even with exact paths the published method missed half the doors, and our radar paths will be far worse.
