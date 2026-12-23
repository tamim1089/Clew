# Where the wrong ground-floor lines come from, 23 December

Simulated, stored scans, frozen reader, strict count, seen houses. Wrong metres; in brackets the share random depths put in that bin. Script sim/lab/otter_bins.py.

| Bin (first that fits) | G501 | G502 | G503 | G504 | All four |
|---|---|---|---|---|---|
| second line, same wall | 0.0 (0%) | 2.2 (0%) | 0.0 (0%) | 0.0 (0%) | 2.2: 7% (0%) |
| a other floor's wall | 1.5 (8%) | 0.2 (3%) | 3.8 (10%) | 0.0 (6%) | 5.5: 17% (7%) |
| b wall 0.3-0.6 nearer | 0.0 (6%) | 0.0 (6%) | 0.0 (6%) | 0.0 (9%) | 0.0: 0% (6%) |
| c true wall + g or 2g | 0.0 (20%) | 0.0 (20%) | 0.0 (18%) | 0.0 (17%) | 0.0: 0% (19%) |
| d twice a true depth | 0.0 (5%) | 0.0 (2%) | 0.0 (3%) | 0.0 (6%) | 0.0: 0% (4%) |
| e door or window gap | 3.4 (2%) | 1.4 (1%) | 6.0 (3%) | 2.7 (3%) | 13.5: 43% (2%) |
| f furniture, stairs, slab edge | 0.1 (12%) | 1.2 (18%) | 0.1 (13%) | 0.0 (14%) | 1.4: 4% (14%) |
| g nothing there | 0.7 (48%) | 0.9 (51%) | 4.7 (47%) | 2.7 (45%) | 9.0: 28% (48%) |
| wrong of drawn | 5.7 of 14.7 = 0.39 | 5.9 of 19.8 = 0.30 | 14.6 of 25.5 = 0.57 | 5.4 of 12.4 = 0.44 | 31.6 of 72.4 = 0.44 |

If 'second line, same wall' is no longer drawn: G501 0.39, G502 0.21, G503 0.57, G504 0.44; 1 of 4 at 0.30 or less

If 'a other floor's wall' is no longer drawn: G501 0.32, G502 0.29, G503 0.50, G504 0.44; 1 of 4 at 0.30 or less

If 'b wall 0.3-0.6 nearer' is no longer drawn: G501 0.39, G502 0.30, G503 0.57, G504 0.44; 1 of 4 at 0.30 or less

If 'c true wall + g or 2g' is no longer drawn: G501 0.39, G502 0.30, G503 0.57, G504 0.44; 1 of 4 at 0.30 or less

If 'd twice a true depth' is no longer drawn: G501 0.39, G502 0.30, G503 0.57, G504 0.44; 1 of 4 at 0.30 or less

If 'e door or window gap' is no longer drawn: G501 0.20, G502 0.24, G503 0.44, G504 0.28; 3 of 4 at 0.30 or less

If 'f furniture, stairs, slab edge' is no longer drawn: G501 0.38, G502 0.25, G503 0.57, G504 0.44; 1 of 4 at 0.30 or less

If 'g nothing there' is no longer drawn: G501 0.36, G502 0.26, G503 0.48, G504 0.28; 2 of 4 at 0.30 or less

## Verdict
Fix (e), lines drawn across door and window gaps: 13.5 of 31.6 wrong m (43 %, random depths 2 %). Without them 3 of 4 houses reach 0.30 or less (G501 0.20, G502 0.24, G503 0.44, G504 0.28; G504 still shows only 0.29).
Of the 13.5 m, 8.0 are shut doors and 5.5 open doorways (windows: none). Open doorways alone are not enough: G501 0.31, G502 0.30, G503 0.54, G504 0.33, so 1 of 4.
Physical information, not tried on a scan:
- open doorway: antenna at 1.2 m with 8 m of walk (Astra, calculated: dip 15 to 19 dB against 3 to 5 with 0.45 m);
- shut door: its pattern over frequency. A leaf of about 4 cm wood (assumed, er 2.6) has a reflection null near 2.3 GHz; a 10 cm block (er 5.24) has them every 0.65 GHz (calculated, flat slabs).
Floor label (a) is 5.5 m (17 %) and alone gives 1 of 4. Rows 2.8 and 3.3 m give a height cell of about 2.4 m at 26 m, floors are about 3.5 m apart (calculated): too coarse to lean on.
