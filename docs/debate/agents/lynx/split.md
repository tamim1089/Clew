# Two boxes, one sends, one listens (23:18)

Script sim/lab/lynx_far_split.py. All levels calculated at 2.45 GHz, 14 dBm e.i.r.p., poles 2.8 m, sitting person 5 m inside, garden wall in place. Antenna pattern assumed. Walls taken as flat, finite mirrors. Neighbour houses not included.

## People
| places (about 22 m from the house) | person, dBm | strongest steady | over person, dB |
|---|---|---|---|
| street, 5 m apart | -142.9 | front wall mirror -53 | 90 |
| street, 10 m apart | -143.2 | front wall mirror -53 | 90 |
| street, 20 m apart | -144.5 | front wall mirror -54 | 90 |
| street, both toward one end, 16 m apart, halfway point past the house end | -144.8 | direct path -76 | 68 |
| one box on the street, one on the side (corner plot) | -146.6 | direct path -82 | 65 |
| street and back | -163.4 | direct path -47 | 116 |

- The angle cannot remove the front wall mirror: seen from a box, the person behind the wall is about 2 deg from the mirror point, and the beam is 35 deg wide.
- What removes it is place: the point halfway between the two boxes must not lie on a wall.
- At 20 m out, the corner does not block the direct path on an empty plot. If a neighbour blocks it, use another strong steady echo as the reference.
- Best for two men: corner plot, one on each open side. One open side only: both toward the same end, halfway point past the corner. A neighbour wall standing in line would bring the mirror back.
- Walls need the opposite: halfway point ON the house. So people and walls are two different stances.

## Clock
- Separate clocks (B210: 2.0 ppm, 4.9 kHz at 2.45 GHz) drop out when the person's delay bin is divided by the direct path captured in the same samples. What is left of the sender's wobble is 2 pi x 0.5 Hz x 150 ns, about -126 dB (calculated). No cable.
- The listener's own wobble hits both paths alike and also divides out. This corrects leak.md: its wobble limit assumed no such division. Not measured.
- Needed reference level, worst case (no delay separation): above -81 dBm for 10 dB margin with 30 s of data (noise figure 8 dB). Direct path at 5 to 20 m is -66 to -78 dBm. Passes.
- Sample clocks slide 60 us in 30 s, so re-align on the direct path every sweep.
- B210 with its own clock is enough on paper. No GPS clock needed for this.
- Measured by others: Yamamoto, https://arxiv.org/abs/2602.05344 , two Wi-Fi cards with free clocks, 1 m apart, direct path as reference, saw breathing of a person 3 m away, same room, 5.57 GHz, 160 MHz. No wall, not 20 m.
- B210 figures: Ettus B200/B210 specification sheet https://gitlab.eng.unimelb.edu.au/elen90089-cdc/documentation/-/wikis/datasheets/b200-b210_spec_sheet.pdf

## Walls
- A split pair still gets the mirror echo of an inner wall parallel to the line between the boxes, at the halfway point, about 10 deg off straight (10 m split).
- Position: keep 12 mm per box at 1.5 GHz. If the two errors are independent, random error could be 18 mm, but do not buy on that. The direct path also checks the spacing.

## The officer's rule (23:21, calculated; not traced, not measured)

People (two units, street front, poles 2.8 m):
1. Go to one end of the house.
2. One man stands 3 m inside the corner, the other 13 m past it (16 m apart). The point halfway between you is then 5 m past the house corner, 3 m past the garden wall's corner.
3. Listen. Then do the same at the other end.
4. Corner plot: one man on each open side instead.

Walls: both square in front of the part you want, close together.

Garden wall (1.96 m): yes, it has its own mirror point when the halfway point is on it. Level -54 dBm on 1.5 m tripods (as strong as the house), -67 at 2.8 m, -79 at 6 m; past its corner it goes too. A neighbour's wall running on in the same line brings the mirror back: then the rule gives nothing.

What it buys (sim/lab/lynx_stance.py):
| stance | strongest steady signal over the person, dB |
|---|---|
| square in front, 10 m apart, 2.8 m | 90 (house mirror) |
| one end, 12 and 28 m, 1.5 to 6 m high | 70 to 72 (direct path) |
| corner plot | 65 (direct path) |

Correction to my first post: the gain on a street front is about 18 dB, not 22. The person also gets 4 to 5 dB weaker, and the far half of the house about 10 dB weaker than the near half, so do both ends.

## Wolf's traced paths (sim/lab/lynx_split_wolf.py, simulated, rays NOT converged)
Prediction in split_prediction.txt, written first. His places are at -0.5, 7.5, 15.5 m on the front, so no pair has its halfway point past the house, and the files hold no wall echoes: the mirror cannot be tested there.
Person only: corner pair against one front unit, middle -2.3 dB (G501) and -6.5 dB (G503); predicted within 3, so G503 misses. Single spots from -30 to +20 dB.

## Card line (32 million rays, coordinator queues; script untried on a card)
Folder with p4r_small.tgz and sim/lab/lynx_split_trace.py, then: bash sim/lab/lynx_split_trace.sh <that folder> <work folder>
6 short calls, one villa (G501), prints the levels. Prediction and kill line are in the script head.

## Noise or wall echo?
The stance changes neither Wolf's nor Bat's number: neither has a wall echo in it, both are noise against the person. It changes what the radio must hold: 90 dB to 72. Bat's 63 dB (25 mW) has no garden wall in it (claude_far_sums.py person line); with 27 dB for the garden wall it is about 36. Wolf has the garden wall: 23 in 100 standing. So under 6 m the garden wall and noise decide in the models; on real kit, test 1 decides.
