# Real wall day, 20 m stand: what we expect, and what would prove us wrong

Written 23 December 2026, before any real reading. Nothing here is measured. Status: (sim) simulated, (calc) calculated, (ours) a line we chose. The older plan, with an analyser 1 m from one wall, is replaced; its file hash was 6fe5536f99ea5a5c.

**Before anyone transmits:** a written yes from the owner and a temporary permit from TDRA ([hardware.md](../../../hardware.md)).

**Where to stand:** radios about 20 m outside the garden wall, on two sides at right angles (front and west), antennas at 2.3 and 2.8 m height (sim). Tape the house outline to 5 cm (sim). Hold the antennas within 5 mm toward the house while they read (sim). The kit on the buying list cannot measure that, and we have no way yet to hold it: without a sway reading, a bad wall result cannot be blamed on the simulator.

**Fix first, both in our own code (for whoever runs the program):** group antenna rows by row, not by height rounded to 1 cm; count delays from the house front or in double precision, because single precision errs -72 dB at 250 ns against our -80 dB line (calc).

## The test rows in hardware.md

| row | if the simulator is right | what proves us wrong |
|---|---|---|
| 2, house wall loss | no prediction | no prediction |
| 3, garden wall loss | 21.8 dB there and back, so 10.9 dB one way (calc for a block wall, 1.6 to 4.8 GHz, sim/lab/otter_far_rows.py) | under 8 or over 14 dB one way (ours) |
| 4, second wall from 20 m | no prediction for its strength or depth | no prediction. The plan stops if it is not seen (ours) |
| 5, position receiver on 10 points | no prediction. Its 5 cm pass line does not test the 5 mm the antennas must hold | no prediction |
| 6, a still person | no prediction. Our walking test found too little to say a person can be found (calc) | a breathing line in the empty run (ours) |

## The whole house, inner walls (not one of rows 2 to 6)

| house in the simulator | walls shown | drawn lines that are wrong |
|---|---|---|
| practice house G502, two sides added together, so a wall seen from both counts twice (sim; the rule was tuned on this house) | 33 % | 21 % |
| second house G503, street side, older scan (sim) | 18 % of 34.6 m, failed | 73 % of 24.0 m, failed |

The practice house also failed one control: with the picture blanked within 40 cm of every true wall, its west side still drew 7.1 m of line, over the 5 m limit. On the second house 10.4 m stayed. The second house's 18 % is one long line that runs on where the wall has ended, so it is probably luck, and a real house may do no better (our judgement). Neither house has been scanned without its inner walls yet.

**Pass for saying "walls from 20 m" (all ours).** Score each side alone, inner walls on both floors, against a tape plan made before anyone looks at the picture. A side passes only with 30 % or more of its wall length shown, 30 % or less of the drawn length wrong, and under 5 m still drawn when the same rule runs on a simulated copy of that house without inner walls. The plan moved by 1 m must match almost nothing.

**Doors, furniture, stairs, upstairs:** no prediction.
