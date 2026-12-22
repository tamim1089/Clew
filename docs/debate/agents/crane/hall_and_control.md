# Claude's wall rule: why G504 left-to-right is low, and what it draws with no walls (22:49, simulated)
Scripts: sim/lab/crane_hall.py G504, crane_hall_ref.py, crane_attack_wall.py. Frozen rule and cached maps; no new filter.

## Long hall wall g_x_hall1, 11.3 m without doors, limit -39.5 dB
| metres | what happens |
|---|---|
| 1.8 | shown |
| 3.7 | under the limit, behind an inner wall (closet1) seen from the front, median -47 dB |
| 2.6 | under the limit, no wall or tall furniture straight in front: cause NOT found |
| 1.3 | behind the front outer door, which the scorer masks, and weak from the back |
| 0.9 | under the limit, next to a ground-floor coated window |
| 1.0 | over the limit but dropped (run under 0.8 m or no depth peak) |

- From the back it is over the limit in 9 % or less of places in every group (wall g_x_hall2 and closet0, wardrobe, or nothing).
- The outer-wall reference is flat (-0.5 to 1.0 dB), so a loud reference is not the reason.
- Furniture in front is not the main cause: at most 0.4 m (front) has tall furniture alone.
- Limit: set by walls, not clutter. The lanes above the 75th percentile are closet1 (1.5 m) and hall1 itself (1.8 m, about -31 dB).

## Other left-to-right walls of G504 (shown / under limit / dropped, metres)
hall2 2.5 / 2.6 / 0.4; closet0 1.2 / 1.6 / 0.4; closet1 3.0 / 1.1 / 0.4.

## Control: inner wall echoes cut from the maps (not a traced empty house), west/east, frozen rule
Metres drawn where no kept wall is (range over two cut orders).
| house | all walls | half | quarter | none |
|---|---|---|---|---|
| G501 | 0.0 | 0.0-2.1 | 5.2-24.1 | 26.1 |
| G502 | 0.0 | 0.0-1.9 | 5.0-7.8 | 16.1 |
| G503 | 0.0 | 0.0 | 0.0 | 39.8 |
| G504 | 3.1 | 3.1-5.1 | 3.1-18.7 | 24.3 |
| G505 | 1.0 | 1.0-4.4 | 5.4-6.4 | 7.5 |

With no inner walls it draws 7.5 to 39.8 m. The rule cannot say "nothing here": its limit follows whatever is loudest.

## Does the house have inner walls at all? (22:52, simulated)
Script sim/lab/crane_haswalls.py, frozen before the test (sha256 d57a4a00336dfa33). Five candidate numbers tried on G502 to G504 against echo-cut maps; none separates all six cases.
Best one: loudest echo of a lane over that lane's middle level, line 27 dB (5 of 6 on practice).
Test on houses with walls never looked at with it: G501 31.0 (right), G505 24.0 (called empty, wrong). By my line (one miss of four) it is DEAD before the empty houses are traced. No new line is picked now.

## Empty-house scans (queue)
sim/lab/crane_empty_card.py takes out inner walls and their door leaves; dry check: G501 19 walls and 12 leaves, G503 22 and 10, only outer walls left. Score of Claude's rule on them: sim/lab/crane_empty_score.py G501 G503.
