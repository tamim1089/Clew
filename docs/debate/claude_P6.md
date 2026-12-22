# P6, Claude, written alone, 2026-12-22 20:35. Gemini's file and the helper's folder not opened.

Question: how do we find every person, standing, sitting or lying, on the right floor, and never call an animal or a thing a person?
Everything here is calculated or simulated unless a source is named. Nothing was measured by us.

## 1. The obstacle in one sentence
We listen for a chest that moves by millimetres behind two walls with a sender of one millionth of a watt, so the receiver's own noise covers most people who sit or lie.

## 2. Best method
**Use two radios in one box. The fine one (1.6 to 4.8 GHz, 1 microwatt) draws walls. A second, narrow one hears people: 2400 to 2483.5 MHz, 25 milliwatt.** That is 44 dB more.
- We had written "more power needs a permit". That is wrong for this band. UAE rules for short range devices, V4.0, page 9 to 10: "Radiodetermination applications, 2400 to 2483.5 MHz, 25 mW e.i.r.p., EN 300 440", under class authorization (article 3.2.1), without protection from others. The European decision ERC/DEC/(01)08 gives the same 25 mW for movement detection with no limit on sending time (search summary, not opened). V4.0 was replaced by V5 in 2023 (Decision 35/2023) and nobody here has read V5.
- Walls need the wide band, because a narrow band can only tell distances 1.8 m apart. A person needs only strength and a rhythm, and strength is what we lack.
- **Then use the rhythm to place the person.** The strong radio learns how this person moves. The fine radio, running at the same time, looks for exactly that movement in its 4.7 cm cells. Looking for a known movement needs far less signal than looking for an unknown one.

## 3. What it should reach
Share found, from the saved echoes of 324 people (G501, G502, 32 places, 120 s, old distances), `sim/lab/claude_p6_power.py`:

| | standing | sitting | lying |
|---|---|---|---|
| today, 1 microwatt | 0.70 | 0.08 | 0.03 |
| +20 dB | 1.00 | 0.86 | 0.68 |
| +30 dB | 1.00 | 0.98 | 0.94 |
| +44 dB, noise only | 1.00 | 0.99 | 0.95 |

**What limits us then is the radio's own steadiness.** The wall sends back -54 dB in this band at 1.0 m (from Gemini's scan). Any flicker of the radio rides on that echo. Calculated: leftover flicker of -90 dBc/Hz at breathing speed eats the whole gain, -110 leaves +20 dB, -120 leaves +30 dB.
- Sorting by distance helps: at 4 to 6 m the still echo is 30 to 36 dB under its peak even with this narrow band (same scan). So the radio itself needs only about -80 to -90 dBc/Hz.
- Measured flicker of eight microwave amplifiers: -105 to -130 dB at 1 Hz, one at -141.5 for low bands (Boudot and Rubiola, arXiv 1001.2047, table 1, read). At 0.25 Hz that is 6 dB worse. It fits, with about 10 to 20 dB to spare for one or two stages.
- Movement of the antennas is the harder part. -80 dBc/Hz means 1 micrometre per root hertz after correction, at breathing speed. A stand on the ground in wind may move 100 times that. The wall echo itself must be the ruler, and the correction must reach about 40 dB. Our old test took out up to 1 mm of movement at the cost of a third of the signal. **This is where my answer can die.**

## 4. Lying people
- Twenty people lay under a 2.4 GHz radar on the ceiling (Kiriazi 2021, read except pages 4, 8, 9). Seen from the side, the moving echo falls to 0.35 of its height (9 dB) and the movement by 20 %. From the back it rises 7 dB and the movement halves. A radar in the garden sees a person on their back from the side, so 9 to 11 dB are lost against a person who faces us. That is physics of the pose, no filter brings it back. Only power, or a place from which the chest is seen from its foot end or from above.

## 5. Human or not
- Height from two rows stays the first mark. It fails for a cat on a bed.
- With 30 dB more, the heart becomes a second mark. It moves the chest roughly 20 to 25 dB less than breathing (my estimate). A cat at home: 132 beats a minute, SD 19 (Abbott 2005, abstract through a summary page). A resting adult is mostly 50 to 100. A frightened person or a child can reach cat numbers, so it may only add weight, never decide alone.
- Breathing rate can't tell them apart: cats stay under 30 a minute asleep, and so do people.
- A shoe does not move. With a steady radio it can't give a mark. With a shaking radio everything seems to move, so the shoe test belongs to the movement test.

## 6. False people
Louder people make louder copies. Without a cure I expect about 1 false person per house in place of 0.39. The cure is the match in time: a copy moves exactly like its owner. On G501 it removed 6 or 7 of 11 false marks at today's strength. With 20 to 30 dB more, both rhythms are clean, so it should remove nearly all. Two real people don't move alike for 120 s, because of sway and small shifts.

## 7. Predictions before the test
Detector run with `sim/lab/claude_people_ism.py`, 32 places at 1.0 m, 120 s, G502 and G501 ground floor, a mark within 1 m of the person:

| GAIN | standing | sitting | lying | false per house, no time match |
|---|---|---|---|---|
| 20 | 0.92 | 0.70 | 0.50 | 0.8 |
| 30 | 0.95 | 0.85 | 0.72 | 1.0 |
| 44 | 0.96 | 0.92 | 0.85 | 1.3 |

I stay under the table of section 3 because a narrow band places people less well, and because my last four people predictions were too high.
**Dead if** sitting stays under 0.60 at GAIN 30. Then the narrow band can't place people, and the strong radio may only say "somebody is on this side of the house".

## 8. Cheapest tests, in order
1. The run above. Same paths as the people job that is waiting.
2. The antenna movement: put 0.1 mm of sway on the antennas in the same run and correct it with the wall echo. Dead if less than 35 dB of it goes.
3. First real test with people, no house needed: an analyser at 2.4 GHz, two patch antennas, one block wall, one sitting person, 5 minutes, then the empty room. It gives the leftover flicker, the strength of the chest and the wall in one evening. hex decides on buying anything.

## 9. Runner-up
A sender inside the house, or the house's own router: one wall less each way, 7 to 22 dB by hand calculation. It needs luck (router on, on the right floor) and a receiver that can stand its direct signal. It can be added to the method above.

## 10. What I don't know
V5 of the rules. Type approval for a home-made radio. How busy 2.4 GHz is beside a house full of Wi-Fi: with neighbours sending, the noise is not 6 dB over the physical limit. That could cost 10 dB or more and is in none of my numbers.
NEEDS-HEX: none tonight. Later: a written question to the regulator.
