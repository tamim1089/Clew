# Tick audit, Gecko, 2026-12-22

List audited: docs/debate/done.txt, 565 ticked rows. All numbers simulated or calculated.

## Take back (4)
| id | what is wrong | keep or take back |
|---|---|---|
| P4.10.7 | It tested the garden-copy depths before the scorer's shift (12.92 m). Lines where the scorer draws the copies (13.21 and 8.77 m from west) "find" 0.55 and 0.22 of the G502 walls with no radar, 0.78 together (at 0.59 wrong). "None can be scored by a garden copy" is false. Check: sim/lab/gecko_lines.py | take back |
| P4.10.6 | 0.00 holds for one start point. Lines every 2.5 m find 0.00 to 0.55 of walls depending on where they start (wrong share 0.86 or more). Same script. | take back |
| P4.2.1 | "The scorer already takes off about 20 cm" is wrong: the code removes 15.3 cm, the simulator's block adds 21.4 cm, and walls still come out 12 cm too deep (otter/real_yard.md). | take back |
| P8.2.5 | "Two seeds agree to -92 dB" is false. -92 dB compares 268 with 536 million table slots. Seeds differ by ray error 10 to 21 dB under the echo (simulation_realism_2026-12-22.md line 196). | take back |

## Keep, but change the words
| id | what to add or change | keep or take back |
|---|---|---|
| P1.7.8, P1.7.11, P1.10.19, P2.7.6, P9.8.2, P10.5.14, P4.4.12, P4.5.9, P4.5.12, P4.10.4, P4.10.16, P3.4.20 | Add "limit picked with the true plan, best case". P1.10.19 should name it as the first attack. | keep |
| P2.10.14 | Old text. Without a refit 1 cm gains nothing; with shift and strength refitted per place a pure shift of 1 to 3 cm keeps 76 % (raven/fitted.md). | keep, replace text |
| P2.8.12, P4.9.16 | The 0.83 on 37 villas used the old, faulty edges (handover/parts/walls_ground_floor.md line 76). | keep |
| P1.6.20 | Opposite sides are independent looks. "Agreement proves" was not shown: the two sides mark faces 0.2 m apart and the agreement test drew under a quarter. | keep |
| P3.9.14, P3.10.10, P3.10.19, P9.10.29, P10.5.12, P10.5.20 | Add "at best": simulator people are too loud (doors_and_furniture.md line 230). | keep |
| P9.10.29 | Lying 0.46 needs breathing in step, 8 receive chains and 32 places. Other detector model: 0.34, with 6 false hints 0.28 (crow/two_round.txt). | keep |
| P10.10.7 (mine) | The small model's 25 dB did not repeat: full size gave 11 dB, and Claude later traced the leftover echo to the box edge. | keep |
| P8.2.12 | 0.013 holds at block walls only; 0.16 to 0.40 near pane and concrete joins (bee/check.md). | keep |
| P2.4.20 | done.txt still has the old line; use the corrected one in the owner's items.md. | keep |
| P9.3.3 | Add: through the glass onto an object inside, 15 % of words on average. | keep |
| P4.2.18 | 8.7 cm is for a solid 10 cm inner wall; the simulator's drawn 10 cm hollow block gives 12.3 cm (otter_delay_out.txt), about 8 cm seen. | keep |
| P2.3.14 | Physics holds; the cited file has no garage door sentence. | keep |
| P6.3.15 | The paper says "a blanket", not "thick". | keep |

## Random 25
Drawn with Python random.Random(20261222).sample over ticked ids sorted by number, after removing flagged ids and my own sections (P10.5 to P10.10, P11.1 to P11.3): pool 477 (script: /tmp/claude-1000/s/314614984985/scratchpad/gecko_draw.py).
P1.4.16 P1.6.1 P1.8.11 P1.8.18 P1.9.1 P1.10.1 P2.3.14 P2.5.3 P3.6.17 P4.2.18 P5.3.8 P5.3.10 P5.5.8 P5.9.10 P5.9.19 P6.3.15 P7.6.4 P7.10.11 P8.1.7 P8.1.18 P8.4.3 P9.6.1 P10.2.8 P10.3.6 P11.10.12
Checked by rerun (claude_p1_noise.py, claude_p1_window.py, bat_slabs.py), saved outputs, hand sums, source files and three web pages.
Result: 0 wrong, 3 need words changed (P4.2.18, P2.3.14, P6.3.15) = 12 %. The other 22 hold.

## Limits
Flagged rows were found by keyword search (score, yard, depth, template, people), not by reading all 565. P2.7.11 is not ticked. DECISIONS sends the P1.3 and P1.6 group sign-off back to test; rows there with their own calculation I did not flag.

## Seven steps, short
- Step back, my weakest: P10.5.14 had no true-plan note; P10.10.7 leaned on a small model; my people rows use loud bodies.
- Question: which ticks would change what we build if false? The controls (P4.10.6, P4.10.7), depth (P4.2.1) and repeatability (P8.2.5).
- Case of: a correction that did not reach its copies, like a paper citing a retracted result. Fix: search for every copy of the number.
- By hand before the draw: about 12 % of random rows weaker (from 361 rows checked earlier). Got 12 %.
- Against myself: P4.10.6, P4.10.7 and P4.2.1 each contain a true first half. Re-tick them with the narrower sentence if wanted.
- Class of failure: a control tried at one convenient setting. Sweep the setting (P4.10.6 gave 0.00 to 0.55).
- Rules: sweep every control (0.00 to 0.55). Say "best case" on true-plan limits (0.76 becomes 0.58 from half the walk). Update done.txt when items.md changes (P2.10.14).
