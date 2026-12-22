# Hawk: P3 and P4 items, most important first

P3 and P4 are owned by Raven, Lynx, Crane and Mole in split.json, so their answers are in their folders. Only the items my own work answers are filled in here; the rest are listed as not looked at.

P4.7.20 | open | No upstairs scan scored yet; the four G502 traces come about 01:30; the scorer is frozen (sha256 aa4fd7c0) and predictions are posted | sim/lab/upstairs_score.py
P4.7.15 | test | Pole at 1 m, yard removed: my prediction for upper walls shown is 0.55 (rows 4.0/4.3) and 0.20 (5.9/6.2); my image model under the frozen wall rule gives 0.59 shown, 0.05 wrong and 0.46, 0.51 (calculated, no trace) | sim/lab/upstairs_score.py
P4.4.15 | test | Ground wall at 1.63 m: focusing the wall and ceiling corner on a clean ceiling beats what is there without the wall by 9.3 dB (slab) and 12.3 dB (hung ceiling); the level look beats it by 41.6 dB (full wave 2D, simulated) | sim/lab/upstairs_fdtd2d.py, upstairs_fdtd2d_image.py
P4.4.1 | test | Level look (peak in depth) at a ground wall with no mirror copy at its depth: 41.6 dB over what is there without the wall (full wave 2D, simulated) | sim/lab/upstairs_fdtd2d_image.py
P4.10.7 | test | Behind the G502 east wall the garden wall mirrors to 2.08 m and the neighbour to 4.15 m (geometry); with the inner wall moved there, the level look loses (-16.6 dB) and the ceiling corner keeps 11.5 to 12.7 dB (full wave 2D, simulated) | sim/lab/upstairs_fdtd2d.py case atcopy
P4.1.5 | open | A half height wall makes no ceiling corner, so only the level look can find it (by geometry); not simulated | sim/lab/upstairs_fdtd2d.py
P4.7.4 | test | Wall and roof slab corner from a 3.9 to 4.5 m stick: image model only: 4 of 5 upper east walls beat the outside echoes by 12 to 30 dB; my 2D full wave run upstairs is unusable because its antenna has no front to back ratio, so a path with one leg backwards floods the cell | sim/lab/upstairs_fdtd2d.py u
P4.7.3 | test | A worst ceiling (metal grid, AC duct, pipe, cable tray, balcony slab): kills the ceiling corner (-18 to -28 dB) and leaves the level look 35.4 dB over the clutter with 13 antenna heights 5 cm apart (11.6 dB with 7) (full wave 2D, simulated) | sim/lab/upstairs_fdtd2d.py case fullhard
P4.7.1 | test | From a 2.5 to 3.1 m mast only 2 of 5 upper east walls beat the outside echoes by their ceiling corner; deep rays hit the slab (calculated, image model, 15 cm gate) | sim/lab/upstairs_elev.py
P3.2.9 | test | A 0.6 m stick with 13 places 5 cm apart keeps the ground level look 35 dB over a cluttered metal ceiling; with 7 sending places 10 cm apart it keeps 11.6 dB (full wave 2D, one case, simulated) | sim/lab/upstairs_fdtd2d.py
P3.2.12 | test | Tilting up from a low mast works for near walls only, see P4.7.1 (calculated, image model) | sim/lab/upstairs_elev.py
P3.2.5 | test | Above the 1.96 m garden wall the 7 m neighbour still mirrors to 4.0 m inside from the east and 5.5 m from the west, about 22 dB under the house wall (calculated, image model) | sim/lab/upstairs_image.py
P3.6.13 | test | A garden wall behind the antenna comes back as a false wall through the back lobe; with 40 dB front to back it reads about 5 dB under our 1.63 m wall, so near 35 dB it would match it (2D full wave plus hand sum, one geometry, simulated) | sim/lab/upstairs_fdtd2d_image.py
P3.1.3 | test | The back lobe copy lands at (outside wall distance behind the house face) minus standoff minus 0.15 m; true walls stay put, so two standoffs tell them apart (predicted 0.93 m, full wave 2D 0.94 m, simulated) | sim/lab/upstairs_fdtd2d_image.py
P3.6.19 | solved | A wideband Vivaldi antenna, 1.2 to 9 GHz, 8 dBi, costs GBP 38.05 without VAT, 425 in stock | https://www.digikey.co.uk/en/products/detail/sevskiy-gmbh/AN220202-01A/22592446
P3.9.1 | test | At 1 microwatt the ceiling corner echo has 24 to 29 dB signal to noise per antenna place with 1 s per pair, so noise does not limit walls (calculated by hand, one route) | docs/debate/agents/upstairs/paper.md
P3.9.4 | open | UAE rules version 5.0 section 4.5: wall radar must comply with EN 302 066; section 4.5 names no police licence route; EN 302 066 itself not opened | results/oneside/around/people/colab_copy/paper_texts/tdra_v5.txt lines 1298 to 1327
P3.8.2 | open | A LibreVNA lists 100 dB dynamic range but no noise figure; an amplifier is probably needed (one Mini-Circuits part GBP 202, none in stock) | https://eleshop.eu/librevna-2-ports-full-vna-100khz-6ghz.html ; https://www.digikey.co.uk/en/products/detail/mini-circuits/ZX60-83LN-S/16682907

## Thinking notes (TEAM.md, written 20:56:52, before the copy-depth and worst-ceiling solves ran)

- Three weakest claims, worst first: (1) the ceiling corner finds walls: two weak routes, echo 48 to 61 dB under the outer wall, ceiling junk untested. (2) Upstairs 0.60/0.50 with no yard: image model without diffraction. (3) Shut door beats 0.87 of solid places: one route.
- Question that changes what we build: at a depth where an outside wall mirrors, with a real ceiling, does the corner stand 6 dB above what is there without the inner wall?
- This is a case of telling a target from its mirror image by a second dimension (here height). A relative someone solved: TNO's van mast that sorts wall and ceiling corners (patent US 9851439).
- By hand before the run (hit: copy depth; miss: the worst ceiling killed the hung ceiling corner too, -18 dB): wall moved to 2.08 m: level look loses (signal minus clutter at or under 0 dB), corner keeps at least +6 dB. Worst ceiling: the duct shadows the slab corner (at or under 0 dB), the hung ceiling corner keeps +3 to +10 dB, and some clutter peak reads within 3 dB of the real wall.
- Strongest case against: in 2D every pipe and duct is endless and lined up with the wave, and nothing is measured. Check that settles it: a room with a metal grid ceiling, two antennas on a 0.6 m stick 2.5 m from an inner wall, focus the computed corner; pass if it stands 6 dB over the same ceiling where there is no wall.
- Failure class (beyond-the-hint): a depth gate wider than the gap to the nearest other echo lets one thing count for another. Made twice by me: my attack on Beaver (25 cm) and my corner table (15 cm, which also said the yard buries the level look; the full wave says it does not). Same class in the team scorer: a mark within 20 cm of a wall counts as a hit, so a yard copy landing near a true wall is credited (Owl counted 6 % of wall metres within 20 cm of a copy depth).
- After the runs: the metal grid alone does not hurt the corner, so the settling room needs a duct along the wall as well as the grid.
- Second class (beyond-the-hint, after the runs): I scored a look only at the true spot. Read at every depth, the level look has a garden-wall copy at 0.94 m, 35 dB over the wall (under it by about 5 dB with a 40 dB back lobe, calculated). Rule for us: report the strongest mark with no wall next to every margin at a wall.
- Rules (distill-frameworks): (1) Read within a gate no wider than the gap to the next echo: 15 and 25 cm gates made two false results of mine. (2) Read walls level where no mirror copy sits (42 dB over clutter clean, 35 dB under the worst ceiling with 13 heights 5 cm apart, 2D full wave); the ceiling corner only confirms a depth already known.  (3) A limit set on the ground floor does not carry upstairs: model 0.00 shown at Crane's -32.5 dB, 0.60 with its own limit (calculated).

## Upstairs scorer round (22:46 on)
- Strongest case against: a G502 pass is a practice pass (same house the ground rule was set on) and the ground control has only 4.3 m of wall. Check that settles it: the same frozen script on an unseen house's upstairs (new scans needed).
- Rules: (1) Freeze a scorer only after it gives a known number and fails where it must: 0.74 and 0.13 on G502 downstairs; a downstairs scan scored as upstairs drew 0.91 of ground-only wall. (2) Floors share wall places, so an upstairs score near 0.16 means nothing (a downstairs picture scores that). (3) A depth-peak rule can draw at the first depth it searches: in my model two 5.5 m lines, 0.45 m inside the walls.

## Not looked at

P3.1.1 | not looked at | All four sides against two sides
P3.1.2 | not looked at | Front only, when the back is closed
P3.1.4 | not looked at | Contact with the wall
P3.1.5 | not looked at | Row length along the facade
P3.1.6 | not looked at | Row past the corner of the house
P3.1.7 | not looked at | Spacing between places
P3.1.8 | not looked at | Few good places against many
P3.1.9 | not looked at | Corners of the plot
P3.1.10 | not looked at | Inside the garden against the street
P3.1.11 | not looked at | Neighbour roof or balcony
P3.1.12 | not looked at | Next to windows
P3.1.13 | not looked at | Next to the front door
P3.1.14 | not looked at | Opposite an open doorway inside
P3.1.15 | not looked at | Where the outer wall is thinnest
P3.1.16 | not looked at | Away from metal
P3.1.17 | not looked at | Away from the pool
P3.1.18 | not looked at | Places that see through two rooms in one line
P3.1.19 | not looked at | Places chosen after the first quick look
P3.1.20 | not looked at | Places an officer may not reach
P3.2.1 | not looked at | Foot row at 0.2 m
P3.2.2 | not looked at | Chest row at 1.2 m
P3.2.3 | not looked at | Row at 2 m above the furniture
P3.2.4 | not looked at | Pole at 3 to 4 m
P3.2.6 | not looked at | Level with the upper floor
P3.2.7 | not looked at | Above the roof looking down
P3.2.8 | not looked at | Roof contact with a unit put down by a drone
P3.2.10 | not looked at | Height that cancels the ground
P3.2.11 | not looked at | Height between table top and door head
P3.2.13 | not looked at | Tilt down to the ground floor through the slab
P3.2.14 | not looked at | Vertical aperture for floor separation
P3.2.15 | not looked at | Pole that slides up during the walk
P3.2.16 | not looked at | Two officers at two heights
P3.2.17 | not looked at | Height known to the millimetre or centimetre
P3.2.18 | not looked at | Wind sway of a pole
P3.2.19 | not looked at | Reach over the wall without being seen
P3.2.20 | not looked at | Height limits near a power line
P3.3.1 | not looked at | Slow walk
P3.3.2 | not looked at | Fast walk
P3.3.3 | not looked at | Stop and go
P3.3.4 | not looked at | Drone hover
P3.3.5 | not looked at | Drone flight along the wall
P3.3.6 | not looked at | Drone against the wall with a bumper
P3.3.7 | not looked at | Ceiling rail or cable
P3.3.8 | not looked at | Small car along the wall
P3.3.9 | not looked at | Trolley with wheels
P3.3.10 | not looked at | Handheld sweep like a metal detector
P3.3.11 | not looked at | Rotating arm
P3.3.12 | not looked at | Random walk against straight walk
P3.3.13 | not looked at | Repeat of the same path for averaging
P3.3.14 | not looked at | Second pass at another distance
P3.3.15 | not looked at | Path that keeps the outer wall echo constant
P3.3.16 | not looked at | Path that circles one point inside
P3.3.17 | not looked at | Vibration of the carrier
P3.3.18 | not looked at | Blur during the walk
P3.3.19 | not looked at | Battery time
P3.3.20 | not looked at | Noise of a drone at 3 a.m.
P3.4.1 | not looked at | Camera tracking
P3.4.2 | not looked at | Camera with inertial sensor
P3.4.3 | not looked at | Laser distance to the wall
P3.4.4 | not looked at | Radar echo of the outer wall as a ruler
P3.4.5 | not looked at | Ultra-wideband beacons
P3.4.6 | not looked at | Wheel encoder
P3.4.7 | not looked at | Total station
P3.4.8 | not looked at | Satellite position with phase
P3.4.9 | not looked at | Markers stuck to the wall
P3.4.10 | not looked at | Autofocus from the data
P3.4.11 | not looked at | Time stamp match between radar and position
P3.4.12 | not looked at | Rotation of the antenna
P3.4.13 | not looked at | Distance between two units
P3.4.14 | not looked at | Position in the dark
P3.4.15 | not looked at | Position in smoke or rain
P3.4.16 | not looked at | Position without features on a white wall
P3.4.17 | not looked at | Drift over 60 m of walk
P3.4.18 | not looked at | Accuracy needed for strength only
P3.4.19 | not looked at | Accuracy needed for phase
P3.4.20 | not looked at | Accuracy needed for subtraction
P3.5.1 | not looked at | Lower band under 1 GHz for wet walls
P3.5.2 | not looked at | 1 to 2 GHz
P3.5.3 | not looked at | 2 to 5 GHz as today
P3.5.4 | not looked at | 5 to 8 GHz for fine shape
P3.5.5 | not looked at | 24 or 60 GHz through windows
P3.5.6 | not looked at | Several bands at once
P3.5.7 | not looked at | Holes in the band for legal limits
P3.5.8 | not looked at | Tone spacing and repeat distance
P3.5.9 | not looked at | Tone order
P3.5.10 | not looked at | Pulse against stepped tones
P3.5.11 | not looked at | Coded waveforms
P3.5.12 | not looked at | Noise waveform
P3.5.13 | not looked at | Dwell time per tone
P3.5.14 | not looked at | Tones where the outer wall is nearly transparent
P3.5.15 | not looked at | Tones where hollow block opens a pass band
P3.5.16 | not looked at | Band chosen after measuring the wall
P3.5.17 | not looked at | Waveform that changes with each echo
P3.5.18 | not looked at | Two tones and their mix product
P3.5.19 | not looked at | Phase coded sender and receiver pairs
P3.5.20 | not looked at | Time reversal of the measured echo
P3.6.1 | not looked at | Single patch
P3.6.2 | not looked at | Two by two patch
P3.6.3 | not looked at | Horn
P3.6.4 | not looked at | Vivaldi
P3.6.5 | not looked at | Spiral with circular polarisation
P3.6.6 | not looked at | Loop for near field contact
P3.6.7 | not looked at | Array on a board
P3.6.8 | not looked at | Array on a vest
P3.6.9 | not looked at | Array along a pole
P3.6.10 | not looked at | Foldable reflector
P3.6.11 | not looked at | Lens
P3.6.12 | not looked at | Metasurface plate
P3.6.14 | not looked at | Side lobe level
P3.6.15 | not looked at | Pattern through the wall when close
P3.6.16 | not looked at | Coupling between sender and receiver
P3.6.17 | not looked at | Cross polarisation purity
P3.6.18 | not looked at | Weight and wind load
P3.6.20 | not looked at | Calibration of each antenna
P3.7.1 | not looked at | Two officers on one side
P3.7.2 | not looked at | Two officers on neighbouring sides
P3.7.3 | not looked at | Two officers on opposite sides
P3.7.4 | not looked at | One fixed on the wall, one walking
P3.7.5 | not looked at | One drone and one officer
P3.7.6 | not looked at | Units left on the wall
P3.7.7 | not looked at | Unit thrown onto the roof
P3.7.8 | not looked at | Unit slid under the door
P3.7.9 | not looked at | Router inside as the sender
P3.7.10 | not looked at | Phones inside as senders
P3.7.11 | not looked at | TV or mobile mast as the sender
P3.7.12 | not looked at | Shared clock by cable
P3.7.13 | not looked at | Shared clock by radio
P3.7.14 | not looked at | Clock drift removed by the direct signal
P3.7.15 | not looked at | Shadow behind objects on the line
P3.7.16 | not looked at | Travel time map through the house
P3.7.17 | not looked at | Loss map through the house
P3.7.18 | not looked at | Paths under 1 m apart as a check
P3.7.19 | not looked at | Number of pairs that give new facts
P3.7.20 | not looked at | Pairs that hear walls at right angles to the facade
P3.8.1 | not looked at | Noise figure
P3.8.3 | not looked at | Leak from sender to receiver
P3.8.4 | not looked at | Phase noise next to a strong echo
P3.8.5 | not looked at | Clock jitter
P3.8.6 | not looked at | Gain drift with heat
P3.8.7 | not looked at | Tone to tone phase error
P3.8.8 | not looked at | Cable that moves
P3.8.9 | not looked at | Nonlinearity on the strong wall echo
P3.8.10 | not looked at | Number of bits
P3.8.11 | not looked at | Sampling speed
P3.8.12 | not looked at | Warm up time
P3.8.13 | not looked at | Interference from Wi-Fi and phones
P3.8.14 | not looked at | Jammers
P3.8.15 | not looked at | Two of our own units disturbing each other
P3.8.16 | not looked at | Self test in the field
P3.8.17 | not looked at | Temperature of 45 degrees
P3.8.18 | not looked at | Dust and rain
P3.8.19 | not looked at | Battery voltage
P3.8.20 | not looked at | Screen and computer noise
P3.9.2 | not looked at | 10 milliwatt with a permit
P3.9.3 | not looked at | 100 milliwatt with a permit
P3.9.5 | not looked at | Power against dynamic range
P3.9.6 | not looked at | Averaging in time
P3.9.7 | not looked at | Averaging while walking
P3.9.8 | not looked at | Two minutes per place
P3.9.9 | not looked at | One hour with units left behind
P3.9.10 | not looked at | Time until entry in a real case
P3.9.11 | not looked at | Time to set up
P3.9.12 | not looked at | Time to compute the picture
P3.9.13 | not looked at | First rough picture in one minute
P3.9.14 | not looked at | Better picture while the scan runs
P3.9.15 | not looked at | Stop rule when the picture is good enough
P3.9.16 | not looked at | Energy per joule on the target
P3.9.17 | not looked at | Heat of the unit
P3.9.18 | not looked at | Charging in the field
P3.9.19 | not looked at | Spare units
P3.9.20 | not looked at | What happens when one unit fails
P3.10.1 | not looked at | Map of what is still unknown
P3.10.2 | not looked at | Expected gain of each next place
P3.10.3 | not looked at | Cost of walking there
P3.10.4 | not looked at | Danger of standing there
P3.10.5 | not looked at | Places that split two rival plans
P3.10.6 | not looked at | Places that test one suspected false echo
P3.10.7 | not looked at | Greedy choice against a full plan
P3.10.8 | not looked at | Choice made by the officer
P3.10.9 | not looked at | Choice shown as one arrow
P3.10.10 | not looked at | Budget of 5, 10, 20 minutes
P3.10.11 | not looked at | Same places for people and walls
P3.10.12 | not looked at | First pass wide, second pass narrow
P3.10.13 | not looked at | Two units planned together
P3.10.14 | not looked at | Drones that share a map
P3.10.15 | not looked at | Place where a deaf side can be heard
P3.10.16 | not looked at | Place to separate the two floors
P3.10.17 | not looked at | Place to look through an open door
P3.10.18 | not looked at | Place to test one doubtful person
P3.10.19 | not looked at | When more places add nothing
P3.10.20 | not looked at | How to prove the choice beats a fixed route
P4.1.1 | not looked at | Block wall
P4.1.2 | not looked at | Concrete wall
P4.1.3 | not looked at | Gypsum wall
P4.1.4 | not looked at | Glass wall
P4.1.6 | not looked at | Kitchen counter that looks like a wall
P4.1.7 | not looked at | Wardrobe wall
P4.1.8 | not looked at | Column inside a wall
P4.1.9 | not looked at | Wall with a niche
P4.1.10 | not looked at | Wall with a pocket door
P4.1.11 | not looked at | Stair wall
P4.1.12 | not looked at | Shaft wall
P4.1.13 | not looked at | Bathroom wall with tiles
P4.1.14 | not looked at | Balcony wall
P4.1.15 | not looked at | Wall between two doors, under 0.5 m
P4.1.16 | not looked at | Beam under the ceiling
P4.1.17 | not looked at | Curtain in front of a wall
P4.1.18 | not looked at | Garden wall, which is not counted
P4.1.19 | not looked at | Outer wall, which is known
P4.1.20 | not looked at | Door leaf, which is not a wall
P4.2.1 | not looked at | Delay in the outer wall
P4.2.2 | not looked at | Delay in each inner wall
P4.2.3 | not looked at | Bending at the wall
P4.2.4 | not looked at | Wrong thickness
P4.2.5 | not looked at | Wrong permittivity
P4.2.6 | not looked at | Hollow block taken as solid
P4.2.7 | not looked at | Error of our own position
P4.2.8 | not looked at | Error of the outline
P4.2.9 | not looked at | Tilt of the row
P4.2.10 | not looked at | Front face against back face
P4.2.11 | not looked at | Shift between sides
P4.2.12 | not looked at | Shift between bands
P4.2.13 | not looked at | Shift between heights
P4.2.14 | not looked at | Doorway shifts the visible part
P4.2.15 | not looked at | Mirror point is not in front of us
P4.2.16 | not looked at | Rounding to the grid
P4.2.17 | not looked at | Snapping to a wrong neighbour wall
P4.2.18 | not looked at | Error that grows with depth
P4.2.19 | not looked at | Error that differs left and right
P4.2.20 | not looked at | Tolerance used in the score
P4.3.1 | not looked at | Wall drawn too long
P4.3.2 | not looked at | Wall drawn too short
P4.3.3 | not looked at | Wall cut at a doorway
P4.3.4 | not looked at | Doorway closed by mistake
P4.3.5 | not looked at | Wall end hidden by furniture
P4.3.6 | not looked at | Wall end hidden by the row end
P4.3.7 | not looked at | Two walls joined into one
P4.3.8 | not looked at | One wall split into two
P4.3.9 | not looked at | Line that runs through the whole house
P4.3.10 | not looked at | Line beyond the outline
P4.3.11 | not looked at | Wall drawn through a room
P4.3.12 | not looked at | Missing piece behind a column
P4.3.13 | not looked at | Missing piece near a facade
P4.3.14 | not looked at | Missing last metre at a corner
P4.3.15 | not looked at | Wall that ends in the air
P4.3.16 | not looked at | Wall ends that do not meet
P4.3.17 | not looked at | Double line for one thick wall
P4.3.18 | not looked at | Line caused by a table edge
P4.3.19 | not looked at | Line caused by a sofa back
P4.3.20 | not looked at | Line caused by a kitchen block
P4.4.2 | not looked at | Line along the row
P4.4.3 | not looked at | Two faces with the right gap
P4.4.4 | not looked at | Three faces for wall and tile
P4.4.5 | not looked at | Curved track for an edge
P4.4.6 | not looked at | Match against a full wall model
P4.4.7 | not looked at | Sparse solve
P4.4.8 | not looked at | Least squares with outer wall included
P4.4.9 | not looked at | Full wave fit
P4.4.10 | not looked at | Fit of families of echoes
P4.4.11 | not looked at | Phase along the wall
P4.4.12 | not looked at | Coherence across the band
P4.4.13 | not looked at | Coherence across the heights
P4.4.14 | not looked at | Coherence across the places
P4.4.16 | not looked at | Shadow edges as anchors
P4.4.17 | not looked at | Delay of things behind the wall
P4.4.18 | not looked at | Loss of things behind the wall
P4.4.19 | not looked at | Echo that vanishes at the doorway
P4.4.20 | not looked at | Change between two polarisations
P4.5.1 | not looked at | West and east for one direction of walls
P4.5.2 | not looked at | Front and back for the other
P4.5.3 | not looked at | Same wall seen from both faces
P4.5.4 | not looked at | Wall seen from one side only
P4.5.5 | not looked at | Agreement in position within the error
P4.5.6 | not looked at | Weight by how deaf a side is
P4.5.7 | not looked at | Weight by the number of walls crossed
P4.5.8 | not looked at | False echoes that agree by chance
P4.5.9 | not looked at | Common grid in house coordinates
P4.5.10 | not looked at | Solving the outline errors at the same time
P4.5.11 | not looked at | Solving the wall delay at the same time
P4.5.12 | not looked at | One side turned or flipped by mistake
P4.5.13 | not looked at | Upper and lower floor share walls
P4.5.14 | not looked at | Through signals between opposite sides
P4.5.15 | not looked at | Corner of the house seen from both
P4.5.16 | not looked at | Votes against likelihoods
P4.5.17 | not looked at | Correlated errors between sides
P4.5.18 | not looked at | Missing side
P4.5.19 | not looked at | Side with a neighbour too close
P4.5.20 | not looked at | Order of adding sides
P4.6.1 | not looked at | Ground echo close to the wall foot
P4.6.2 | not looked at | Tables and chairs in front
P4.6.3 | not looked at | Kitchen
P4.6.4 | not looked at | Majlis with its own entrance
P4.6.5 | not looked at | Garage
P4.6.6 | not looked at | Maid room
P4.6.7 | not looked at | Stairs
P4.6.8 | not looked at | Open plan rooms with few walls
P4.6.9 | not looked at | Big windows
P4.6.10 | not looked at | Porch columns
P4.6.11 | not looked at | Bathroom next to the entrance
P4.6.12 | not looked at | Storage under the stairs
P4.6.13 | not looked at | Electric room
P4.6.14 | not looked at | Lift
P4.6.15 | not looked at | Wall lines that carry the upper floor
P4.6.16 | not looked at | Floor tiles on wet sand
P4.6.17 | not looked at | Cars in the garage
P4.6.18 | not looked at | Heavy curtains
P4.6.19 | not looked at | Rugs and cushions
P4.6.20 | not looked at | Doors to the garden
P4.7.2 | not looked at | Slab between floors
P4.7.5 | not looked at | Parapet
P4.7.6 | not looked at | Balconies
P4.7.7 | not looked at | Bedrooms with wardrobes
P4.7.8 | not looked at | Bathrooms above each other
P4.7.9 | not looked at | Corridor in the middle
P4.7.10 | not looked at | Void over the hall
P4.7.11 | not looked at | Walls standing on beams
P4.7.12 | not looked at | Walls that do not sit over lower walls
P4.7.13 | not looked at | Echo of the lower floor at the same delay
P4.7.14 | not looked at | Echo of the slab edge
P4.7.16 | not looked at | Looking down through the roof
P4.7.17 | not looked at | Roof tanks and air conditioners
P4.7.18 | not looked at | Range to the far side
P4.7.19 | not looked at | Lower power on the target
P4.8.1 | not looked at | Lines from marks
P4.8.2 | not looked at | Rooms from closed loops
P4.8.3 | not looked at | Right angles
P4.8.4 | not looked at | Walls that end at walls
P4.8.5 | not looked at | Minimum room size
P4.8.6 | not looked at | Corridor width
P4.8.7 | not looked at | Doors to every room
P4.8.8 | not looked at | No room without access
P4.8.9 | not looked at | Thickness of outer and inner walls
P4.8.10 | not looked at | Graph of rooms
P4.8.11 | not looked at | Shortest description that explains the echoes
P4.8.12 | not looked at | Several possible plans at once
P4.8.13 | not looked at | Chance for each wall
P4.8.14 | not looked at | Threshold for sure, likely, unknown
P4.8.15 | not looked at | Empty space as proof of no wall
P4.8.16 | not looked at | Regions never seen
P4.8.17 | not looked at | Plan changes when new data comes
P4.8.18 | not looked at | Upper floor drawn over the lower
P4.8.19 | not looked at | Stairs link both floors
P4.8.20 | not looked at | Picture for the officer
P4.9.1 | not looked at | Hand made rule
P4.9.2 | not looked at | Rule with six inputs
P4.9.3 | not looked at | Small trees
P4.9.4 | not looked at | Network on the raw echo
P4.9.5 | not looked at | Network on the plan
P4.9.6 | not looked at | Network that sees all sides
P4.9.7 | not looked at | Physics in the loop
P4.9.8 | not looked at | Training houses against test houses
P4.9.9 | not looked at | Labels by position only
P4.9.10 | not looked at | Labels by traced path
P4.9.11 | not looked at | Weight for rare walls
P4.9.12 | not looked at | Loss that matches the score
P4.9.13 | not looked at | Noise in the training scans
P4.9.14 | not looked at | Different simulator settings in training
P4.9.15 | not looked at | Wall types in training
P4.9.16 | not looked at | Overfit to one house style
P4.9.17 | not looked at | Change of threshold between houses
P4.9.18 | not looked at | Scatter between seeds
P4.9.19 | not looked at | Test on G503 to G505
P4.9.20 | not looked at | Final test on the sealed 40 houses
P4.10.1 | not looked at | Walls moved by 2.5 m
P4.10.2 | not looked at | Walls of another house
P4.10.3 | not looked at | Empty house
P4.10.4 | not looked at | Shuffled places
P4.10.5 | not looked at | No radar, only the average plan
P4.10.6 | not looked at | Lines at fixed depths
P4.10.8 | not looked at | Only long walls counted
P4.10.9 | not looked at | Only near walls counted
P4.10.10 | not looked at | Score by wall and not by metre
P4.10.11 | not looked at | Score per villa
P4.10.12 | not looked at | Score per side
P4.10.13 | not looked at | Score per depth
P4.10.14 | not looked at | Score per wall material
P4.10.15 | not looked at | Score with doorway pieces left out
P4.10.16 | not looked at | Same score from two programs
P4.10.17 | not looked at | Second person writes the scorer
P4.10.18 | not looked at | Threshold set before the test
P4.10.19 | not looked at | Numbers for five seeds
P4.10.20 | not looked at | Picture next to the truth
P4.11.1 | not looked at | Walls never heard from any place
P4.11.2 | not looked at | Walls heard but under the false ones
P4.11.3 | not looked at | Walls heard and drawn in the wrong place
P4.11.4 | not looked at | Walls guessed from rules of building
P4.11.5 | not looked at | Walls guessed from the floor above or below
P4.11.6 | not looked at | Walls guessed from doors and furniture
P4.11.7 | not looked at | Walls proven by people walking
P4.11.8 | not looked at | Walls proven by signals through the house
P4.11.9 | not looked at | Walls proven by a known plan
P4.11.10 | not looked at | Walls that stay unknown and are shown as unknown
P4.11.11 | not looked at | What 60 % needs
P4.11.12 | not looked at | What 80 % needs
P4.11.13 | not looked at | What 95 % needs
P4.11.14 | not looked at | What the last 4 % needs
P4.11.15 | not looked at | Which part is measurement
P4.11.16 | not looked at | Which part is inference
P4.11.17 | not looked at | Which part is guesswork, and how it is marked
P4.11.18 | not looked at | Harm of a wrong wall for an officer
P4.11.19 | not looked at | Harm of a missing wall for an officer
P4.11.20 | not looked at | Whether 99 % is the right target for every wall
