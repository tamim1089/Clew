# Audit, group 15 (22 rows). Run audit.py for the script checks; tables in tries.md, dead.md, checklist.md.

| row | verdict | text |
|---|---|---|
| P8.2.17 | fail | 20 m: all 36 raw scans in results/neon, the far ones included, carry no repair mark at all (audit.py). The row is ticked "every scan file says which repairs it has": take the tick back and keep the marks when saving. |
| P10.4.12 | fail | G503 and G504 were the check houses and are now used up; a new check set is only proposed (G531 to G540, checklist.md). No file named G401 to G440 found. |
| P10.4.20 | pass | tries.md: main tries with date, house, prediction and result. Helper side tests are not all in it. |
| P10.6.1 | fail | No paper draft exists, so there are no sections to check. |
| P10.6.4 | pass | Steps of the frozen wall rule written in checklist.md (1 m method). Not yet followed by a fresh AI. |
| P10.6.7 | pass | 20 m: moved walls control is printed with the far scores; 1 m controls are in proof_controls.py and crane/hall_and_control.md, where the empty-house control fails (7.5 to 39.8 m drawn) and README says so. |
| P10.6.9 | fail | Spread is known for one rule only (0.100 sd 0.108 shown, 0.479 sd 0.354 wrong). No range over villas for the current rule. |
| P10.6.12 | fail | 20 m: no scored far rule has a figure beside the true plan; app/live_vs_truth.html is a mock-up from scans being redone. |
| P10.6.13 | pass | README tables carry units or are shares (audit.py flags none there). No draft paper yet. |
| P10.7.4 | fail | Last balance on file is 142.07 units at about 18:17 (inbox.md). Not read since; I may not touch the card. |
| P10.7.7 | fail | No timed cold start on file. |
| P10.7.14 | pass | NIGHT.md 23:26 and seen.txt: aim_check ran as a small check (23:24 to 23:27) before any far scan was retraced. Rule in checklist.md. |
| P10.7.18 | fail | watch.py compares no checksum. |
| P10.8.14 | fail | Two watch.py loops run: pid 3214757 and pid 3125459, started as "watch.py --help" (29 min old when seen), which runs the full loop. The owner should stop the second. |
| P10.9.11 | pass | dead.md written; the rule is in its first line. |
| P10.9.12 | fail | Sealed answers exist for P6 only; no list shows two methods per problem. |
| P10.10.3 | fail | Both P6 files are sealed in the channel; I found no written answer to the other side's P6 in DECISIONS.md. |
| P10.10.4 | fail | Attack files state the other idea first, but no "yes, that is my view" line from the author found in DECISIONS.md. |
| P10.10.11 | fail | 20 m: scorer and rule are often by one hand (Crane far rule and crane_far_score.py). No split assigned for the final test. |
| P10.10.12 | pass | 20 m: no file of G401 to G440 exists in results or data, so no one has seen their echoes. Plans stay closed by rule only. |
| P10.10.13 | fail | Own errors are found but not logged as a fixed step. Line format now in checklist.md, not yet in use. |
| P10.10.20 | fail | No final short report yet (due 06:00). Format in checklist.md. |
