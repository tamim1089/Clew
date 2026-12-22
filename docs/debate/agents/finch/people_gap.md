# Why Seal's 35 dB and Owl's "10 dB short" disagree (Finch)

Sitting person, 22 m, 25 mW, 2.8 m pole, 120 s. All calculated or simulated, nothing measured. Script: sim/lab/finch_people_gap.py, on Wolf's traced paths (G501, not converged, walls traced at 3.2 GHz) and Owl's saved echoes. Traced numbers are medians of 24 sitters, each from the best of 4 places.

## Answer

The walls. Seal's sum charges 25 dB there and back: one house wall, no garden wall. The trace loses 61 dB. That is 36 dB of the gap.

The "45 dB" compares two different things. Seal's 36 dB is echo over noise. Owl's "10 short" is echo against the 15 dB the detector needs. In the same units it is 36 dB against 5 dB (Owl) or -1 dB (my rerun).

## Both sums, step by step

| step | Seal's link sum | traced run | dB of the gap |
|---|---|---|---|
| send power, listen antenna | 25 mW e.i.r.p., 8 dBi | same | 0 |
| frequency | 2.44 GHz | 2.40 to 2.48 GHz | 0 |
| bandwidth | does not enter | does not enter | 0 |
| body echo | -5.2 dBsm (0.3 m2) | -10.1 dBsm | 4.9 |
| distance | 27.1 m | 30 m | 1.7 |
| noise, time, bookkeeping (remainder) | noise figure 10 dB, full 120 s | noise figure 6 dB, time shared over pairs and tones | -3.0 |
| **over noise with no walls, still body counted as moving** | **93.0** | **89.4** | 3.6 |
| walls, there and back | 25 | 61.3 | **36.3** |
| share of the echo that moves | -32 (-5, -15, -12) | -25.1 | -6.9 |
| adding pairs and tones into one map cell | no loss | -1.7 | 1.7 |
| things that move by themselves | none | none | 0 |
| **over noise** | **36** | **-1** (Owl: 5, best of 12 places) | **37** (31 with Owl's 5) |
| needed by the detector | not subtracted | about 15 (Owl) | |

The traced column does not add exactly (89.4 - 61.3 - 25.1 - 1.7 = 1.3, not -1) because each line is its own median.

## What this means

With the traced body and movement, a sitter clears 15 dB from the pole only if all walls cost under about 48 dB there and back (89.4 - 25.1 - 1.7 - 15).

| case | walls there and back | against 48 |
|---|---|---|
| traced, 2.8 m pole, through the garden wall | 61 | 13 short |
| traced, 6 m, mostly over the garden wall | 51 (limit 46 here, because combining loses 4.2) | 5 short |
| two 20 cm block walls, measured values others report (Ant: 13 to 26 each) | 26 to 52 | from 22 to spare to 4 short |

So arithmetic cannot decide it. It depends on the loss of the two real walls, which nobody here has measured. The trace is at the lossy end.

## Limits

- I did not split the 61 dB into garden wall, house wall and the rest. The model's blocks are 13.5 dB each way, so two walls straight through are about 54.
- At 6 m Owl reports 20 dB; I get 12 before combining and 6 after, from 4 places against Owl's 12. Not reconciled.
- One house, 8 spots 2 m from the front or back wall, ground floor.

## For hex, one line

Do not say "35 dB to spare". Say: a sitting person behind the garden wall is not shown to be found; it turns on what the two walls really cost, so measure them first.

## Pass lines, one form (calculated from the table above)

House wall plus garden wall, one way, 2.4 GHz, 25 mW, both stands: **sitting 20 dB or less, walking 22 dB or less.** A pass only means "not ruled out".

- Sitting: (89.4 - 25.1 - 1.7 - 15) = 47.6 there and back, less 7 the trace loses beyond the two walls, halved: 20.
- Walking: whole echo counts (0, not -25.1), 1 s window in place of 120 s (-20.8, assumed): 51.9, less 7, halved: 22. No walker detector was run.
- Both stands look through the garden wall at a body 1 m high: from 2.8 m the line meets it at about 1.3 to 1.6 m. The 1.2 m tripod was not traced.
- The 19 and 20 dB lines (Proof, union_and_hardware.md) have no sum behind them in any file I searched. Together they allow 39 one way, 78 there and back, against 48.
- The 61 dB split, by the model's materials, not traced: garden wall 27, house wall 27, not explained 7 (there and back; 13.5 each way per 20 cm block).

## How wrong the phone and laptop test can be

- Orientation: up to 10 dB; phone within 3 dB of an instrument when held still ([Boussad 2021](https://eprints.whiterose.ac.uk/id/eprint/213513/1/Evaluating%20Smartphone%20Accuracy%20for%20RSSI%20Measurements.pdf), citing earlier work; its own corrected error under 5 dB).
- One Wi-Fi card's reading follows a set attenuation within 2 dB from 20 to 66 dB ([Wei 2022](https://arxiv.org/pdf/2203.12888)). One setup, not our laptop.
- A move of a few wavelengths changes the reading 5 to 10 dB (search summary, not opened).
- Spots (calculated, assumed scatter 4 to 5.6 dB a reading): the random part of one wall's middle loss falls under 3 dB (95 %) with 15 to 30 spots, each with its own open-air reading. More seconds at one spot do not help.
- A fixed part of about 2 dB or more does not average out. So one wall is good to about 3.5 dB at 30 spots, and the sum of two walls to about 6 dB (estimate).

**So the test decides only if the sum comes out under 14 dB (go on) or over 26 dB (no people).** Between them it decides nothing. Published 20 cm blocks (6.5 to 13 each way) put two walls at 13 to 26, almost all inside that band.
