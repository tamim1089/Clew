# P2, Claude, written alone, 2026-12-22 19:23. Gemini's file not opened.

Question: how do we get the front-to-front mirrored yard path at least 10 dB under the inner walls without touching the house?
Everything here is calculated or simulated. Nothing was measured by us.

## 1. The real obstacle in one sentence
The wave that makes the mirrored yard bounces off the house, passes the place where the antenna stands, hits the yard wall and passes the antenna's place again on the way back, and in our scans nothing stands there to stop it.

## 2. Best method and its physics
Carry an absorbing screen right behind the antennas, 0.5 to 1.0 m from the house, moving along with them. Foam with metal at its back, 1.6 to 2.0 m square, with the antennas 8 cm in front of it.
- The false path crosses the screen twice, so it is shaded twice. The echo from an inner wall never goes behind the antenna, so it loses nothing.
- What is left bends round the edges. It arrives later, so it shows up 0.1 to 0.6 m deeper than before.
- Closer to the house means a smaller screen, because the wave has spread less when it reaches the screen.

Gemini's contact scan already holds such a screen. `neon_hood_test.py` builds an absorber curtain 10 cm behind the antennas along the whole side, closed to the wall above and below. So the 0.84 at contact belongs to "curtain and 5 cm" together. Nobody has separated the two.

## 3. What it should reach
Wanted: the yard at -45 dB against the outer wall, because the inner wall used as reference on the east side is at -35 dB. Without a screen the garden wall is at -25 dB and the neighbour at -17 dB (east side, used for all four sides).

Calculated with a 2.0 m screen at 1.0 m from the house (`claude_p2_sides.py`, ideal absorber):

| side | garden wall | neighbour |
|---|---|---|
| front | -54 dB | none |
| west | -56 dB | -43 dB |
| east | -55 dB | -47 dB |
| back | -56 dB | -44 dB |

With a 1.6 m screen at 0.5 m: garden wall -53 to -58 dB, neighbour -46 to -54 dB. That meets the goal on all four sides. At 1.0 m, west and back miss it by 1 to 2 dB.

Second check with a different method, a wave solver in two dimensions with real wall thickness and foam (`claude_p2_fdtd.py`, 1.6 to 3.2 GHz). Predictions came from the formula for a strip:

| antennas | yard wall | screen | formula | wave solver |
|---|---|---|---|---|
| 1.0 m | 2.08 m | 1.2 m | -25 dB | -36 dB |
| 1.0 m | 2.08 m | 2.0 m | -33 dB | -44 dB |
| 1.0 m | 4.15 m | 2.0 m | -36 dB | -33 dB |
| 1.0 m | 5.65 m | 2.0 m | -37 dB | -38 dB |
| 1.83 m | 2.08 m | 2.0 m | -23 dB | -31 dB |
| 0.5 m | 2.08 m | 1.2 m | -33 dB | -49 dB |

The formula is mostly on the safe side. For the neighbour at 4.15 m it is 3 dB too hopeful. The inner wall behind the house wall kept its level to 1 dB with the screen in place.

**What it does for the map, and this is the bad news.** I lowered the yard echo by hand in the four-side map of G502 (`claude_p2_score.py`, true wall shown at 50 / 20 / 10 / 1 % wrong):

| yard lowered by | score |
|---|---|
| 10 dB | 0.00 / 0.00 / 0.00 / 0.00 |
| 20 dB | 0.45 / 0.00 / 0.00 / 0.00 |
| 30 dB | 0.86 / 0.26 / 0.00 / 0.00 |
| 60 dB | 0.82 / 0.23 / 0.00 / 0.00 |

I had predicted 0.10 to 0.18 for 30 dB at 20 % wrong, so I was too low. Beyond 30 dB nothing more is gained. **A screen that only removes the yard echo gives about 0.26 at 20 % wrong. It does not solve the walls alone.** This test can't show one thing: the real screen also stops waves that went through an inner wall and then to the yard, and the subtraction may leave those in.

## 4. Closest earlier work
Opened and read:
1. Gierhart and Johnson 1969, *Effects of security fences on VHF/UHF propagation*, https://its.ntia.gov/publications/download/ERLTM-ITS-196.pdf . Fence loss as knife-edge diffraction plus ground reflection. Table 3: two fences 2.13 m high, 15.2 m from each antenna, 415.9 MHz, 20 dB together (calculated). Measured and calculated path loss agree within 2 dB only where the antenna pattern was known, and by 2 to 11 dB on the 2.41 km path. Lesson: the ground path decides, and it is missing in my numbers.
2. Harness and others 2020, *Optical verification experiments of sub-scale starshades*, https://arxiv.org/abs/2011.04432 (astronomy, pages 1 to 52). A screen with shaped edges in front of a telescope. Measured: average contrast 2.0e-10 at the edge angle at Fresnel number 12 to 14, model right to 35 %. Our screen of 2 m has a Fresnel number of about 4 to 12 across the band, but the shape works for a 10 % band and ours is 100 %.
3. Eccosorb AN bulletin, https://library.nrao.edu/public/memos/sis/SISM_08.pdf . Maker's data: AN-77 reflects under -20 dB above 1.2 GHz, 5.7 cm thick, 4.03 kg per square metre. It stops working when wet. A later data sheet says -17 dB. Foam for 2 x 2 m weighs 16 kg, for 1.6 x 1.6 m 10 kg.
4. US patent 5963176, https://patents.google.com/patent/US5963176 . Corrugated or loaded edges on radar fences. It gives no dB value.

Only the abstract: Becker and Millett 1968, *A double-slot radar fence*, https://ieeexplore.ieee.org/document/1139120 : straight edge 28 dB, two slots in the edge 64 dB, two-way, measured, one angle, millimetre waves.

I found no paper that puts a screen behind a through-wall radar to stop this path. I ran eleven searches, so that isn't proof that none exists.

## 5. Where it breaks
- **The map stays poor.** See part 3. False marks with other causes remain.
- **Our own record:** a panel of 1.2 m behind antennas standing 2 m away lowered the copies by 5 to 19 dB and the map went from 0.88 to 0.84 wrong. Taking out all yard copies by hand gave 0.78, the ground copies too gave 0.73. That matches part 3: too far, too small, and not enough even when perfect.
- **The screen has its own echo:** house, screen, house. It shows as a wall at a depth equal to our distance: -38 dB at 1.0 m and -32 dB at 0.5 m in the solver, about -36 dB by hand with -20 dB foam. That is as loud as an inner wall. It sits at a known depth, so the opposite side has to cover that strip.
- A screen of bare metal makes a new, stronger mirror.
- Ground: waves under the screen and off the ground are in none of my numbers.
- Wind, wet foam, bushes, cars, a garden narrower than about 1.3 m.
- It must stand inside the garden. Only hex can say how close is allowed.
- The tracer handles one bend per path. Here two are needed, so its answer for a screen would be too good.

## 6. Cheapest test
Gemini's script has the options already. G502, east and west, antennas at **1.0 m**, 40 dB antenna, once with `no_ext_bound` (no garden wall, no neighbour, as if the screen were perfect) and once with `none`. Four runs of about 5 minutes each on Colab. Both focused and scored exactly like the contact scan, doorways counted as wrong.

Prediction at 20 % wrong, east and west walls only: `none` 0.00. `no_ext_bound` 0.5, somewhere between 0.3 and 0.8. I am about half sure.
- **Under 0.30: the screen is dead as the cure.** Then being near or the closed hood made the contact result, and P2 has to look there.
- Over 0.60: build the screen, then add my calculated remainder to the difference of the two scans, then G503 untouched, with and without inner walls.

One thing to repair first: the maps from the allowed distance were focused in four bands with four tapers, the contact map in one band with one taper. One echo in the four-band map has side echoes of -6 dB at 16 to 24 cm and -29 dB at 24 to 32 cm. So 0.18 against 0.84 in P1 is not a clean comparison. I tried to repair the old profiles afterwards. My filter failed its own check, so I use no number from it.

## 7. Runner-up
Scan twice, with and without the screen. The difference is the echo of this yard, measured on the spot and without a model. Scale it and subtract it from what the screen lets through. It needs the remainder of the screen to about 30 % in strength and phase, and my two methods still differ by up to 16 dB. So it comes after the screen has been measured.

Confidence: 0.85 that the screen lowers this path by 20 dB or more at 1.0 m. 0.8 that it isn't enough alone at 20 % wrong. 0.5 on the number in part 6.
