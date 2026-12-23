# Holes in the band, fewer steps, which part works (Lynx)

## Prediction, written 00:13 before any cut. G502 west and front pole, rule C frozen.
1. Mobile bands, 2.7 to 2.9 and 4.2 to 4.4 GHz taken out (about half the tones): left empty, the walls are gone (shown under 0.10 or wrong over 0.5). With sparse gap filling they come back to within 0.10 of the full band.
2. 16 or 32 MHz steps (repeat 9.4 or 4.7 m): walls gone (shown under 0.15). A random third of the tones: about half of the full band's shown.
3. 1.6 to 2.4 plus 3.4 to 4.2 GHz: clearly worse than the whole (under 0.25 shown).

## Result (04:07 on 23 Dec, simulated scans, aimed pole scans of G502 west ; front, rule C frozen)
**Leaving the mobile bands out works only if the gaps are filled by calculation.** Filled, the walls come out within 0.05 (mobile only out) or 0.08 (mobile and aircraft bands out) of the full band's "shown". Left empty, the picture is junk.

shown = share of true wall places with a line; wrong = share of lines with no wall; m = metres of line drawn. All depths, both floors.
| tones used | count | shown / wrong, west ; front |
|---|---|---|
| 1.6 to 4.8 GHz, all | 401 | 0.35/0.21 ; 0.30/0.23 |
| 1.6 to 4.4 | 351 | 0.35/0.21 ; 0.30/0.23 |
| 2.0 to 4.4 | 301 | 0.36/0.21 ; 0.30/0.23 |
| mobile out of 1.6 to 4.4, gaps empty | 194 | 0.62/0.73 of 86 m ; 0.35/0.80 of 70 m |
| mobile out, gaps filled (setting .02) | 194 | 0.31/0.20 ; 0.30/0.22 |
| mobile out, filled (setting .003) | 194 | 0.32/0.27 ; 0.32/0.21 |
| mobile and aircraft out, empty | 142 | 0.79/0.85 of 309 m ; 0.68/0.92 of 252 m |
| mobile and aircraft out, filled .02 | 142 | 0.27/0.23 ; 0.26/0.21 |
| mobile and aircraft out, filled .003 | 142 | 0.32/0.31 ; 0.27/0.20 |
| 1.6-2.4 plus 3.4-4.2, empty | 202 | 0.22/0.69 ; 0.00/0.96 |
| 1.6-2.4 plus 3.4-4.2, filled .003 | 202 | 0.09/0.35 ; 0.00/1.00 |
| 3.8 to 4.8 (the only wide run free of mobile) | 126 | 0.31/0.88 of 104 m ; 0.10/0.94 of 64 m |
| 16 MHz steps | 201 | 0.21/0.76 ; 0.66/0.66 |
| 32 MHz steps | 101 | 0.28/0.89 ; 0.79/0.82 |
| random third of the 8 MHz tones | 134 | 0.81/0.82 ; 0.54/0.87 |

High "shown" next to wrong 0.6 or more means the map is covered in lines, not that walls were found.

**Left out.** Mobile: 1710-1785, 1805-1880, 1920-2200, 2300-2400, 2496-2690, 3300-3800 MHz (UAE 15 of the [UAE National Frequency Plan 2024](https://tdra.gov.ae/-/media/About/regulations-and-ruling/Regulations/Spectrum-and-Radiation/National-Frequency-Plan-2024-En.ashx)). Aircraft: 2700-2900 MHz (radar) and 4200-4400 MHz (altimeters), plus 2690-2700 MHz where the plan's UAE 4 forbids all sending (the "mobile only" rows keep that one tone; a real request must drop it).

**For the TDRA question.** Ask for 1.6 to 4.2 GHz with these gaps: 1710-1785, 1805-1880, 1920-2200, 2300-2400, 2496-2900, 3300-3800. No single unbroken band free of mobile draws the walls. What stays on the air is still shared with others (1610-1626.5 aircraft navigation, Wi-Fi at 2.4 GHz, fixed links 3.8-4.2), and the level is still far above the ordinary wideband limit (hardware.md), so it remains a special permit.

**Seconds per antenna place** (8 MHz steps, calculated): all of 1.6-4.4, 351 tones: 0.35 s at 1 ms a step, 3.5 s at 10 ms. Mobile out, 194: 0.19 s / 1.9 s. Mobile and aircraft out, 142: 0.14 s / 1.4 s. Fewer steps by going 16 or 32 MHz, or a random third with gaps empty, does not work.

**Limits.** One house, two faces; G503 not run with holes. The filling is a few-echo fit (l1, sparse recovery), computed from the kept tones only; it has not met a real radio, its noise, or spill from a transmitter into the gaps. West's control is weak with any band: with the true walls erased from the map, 7 of 18 m are still drawn (full), 5 to 12 m (filled); front draws 0.0 m. On the older, not aimed scans the same filling did worse (0.15/0.15 ; 0.21/0.29, mobile and aircraft out).

Prediction: 1 right (empty fails, filled within 0.10). 2 right for 16 and 32 MHz; the random third is junk, worse than my "half". 3 right.

Scripts: sim/lab/lynx_holes_aim.py (in memory, no copies), lynx_holes.py (older scans). Runs: holes_aim_runs.txt, holes_runs.txt.
