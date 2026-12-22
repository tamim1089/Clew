# Predictions, written before the result (22 Dec 07:39)
P1. Coverage, G41 ground floor: at least 98 % of the spots have an echo of 25 or more from two of the 28 places at 60 s (person -7 dBsm).
P2. The version 3 detector does worse on the version 4 bodies than on its own point bodies (0.79 found at 120 s): below 0.75 at 10 places x 60 s, because a body that sways in two directions and breathes has up to three patterns.
P3. 28 places x 60 s find more people than 10 places x 60 s by at least 0.10.
P4. Asking for two places or more halves the false people and costs less than 0.05 of the people at 28 places.

## New villas, corrected edges (written 08:18, before any G5xx people result)
Ceiling counted as in the old table: share of people whose echo over noise, summed over the places used, is 60 or more; 120 s a place, -7 dBsm. Old: 92.2 % (10 places, ground floors of G101 to G109, old edges, movement along one axis only). Also counted the stricter way that a two-place rule needs: 25 or more from two places.
P5. 10 places, ground floors of G501 and G502: 0.93 (0.85 to 0.98). Upper floors: 0.95 (0.88 to 1.00).
P6. 32 places: at least 0.98 on both floors. 16 places: at least 0.96.
P7. Two places with 25 or more, 120 s: 10 places 0.75, 16 places 0.87, 24 places 0.95, 32 places 0.97.
P8. Version 3 rule, 32 places x 60 s, version 4 bodies: at least 0.85 of the people found; marks heard from two places or more: at most 3 false in 20 houses.
Rule for the number of places, fixed now: the smallest of 10, 16, 24, 32 whose two-place share at 120 s is within 0.01 of the share with 32 places, both floors pooled. If the detector then finds over 0.02 fewer people than with 32, take the next larger number.
Old results for P2 to P4 (G41, old edges, 12 houses): P2 held (24 of 36), P3 open (the 28 place run did not come home; 16 places gave 30 of 36), P4 failed at 16 places (asking for two places costs 0.17 of the people).

## P9 share of rays through a wall, and depth (written 09:04, before the runs)
Same place and 82 links as ray test 3. My tracer has used depth 6, not 8. The plain way through all walls is found with few rays; what is missing behind walls must be paths that also bounce, chance p^n (1-p)^b.
- Behind 3 or more inner walls, 4 million rays: p 0.8 loses at most 1.5 dB against the union of all runs with the same depth, p 0.5 loses 3 to 4 dB. p 0.9 is no better than 0.8.
- Behind the outer wall only, p 0.9 is up to 0.3 dB worse than 0.5.
- Rays needed for 1 dB up to 2 inner walls: 2 million at p 0.8 (8 million at 0.5).
- Depth 6 against 12: under 0.3 dB up to 1 inner wall, 0.5 to 1 dB behind 2, 2 to 3 dB behind 3 or more. Depth 8 against 12: under 1 dB everywhere.

## P10 path list of 1,000,000 per sender (written 09:41, before the count)
In my calls a sender is one antenna and the receivers are body spots: 8 in the ray test, 16 in the full tracer. Found paths kept growing by 28 to 40 % for each doubling of the rays up to 16 million, with no flat end, so:
- 8 million rays, p 0.5, depth 6, 8 receivers: 0.5 million wanted (0.2 to 1.2), so not cut or hardly cut; level change under 0.3 dB in all four wall groups.
- 16 receivers: twice as many, about 1 million, some calls cut.
- 16 million rays, 8 receivers: about 0.7 million. p 0.8, 4 million, depth 12: more than 0.5 million.

## P11 deeper runs with enough room (written 09:52, before the runs)
- Depth 8 now finds at least as much as depth 6 in paths of up to 6 touches (within 0.3 dB).
- Depth 6 loses under 1 dB up to 2 inner walls and 1 to 2 dB behind 3 or more, against the union; depth 8 under 0.5 dB more than depth 12.
- p 0.7 or 0.8 at 8 million, depth 8, is within 1 dB of the union up to 2 inner walls; behind 3 or more it is still 1 to 2 dB low.

## P12 with the repaired edge distance (written 10:14, before the runs)
- Depth 6 against 8, same rays and seed: no path differs by more than 0.5 dB.
- Edge paths get stronger, so 6 to 8 touches matter more than before: depth 6 loses 0.5 to 1 dB behind 2 and 1 to 3 dB behind 3 or more inner walls against the union; depth 8 within 0.5 dB of depth 12.
- 8 million rays, depth 8: within 1 dB of the union up to 1 inner wall, 1 to 2 dB low behind 2, 2 to 4 dB behind 3 or more. The three shares 0.5, 0.7 and 0.8 differ by less than two seeds of one share do.
- Time: 4 senders and 16 receivers in one call is the fastest that stays under 5 GB; one floor (32 places) 2 to 3 hours with three scans beside it.

## P13 echo from one person to another, 1 m apart (written 11:00, before the run)
A body of 0.16 m2 echo area (-8 dBsm) sends a field of sqrt(0.16 / 12.6) / 1 m = 0.11 of what falls on it, so -19 dB against the direct field at the other person. Flat box sides act as mirrors and give more.
- Added field against the field of the empty house: -15 dB in the middle (-25 to -5); level of the link changes by less than 1 dB in the middle, up to 3 dB in 1 of 20.

## P14 step 2: G501 and G502, both floors, 32 places, 8 spots a floor (32 spots), 120 s, person -7 dBsm (written 11:00, before the run)
- Two places with 25 or more: 10 / 16 / 24 / 32 places 0.85 / 0.92 / 0.95 / 0.97. Sum of 60 or more: 0.93 / 0.96 / 0.97 / 0.98. One spot is 3 points, so 0.99 cannot be told from 0.97 here.
- 16 places are 0.03 or more below 32, so by my rule of this morning 16 are not enough and the choice is 24 or more.

## P15 edge factor per tone (edge_tones) on one-way links (written 11:10, before the run)
One place, same paths summed with and without it. Level of a link: middle change 0.3 dB, 90 % within 1.5 dB, more behind inner walls. Peak of a body in the two-way image: middle 0.3 dB, 90 % within 1.5 dB. So I expect it to miss the lead's limit (1 dB in 90 %) by a little and to go into the path files.

## P16 detector with all places added up, 32 places, 120 and 240 s (written 12:55, before the run; path files of 12:42, before the edge repair)
Limit on the total evidence so that at most 1 empty house in 100 gives a mark. Empty cases hold receiver noise only (still house taken out, radar perfectly still), so they test noise and nothing else.
Zero false in n empty houses shows at most 3/n (95 % sure): 1 in 100 needs 300 houses = 600 floors with none. With fewer, only a fitted tail can point to 1 in 100, and it is then a fit, not a count.
- Limit on the total: 10 to 13 log units at both times.
- People found (3 a floor, strength -8 dBsm spread 3 dB, any distance to other people): 0.75 at 120 s, 0.87 at 240 s.
- False people in houses with 3 people and a cat a floor: 5 to 10 in 100 floors, so NOT within 1 in 100 houses; they come from bounces of real people, which empty houses cannot show.
- Cat called a person: 10 in 100 floors with a cat. Shoe: none, because a shoe that lies still gives no movement while the radar is still; says nothing about a moving radar.
Cases (fixed 13:22, before the run): 300 empty houses (600 floors) at each time; 48 floors with 3 people and a cat (144 people); 48 floors with a cat alone. Limit = the highest total of the 600 empty floors, plus 0.5; the fitted tail is shown beside it. The same limit then holds for all cases.

## P17 main row with weaker bodies, -11 dBsm spread 3 (written 13:28, before any result of the detector run was read; one measured person only)
People found, all places added up, limit from empty houses: 32 places 120 s 0.62, 32 places 240 s 0.75, 16 places 240 s 0.65. False people a little lower than with -8 (weaker bounces). Not tested: shoe with a moving radar.

P18 (13:59, before any run with measured movement). Movement frozen from measured values (people_v4_run.py, SimM), -11 dBsm, 32 places, 120 s, still radar, limit from the 300 empty houses.
Called a person: standing 0.55, sitting 0.30, lying 0.25, all 0.37. Any mark: lying clearly higher than called a person, because a lying body is low like a cat. 240 s: all 0.47. False people per house of two floors: 0.3.

P19 (13:59, before the pair test). A false mark that comes from a person matches that person's movement with 0.8 or more at its strongest place in 6 of 10 cases; two real people stay under 0.6 in 9 of 10 pairs with different rates and in 7 of 10 with the same rate and another start. Double strength adds little.
Limit is set on G501 only, then G502 is counted once. Kept only if at least half of the false marks on G502 go and at most 1 found real person is lost (order of the lead, fixed before). G502 had only 2 false marks in 24 floors, so this count will be thin.

P19, stopping rule for G502 (14:01, fixed before any pair result was seen; order of the lead). Only the NUMBER of false marks is looked at first, not their match. Under 10 false marks (called a person, over the limit, not the cat): 24 more floors with new seeds at a time, until there are 10 or 96 floors are done. Then one count with the G501 limit. Kept only if at least half of the false marks go and at most 1 in 100 of the real people found is lost (with fewer than 100 found that means none).
P20 (14:01, before the run). Everything under 0.05 Hz cut for people, cats and empty houses, own limit from own empty houses: standing falls from 0.55 to 0.45, sitting and lying lose under 0.03; all at 120 s from 0.37 to 0.33. False people about the same.

P19, how the count is made (15:14, after G501 with different rates was seen, before any match on G502 was seen): marks that follow a stronger mark are removed first, then the floor is scored again. Reason, seen on G501: one person had two marks 1 m apart; removing the weaker one is not a lost person, because the stronger one still lies within 1 m of them. The limit is chosen on G501 from both runs (different rates and same rate).

P21 (15:18, before the runs; made from the summed echoes of the pair test files and the share found per summed echo, so not blind to the 0 dB case). Sitting and lying only, ground floors of G501 and G502, 32 places, 120 s, echo of the body raised: sitting +5 0.20, +10 0.4, +15 0.65, +20 0.85; lying +5 0.07, +10 0.2, +15 0.45, +20 0.65. One in two: sitting about 12 dB, lying about 17 dB. (Lead: 8 and 14 dB.)
P22 (15:18) 600 s on G502 ground, sitting and lying, own limit: gain like 5 to 7 dB over 120 s, so sitting 0.3, lying 0.15.

P23 (15:19, before the calculation; summed echoes were seen before). (a) 32 places x 2 min against (b) 8 units spread evenly, 20 and 60 min at once. Sitting, breathing only: a 0.08, b20 0.12, b60 0.25. Sitting with movements (event worth 10 dB over 2 min of breathing): a 0.30, b20 0.35, b60 0.55. Lying asleep with movements: a 0.15, b60 0.4. (Lead: sitting with movements a 0.35, b60 0.70.)

P24 (16:08, before the calculation). Router inside, 5 GHz, listening from the 32 places, 120 s, breathing only: with steady traffic (100 packets a second) standing 0.85, sitting 0.40, lying 0.25; with beacons only (10 a second) sitting 0.20. The limit will be the error of the receiver's channel data against the direct signal, not the receiver noise. Place: 80 MHz room at best. A cat cannot be told from a person. (Lead: sitting 0.45, lying 0.25, place 3 m.)
