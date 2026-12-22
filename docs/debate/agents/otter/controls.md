# One battery of controls for rule C (Otter, group 7 SCORER)
Script sim/lab/otter_far_controls.py, on Crane's frozen two-place scorer (crane_far_two.py, 049a1bee). Simulated.
## Said before the first run (23:50)
The control nearest to the real score will be the **average plan** (no radar at all): wall places in UAE-like houses repeat. I expect it at about 0.15 shown and 0.6 wrong against the real 0.37 / 0.12 on G502 west.
Next nearest: another house's walls. Shuffled tones and places should draw almost nothing right. A control "scores as well" if it reaches the real shown share at no more than the real wrong share.

## What happened (seven files, depths under 6 m, controls_out.txt)
| file | real shown / wrong | nearest control |
|---|---|---|
| G502 front pole | 0.24 (0.08 to 0.35) / 0.00 | none near: other houses 0.00, average plan 0.00 / 1.00 |
| G502 west drone | 0.97 (0.89 to 1.00) / 0.28, on 3.5 m of wall | G503's walls 0.20 / 0.17 |
| G503 front pole | 0.00 / 1.00 | average plan 0.71 / 0.66 beats it; G501's walls 0.58 / 0.56 beats it |
| G502 front 8 and 10 m | 0.03 / 0.99 | average plan 0.82 / 0.67 beats it |
| G502 west pole, fine, even | no line and no hit under 6 m (3.5 m of wall) | nothing to compare |
My prediction (average plan nearest) is wrong where rule C works (G502 front: the nearest is another house's walls) and understated where it fails: there the average plan beats it.
Shuffled tones draw 57 to 97 m of noise lines: the rule has no check that a house face was heard at all.
Not run: empty house (needs a trace), swapped doors and furniture (no such marks from 20 m).
Rerun when the aimed files land (all depths then): `for f in results/neon/*far20_*_aim*.npz; do ~/ai-bridge/slot.sh .venv/bin/python sim/lab/otter_far_controls.py $f; done`

## Rows (37 in test_groups.json)
| row | verdict | text |
|---|---|---|
| P2.10.18 | test | 20 m: needs one traced house without inner walls. The nearest thing, wall echoes cut out of the map, still draws 10.4 m on G503 front (Crane), so the rule fails that stand-in there. |
| P4.10.3 | test | 20 m: needs one traced house without inner walls. The nearest thing, wall echoes cut out of the map, still draws 10.4 m on G503 front (Crane), so the rule fails that stand-in there. |
| P4.10.4 | test | 20 m: echoes dealt to random antenna places draw 0 m on five of the seven files, 23.6 m all wrong on G503 front and 44 m at 0.98 wrong on the 8/10 m file (seven far files, depths under 6 m). The owner's other shuffle (places along the walk in the map) left 0.25 shown, so the two shuffles disagree. |
| P4.10.5 | solved | 20 m: the average plan was drawn with no radar against both floors. It loses on G502 front pole (0.00 shown against 0.24) and west drone, and beats rule C on G503 front (0.71 shown, 0.66 wrong against 0.00, 1.00) and on the 8/10 m file (0.82, 0.67). Where it wins, the radar claim is dropped. |
| P4.10.13 | test | 20 m: no depth curve: the battery counts under 6 m only until the aimed files land; rerun then. |
| P4.10.16 | solved | 20 m: a second scorer written in the battery gives the same shown and wrong to two decimals on all seven files. |
| P4.10.18 | solved | 20 m: rule C's limit was frozen on G502 and scored once on the unseen G503 front: shown 0.18, wrong 0.73 (all depths, Crane). The threshold was set before the test, and the test failed. |
| P5.11.1 | test | 20 m: rule C draws walls only; there are no door, furniture or people marks from 20 m to swap or score. |
| P5.11.2 | test | 20 m: rule C draws walls only; there are no door, furniture or people marks from 20 m to swap or score. |
| P5.11.3 | test | 20 m: rule C draws walls only; there are no door, furniture or people marks from 20 m to swap or score. |
| P5.11.4 | test | 20 m: rule C draws walls only; there are no door, furniture or people marks from 20 m to swap or score. |
| P5.11.6 | test | 20 m: rule C draws walls only; there are no door, furniture or people marks from 20 m to swap or score. |
| P5.11.7 | test | 20 m: rule C draws walls only; there are no door, furniture or people marks from 20 m to swap or score. |
| P10.1.1 | test | 20 m: not reached from 20 m: best side shows 0.38 of wall places (G502 front, all depths), unseen G503 front 0.18. |
| P10.1.2 | test | 20 m: not reached from 20 m: wrong share 0.12 and 0.18 on the practice sides and 0.73 on unseen G503 front. |
| P10.1.3 | test | 20 m: the scorer prints both floors apart; there is no upper floor number from an unseen house yet. |
| P10.1.6 | test | 20 m: rule C draws walls only; there are no door, furniture or people marks from 20 m to swap or score. |
| P10.1.7 | test | 20 m: rule C draws walls only; there are no door, furniture or people marks from 20 m to swap or score. |
| P10.1.12 | test | 20 m: for walls every house wall place under the depth limit is in the total, heard or not, except the garden strips; furniture and people scorers have no far marks to check. |
| P10.1.13 | solved | 20 m: Crane's two-place scorer leaves the garden depth strips out of shown and of wrong. On G503 front that drops 9.3 of 34.6 m of wall (27 %) from the total, 0.0 m on G502. Unknown areas must stay in the total: the scorer does drop them. |
| P10.2.5 | test | 20 m: the two street sides must be printed together: G502 front 0.24 shown, 0.00 wrong; G503 front 0.00 shown, 1.00 wrong (under 6 m). No page does this yet. |
| P10.2.12 | test | 20 m: not covered by these controls; nothing new from 20 m. |
| P10.2.13 | test | 20 m: not covered by these controls; nothing new from 20 m. |
| P10.3.4 | test | 20 m: needs one traced house without inner walls. The nearest thing, wall echoes cut out of the map, still draws 10.4 m on G503 front (Crane), so the rule fails that stand-in there. |
| P10.3.8 | solved | 20 m: with the tones shuffled the rule draws 57 to 97 m of lines that are 86 to 100 % wrong. Shown alone rises with the clutter (up to 1.00), so shown must never be quoted without the wrong share. |
| P10.3.10 | test | 20 m: needs one traced house without inner walls. The nearest thing, wall echoes cut out of the map, still draws 10.4 m on G503 front (Crane), so the rule fails that stand-in there. |
| P10.3.12 | solved | 20 m: the average plan was drawn with no radar against both floors. It loses on G502 front pole (0.00 shown against 0.24) and west drone, and beats rule C on G503 front (0.71 shown, 0.66 wrong against 0.00, 1.00) and on the 8/10 m file (0.82, 0.67). Where it wins, the radar claim is dropped. |
| P10.3.16 | test | 20 m: rule C draws walls only; there are no door, furniture or people marks from 20 m to swap or score. |
| P10.3.17 | test | 20 m: rule C draws walls only; there are no door, furniture or people marks from 20 m to swap or score. |
| P10.3.20 | test | 20 m: a second scoring loop matches to two decimals on all seven files, but I had read Crane's code and the focusing was not rewritten, so it is not the blind rewrite asked for. |
| P10.4.6 | test | 20 m: ranges are now per file (G502 front 0.08 to 0.35 shown under 6 m, wrong 0.00); the paired difference between two methods over several houses is not computed. |
| P10.4.7 | test | 20 m: not covered by these controls; nothing new from 20 m. |
| P10.6.8 | test | 20 m: not covered by these controls; nothing new from 20 m. |
| P11.4.6 | test | 20 m: from 20 m the share of drawn wall metres that are wrong swings from 0.00 (G502 front, under 6 m) to 1.00 (G503 front), so no 'sure' or 'likely' grade has a measured rate. |
| P11.4.7 | test | 20 m: from 20 m the share of drawn wall metres that are wrong swings from 0.00 (G502 front, under 6 m) to 1.00 (G503 front), so no 'sure' or 'likely' grade has a measured rate. |
| P11.4.14 | test | 20 m: rule C draws walls only; there are no door, furniture or people marks from 20 m to swap or score. |
| P11.6.13 | test | 20 m: not covered by these controls; nothing new from 20 m. |
