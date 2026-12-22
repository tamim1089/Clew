# H (lying waves) or V (upright) from 22.5 m: prediction, written 23:38 before the calculation
Floor corner, H minus V: about +3 dB from 2.3 m, +8 from 4.5, +18 from 8 m. Hollow block and garden wall passage: within 5 dB either way. People: within 3 dB. Against the facade's own corner with the garden ground: no gain (within 3 dB).

## Result (23:39, calculated, sim/lab/lynx_h_or_v.py; nothing traced or measured)
- Walls: both. Front-wall echo H against V: -1.5 to +0.5 dB at 2.4 GHz. What gets through depends on the block build, not on a rule.
- Furniture: V stays. No H scan.
- People: both, no sure winner.
Turning the antenna 90 degrees is free, so on a real wall measure both and keep the better one.

| H minus V | 2.3 m | 2.8 | 4.5 | 6 | 8 m |
|---|---|---|---|---|---|
| floor-corner echo, 3 to 10 m in, dB | +3 | +3 to +4 | +5 to +7 | +8 to +10 | +11 to +16 |
| same against the facade's own corner with the garden ground, dB | 0 | 0 | -0.5 to +1 | -0.5 to +2 | -1 to +4 |
| person, mean floor-bounce gain, dB (with fading; body shape not computed) | +3 | +3 | +4 | +4 | +4 |

Hollow block, one passage, H minus V, straight on, four builds (plaster, bare, thin webs, damp):
2.4 GHz -3.1, -1.7, -9.1, +2.7 dB; 3.2 GHz +5.8, +4.7, +2.9, +0.5 dB. An echo passes the house wall twice, and the garden wall twice more when the ray is under 1.96 m there (1 m target: up to 4.5 m height for the near rooms). Climbing angle changes this by under 0.3 dB (even slab).

Attack on the claim "H gives 22 dB more":
1. It is one height. 22 dB is at 20 degrees (10 m up). On the 2.3 to 2.8 m poles the ground-floor corner is seen at 4 to 6 degrees: +3 to +4 dB.
2. The floor gain also lifts the facade's corner with the garden ground, so furniture against that corner changes by -1 to +4 dB. Fox's own run says other echoes, not noise, stop the furniture.
3. At 2.4 GHz the block can take the gain back: -7 to +21 dB at 8 m over the four builds, -33 to +15 on the low poles.
So H does not win by 10 dB after everything, and I write no lane line.

Prediction: floor +3 / +8 / +18, got +3 / +6 / +11 to +16. Block "within 5 dB": missed (-9 to +6). People "within 3": got +3 to +4. Facade "within 3": got -1 to +4.

What an H scan would need first: with POL=H, sim/hollow.py still multiplies block paths by the upright-field (V) table and treats floors and ceilings with the V formula. It needs the across-the-webs solve (tm() in the script) and the two sheet formulas swapped. Fox's queued line as written would not be a true H answer if HOLLOW=1.
Not covered: walls seen at an azimuth angle, horizontal cavities, carpets, the body's own H against V.
