# Side walls from corner echoes, rerun from the pole

Written at 19:28 on 2026-12-16, before any of these scans was run. Everything here is simulated.

## Three faults in the 12 December test

The side-wall test of 12 December found 28% of side walls in villa A and 0% in villa B. Three things in it are now known to be wrong or weak:

- The path solver used the library's table of 1e6 slots, which drops echoes (measured today: 10 to 13% of antenna pairs lose more than 1 dB). A corner echo is a path with several bounces, so it may be hit harder than a flat wall. That is a guess until the test below is read.
- The antennas were at 1.1 to 2.2 m, under the top of the 2.5 m garden wall, so every echo crossed that wall twice.
- Edge diffraction was off.

## Scans

Villas A and B, both polarisations (POL=VH), directional element, 200,000 rays, depth 8, diffraction on.

| Name | Antenna rows | Path table | What it tells |
|---|---|---|---|
| low_old | 1.1, 1.5, 1.8, 2.2 m | 1e6 | the old test with diffraction on |
| low_new | same | 16e6 | effect of the table alone |
| pole_new | 3.0, 3.4 m | 16e6 | effect of looking over the garden wall |

## Method and score

`sim/lab/pauli.py` exactly as it was on 12 December: same plan walls, same noise-set threshold, same 0.15 m tolerance. Nothing is tuned on these scans. Villa B stays the held-out villa.

Pass mark, from GOALS.md row B9: more than half of the side-wall length found and less than half of the drawn length false, on both villas.

## Predictions

1. low_new against low_old: the corner list changes in at least one villa.
2. pole_new: the strongest corner stands at least 6 dB higher over the noise than in low_new, in both villas.
3. pole_new passes the mark on A. On B I expect it to miss, because B's old error was a corner 0.3 m off, which is a position error and not a weak echo.

## Second set: the pole antennas turned 40 degrees

Added 19:30, before any result above was read.

Deng and others (2019, EURASIP Journal on Wireless Communications and Networking 2019:231, read in full) measured corners of a real room at 1 to 2 GHz through a 0.20 m wall of permittivity 6.4. Their array sat at 45 degrees to the wall, 1.00 m from the corner, and they report better results for any tilt from 30 to 60 degrees. Their room was 2.4 m wide with one corner in front of the array, so it says nothing about deep rooms or furniture.

In all our scans so far today the antennas face the facade, so two more pole scans per villa turn them 40 degrees left and 40 degrees right (names pole_yp40 and pole_ym40). The three corner images are added, as on 12 December (the saved 3-turn image equals that sum exactly, checked today), by `sim/lab/pauli_sum.py`. Same threshold rule, same pass mark. This takes three walks instead of one.

4. Prediction: the three-angle pole image finds at least one corner behind the first inner wall in at least one villa. The old scans found none on either villa.

An earlier audit (docs/research/audit/10_side-walls-corners.md) listed the mast test as B021 and the ray-sampling doubt as B011. It also warns that each score rests on very few corners: villa A has 3 inner side walls on the ground floor and needs 2 of them to pass, villa B has 2 and needs 1. A pass here is a reason to run the 20 villas with both polarisations, and it is not a rate.

## Results

Read between 19:30 and 19:40 on 2026-12-16. Simulated. "Found" is the share of side-wall length found, "false" is the share of drawn length that is not a side wall.

| Scan | A found | A false | B found | B false |
|---|---|---|---|---|
| low_old | 0.00 | 1.00 | 0.00 | 1.00 |
| low_new | 0.284 | 0.667 | 0.332 | 0.212 |
| pole_new | 0.574 | 0.747 | 0.332 | 0.889 |
| pole, three angles | 0.574 | 0.875 | 0.332 | 0.936 |

**The pass mark is not met.** Both villas need more than half found and less than half false. Villa A from the pole finds enough but three quarters of what it draws is false. Villa B has one good scan on false length (low_new, 0.212) and finds only a third.

How the four predictions did:

1. Held. The path table changed the corner list in both villas.
2. Held. The strongest corner rose 27 dB over the noise in A and 23 dB in B.
3. Failed for A, which I expected to pass. B missed as I expected, for a different reason: its corner was in the right place, and false corners caused the miss.
4. Failed. No true corner behind the first inner wall was found in either villa. Turning the antennas only added false corners.

What the pole did buy: true corners now stand 31 to 32 dB over the noise (A at x = 6.0 and 10.05, B at x = 7.95), against 5 to 9 dB from the low rows. Weak echo is no longer the problem. False corners are.

Where the false ones sit: near door edges (A: doors at x = 2 to 3, 7 to 8.6 and 12 to 13 in the wall at y = 5; B: door at 3 to 4), by the stairs (x = 8.4 to 10), and at (12.95, 12) in both villas at 35.8 dB, near the oven, which is unexplained.

Next: a rule that separates a wall corner from a door edge, by echo level or by how many walk positions see it. It gets fixed on A and B and then tested once on the generated villas.

These scans used 2.0 m scan windows. See the window check in villas20_2026-12-16.md before quoting the numbers above.
