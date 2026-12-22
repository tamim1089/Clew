# Working notes, agent `proof` (server name Badger), 2026-12-22

Every number here has a status: calculated, simulated, source (read by me), or lead (seen, not opened).

## 1. What 40 sealed villas can prove (calculated, sim/lab/proof_stats.py)

Independent cases needed to say "at least 99 %" with one-sided 95 % confidence (exact binomial):
0 misses 299, 1 miss 473, 2 misses 628, 3 misses 773, 4 misses 913, 5 misses 1049.
A rate of at most 1 false person per 100 houses needs the same numbers, in houses.

40 villas, all passing, only shows that at least 92.8 % of villas of this type pass. 39 of 40: 88.7 %. 38 of 40: 85.1 %.
0 false people in 40 houses: the true rate can still be 7.2 %. 1 false: 11.3 %. 2 false: 14.9 %.

Doorways, 360 open and 360 shut over 40 villas. Zero misses gives a lower bound of 99.2 % only if doorways fail
independently. If doorways of one villa fail together with correlation 0.05, the same result gives 98.8 %.
The 299 needed cases survive only if that correlation is below 0.026.

Walls, the protocol's method (draw villas again with replacement), simulated 2000 studies per case:

| true share shown | how misses sit | "reached" by the point value | by the lower end of the range |
|---|---|---|---|
| 98.5 % | 10 % of villas hard | 35 % | 7.5 % |
| 99.0 % | 10 % of villas hard | 61 % | 17 % |
| 99.0 % | 5 % of villas hard | 62 % | 14 % |
| 99.0 % | spread evenly | 61 % | 7.7 % |
| 99.5 % | spread evenly | 97 % | 47 % |
| 99.8 % | spread evenly | 100 % | 90 % |

A valid 95 % range would pass a system sitting exactly at 99 % about 2.5 % of the time. With 40 villas it passes
8 to 17 %. A 99 % range still passes 11 %. 80 villas: 9 %. 160 villas: 6 %.

So: decide now that "reached" means the lower end, print beside it how many villas met 99 % on their own,
and do not open G401 to G440 until practice villas show about 99.8 %. Otherwise the one-time test is wasted.
The protocol text (test_protocol_99.md) does not say which of the two "reached" means.

## 2. Repair ticks that say more than the files do

- P8.2.17 (every scan file says which repairs it has): false as stated. The small copies drop `edge_fix` and
  `diffraction` (sim/lab/scan_small.py keeps a fixed list). The back, east and west scan files of G501 that I
  opened have no `diffraction`, `element`, `hard` or `seed` mark, and the lines that save them do not write one
  (sim/lab/around_hollow.py line 70, around.py line 67).
  scan_check.py does not test edge_fix, diffraction, seams or ray_share.
- P8.2.10 (rays behind walls): partly. Own table (simulation_realism_2026-12-22.md lines 124 to 129): behind 3 or
  more inner walls 8 million rays are -3.0 dB one way against 16 million, so -6 dB there and back.
- P8.2.7 (thin sheet edges): the jump is repaired; edge strength is still 0.5 to 7.5 dB too strong.
- P8.2.3 (seams): within 1 dB to 0.3 m from the seam, up to 10 dB off at 3 m.
- P8.2.5 (duplicate table): holds; about 1 % of paths are still dropped at random (Sionna's two hash tables).
- P8.1.5 (double diffraction): Sionna RT 2.2.1 supports first order only (sb_candidate_generator.py, about line 429).


## 3. What the wall number survives (simulated, G502 west and east at 1 m, yard removed)

The team scorer reruns as 0.80 / 0.76 / 0.64 / 0.19 of walls shown at up to 50 / 20 / 10 / 1 % wrong (sim/lab/proof_poserr.py).

- Receiver noise 33 dB above the simulator's: 0.75 at 20 % wrong. 36 dB: 0.70. 40 dB: 0.40. 53 dB (bare LibreVNA): 0.00.
  One 20 dB amplifier gives about 33 dB; 1 ms per tone buys about 7 dB more (calculated).
- Antenna offsets 2 to 20 mm, sway 0.5 to 5 cm: 0.64 to 0.77. Sway during a sweep of 4, 40, 400 ms: 0.76, 0.78, 0.74.
- The 10 % and 1 % columns swing between 0.00 and 0.76 with these changes. Quote only the 20 % column.
- Controls (sim/lab/proof_controls.py): noise only, shuffled tones, shuffled places, swapped sides, walls of G503 and
  G501, walls moved 2.5 m: 0.00 each. Limit set on one half of the walk: 0.64 at 0.08 wrong one way, 0.98 at 0.51 the other.

## 4. Two sides (sim/lab/proof_witness.py)

Yard removed: stronger side 0.76; both sides required (within 0.3 m) 0.56; weaker side 0.56. Marks heard by both were
0.16 to 0.21 wrong, by one side only 0.00 to 0.02. With the yard left in: stronger side 0.00, weaker side 0.35.
One villa, 11.3 m of wall, so these are signs from one house.

## 5. Materials, once through at 3.2 GHz

| what | measured by NIST (read in part) | simulator (calculated) |
|---|---|---|
| dry 203 mm hollow block | 14.9 dB (11.3 at 2 GHz) | 18.3 median of 24 drawn blocks |
| plain concrete 203 mm | 46 dB | 18 (ITU); HARD villas draw 18 to 52.8 |
| dry lumber 38 mm | 3.8 dB (wet 5.4) | 0.9 |
| 6 mm glass | 1.8 dB | 2.6 |
| drywall 6 mm / plasterboard 13 mm | 0.3 dB | 1.3 (13 mm) |
| bar grid, 19 mm bars at 140 mm | 2.8 dB | not in the scene |

No UAE block, and no wet or plastered block, was measured in anything I opened. Team estimates: plaster adds 0.5 to 2 dB,
damp adds 1, 3 or 8 dB (no source opened). The mattress in sim/villa.py is assumed, about 59 dB once through.

## 6. First real test

Kit: LibreVNA, one 20 dB amplifier, two antennas, a metal plate, about USD 1,500 to 1,700 (team buy lists).
Set up: one hollow block wall in a yard, antennas 1 m off each face at 1.2 m height, 1.6 to 4.8 GHz, 1 kHz filter,
several sweeps, about 1 microwatt. Written down first, from a trace of this set up:
through loss 14 to 18 dB with plaster (drawn blocks 13.3 to 16.3, NIST 13.0 as four tone means); plate 1.5 m behind
loses twice the through loss within 6 dB; face echo 7 to 13 dB under the 0.6 m plate (guess, to be replaced by the trace).
The simulator's wall is wrong if the loss is under 11 or over 20 dB, or the face echo is outside 4 to 16 dB.
This needs hex: purchase, the TDRA question, the wall owner's consent.

## 7. The officer, the law, the price

First five seconds: where people are, how sure, what was not searched, the doors (my design proposal, not tested).
NIJ 245746 (read in part): practise first; the unit must not move while scanning; a scan under a minute; sleeping or
shallow breathers may be missed; fans, curtains and people behind the operator give false signals; metal blocks;
it should not be the only reason for entry. 2012 prices there: Range-R USD 6,000, Xaver 100 USD 9,000, Xaver 400 USD 47,500.
Camero's 2022 brochure claims room layout with dimensions for the Xaver 1000, so a room plan alone is not new.
UAE (primary texts): TDRA UWB and SRD Regulations V5.0, class authorisation on a no interference basis (art 3.2);
2.4 GHz radiodetermination 25 mW; wall radar per EN 302 066 (mean at most -51.3 dBm/MHz 1.6 to 3.4 GHz, -41.3 to 5 GHz,
peak -30), used in contact with or within 1 m of the wall. Telecom law of 2003, art 50: no wireless sending without
authorisation; art 72: up to 1 year and AED 50,000 to 200,000 (WIPO copy; later changes not checked). No police
exemption found. ICNIRP 2020 Table 5: 10 W/m2 for the public above 2 GHz; 25 mW at 0.3 m is 0.022 W/m2 (calculated).

## 8. Q8 and the marks

The G502 files behind the 76 % (and the low rows with doors, people, cat and shoe) hold no repair mark and used
2,000,000 rays; the counting rule asks 8,000,000 (13 files, sim/lab/proof_scan_check.py, which had skipped them).
I read only their key names and ray counts, the people row file included; no echo of it was opened.
G502's inner wall is all first in line from west or east; G503 64 %, G504 83 %. The dead lines for Crane's frozen limit
are in q8_before.md, written before any G503 or G504 scan landed (G503 west landed 21:06).

## 10. G503 (21:11 to 21:17)

Frozen rule: 0.00 shown, 0.11 wrong at -32.5 dB (16.6 m drawn). No limit from -60 to -5 dB passes; the most shown is
0.08 (sim/lab/proof_q8_verdict.py G503).
Before saying the walls are invisible, sim/lab/proof_g503_look.py looked at the first walls one by one:
- echoes are there, -27 to -40 dB against the outer wall, 25 dB or more above the level beside them;
- the strongest part sits +0.24 to +0.28 m behind the plan on G503 and +0.10 to +0.14 m on G502, at every depth and on
  both faces, while the outer wall itself sits at 0.00 m;
- one echo is a smear from about -0.1 to +0.4 m: the block's front face, voids and back face;
- the walls mirrored along the face fit far worse, so the scan is not turned round.
The scorer allows 0.2 m, so G502 passes and G503 fails on where the line is drawn.

Leading edge rule (sim/lab/proof_edge_rule.py): first sample within 10 dB of the peak in the 0.45 m before it, plus
0.08 m. First form (stop at the first dip) gave 0.03. Second gave G503 0.49 shown, 0.11 wrong; G502 unchanged at 0.75
and 0.19; walls moved 2.5 m 0.00. By wall: nothing in front 14.7 of 19.6 m (75 %; G502 8.4 of 11.2 m, 75 %), behind
another wall 0.0 of 10.3 m. No single limit passes both houses under this rule (G503 up to -34 dB, G502 from -33.5 dB).
Both houses are practice for this rule. Its one test is G504 (q8_edge_before_G504.md, written 21:16:58, no G504 file then).

## 9. Dropped, and what killed it

- Loss through the house counts walls: a 4 to 5 dB spread over five walls (Beaver, calculated).
- Both sides must see a wall: costs 0.2 of walls and the doubles were more often wrong (section 4).
- One officer sends to the other for breathing: adds little (Lynx, Wolf; their runs, not rerun).


## 11. One fixed outer wall for every house (21:20 to 21:22, sim/lab/proof_fixed_wall.py)

The focusing took the outer wall's permittivity from the house file: 3.12 for G502, 3.87 for G503. The drawn blocks
delay the wave like a 0.2 m slab of 5.49 and 7.07 (through delay, 1.6 to 4.8 GHz). That gap alone is 11.5 cm of
G502's 11 cm offset and 14 cm of G503's 25 cm (calculated); the rest of G503's is the inner wall's own echo.
Middle of 24 drawn blocks 5.07, lowest 3.94, highest 8.51. Shown / wrong:

| wall used | G502 peak | G502 edge | G503 peak | G503 edge |
|---|---|---|---|---|
| house file | 0.75 / 0.19 | 0.75 / 0.19 | 0.00 / 0.11 | 0.49 / 0.11 |
| fixed 5.07 | 0.75 / 0.15 | 0.75 / 0.15 | 0.33 / 0.11 | 0.49 / 0.11 |
| fixed 3.5 | 0.75 / 0.19 | 0.75 / 0.19 | 0.00 / 0.11 | 0.49 / 0.11 |
| fixed 3.94 | 0.75 / 0.12 | 0.75 / 0.12 | 0.00 / 0.11 | 0.49 / 0.11 |
| fixed 8.51 | 0.75 / 0.13 | 0.66 / 0.13 | 0.49 / 0.11 | 0.46 / 0.11 |

So the edge rule needs no knowledge of the wall. The outer windows and doors still come from the file; a camera sees them.
