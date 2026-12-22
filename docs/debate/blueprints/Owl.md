# Owl blueprint: every mark needs a witness

Written blind; numbers are simulated or calculated unless marked guess or measured, and none reaches 99 %.

**Principle:** take each thing from the one measurement that contains it, and keep a mark only when a second measurement that would see the fake agrees.

## Targets

1. **Ground floor walls.** Radar 1.6 to 4.8 GHz on a trolley 1 m out, screen to the ground behind it, four sides joined, witness the opposite side (Claude, Gemini). 0.76 of wall metres at 20 % wrong, 0.19 at 1 % (simulated, G502 east and west, perfect screen); four sides 0.60 (guess). Dies under 0.50 with a real screen.
2. **Upstairs walls.** Same radar on a telescopic pole at 4.0 to 4.3 m, screen against the 7 m neighbour. No drone: the radio class excludes aircraft (Owl; heights Gemini). 0.62 at 20 % wrong (guess); dies under 0.45.
3. **Doors.** Rows at 0.5 to 1.5 m and one above the door head: a gap below with wall above is an open door (Claude, Gemini, P5.3.7). Today open 0.71, shut 0.65 to 0.72 (simulated, 0.5 is chance); aim 0.90 and 0.75 (guess); dies if open doorways stay under 0.75.
4. **Stairs.** Not answered; a climber would change height between rows (guess).
5. **Furniture.** Low rows: metal and tall pieces 10 dB over noise in 9 of 10 (Gemini's guess, scans with and without furniture), reported as metal box, large soft thing or small thing; dies if fridge and washer don't show.
6. **People.** Three tripods 1 m out, screens behind, 8 minutes. A 2.4 GHz radio at 25 mW hears the rhythm (Claude; TDRA V5.0 page 12 allows it) and the fine radar, with 8 receivers at once (Owl), places it. Sweep 50 times a second so a fan can't fold into the breathing band; listen at 0.2 to 0.5 Hz so children count. Fine radar alone, standing/sitting/lying, 324 simulated bodies: today 0.70/0.07/0.03, new 1.00/0.72/0.40, with 2x2 patches 1.00/0.87/0.65. With the strong radio: sitting 0.85 to 0.92, lying 0.72 to 0.85 (Claude's guess). Dies if 8 receivers leave sitting under 0.40.
7. **Person, cat, shoe.** A shoe has no rhythm; two rows give height, and a low small mover shows as "person or animal". 1 cat in 100 houses: not reached (guess).
8. **Officer's picture.** Roof off, floor switch, marks that are measured (two witnesses), likely (one) or unknown (blind on Claude's yard-cover map). Person: dot, height class, seconds since heard. A known plan stays a separate track.

## New join: the yard guard

A person or thing behind the radar, our second officer or a palm in wind, can be mirrored by the house wall as a person inside. With the simulator's wall (reflects −10 dB, passes −13.5 dB each way), a still officer there is 7 dB stronger than the same body just inside, 21 dB stronger than one behind an inner wall (calculated). AKELA's standoff radar report says targets behind can appear inside the building, and a windy palm was detected (NIJ 240231, pages 17 and 41; side lobes there, here also the wall mirror through the front beam). The checklist lists our team as a source (P2.1.18); I found no false-people count with it.

The guard joins three things: the walls' screen blocks the mirror path, a backward antenna (P2.7.14, a wall idea) records the mover, and the people rhythm test (part file 3.16) drops inside marks that move like it. The antenna gives the test an owner the front antennas can't pick out, and the test lets the antenna work uncalibrated, comparing rhythms only.

A failed join: copies drawing walls (3 copies on G501, none near a mirror wall).

## Kit, time, price

Officer A pushes the trolley (about 10 kg of screen foam), 4 minutes for four sides; officer B walks the upstairs pole, 4 minutes; the tripods then listen 8 minutes, both out of view. Walls after 5 minutes, all after 20 (guess). LibreVNA for first tests: EUR 380; a full set under USD 10,000 is my guess.

## Three cheapest tests that can kill it

1. **A letter to TDRA** (hex). Our 1 microwatt comes from the wall-probing class (EN 302 066): within 1 m, not on aircraft, off when released, and ECC (06)08 defines it for objects inside walls. Is police through-wall imaging in it, or licensed? As generic UWB we lose 6 to 15 dB below 3.8 GHz. Guess: licence needed.
2. **Claude's near-people run with noise divided by 8, plus one still body 2 m behind the antennas.** Ground floor prediction: standing 0.97, sitting 0.60, lying 0.25; the body behind appears as a person about 3 m inside in 8 of 10 tries until the back antenna removes it. Kill: sitting under 0.40, or over 5 % of real people removed.
3. **The 3D screen run with its skirt to the ground, fed into the four-side score.** Prediction 0.50 (0.35 to 0.65) at 20 % wrong; kill under 0.40.

## Not answered

P1.1 (only face echoes used), P1.2, P1.5 to P1.7, P1.9, P2.2, P2.3, P2.5, P2.7, P3.4 (antenna position), P3.8 (receiver flicker, the strong radio's weak point), P3.10, P4.2, P4.3, P4.9, P4.11 (walls stay far from 99 %), P5.6, P5.7, P5.8, P5.10, P6.6 beyond fans (curtains, AC louvres), P7, P8 (nothing measured), P9 beyond the two radios, P10, P11.1 to P11.3, P11.5 to P11.7, P11.10, P11.11.
