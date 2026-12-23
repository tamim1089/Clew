# How narrow may the radio be before the walls are gone? (Lynx)

**04:56 note: the half-band result below does not hold on the newer aimed scans.** There (G502, rule frozen, simulated) 1.6 to 3.2 GHz shows 0.39 west (0.59 wrong) and 0.42 front (0.21 wrong), 3.2 to 4.8 shows 0.38 (0.50) and 0.30 (0.24), against 0.35 (0.21) and 0.30 (0.23) for the full band (now_out.txt). The table below is from the older scans.

## Prediction, written 23:50 before any band was cut
Crane's rule C as frozen, G502 west and front pole and G503 front, walls of both floors under 6 m depth.
1.6 GHz of band: within 0.05 of the full 3.2 GHz. 800 MHz: shown falls by about a third. 320 MHz: under 0.15 shown, over half the lines wrong. 80 MHz: no better than the same walls moved 1 m.
My guess for the narrowest useful radio: 800 MHz.

## Result (00:07, simulated scans, rule C frozen, nothing retuned)
**1.6 to 4.4 GHz is enough; 2.0 to 4.4 GHz scores the same on G502** (corrected 03:45 after Ibis's check: 2.0 to 4.4 gives 0.38/0.12 west, 0.39/0.18 front; on the unseen house G503 it falls from 0.18 to 0.09 shown). With half the band (1.6 GHz) the walls are gone.

shown / wrong, all depths, G502 pole scans (west ; front):
| band, GHz | width | shown / wrong |
|---|---|---|
| 1.6 to 4.8 | 3.2 | 0.37/0.12 ; 0.38/0.18 |
| 1.6 to 4.4 | 2.8 | 0.36/0.12 ; 0.38/0.18 |
| 1.6 to 4.0 | 2.4 | 0.27/0.15 ; 0.30/0.22 |
| 2.4 to 4.8 | 2.4 | 0.16/0.14 ; 0.16/0.00 |
| 1.6 to 3.2 | 1.6 | 0.06/0.80 ; 0.00/1.00 |
| 3.2 to 4.8 | 1.6 | nothing drawn |
| 1.6 to 2.4, 2.4 to 3.2, 4.0 to 4.8 | 0.8 | 0.00 to 0.17, wrong 0.60 to 0.75 or nothing |
| 320 MHz at 1.6, 2.4, 3.2 | 0.32 | 0.00 to 0.47, wrong 0.59 to 1.00; drawn just as much with the walls cut out |
| 2.40 to 2.4835 | 0.08 | 0.00 to 0.12, wrong 0.83 to 1.00 |

- The house the rule had not seen, G503 front, fails at every band (full 0.18/0.73). Its best is 3.2 to 4.8: 0.26/0.41.
- Under 6 m depth: G502 west draws nothing at any good band; G502 front 0.24/0.00 at 3.2, 2.8 and 2.4 (from 1.6) GHz of band, nothing at 1.6.
- Is it the rule's fixed limit? No: picking the best limit WITH the answer (lynx_band_ceiling.py, a ceiling, not a result), 1.6 GHz halves and everything narrower show at most 0.02 with wrong under 0.3.
- Is it the face's zero? No: same within 0.02 m on every band.
- Depth cell (c/2B) is 9 cm at 1.6 GHz of band, under the 20 cm scoring distance, so it is not the cell either. No second cell number is kept.
- Taper along the 0.9 m listening row (cos squared): front 0.36/0.21, G503 0.18/0.72. On west my first run tapered along the depth axis and so did nothing; Ibis's corrected run gives 0.34/0.12. Changes nothing much.
- Other antenna patterns cannot be applied to stored sums; they need a new trace.

Limits: two houses, one rule, rule C's limit was chosen on the G502 full band (so the full band is favoured there; the ceiling check covers this), rays not converged behind 6 m, block is drawn, not measured.
Prediction: wrong. I said 800 MHz would do and 1.6 GHz would equal the full band.

**For Seal:** the wall sweep in hardware.md, 1.6 to 3.2 GHz, draws no walls in these scans. 2.0 to 4.4 GHz was enough on G502; 1.6 to 4.4 (757 tones at 3.7 MHz) too.

Scripts: sim/lab/lynx_band.py, lynx_band_ceiling.py. Runs: band_runs.txt, band_ceiling.txt.

## Rows
P10.5.5 | solved | 20 m: 1.6 to 4.4 GHz scores as the full band on G502 (simulated); whether half the band is enough depends on the scan (see the 04:56 note) | lynx/band.md
P3.5.16 | test | 20 m: picking a half after measuring the wall cannot work on G502 (both halves empty); on G503 the top half is better than the full band (0.26/0.41 against 0.18/0.73) but still fails | lynx/band.md
P3.5.1 | test | 20 m: under 1.6 GHz is not in the stored tones; 1.6 to 2.4 alone draws 0.00 to 0.17 with 0.68 to 0.81 wrong. Needs a trace below 1.6 | lynx/band.md
P3.5.2 | test | 20 m: 1 to 2 GHz is not in the stored tones; from 1.6 a 0.8 GHz piece shows no usable wall, so a 1 GHz piece is unlikely to (not run) | lynx/band.md
P3.5.4 | test | 20 m: 5 to 8 GHz is not in the stored tones; 4.0 to 4.8 alone shows almost nothing | lynx/band.md
P3.5.14 | test | 20 m: dropping tones only lost walls on G502; weighting tones by the wall's pass was not run | lynx/band.md
P3.5.9 | test | 20 m: tone order matters only for moving things; the stored wall scans are still, so not tested | lynx/band.md
P3.5.15 | test | 20 m: a hollow block's pass band is in these traces' block table; no unit-cell run made here | lynx/band.md
P3.5.19 | test | 20 m: phase codes cannot be tried on stored sums; not tested | lynx/band.md
P3.6.1 | ruled out | 20 m: one patch covers about 83.5 MHz; that band draws no wall (0.00 to 0.12 shown, 0.83 to 1.00 wrong), so it is no wall antenna; people use is untouched by this | lynx/band.md
P3.6.2 | test | 20 m: a 2 by 2 patch needs a trace with its pattern; not tested | lynx/band.md
P3.6.5 | test | 20 m: circular polarisation needs a trace; not tested | lynx/band.md
P3.6.14 | test | 20 m: element side lobes cannot be changed after the trace; not tested | lynx/band.md
P2.4.19 | ruled out | 20 m: a taper along the listening row changes shown and wrong by 0.03 at most on three faces | lynx/band.md
P1.7.10 | test | 20 m: narrowing the band loses walls; more than 3.2 GHz is not stored, so a wider cell test was not run | lynx/band.md
P1.10.12 | test | 20 m: no crossed-polarisation channel in the far scans; not tested | lynx/band.md
P2.9.6 | test | 20 m: not touched by the band runs; antenna patterns need a trace | lynx/band.md
P6.5.13 | test | 20 m: patch gain for people needs a trace; not tested | lynx/band.md
P6.5.15 | test | 20 m: not touched by the wall band runs; at 2.4 GHz and 83.5 MHz wide there are no walls | lynx/band.md
P1.10.7 | test | 20 m: power was not changed here; earlier text stands | lynx/band.md
