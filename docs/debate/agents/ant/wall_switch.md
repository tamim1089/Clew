# Ant: test 6, one wall rule with one switch at a time (simulated)

Rule: Crane's frozen `sim/lab/crane_factory.py` (limit -32.5 dB, sha 96e000a9...), imported untouched. Script `sim/lab/ant_wall_switch.py`.

## Switches, fixed before any run
- snap off: NOT PRESENT. No snapping step exists in Crane's rule or any wall scorer here, so nothing to switch off. Rows that assume it (4.2.17) stay open.
- run length: a line needs 0.4 m or 1.2 m instead of 0.8 m.
- side weights: each side's far half (over 7.5 m from that side) turned down 3 dB.
- depth correction: maps read deeper by my calculated left-over delay: G502 9.5, G503 9.4, G504 6.9 cm (Otter has 10.5, 25.0, 5.7).

Controls, all must stay at or under 0.10 shown: plan mirrored front to back along the walk; tones shuffled (same order for all pairs); east and west echoes swapped; random lines (the base's own lines put at random places, mean of 200); walls moved 2.5 m.

Kill for a switch: shown AND wrong both change by less than 0.03 on all three houses, then it goes out.

## Predictions, before the first run (G502 base known to me from Otter: 0.75 shown, 0.19 wrong, yard removed)
| switch | shown | wrong |
|---|---|---|
| run 0.4 m | +0.05 | +0.08 |
| run 1.2 m | -0.10 | -0.04 |
| far half -3 dB | -0.08 | -0.02 |
| depth +9.5 cm | 0.00 | -0.04 |

Controls: I expect trouble with the 0.10 line itself. Mirrored front to back keeps every wall's depth, so long walls still match: guess 0.35 shown. Random lines hit by chance about 0.10. Swapped sides 0.15 (the villa's two halves share depths). Tones shuffled under 0.05. Walls moved 2.5 m 0.05.

Frozen 2026-12-22 21:01:50, sha256 0bb19f63f3517d99c732b553df7cd8a0fd61576217e23f711939b573f889c79f

## G502 practice run, 21:02 (output wall_switch_output.txt). Stopped here on the control rule.

| run | shown | wrong | drawn | my guess |
|---|---|---|---|---|
| base (Crane) | 0.75 | 0.19 | 10.4 m | |
| run 0.4 m | 0.79 | 0.23 | 11.4 m | close |
| run 1.2 m | 0.75 | 0.12 | 9.6 m | wrong on shown |
| far half -3 dB | 0.64 | 0.16 | 8.6 m | close |
| depth +9.5 cm | 0.75 | 0.15 | 9.9 m | right |
| mirrored front to back | 0.16 | 0.83 | 10.4 m | OVER 0.10 |
| tones shuffled | 0.76 | 0.97 | 268 m | OVER 0.10, I guessed under 0.05 |
| sides swapped | 0.00 | 1.00 | 10.4 m | passes |
| walls moved 2.5 m | 0.00 | 1.00 | 10.4 m | passes |
| random lines, mean of 200 | 0.03 (95th 0.13) | 0.95 | 10.4 m | passes |

Why shuffled tones "shows" 0.76: the noise map is over the limit nearly everywhere (268 m of line), so every wall has a mark near it. `shown` alone can be bought by drawing everything. Read with `wrong` (0.97) the control does fail. The limit is measured against the outer wall's echo at the same spot, and shuffling destroys that reference too (my reading, not tested).
Mirrored front to back keeps every wall's depth, so some long walls still match.

So the fault is in the one-number control test, not shown to be in the focusing: every wall figure must be quoted as shown AND wrong, and a rule should refuse to draw when the drawn length is far beyond what a house holds. Neither change is made here: Crane's rule and my frozen script stay as they are.
No switch is judged yet (needs G503 and G504). G503 and G504 not run.

## The alarm line changed at 21:05, after seeing G502 (coordinator's change, not a prediction)
Old: a control raises the alarm if it shows over 0.10. New: over 0.10 shown with 0.30 wrong or less. Why: `shown` can be bought by painting the whole floor (tones shuffled: 268 m, 0.97 wrong). Under the new line no G502 control raises the alarm.
Added to every score from now on: excess = shown minus what random lines of the same lengths show on the same wall list (mean of 100 draws), so painting earns nothing. Computed by `sim/lab/ant_wall_excess.py`, which runs the frozen script unchanged and only adds the number.

## Excess over chance, G502, 21:14 (wall_excess_output.txt, shift_base_output.txt)
| | shown | wrong | random lines, same lengths | excess |
|---|---|---|---|---|
| base | 0.75 | 0.19 | 0.03 | +0.72 |
| tones shuffled, 268 m | 0.76 | 0.97 | 0.53 | +0.23 |
| mirrored front to back | 0.16 | 0.83 | 0.03 | +0.13 |
| sides swapped / walls moved 2.5 m | 0.00 | 1.00 | 0.03 / 0.01 | -0.03 / -0.01 |

Random lines overlap, the rule's own lines are evenly spaced, so random lines cover less and painting still earns +0.23. Fix, tried once with the guess written first: compare with the same drawing slid in depth (every slide of 0.5 m or more). Base 0.01, excess +0.74. Tones shuffled 0.70, excess +0.06. I propose the slid drawing as the chance figure; it is the coordinator's choice which to print. The switch results do not change.
