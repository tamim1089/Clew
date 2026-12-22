# Group 18 MATERIALS, prediction written 23:55, before the card run (nothing traced)

Script: sim/lab/fox_mat_card.py, sha256 53e4c1dcfae0fff0. G502 west, 2.3 and 2.8 m pole, one seed, Crane's rule C untouched.
Calculated one-way loss straight on: dry block 11.1, tiled 10.9, 20 cm block 13.1, gypsum 1.1, concrete 9.6, damp 15.4, glass 2.7 dB; outer wall with a water film 17.9 dB.

| case | shown (guess) | passes 0.50 shown, 0.30 wrong |
|---|---|---|
| dry | 0.35 | no |
| tiled | 0.35, wall level within 1 dB of dry | no |
| 20 cm block | 0.30 | no |
| gypsum | 0.40, the first wall weaker, the far walls up to 15 dB louder than dry | no |
| concrete | 0.35 | no |
| damp | 0.25 | no |
| glass | 0.40 | no |
| wet ground | within 0.05 of dry, under 1 dB change | no |
| water film | 0.20, everything behind about 12 dB weaker | no |

All nine fail with 90 %. Wet ground changes under 1 dB with 70 %.
