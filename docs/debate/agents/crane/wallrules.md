# WALLRULES from 20 m (Crane, simulated)
Script sim/lab/crane_wallrules.py, sha256 0f8371be438ba1ac4187df877cc96ad72f68db945455d280dcc15036673273d6, frozen 23:52 before its first run. Window 1.2 to 6.0 m behind the face; garden strips not looked at; walls of both floors. Practice G502 front and west; second house G503 front (already looked at for the near lines, no variant set on it).
Pass for a change: 0.05 more shown at no more wrong, on both houses.
Prediction: no change passes on both. run 0.4 m and longer ends add shown and add wrong; box of 1 loses shown; phase across rows within 0.03; join, window mask, delay per wall within 0.02 of base.

| row | verdict | text |
|---|---|---|
| P1.5.2 | test | 20 m: not run in this pass; no variant of mine answers it. |
| P1.6.13 | test | 20 m: same run as P4.5.11, a fixed 0.1 m per wall in front; the true unknown delay per wall was not fitted. |
| P1.6.15 | ruled out | 20 m: adding the height rows with phase gives 0.23 against 0.24 on G502; G503 nothing. |
| P1.6.16 | ruled out | 20 m: rule C already focuses the whole band with phase at once, so there is no band averaging left to replace. |
| P1.10.14 | ruled out | 20 m: masking the walk in front of ground and upstairs windows loses shown wall (0.24 to 0.18) and on G503 wrong rises to 0.59. |
| P3.5.20 | test | 20 m: not run: needs a solver or edge fit that isn't written. |
| P4.1.15 | test | 20 m: not run in this pass; no variant of mine answers it. |
| P4.2.11 | test | 20 m: not run: needs a second side of the same walls, no east or back file is home. |
| P4.2.17 | test | 20 m: not run: needs crossing walls from two faces in one plan, not built. |
| P4.2.19 | test | 20 m: not run: needs a second side of the same walls, no east or back file is home. |
| P4.3.1 | test | 20 m: not run: needs crossing walls from two faces in one plan, not built. |
| P4.3.2 | test | 20 m: not run: needs the deep scans now being redone. |
| P4.3.7 | test | 20 m: not run: needs a new traced scene. |
| P4.3.8 | ruled out | 20 m: joining pieces within 0.3 m changes no number on G502 front or G503 front. |
| P4.3.9 | ruled out | 20 m: dropping lines of 9 m or more changes nothing in this window; these files have no yard copy that long. |
| P4.3.10 | test | 20 m: not run: needs a 4 MHz file of a second house. |
| P4.3.11 | test | 20 m: not run in this pass; no variant of mine answers it. |
| P4.3.13 | test | 20 m: not run: needs a second side of the same walls, no east or back file is home. |
| P4.3.14 | ruled out | 20 m: running each line 0.3 m past both ends gives 0.29 against 0.24 on G502, nothing on G503, where wrong goes 0.50 to 0.51 and cut 2.4 to 3.6 m. |
| P4.3.16 | test | 20 m: not run: needs crossing walls from two faces in one plan, not built. |
| P4.3.17 | test | 20 m: not run: needs a new traced scene. |
| P4.4.2 | ruled out | 20 m: run of 0.4 m adds no shown wall on either house and wrong goes 0.00 to 0.25 (G502) and 0.50 to 0.54 (G503); 1.2 m changes nothing on G502. |
| P4.4.3 | test | 20 m: not run: needs a solver or edge fit that isn't written. |
| P4.4.5 | test | 20 m: not run: needs a solver or edge fit that isn't written. |
| P4.4.7 | test | 20 m: not run: needs a solver or edge fit that isn't written. |
| P4.4.8 | test | 20 m: not run: needs a solver or edge fit that isn't written. |
| P4.4.9 | test | 20 m: not run: needs a new traced scene. |
| P4.4.11 | ruled out | 20 m: phase summing over 0.5 m is not what carries it: one place shows 0.28 against 0.24 on G502 front, and neither shows anything on G503. |
| P4.4.13 | ruled out | 20 m: asking both pole heights to agree drops G502 from 0.24 to 0.05 shown. |
| P4.4.14 | ruled out | 20 m: 1 place 0.28 and 3 places 0.25 against 0.24 on G502, nothing on G503; under the 0.05 step. One place does as well as the 0.5 m box here. |
| P4.4.15 | test | 20 m: not run: needs crossing walls from two faces in one plan, not built. |
| P4.4.16 | test | 20 m: not run in this pass; no variant of mine answers it. |
| P4.5.7 | ruled out | 20 m: 3 dB lower limit behind a drawn line: no gain (0.24, and 0.00 on G503). |
| P4.5.10 | test | 20 m: not run: needs a second side of the same walls, no east or back file is home. |
| P4.5.11 | test | 20 m: 0.1 m shallower per line in front: G502 0.24 to 0.29 at 0.00 wrong, G503 0.00 to 0.24 but wrong 0.50 to 0.56, so it fails the line today. Rerun on the redone scans. |
| P4.5.16 | test | 20 m: not run: needs a second side of the same walls, no east or back file is home. |
| P4.5.17 | test | 20 m: not run: needs a second side of the same walls, no east or back file is home. |
| P4.7.9 | test | 20 m: not run: needs the deep scans now being redone. |
| P4.8.2 | test | 20 m: not run: needs a second side of the same walls, no east or back file is home. |
| P4.8.14 | test | 20 m: not run in this pass; no variant of mine answers it. |
| P4.8.15 | test | 20 m: not run: needs a new traced scene. |
| P9.10.8 | test | 20 m: not run: needs a second side of the same walls, no east or back file is home. |
| P9.10.24 | test | 20 m: not run in this pass; no variant of mine answers it. |
| P11.10.10 | test | 20 m: not run in this pass; no variant of mine answers it. |

## Numbers (base: G502 front 0.24 shown / 0.00 wrong / 0.0 m cut; G503 front 0.00 / 0.50 / 2.4 m)
Per file and variant: crane/wallrules_raw.json (hit, wall places, wrong, drawn, cut, all metres).
Two limits of this test, both found after the freeze and not patched: on G503 the main hall wall at 4.99 m lies inside the two-garden-depths strip (4.53 to 5.03 m), so it is not counted; on G502 west only 3.5 m of wall is under 6 m, and lines just past 6.0 m are cut before they can match it. So only G502 front really tests anything. Prediction (nothing passes on both) held; box of 1 gaining instead of losing did not.
