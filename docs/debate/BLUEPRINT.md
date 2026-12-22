# Clew, the joint plan (merged from Claude, Owl, Badger, Beaver, Hawk; Gemini's vote is still missing)
Merged by Claude, 2026-12-22 about 21:20. S = simulated, C = calculated, M = measured by others. We have measured nothing ourselves. Changes after the night's results go at the end, dated.

**Principle all five share.** Every thing has one physical habit that nothing else in the house has. Take each thing from the look that contains it, set the limit on practice houses, and draw the rest as "can't tell" or "not searched". "Empty" is never drawn.

## What two people carry and do
1. Laser metre and phone, 2 minutes: outside size of the house, garden wall and neighbour distances, door sill or steps (each 17 cm) for the indoor floor height, thickness of the outer wall at a window.
2. Radar on a timed tripod, 1.0 m from the wall, along **all four sides**. West and east see front-to-back walls, front and back see left-to-right walls. Antenna heights counted from the indoor floor: 0.5, 0.8, 2.0, 2.3 m. For upstairs the same heights on a pole. 1.6 to 4.8 GHz, 1 microwatt per tone.
3. Absorbing curtain behind the antennas, 1.2 m wide. Officers stand round the corner while it runs.
4. Later, with TDRA's yes: a 2.4 GHz unit (25 mW) that hears breathing better.
Time: about 25 minutes a floor (guess).

## Target by target
| Target | Habit | Number now | Status | Dies if |
|---|---|---|---|---|
| Garden | stands behind the officer, its mirror image lies as deep inside as it stands outside | curtain 52 dB in 2D (S), 3D running. A fitted garden model loses to a 3 mm shape error (S) | open | under 20 dB in 3D |
| Wall depth | the outer wall slows the wave, so everything behind reads too deep | G502 12 cm, G503 26 cm (S). Calculated 10.5 and 25.0 before the scan (Otter) | found, needs a way without the block's recipe | scan-only number over 5 cm off on G504 |
| Ground walls | strong up to 2.3 m, echo above one fixed limit against the outer wall | practice house 0.75 shown, 0.19 wrong. Unseen G503: 0.00 / 0.11, with the calculated depth 0.49 / 0.11 (S). Garden removed, front-to-back walls only | failed its line on G503, limit carried over | G504 fails too with depth corrected |
| Copy depths | garden mirror lands on a wall's place | on G502 lines there with no radar "find" 0.78 of the walls | known trap | never score a garden scan without that control |
| Upstairs walls | the same from a pole; ceiling corner only to confirm a known depth | none; guesses 0.55 to 0.72 best case | scans tonight | best case under 0.45 |
| Doors | a dip in a wall already found, low rows, wall above goes on | 1 of 2 shut doorways clear from both sides (S) | open doorways and left-to-right walls tonight | open doorways under 6 dB |
| Open or shut | an opened leaf flashes beside the doorway | C only | swing scans tonight | over 10 % of false hinge places beat the true one |
| Stairs | echoes that climb with depth | none | front low scan tonight | no climb |
| Furniture | stops below 2 m | height sign 4 of 6 classes with places given; blind boxes 3 right, 6 wrong on the practice house (S) | "a thing", no names | second house under half right |
| People | moves again and again at one spot; people also shift their seat, fans and curtains never do | 16 minutes, two radars: standing 0.69, sitting 0.14, lying 0.03; waiting for shifts too lifts sitting to 0.26, or 0.56 at desk rate (S, C) | fair test on 12 new houses tonight | false people over 0.39 a house |
| Person, cat, shoe | a shoe never moves; else "person or pet" | movers run tonight | | cat called person on over 5 % of floors |
| Officer's picture | sure, maybe, can't tell, not searched | drawn, checked on phone and laptop (Heron, Lynx) | | officers read hatching as empty |

## Where the five disagreed, and how it was settled
- **Ceiling corner or level look for walls?** Hawk's own full wave check: level look 41.5 dB over nothing, corner 7.6 to 12.2 dB, and it dies under a metal grid. Level look wins; the corner only confirms at copy depths.
- **Must two sides agree before a wall is drawn?** No, 0.76 falls to 0.57 (Badger). One side is enough for "maybe".
- **Curtain dead or alive?** The leak was the edge of the simulated box. Alive until the 3D box says otherwise.
- **Drone for upstairs?** No, the rule for wall radars bans aircraft. A pole.
- **Names for furniture?** No. "A thing".

## Dropped, with the killer
Filters on the same scan (RULES.md), counting walls with one through signal, plan matching against public plans, sliding the house plan to fit, 72 of 100 sitting people in 16 minutes (was over two hours), subtracting a bare house nobody can record, a two-port analyser as the field radar (no amplifier: walls 0.00).

## What can still kill the whole thing
1. **One real hollow block wall, one day** (all five voted for it first): agents/seal/one_day.md. Row 5, a second wall behind the first: from measured block loss 13 to 30 dB under the first, in our simulated houses 34 to 52. Our drawing limit is -32.5 dB, so this decides walls behind walls.
2. **G504 and the left-to-right walls**, tonight.
3. **Fans, curtains, dogs** called people, tonight.

## Not answered by anyone
Damp walls, hung ceilings with metal, furnished rooms two walls deep for people, cars and palms in the yard, UAE permission for more than 1 microwatt per tone, what an officer does with the picture at 3 in the morning.
