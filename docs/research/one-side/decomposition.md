# One-side Clew: the problem split into pieces

Product: one police officer walks along one outside side of a furnished UAE villa with a chest-worn radar panel (car-mounted as an option). An iPad shows a live 3D model of the inside: walls, doors, rooms, stairs, furniture, appliances, materials, and people with their posture and movement, for planning an entry in a hostage or raid case. Written 2026-12-11. Each piece gets the strongest published method, with its number, its source and its cost, in the research file named in brackets.

## A. Radio hardware and waveform [A_hardware.md]
1. Frequency band: penetration of concrete block against resolution (0.5 to 6 GHz).
2. Bandwidth needed for the target depth resolution.
3. Waveform: stepped-frequency, FMCW, impulse, OFDM, noise radar.
4. Antenna element type (Vivaldi, bow-tie, patch, spiral) and polarisation.
5. MIMO array layout for 3D (virtual aperture, element count, spacing, grating lobes).
6. Panel size and weight that fits on a chest.
7. Transmit power and the UAE TDRA and ITU rules for ultra-wideband and through-wall imaging.
8. Human exposure limits (ICNIRP) for the operator and the people inside.
9. Receiver dynamic range and ADC bits (strong wall echo against weak inside echoes).
10. Removing the direct antenna coupling and the front-wall echo in hardware.
11. Switching speed: full MIMO frame rate.
12. Low-cost chips and software radios that cover the band; bill of materials.
13. Calibration in the field (antenna delays, panel flex).
14. Power and battery life for a shift.
15. Data rate from panel to iPad.
16. Car-mounted variant: larger array, same software.

## B. Walking aperture and position [B_motion.md]
17. Position accuracy needed for coherent imaging at 1 to 3 GHz.
18. iPad or iPhone ARKit visual-inertial tracking with LiDAR: measured drift.
19. Chest-worn motion: gait sway, bounce, rotation.
20. Using the outer-wall echo as a ruler (radar autofocus from a known wall).
21. Phase-gradient and other SAR autofocus for irregular paths.
22. Back-projection and fast imaging along arbitrary paths.
23. Stretch-wise coherent imaging plus incoherent fusion.
24. UWB ranging tags placed on the outside wall.
25. Scanning time: how long a pass takes for a 15 to 25 m villa side.
26. Standoff distance and the plot boundary wall (villas have 2 to 3 m perimeter walls).
27. Several passes at different heights and distances.
28. Operator guidance: telling the walker where to go next.

## C. Imaging, walls and layout [C_layout.md]
29. Estimating the outer wall's permittivity and thickness from its echoes.
30. Compensating the wall delay and refraction.
31. Mirror (specular) wall model and its limits.
32. Corner echoes for walls perpendicular to the walking side.
33. Multipath exploitation: using two-bounce echoes to find hidden walls.
34. Removing point echoes from door frames and wall ends (CLEAN and sparse methods).
35. Joint wall-and-corner models (sparse Bayesian, graph models).
36. Compressive sensing to cut measurements.
37. 3D imaging: floors, ceilings, slabs, stairs.
38. Learned reconstruction (networks, diffusion) and training on simulated houses.
39. Floor plan priors: datasets of real plans, UAE villa plan types.
40. Layout completion with honest labels for inferred walls.
41. Doors and windows: finding openings.
42. Windows as low-loss paths into the house.
43. Differentiable ray tracing to refine the layout (inverse rendering).
44. Real-time GPU imaging.
45. Uncertainty per voxel for the display.
46. Simulation-to-real gap: what changes on real walls.

## D. Objects, furniture, materials and fine detail [D_objects.md]
47. Radar signatures of furniture (tables, chairs, beds, sofas, wardrobes).
48. Metal appliances (fridge, oven, washing machine) as strong reflectors and shadows.
49. Object detection and classification behind walls.
50. Material identification from permittivity and frequency response.
51. Resolution limits: smallest detectable object behind a wall (spoon, toy, phone).
52. Super-resolution (MUSIC, ESPRIT, sparse recovery) and its real gain.
53. Frequency diversity and polarisation to separate classes.
54. Shadowing: what metal and furniture hide behind them.
55. Clutter from furniture when detecting people.
56. Matching detections to a library of furniture shapes.
57. Showing objects in 3D with confidence.

## E. People and live activity [E_people.md]
58. Detecting still people from breathing and heartbeat.
59. Locating several people at once and separating them.
60. Tracking moving people live (frame rate, latency).
61. Posture: standing, sitting, lying, crouching.
62. Body outline and limb movement (RF-Capture line of work).
63. Counting people reliably.
64. Height of a person and which floor they are on.
65. False alarms: fans, curtains, pets, water, vibration.
66. Telling people apart from mirror ghosts of people.
67. People behind two walls or on the upper floor.
68. Update rate needed by an entry team.

## F. Product, villas, competitors, law and novelty [F_product.md]
69. UAE villa construction: block type, wall thickness, rebar, finishes, glass.
70. UAE villa layouts: sizes, floors, room types, majlis, boundary walls.
71. Competitors: Camero Xaver 1000, 400, LR80; L3Harris Range-R; Lumineye; others; specs and prices.
72. Prior programmes: DARPA VisiBuilding and similar.
73. Patents on handheld through-wall 3D imaging and building mapping.
74. Novelty check: closest work, and what this product adds.
75. iPad 3D display: RealityKit or SceneKit, live updates, layers.
76. Operator workflow for entry planning (police tactics sources).
77. UAE legal basis for police through-wall sensing; warrant and privacy.
78. Export controls on through-wall radar (dual-use lists).
79. Cost target against competitors.
80. Field test plan and legal test sites.
