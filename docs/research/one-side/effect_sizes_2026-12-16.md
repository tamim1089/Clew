# Size of each real-world effect on our map

Written 2026-12-16, 20:07. All values are modelled from formulas, not traced and not measured. Script: `sim/lab/effect_sizes.py`.
Assumptions: block wall 13 dB one way and 3.5 permittivity, inner wall 5 m behind the facade, walker 3 m in front of the facade, 3.2 GHz unless stated.
The inner wall echo is the reference. An effect matters when it is near 0 dB or above on this scale, or when it removes many dB from the echo.

```
block wall echo: 0.10 m -10.1 dB, 0.20 m -10.3 dB
front-to-back 15 dB, house front 14 m behind: echo -9 dB against the inner wall
front-to-back 15 dB, garden wall 10 m behind: echo -6 dB against the inner wall
front-to-back 20 dB, house front 14 m behind: echo -19 dB against the inner wall
front-to-back 20 dB, garden wall 10 m behind: echo -16 dB against the inner wall
front-to-back 25 dB, house front 14 m behind: echo -29 dB against the inner wall
front-to-back 25 dB, garden wall 10 m behind: echo -26 dB against the inner wall
front-to-back 30 dB, house front 14 m behind: echo -39 dB against the inner wall
front-to-back 30 dB, garden wall 10 m behind: echo -36 dB against the inner wall
beam (35 dB one way) in front of the same wall: -44 dB; beam 50 dB: -74 dB; ITU concrete 17 dB: -8 dB
damp block +5 dB one way: -10 dB on every inner echo; second 0.10 m wall: -13 dB
position error 3 mm rms along the beam: coherent loss -0.7 dB at 3.2 GHz, -1.6 dB at 4.8 GHz
position error 5 mm rms along the beam: coherent loss -2.0 dB at 3.2 GHz, -4.4 dB at 4.8 GHz
position error 10 mm rms along the beam: coherent loss -7.8 dB at 3.2 GHz, -17.6 dB at 4.8 GHz
position error 20 mm rms along the beam: coherent loss -31.2 dB at 3.2 GHz, -70.2 dB at 4.8 GHz
plaster roughness 2 mm rms: mirror echo -0.3 dB at 3.2 GHz
plaster roughness 5 mm rms: mirror echo -2.0 dB at 3.2 GHz
plaster roughness 10 mm rms: mirror echo -7.8 dB at 3.2 GHz
phase error 5 deg rms per channel: -0.03 dB loss, side level about -33 dB with 16 channels
phase error 10 deg rms per channel: -0.13 dB loss, side level about -27 dB with 16 channels
phase error 20 deg rms per channel: -0.53 dB loss, side level about -21 dB with 16 channels
phase error 40 deg rms per channel: -2.12 dB loss, side level about -15 dB with 16 channels
sweep 10 ms at 1 m/s: moves 1 cm in one sweep = 0.21 half waves
sweep 50 ms at 1 m/s: moves 5 cm in one sweep = 1.07 half waves
sweep 200 ms at 1 m/s: moves 20 cm in one sweep = 4.27 half waves
sweep 1000 ms at 1 m/s: moves 100 cm in one sweep = 21.33 half waves
cable or amplifier drift of 5 ps: 0.7 mm of depth, 6 deg at 3.2 GHz
cable or amplifier drift of 10 ps: 1.5 mm of depth, 12 deg at 3.2 GHz
cable or amplifier drift of 20 ps: 3.0 mm of depth, 23 deg at 3.2 GHz
walker's own body or pole moving at 2 mm: 15 deg of phase
walker's own body or pole moving at 10 mm: 77 deg of phase
walker's own body or pole moving at 30 mm: 230 deg of phase
duct 0.4 m wide metal strip 5 m in: +10 dB over the block wall before the beam
fan blade 0.6 m at 200 rpm: tip speed 12.6 m/s, Doppler up to 268 Hz; breathing 0.25 Hz; walking person 1 m/s 21 Hz
Wi-Fi 2.4 GHz covers 2.6% and 5G 3.3-3.8 GHz 16% of our band
```

## What these numbers connect to

1. **Back of the antenna and the house across the street.** The datasheet of the cheap Vivaldi gives 8 dB front-to-back at 1.6 GHz and 12 dB at 4.5 GHz. At 15 dB the garden wall behind the walker is already only 6 dB below an inner wall, so at 8 to 12 dB it is at about the same level or stronger. Test: `hard2/two.sh` with FB_DB=10.
2. **Two walks fix part of that.** An echo from behind moves 0.8 m on the map when the walk moves from y = -3.0 to y = -3.4 m. A wall inside the house stays in place. Test: `sim/lab/two_walks.py`.
3. **Beam and pole height.** A beam of 35 dB one way takes 44 dB off everything behind it. The rows at 3.0 and 3.4 m look through it; the rows at 2.6 and 2.85 m look under it. Test: mounts in `hard_score.py`.
4. **Position error and the top of the band.** 5 mm rms costs 2.0 dB at 3.2 GHz and 4.4 dB at 4.8 GHz; 10 mm costs 7.8 and 17.6 dB. The block wall also takes more at the top of the band. Both say the upper third of the band gives little on a real walk. Test: score the same scan with 1.6 to 3.8 GHz only.
5. **Sweep time and walking speed.** A 40 ms sweep (LibreVNA) at 1 m/s moves the antenna 4 cm, close to one half wave at 3.2 GHz (4.7 cm). The walker has to go at 0.5 m/s or slower.
6. **Metal ducts and air conditioners.** A metal strip is about 10 dB stronger than a block wall at the same depth, so it can be drawn as a wall. The height of the dots separates them: ducts sit above 2.8 m, walls run from the floor up.
7. **Fans and people.** A ceiling fan gives up to about 270 Hz of Doppler, a walking person about 21 Hz, breathing 0.25 Hz. A slow sweep (25 per second) folds the fan onto the person band, so a running fan can look like a person.
8. **Wi-Fi and 5G.** Wi-Fi at 2.4 GHz covers 2.6% of the band and 5G at 3.3 to 3.8 GHz covers 16%. Losing both leaves 81% of the tones, with higher side levels in depth.
