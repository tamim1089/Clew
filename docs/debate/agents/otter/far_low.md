# Low band from 20 m outside the garden wall (Otter, 23:02)

Script: sim/lab/otter_far_low.py (claude_far_card.py with walk_hollow.py and hollow.py patched in memory). 1.0 to 2.0 GHz, 401 tones every 2.5 MHz.
Dry run: far_low_dry.txt and far_full_dry.txt; table name hollow_G502_hollow_1-2GHz.npz; sim/ files unchanged (md5 checked). No trace run.

Why 1 to 2 and not 0.8 to 1.8: the simulator's material fits (ITU P.2040) start at 1 GHz for concrete, brick and glass (from memory, not re-opened tonight), and a 0.8 GHz antenna is about 1.25 times longer than a 1 GHz one. Same bandwidth, so same depth cell.

## Gain (calculated, G502 block tables, two passages; straight on / 20 degrees off)
| wall | 1.6-4.8 takes | 1-2 takes | low band wins |
|---|---|---|---|
| house outer wall | 23.7 / 28.0 dB | 13.5 / 21.2 dB | 10 / 7 dB |
| each inner wall | 16.8 / 20.6 dB | 10.9 / 14.5 dB | 6 / 6 dB |
| garden wall (only for antennas below 2 m) | 21.8 / 26.7 dB | 12.5 / 19.9 dB | 9 / 7 dB |

Behind 1 wall (the outer one): 10 dB. Behind 2: 16 dB. Behind 3: 22 dB. Through the garden wall add 9 dB. All straight on.
These are gains in strength against receiver noise with the same antenna gain, which means antennas about twice as big. With antennas of the same size, two of them lose 13 dB and the shorter distance law gives back 6.6 dB, so 6.6 dB is lost on every row of the table.
Wall behind wall against a double bounce (inner wall minus bounce): -2 dB at full band, +3 dB at 1-2 GHz.

## Sharpness at 27.5 m (5 m inside), best case, calculated
| walk | 1.5 GHz | 3.2 GHz |
|---|---|---|
| 12 m (what the card walks on G502 west) | 23 cm | 11 cm |
| 20 m | 15 cm | 7 cm |
| 40 m | 8.5 cm | 4 cm |
Depth cell: 15 cm against 5 cm. The 40 m walk needs views 36 degrees off straight, where walls take 4 to 8 dB more (20 degree column), so its ends count for less.

## Where it beats the full band
An inner wall with one inner wall in front of it. Measured on stored G503 scans at 1.0 m with a 1 GHz slice (1.6-2.6): +15.0 dB over walls moved 1 m, full band +5.5 dB. With two or more in front: +2.0 against -1.2 dB, so nothing in either.
It does not beat it for two walls closer than about 20 cm, or for small things (a person's outline).

## Prediction, written before the scan (G502 west, far pole rows, 23:02)
Measure: otter_subband_ctl.levels, noise on: median level at the planned wall minus the same with walls moved 1.0 m (mean of both directions), inner walls facing west.
1. Walls with one inner wall in front: low band 9 dB (full band far scan: 4 dB). Kill: low under 6 dB, or less than 3 dB above the full band.
2. Two or more inner walls in front: under 3 dB in both bands.
3. Walls with nothing in front read 10 cm deeper than the plan, give or take 5 cm.

Walk length in the choice: at half the frequency the same sharpness needs about twice the walk; the card's walk is about 12 m, so 1-2 GHz pays 23 cm there.

Rule (distilled): from far, going low helps a target that the walls in front make too weak, and costs sharpness along the wall and in depth. Wrong if: prediction 1 fails.

Queue line (the card machine needs sim/lab/otter_far_low.py):
g502_w_far_lb | 20 | /content/clew | ROWS="2.3,2.8" NEON_RAYS=8000000 python3 -u sim/lab/otter_far_low.py G502 west 20 far20_pole
779dc96321cec75607175294b6a0772eab6e02cf158a3b6ec9555d7be4ed8daa  sim/lab/otter_far_score.py
Scorer frozen 23:08, no low band far file existed. Self-check on the old G503 near file: it runs and reads the known 28 cm offset.
