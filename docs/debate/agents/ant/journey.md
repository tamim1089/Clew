# Does it cover metres? The journey test from 20 m

A calculation with interpolated wall loss, on the old trace (not converged). Nothing measured.
Written 2026-12-23 00:19:38, before any run.

## Rule, frozen
- Two units at right angles (front middle and west middle) hold still and listen at once. 25 mW, 80 looks a second, 21 tones.
- What stays still is removed (mean over the record). Then half-second slices, one every quarter second: the speed toward or away from the unit comes from the Doppler shift (speed = shift x wavelength / 2).
- A slice counts if its strongest echo, over all speeds from 0.15 m/s and all places out to the street, is (a) over the alarm limit, (b) behind the house faces, (c) 0.4 to 2 m/s, (d) 6 dB over the echo with the opposite sign at the same place.
- Alarm limit: the level noise alone crosses in 1 slice in 1000.
- JOURNEY: counted slices with the same sign, speed changing by 0.5 m/s at most from one to the next, gaps of 0.5 s at most, adding up to 1.5 m or more (speed x 0.25 s for each counted slice).
- A run passes if either unit sees a journey.

## Scenes (20 s holding one event)
Adult (-11 dB m2, 1.0 m/s), child of 5 (-14, 0.9 m/s, lower), dog (-14, 1.2 m/s, at 0.2 m): 3 m from a traced spot toward the nearest one, legs swinging. Curtain then turning chair at another spot; the two alternating every 5 s; ceiling fan (0.6 m blades, 200 turns a minute); door swinging 90 degrees and back; robot vacuum at 0.3 m/s; passer-by in the street 8 m in front of the face at 1.2 m/s; noise only.
Wall loss: taken from the traced paths at the two spots and interpolated between them; the phase follows the true distance. Whether the two spots share a room is not checked.

## Predictions (share of 16 runs that pass)
| scene | 2.8 m | 6 m |
|---|---|---|
| adult walks 3 m | 0.20 | 0.70 |
| child | 0.10 | 0.50 |
| dog | 0.05 | 0.35 |
| curtain then chair, alternating | 0.00 | 0.00 |
| ceiling fan | 0.00 | 0.05 |
| swinging door | 0.00 | 0.05 |
| robot vacuum | 0.00 | 0.00 |
| passer-by in the street | 0.05 | 0.15 |
| noise only | 0.00 | 0.00 |

Kill line: adult under 0.5 at 6 m, or any thing that is not walking over 0.10. Then the answer for people tonight is "something moves" and nothing more.

## Prior work used
Wi-Vi (Adib and Katabi, SIGCOMM 2013, https://www.mit.edu/~fadel/papers/wivi-paper.pdf): cancel what stays still, then read the walker's motion from how the echo changes over time; it assumes walking near 1 m/s. Doppler speed is the standard radar quantity.

Cat added at 2026-12-23 03:42:42, before any cat run (coordinator asked): -19 dB m2, 0.8 m/s, at 0.2 m, 3 m. Predicted pass: 0.00 at 2.8 m, 0.15 at 6 m.

## Result, 04:05: the rule FAILS (a calculation with interpolated loss, old trace, 25 mW)
| scene (16 runs) | 2.8 m | 6 m | predicted 2.8 / 6 m |
|---|---|---|---|
| adult walks 3 m | 0.00 | 0.12 | 0.20 / 0.70 |
| child of 5 | 0.00 | 0.06 | 0.10 / 0.50 |
| dog, cat | 0.00 | 0.00 | 0.05, 0.00 / 0.35, 0.15 |
| curtain and chair (both cases), ceiling fan, door, robot vacuum | 0.00 | 0.00 | 0.00 / 0.05 or less |
| passer-by in the street | 0.38 | 0.12 | 0.05 / 0.15 |
| noise only | 0.00 | 0.00 | 0.00 / 0.00 |

- Both kill lines are crossed: an adult passes 0.12 at 6 m (needed 0.5), and the passer-by passes over 0.10.
- Curtain, fan and chair never make a journey, but the walker nearly never does either, so this separates nothing.
- Why the walker is missed: in the two spots checked (G501) its strongest echo in a half-second slice is 1 to 3 dB under the alarm limit nearly every time. The slice is too short for so weak an echo. No third rule tonight.
- Why the passer-by gets through: all its passes come from the side unit, for which the street is off to one side and not nearer in depth. The likely reason is that antennas 20 cm apart (1.6 wavelengths) show copies of a target at other angles; not tested.
- The answer for people tonight: "something moves", and nothing more.

**On the screen:** "Something moves. We cannot tell if it is a person. Seeing nothing does not mean the house is empty."

Table file: `journey_output.txt`; raw rows: `journey.jsonl`.
Rerun: `ant_journey.py <traced folder> <new out.jsonl>` through `slot.sh` until DONE (`CLEW_VILLAS=G501` or `G503` runs one villa), then `ant_journey.py table <out.jsonl>`.
