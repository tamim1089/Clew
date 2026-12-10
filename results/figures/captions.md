# Clew figures: captions

All numbers are simulated unless a caption says otherwise. Style: sim/figstyle.py (IEEE journal look, 10 Dec 2026).
Red = our result or chosen method, blue = other trials or second series, black dashed = baseline or prediction,
mid grey = true walls, light grey with black hatching = concrete, orange with black hatching = brick, black block = person.
Every figure passed the layout checks (no label touching a label, line, wall, cube or the page edge; 3 pt clearance).
Redraw everything with: sh sim/figs/make_all.sh

## E1

- e1_scene.png: Radar, 20 cm concrete wall and metal target drawn to scale with the real 2 GHz gprMax echoes on the same distance axis: the wall makes the target look 26.3 cm farther (formula 25.8 cm); 26.1 to 26.3 cm at 1 to 5 GHz. Simulated.
- e1_wall_loss.png: Two-way loss of the target echo in 20 cm concrete, as a red bar per pulse frequency starting at the wall: 15.9, 25.5, 34.0, 42.2, 49.7 dB at 1 to 5 GHz, within 0.3 dB of the plan 5.2 formula (dashed ticks). 2 GHz recomputed from its traces, the rest from summary.json. Simulated (gprMax 2D).

## E2

- e2_breathing.png: The gprMax room to scale (radar, 20 cm concrete, brick room, 36 x 22 cm person), the chest echo at 17.1 ns over 32 s, and its spectrum. The breathing peak sits at 0.2502 Hz (true 0.25 Hz); with noise 10 dB above the echo change it is 0.2478 Hz. Simulated (gprMax 2D, 2 GHz).

## E3

- e3_building.png: The test building used in E3 to E9, to scale: 12 m by 8 m, two 3 m floors, 25 cm concrete outer walls, 12 cm brick inner walls with door gaps, a stair hole, person P1 on the ground floor and P2 on the first. Truck antenna rows run 3 m outside every side. Model scene.

## E4

- e4_plan.png: Rebuilt walls painted on the ground-floor plan, same-truck pairs, fixed -12 dB rule. With no compensation or delay compensation the cubes sit along the outer walls (46% and 49% of wall missed) and no inner wall is found. With 31 dB of extra gain 95% is missed; the brightest spots sit at the door gaps. Layer by layer (each echo gated just after its truck's outer wall, imaged again with gain) adds cubes on inner walls: 44% missed overall, 81% of inner wall missed (100% with layer 1 alone), ghosts 43%. Simulated.
- e4_inner_walls.png: Image strength across the long inner walls, drawn on the plan strip. With delay compensation one peak sits 5 cm from the wall at 3.5 m and 5 cm from the wall at 5.0 m; without it the profile is a row of peaks about 0.7 m apart. For the short walls the peaks sit 25, 5 and 55 cm off (x = 5.0, 4.0, 6.5 m; strongest point within 60 cm). Simulated.

## E5

- e5_fit.png: Fitting the five ground-floor inner-wall positions to the echoes. The loss falls from 0.1142 to 0.0951 in the short fit (60 trials, 84 s) and to 0.0919 in the long fit (208 trials, 332 s), but the mean wall error goes from 25 cm to 21 cm and 31 cm; in the long fit the wall at x = 5.0 m ends 90 cm off. Each strip shows the wall at true thickness. Simulated.

## E6

- e6_path.png: The drone path as a thread through the ground floor, coloured by its gap to the true walls. Planned on the rebuilt E4 map (12.66 m) it goes through true walls 4 times, because the map has no inner walls. Planned on the true map with 30 cm inflation (14.64 m) its smallest gap is 21.5 cm; at 20 cm inflation the gap drops to 12.4 cm, under the 15 cm drone radius. Simulated.

## E7

- e7_sides.png: Which truck sides are used, drawn on the plan, and the share of wall missed. Ground floor: south only 78%; south + east 92%; south + north 55%; south, east, north 82%; all four 69%. First floor: south only 75%; south + east 92%; south + north 50%; south, east, north 82%; all four 70%. More sides did not mean fewer missed walls. Simulated.

## E8

- e8_clock.png: Share of ground-floor wall missed when all four trucks are imaged together with random clock offsets between trucks (two draws each): 0 ps 69/69, 10 ps 70/72, 30 ps 75/72, 100 ps 73/69, 300 ps 60/80, 1000 ps 87/55 %. Imaging each truck alone and adding magnitudes, which no clock offset affects, misses 47%. Simulated.

## E9

- e9_shadow.png: The shadow map painted on the plan is speckle with no wall lines; its clearest feature is a ring of loss around person P1. Ground floor: echo only misses 69% of wall (ghosts 36%), shadow only 48% (69%), echo + shadow 92% (71%). First floor echo + shadow misses 85%. Simulated.

## E10

- e10_mirror.png: Walls imaged as mirrors (E10, final method), two trucks moved round all four sides, each truck on its own clock, no gain, ground-bounce echoes cut; inner walls are kept only where the two opposite trucks agree. Ground floor: 23% of true wall missed, 0% ghosts, wall error 0.5 cm, but 88% of the inner walls are missed: the cubes found are mostly the outer walls. First floor: 7.9% missed, 2.4% ghosts, 2.6 cm, inner walls 41% missed. Back-projection on the same echoes (E4): 65% and 73% missed, 34% and 33% ghosts. Plan 5.1 asks for under 5% missed. Simulated, noise-free, flat walls.
- two_trucks.png: Two trucks, three ways, both floors. Parked south and north: 52% (ground) and 41% (first floor) of wall missed; they miss the walls perpendicular to their sides, because a flat wall reflects back only to antennas in front of it. Parked south and east (no opposite pair, so images added, no agreement test): 62% missed on the ground floor, 58% on the first floor with 43% ghosts. Moved round all four sides (twice the scan time): 23% and 7.9% missed, ghosts 0% and 2.4%. Walls a layout cannot see count as missed. Simulated, noise-free.

## People layer

- people_layer.png: Where the breathing difference image peaks, on the plan. Ground floor: 1.45 m from P1, just outside the east wall at [12.25, 6.85]; with noise 40 dB below the building echo 0.56 m. First floor: 1.35 m from P2 (also 1.35 m with noise). Neither counts as found (0.5 m rule). Peak-to-median 44.6 and 57.2 dB. Simulated.

## Drone (D2, D3)

- d2_door_speed.png: Flown tracks through the ground-floor doors, to scale. The E6 path (30 cm from walls on the true map) brings the 15 cm drone body -1.1 cm from a wall at 3 m/s, -0.3 cm from a wall at 5 m/s, 0.9 cm from a wall at 8 m/s (negative = contact). The planner's own A* path with 33 cm inflation keeps at least 11.7 cm at all three speeds. Simulated.
- d3_contact_rate.png: One dot per run, 300 runs per variant: doors_3mps_21.10: control, no map error 0, map trusted, no dodge 152, tilt only 0, canted 15° 0, CO2 gas 7; doors_5mps: control, no map error 0, map trusted, no dodge 153, tilt only 61, canted 15° 31, CO2 gas 67. Simulated.
