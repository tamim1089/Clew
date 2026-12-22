# Table of tries, night of 22 to 23 December (P10.4.20). All simulated or calculated.

Source: docs/debate/NIGHT.md log, sim/lab/claude_wall_rule*.py, /home/hex/ai-bridge/helpers.md. Not every helper side test is here.

| time | try | house | setup | prediction | result (shown / wrong share) | outcome |
|---|---|---|---|---|---|---|
| day | rule with v8 limit, each house left out | G502 to G505 | 1 m | none written | 0.138 / 0.072; redraws 0.100 / 0.479 | weak |
| 21:17 | Crane fixed limit | G503 | 1 m | alive | 0.00 / 0.11 | dead |
| 21:17 | same plus Otter delay 25 cm | G503 | 1 m | alive | 0.49 / 0.11 | under line by 0.01 |
| 21:25 | Crane fixed limit | G504 | 1 m | alive | 0.00 shown, 0.0 m drawn | dead |
| 21:21 | lower limit behind found walls | G503 | 1 m | gain | 0.52 / 0.33 to 0.56 / 0.74 | dead |
| 22:47 | claude_wall_rule.py, once | G501 | 1 m | 0.60 / 0.22 | 0.52 / 0.09 | alive |
| 22:47 | claude_wall_rule.py, once | G505 | 1 m | 0.60 / 0.22 | 0.55 / 0.16 | alive |
| 22:47 | claude_wall_rule_fb.py, once | G503 | 1 m | 0.45 / 0.25 | 0.81 / 0.39 | dead |
| 22:47 | claude_wall_rule_fb.py, once | G504 | 1 m | 0.50 / 0.30 | 0.35 / 0.41 | dead |
| 22:59 | claude_wall_rule_fb.py | G501 | 1 m | as above | 0.41 / 0.40 | dead |
| 22:48 | Wolf rhythm rule on false people | 17 floors | 1 m | under 0.39 a house | 1.06 a house, 0 of 9 removed | dead |
| 23:12 | Claude rule, west pole | G502 | 20 m | none | 0.68 / 0.50 | fail |
| 23:12 | Crane far rule, west pole | G502 | 20 m | none | 0.77 / 0.63 | fail |
| 23:12 | Crane far rule, front pole | G502 | 20 m | none | 0.54 / 0.30 | alive on practice |
| 23:14 | Otter two-height agreement | G502 west | 20 m | 0.60 / 0.50 | 0.07 / 0.00 | dead |
| 23:22 | rule C, 4 MHz tone step | G502 west | 20 m | folding matters | 0.36 / 0.12 (8 MHz 0.37 / 0.12) | folding is not the cause |
| 23:26 | Badger seed check of 20 m scans | G502 | 20 m | converged | seeds differ by 5 dB under inner echo | wrong scan |
| 23:27 | aimed rays AIM=0.9 | G502 | 20 m | converged | seeds differ by -11 dB | still wrong scan |

The 20 m rows of this table come from scans that were later found not converged behind 6 m.
