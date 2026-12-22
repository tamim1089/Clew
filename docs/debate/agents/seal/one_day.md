# One real block wall, one day

All "predicted" numbers come from simulation, calculation or others' measurements. We have measured none. Sources: one_day_sources.md.

**The number that decides (row 5):** the second wall comes back no more than 46 dB under the first, and reads 0 to 35 cm too deep, and we go on. Quieter, or outside that depth, and we stop claiming a floor plan.

**First:** written yes from the wall's owner. Transmit only with a yes from TDRA, or inside a university RF lab under its rules.

**Take:** LibreVNA, 2 wideband antennas (1.6 to 4.8 GHz), 2 coax cables, 2 loads, 60 dB of attenuators (about USD 1,471 in all), laptop, a stick marked every 5 cm, tape, laser metre, camera, one adult.

**Wall:** 200 mm hollow block, plastered if possible, 2 m wide or more, open both sides. Ideal: a second wall 2 m behind with a 0.9 m gap and a door leaf. Look in: a civil engineering lab yard, a mason training bay, a villa under construction, a block factory yard, a mock-up wall.

**Settings:** S21, 1.6 to 4.8 GHz, 401 points, 1 kHz IF, -30 dBm. Save every raw sweep with its time.
"Under the first wall" = first wall peak minus this peak, minus 20 log(distance to this / distance to first).

| # | measure | min | predicted | kills |
|---|---|---|---|---|
| 1 | loads, then cables through attenuators | 10 | flat; drift under 1 dB | if not, fix the kit |
| 2 | antennas face to face in air, wall + 60 cm apart | 10 | path = ruler | if not, fix the kit |
| **3** | same, through the wall, 5 spots | 30 | **21 to 30 cm extra path**; loss 13 to 15 dB | see below |
| 4 | one side, 1 m off, 20 spots along the stick | 20 | back face 41 to 54 cm (air) behind front | not seen: delay cannot be read from outside |
| **5** | **second wall 2 m behind, 20 spots** | 40 | **13 to 30 dB under the first** | see below |
| 6 | 0.9 m gap in second wall | 30 | 3 to 21 dB under the wall beside it | under 6 dB: no doorways drawn |
| 7 | shut wooden leaf in gap | 20 | 2 to 8 dB under wall | within 3 dB of open gap: no "open or shut" |
| 8 | person standing 1.8 m behind, 2 min, then empty | 20 | breathing line 20 dB over noise | none: no people behind block |
| 9 | same, sitting | 20 | 10 dB over noise; less with a poor analyser | none: standing people only |
| 10 | nobody within 5 m | 15 | no breathing line | any line: false alarms, people part stops |

**Row 3, delay.** Keep cables fixed from row 2. 10 to 40 cm, spots within 5 cm of each other: walls can be placed (with a correction, drawn as a 25 cm band). Spots over 10 cm apart: placing walls behind walls to 20 cm dies.

**Row 5, second wall. The project is most likely to die here.**
- **Go on:** 46 dB under the first or louder, and depth right: (measured air depth, minus 15 cm, minus tape) between 0 and 35 cm. It must also stand 6 dB over the same look aimed past the end of the second wall.
- **Stop:** any of the three fails. We draw the first wall only.
- Our simulated houses put inner walls 34 to 52 dB under the outer wall, so some already fail. Measured block loss says 13 to 30. This row settles it.

**Write down:** date, temperature, block size, photo of the holes, plaster, wet or dry, every distance to 5 mm, file names, who stood where and when.

## Nothing bought (1 hour, two laptops or phones)
Sender 50 cm from one face, receiver 50 cm from the other, Wi-Fi channels 1, 6 and 11, ten spots 5 cm apart; repeat in open air at the same spacing. The difference is the loss at 2.4 GHz only. Predicted 6 to 16 dB. Two passes must stay under 46, so at 23 dB or more per wall row 5 fails. At 19 dB or more on every channel, 2.4 GHz people sensing dies too. No delay from this, and leaks round the wall flatter it.
