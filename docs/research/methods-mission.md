# Methods for the Clew mission chain: mapping, planning, flight, operations, evidence

Written 10 December 2026. Scope: review points 1 to 42 and 93 to 160 in `project-realism-review.md`.

How to read this file:
- Each method lists what it does, the strongest number its source reports, the review points it covers, the cheapest test in Clew's Python simulation, and its main risk.
- Read status sits next to each source: **read in full**, **read in part** (I read the sections named), or **abstract only**. Sources I found but did not open are listed as **not opened**, and I took no numbers from them.
- "My arithmetic" marks a number I computed from a source's formula. It is not a measurement.
- No simulation was run for this file.

Two lines of Clew code come up many times below:
- `sim/e6_path.py` line 87: `free = dist > r_inflate`. Every cell more than the inflation radius from a wall counts as free, so unknown space counts as free.
- `sim/e6_path.py` lines 122 to 127: if every path on the rebuilt map crosses a true wall, the planner switches to the true map.

---

## 1. Occupancy mapping with occupied, free and unknown states

### 1a. OctoMap: log-odds voxel map with explicit free and unknown

Source: Hornung, Wurm, Bennewitz, Stachniss, Burgard, "OctoMap: an efficient probabilistic 3D mapping framework based on octrees", Autonomous Robots 34, 2013. **Read in part** (sensor model, node encoding, Table 1).

What it does: Each voxel holds a log-odds occupancy value that starts at probability 0.5, and every sensor ray adds a "hit" value at its endpoint and a "miss" value along the cells it passed through. A voxel that no ray has reached stays unknown, and the stored node labels are unknown, occupied, free, or inner node.

Strongest number: hit probability 0.7 (log-odds 0.85), miss probability 0.4 (log-odds −0.4), clamped between 0.12 and 0.97. The authors chose these by experiment for mostly static scenes and laser scanners. Map accuracy was 97.27 % of cells correct on the FR-079 corridor at 5 cm voxels, and 96.00 % when 20 % of the scans were held out (laser data, scan-matched poses).

Review points: 61, 62, 63, 65, 91.

Cheapest Clew test: Add a third state to the 20 cm map. Start every cube at 0.5, write radar wall evidence as hits, and write free evidence only where a radar-specific rule says the space was observed (see 1b). Then change line 87 of `e6_path.py` so that only cubes with p < 0.12 to 0.2 count as free, and rerun E6 on the rebuilt map without the true-map fallback.

Main risk: OctoMap's sensor model assumes the ray stops at the first surface and that the line of sight before it is empty. Through-wall radar breaks both assumptions, because its signal passes through walls. The 0.7 and 0.4 values are laser values and cannot be copied.

### 1b. Learned radar inverse sensor model with an explicit "occluded" class

Source: Weston, Cen, Newman, Posner, "Probably Unknown: Deep Inverse Sensor Modelling in Radar", ICRA 2019, arXiv 1810.08151. **Read in full**.

What it does: A network maps a raw radar scan to a per-cell occupancy probability and a per-cell uncertainty. Training labels come from lidar: space before the first lidar return is free, space between first and last return is partly observed, space behind the last return is unobserved, and in unobserved space the loss pulls the network back to "50/50, uncertain".

Strongest number: on 8000 urban test scans (Navtech 4 Hz radar, 0.3 m cells, 180 m by 180 m grid), intersection-over-union for occupied cells was 0.35 against 0.24 for the best CFAR filter; free-space IoU was 0.91 against 0.92. The authors say IoU cannot tell observed free space from occluded space. When they weighted the labelled data too heavily, the model "predict[ed] all low power returns as free with a high probability". That is the same error as line 87 of `e6_path.py`.

Review points: 61, 62, 63, 64, 65, 91.

Cheapest Clew test: Clew's simulator already has the true building. Write ray-traced labels from each radar position: free up to the first true wall, unknown behind it. Then fit a simple per-cube model (logistic regression on echo strength, shadow value, number of looks) instead of a network. Score how often "predicted free" cubes are free against "predicted unknown" cubes.

Main risk: the network needs many labelled scans from the real sensor in real buildings. A model trained only on Clew's simulated scenes would learn the simulator. The paper assumes a static world.

### 1c. Calibration of occupancy probabilities

I did not open a source that measures calibration of radar occupancy maps. Neither paper above reports a reliability curve. Weston et al. score with IoU only.

Method I suggest (standard practice, no source opened for it): bin cubes by predicted probability (0 to 0.1, 0.1 to 0.2, and so on) and plot the share of cubes in each bin that are occupied in the true building. A calibrated map lies on the diagonal. This is a 20-line script against the true building.

Review points: 64, 65, 66 (dependence between evidence from the same radio measurements shows up as over-confident bins).

Main risk: OctoMap treats every voxel and every ray as independent. Clew's evidence for many cubes comes from the same few transmitter and receiver pairs, so the same error counts several times and the map grows over-confident. The calibration plot will show this, but it will not fix it.

---

## 2. Planning when the map and the goal are uncertain

### 2a. FASTER: plan through unknown space, but always keep a stop inside known-free space

Source: Tordesillas, Lopez, How, "FASTER: Fast and Safe Trajectory Planner for Flights in Unknown Environments", IROS 2019, arXiv 1903.03558. **Read in full**.

What it does: Each replanning step solves two trajectories. One is fast and may cross unknown space; the other is a braking trajectory that branches off it and stays entirely inside known-free space, ending at rest. The drone only commits to the fast part up to the branch point, so if the next plan fails it can always follow the last committed stop.

Strongest number: in 10 random simulated forests, FASTER succeeded 10 of 10 times. A planner that treats unknown as occupied succeeded 9 of 10 times, and one that treats unknown as free also succeeded 9 of 10 times. FASTER's flights took 52 % less time than the authors' earlier planner. On hardware it flew at up to 3.6 m/s. The 75th percentile of solver time stayed under 32 ms on an onboard Intel NUC. Important condition: the hardware state estimate fused the IMU with a motion-capture system, so these flights did not test onboard localization.

Other useful detail: trajectories are Bézier curves, and every control point must lie inside one convex free polyhedron. Because a Bézier curve stays inside the hull of its control points, the whole curve is collision-free, not just sampled points.

Review points: 61, 62, 98, 99, 103, 105, 107, 108, 143.

Cheapest Clew test: In `drone/d2.py` or `d3.py`, at every replan, check that a full-braking trajectory from the current state stops inside cubes labelled free (needs 1a first). If it does not, cut the speed command until it does. Measure how much the 10 s mission time grows. The stopping distances in `drone/LOG.md` D0 (2.77 to 2.83 m from 10 m/s, modelled) already show the size of the problem: at 10 m/s the drone needs about 2.8 m of confirmed-free space ahead.

Main risk: FASTER's speed comes from a large known-free region. Clew's radar map may confirm little free space indoors, so the safe-stop rule may force very low speeds. That would change the 10 s target, which is the point of running the test.

### 2b. Chance-constrained planning with a collision-probability bound

Source: Liu, Zhang, Gao, Pan, "Tight Collision Probability for UAV Motion Planning in Uncertain Environment", arXiv 2303.02607 (2023). **Read in part** (abstract, benchmark tables).

What it does: The planner propagates the drone's position uncertainty forward as a Gaussian set and computes an upper bound on the chance of hitting each uncertain obstacle. A trajectory is accepted only if that bound stays below a user-set threshold over the horizon.

Strongest number: in two simulated scenarios the planner succeeded in 96 % and 99 % of runs, against 90 % and 92 % for the next method, with 45 to 53 ms computation per plan. The real-world demonstration used motion capture plus an EKF for state.

Review points: 95, 104, 106, 109, 110.

Cheapest Clew test: Turn each cube's occupancy probability into a per-cube collision chance and sum the chance along a candidate path (a union bound, which is conservative). Reject paths above a set total, for example 1 %. In A* this is a cost term plus a hard cap. Compare chosen paths and refusals with the current binary planner.

Main risk: Gaussian position errors and independent cubes are both assumptions. A union bound over 200 cubes is very conservative and may refuse every route.

### 2c. Exploration of unknown space with a stopping rule

Source: Zhou, Zhang, Chen, Shen, "FUEL: Fast UAV Exploration using Incremental Frontier Structure and Hierarchical Planning", RA-L 2021, arXiv 2010.11561. **Read in part** (abstract, method summary, stopping rule).

What it does: It keeps a list of frontiers, the borders between known-free and unknown space, and plans a tour that visits them. The paper states that "exploration is considered finished if no frontier exists".

Strongest number: the authors report finishing exploration 3 to 8 times faster than earlier methods in simulation and real tests.

Review points: 21, 22, 42, 105.

Cheapest Clew test: Clew needs a different stopping rule from FUEL, because Clew wants to reach a target region, not map a whole floor. A rule to test: stop and refuse when no frontier that touches the target region can be reached within the time or battery budget. Add three scenes to `sim/building.py` with no safe route (a sealed room, a 25 cm gap, a blocked stair) and count refusal as the correct answer.

Main risk: a drone exploring inside a damaged building spends time and battery and may meet obstacles the radar did not see. FUEL assumes depth cameras can see free space as it flies; a pod-carrying drone may not carry them.

### 2d. Planning to a region instead of a point

I did not find and open a paper on goal-region planning for rescue drones.

Method I suggest: Run Dijkstra or A* backwards from every cube in the detector's credible region (for example the region holding 90 % of the location probability), and stop the forward search at the first one reached. This costs about the same as one A* run. It replaces the true person location that review point 3 flags.

Review points: 3, 95, 96.

Main risk: Clew's people detector reported `detected: false` in all six cases and 1.35 to 1.45 m errors (review point 92). A 90 % region from that detector may cover most of a room, so "deliver within reach of the person" may not be possible.

### 2e. Refusal and no-go zones from field experience

Source: Tranzatto et al., "Team CERBERUS Wins the DARPA Subterranean Challenge: Technical Overview and Lessons Learned", arXiv 2207.04914 (2022). **Read in part** (scoring, aerial robots, final-run narrative, section 5).

What it says: In the final run the team launched its RMF-Owl drone to explore a cave area. It flew up into the staging area instead, because the software had no way to mark 3D no-go zones, and the safety pilot landed it by hand. In its lessons the team writes that its autonomy did not model navigation risks in full, for example how poor perception should change path planning decisions. It also writes that failures "need to be considered and treated holistically".

Review points: 42, 105, 106, 142, 143.

Cheapest Clew test: Add a no-go mask to the planner input (for example the responders' staging area) and a test that no returned path enters it.

Main risk: this is a team's own report of its own run. It supports the problem, not a solution.

---

## 3. Safe indoor flight with an estimated state

### 3a. Visual-inertial odometry accuracy indoors

Source: Delmerico, Scaramuzza, "A Benchmark Comparison of Monocular Visual-Inertial Odometry Algorithms for Flying Robots", ICRA 2018. **Read in part** (Table I, discussion).

What it does: The paper runs seven open-source VIO methods on the EuRoC drone dataset (indoor machine hall and Vicon room) on four computers, from a laptop to an ODROID board. It reports position error, CPU and memory.

Strongest number: on the laptop, absolute position RMSE after trajectory alignment was 0.04 to 0.10 m for the better methods on the easy Vicon-room sequence V1_01. On the hard, fast sequences V1_03 and V2_03, two of seven methods failed outright, and others ranged from 0.09 to 1.13 m. ROVIO could not run on the Up Board. Condition: the errors are after a best-fit alignment of the whole trajectory, which hides drift at any single moment, such as when passing a door.

Review points: 4, 109, 110, 150.

Cheapest Clew test: In `drone/sixdof.py`, feed the controller `state + error` instead of the true state. Use a random walk with a drift rate chosen so the error after the indoor leg matches 0.05, 0.10 and 0.30 m, plus 0.2 s dropouts. Rerun d3's 300 runs at each level and plot contact rate against error. Example for scale (not a Clew measurement): a 0.30 m drone in a 0.80 m door has 0.25 m on each side.

Main risk: these numbers are for a clean, lit, textured room. Clew's scenes include smoke, dust and darkness, where cameras degrade. I found no number for VIO in smoke that I could open.

### 3b. Radar-inertial odometry for smoke and fog

Sources found but **not opened**: Michalczyk et al., closed-loop radar-inertial odometry on a drone with artificial fog, SSRR 2023 (the PDF at aau.at is behind a bot check); Kramer and Heckman, "Radar-Inertial State Estimation and Obstacle Detection for Micro-Aerial Vehicles in Dense Fog", ISER 2020. I took no numbers from them.

What I can say from the CERBERUS paper (**read in part**): the SubT course included "dust, fog, mist, water, smoke, darkness". The team's lesson is that fusing sensors that fail in different ways (lidar fails in geometric sameness, cameras fail without texture) was "essential" to avoid localization breaking.

Review points: 4, 109, 110, 111.

Cheapest Clew test: none until a real error number is found. Next step is to get the Michalczyk SSRR 2023 paper by another route and read its fog-versus-clear error table.

Main risk: radar point clouds indoors are sparse, which may make radar-only odometry drift in short rooms.

### 3c. Flying through a narrow gap with onboard estimation

Source: Falanga, Mueggler, Faessler, Scaramuzza, "Aggressive Quadrotor Flight through Narrow Gaps with Onboard Sensing and Computing using Active Vision", ICRA 2017, arXiv 1612.00291. **Read in part** (experiments section).

What it does: The drone estimates its pose relative to the gap by detecting the gap with one onboard fisheye camera and fusing that with the IMU. It plans an approach that keeps the gap in view, then flies through.

Strongest number: 80 % success through a gap inclined up to 45°, at up to 3 m/s. The vehicle measured 55 by 12 cm and the gap 80 by 28 cm, leaving 12.5 cm and 8 cm of clearance at the centre. Mean position error at the gap was 0.06 m (standard deviation 0.05 m), counting failed runs. Every failure came from "a persistent absence of a pose estimate from the gap detector during the approach", which led to hitting the frame.

Review points: 4, 19, 20, 103, 109, 110, 125, 127.

Cheapest Clew test: In d3, make the door correction depend on a detection that can drop out, with the offset measured with 0.06 m noise rather than given exactly (review points 126 and 127). Count failures when detection drops for 0.1, 0.3 and 0.5 s near the door.

Main risk: the result is for one gap of known shape in a lab. A damaged doorway with debris is harder to detect. Even so, 1 in 5 failures with good estimation is a warning for a mission that has one pass through one door.

### 3d. Control barrier function safety filter

Source: Ames, Coogan, Egerstedt, Notomista, Sreenath, Tabuada, "Control Barrier Functions: Theory and Applications", ECC 2019, arXiv 1903.11199. **Read in part** (sections I, II, V).

What it does: A safety rule is written as h(x) ≥ 0, for example "distance to the wall minus braking distance is at least zero". A small quadratic program then changes the normal controller's command as little as possible so that h never drops below zero.

Strongest number: on a rebuilt Segway, the safety-filter QP ran in 0.4 ms on average on a BeagleBone Black and kept the robot upright through a kick that made it fall without the filter. The overview cites quadrotor uses (Wu and Sreenath 2016; Wang et al. 2017), which I did not open.

Review points: 103, 104, 118, 143.

Cheapest Clew test: Wrap the d2 controller's acceleration command with one barrier per nearby wall cube: h = distance − v²/(2·a_max) − margin. With one constraint it has a closed-form answer, so no solver is needed. Count contacts and arrival time with and without the filter, using the noisy state from 3a.

Main risk: the theorem assumes the controller knows the state exactly. The paper notes that noise and model error can push the system out of the safe set, and that the filter then pulls it back. It does not bound how far it goes out. With 0.1 to 0.3 m position error, the margin has to absorb the error.

### 3e. Swept volume and continuous collision checks

Source found: "Stochastic Neural Signed Swept Volume for Real-time Chance-Constrained Trajectory Optimization", arXiv 2609.21211 (2026). **Abstract only** (search listing). No numbers taken.

Usable now: FASTER's Bézier convex-hull rule (2a) gives a continuous check for free. For Clew's straight shortcuts (review point 98), a cheaper check is to grow walls by the drone's half-width plus the 2σ position error and test every segment against the grown map with a supercover line walk, which visits every cube the segment touches.

Review points: 97, 98, 99, 100, 102.

Main risk: a 30 cm drone with a pod hanging under it is not a sphere. If the pod or arms stick out, the grown-wall radius must use the largest extent, which narrows doors further.

---

## 4. Drone realism

### 4a. Battery voltage sag

Source: Wu et al., "L1Quad: L1 Adaptive Augmentation of Geometric Control for Agile Quadrotors with Performance Guarantees", arXiv 2302.07208 (2023). **Read in part** (voltage drop experiment).

What it says: A LiPo cell drops from 4.2 V full to 3.2 V at the healthy minimum, and at a fixed motor command the thrust "reduces quadratically" with voltage. In their hover test with an extra 0.5 kg load, the drone without adaptive control sank as the battery drained.

Strongest number: the source gives the relation, not a thrust table. My arithmetic: (3.2 / 4.2)² = 0.58, so at the end of discharge the same command gives about 42 % less thrust.

Review points: 115, 122.

Cheapest Clew test: In `sixdof.py`, scale maximum motor thrust by (V/4.2)², with V falling under load through a series resistance. Run the d1 dash and the full mission at start-of-flight and end-of-flight voltage.

Main risk: a 10 s mission barely drains the pack. The effect that matters for Clew is the voltage drop under full-throttle current, which needs the pack's internal resistance. This source does not give it. Measure it on the real pack.

### 4b. Ground and ceiling effect

Source: Sanchez-Cuevas, Martín, Heredia, Ollero, "Aerodynamic Effects in Multirotors Flying Close to Obstacles: Modelling and Mapping", ROBOT 2019 (preprint on Zenodo). **Read in full**.

What it says: Ground effect follows the Cheeseman and Bennett model, T_IGE / T_OGE = 1 / (1 − (R / 4z)²), with R the rotor radius and z the height above the ground. The ceiling effect is "very abrupt" and pulls the drone toward the ceiling, while ground effect pushes it away. Wall effect "can be considered negligible". At the distances they tested, ground effect was stronger than ceiling effect. Their fitted ceiling constants are a₁ = 6.924 m⁻¹ and a₂ = 0.03782 m; the units in my text copy of the formula were unclear, so check the original before using them.

Strongest number (my arithmetic from the ground-effect formula): +6.7 % thrust at z = R and +1.6 % at z = 2R. For a 30 cm drone, R is a few centimetres, so ground effect only matters within about 10 cm of the floor.

Review points: 38, 117.

Cheapest Clew test: Add the ground-effect factor per rotor in `sixdof.py` when a rotor is within 4R of a floor or pod-drop surface. Most of the effect will show up during the low hover for the pod drop, not during the dash.

Main risk: tests were on a single rotor on a test bench. Partial ground effect, where only some rotors are over a surface, produces a tilting moment. The authors' 2017 paper covers it, but I did not open that paper.

### 4c. Thrust loss and drag in fast forward flight

Source: Bauersfeld, Kaufmann, Foehn, Sun, Scaramuzza, "NeuroBEM: Hybrid Aerodynamic Quadrotor Model", RSS 2021, arXiv 2106.08015. **Read in full**.

What it does: It replaces the usual "thrust = k·ω²" rotor model with blade-element-momentum theory, which accounts for air flowing through the rotor in forward flight. A small network then learns the remaining error from 1 h 15 min of motion-capture flight data.

Strongest number: the test drone was 752 g with about 33 N of static thrust (thrust-to-weight 4.5), close to Clew's vehicle B (0.75 kg, thrust-to-weight 4.8 loaded, per `drone/LOG.md`). In closed-loop simulation compared with real flights, the plain quadratic model's position error grew from 0.061 m at 1.67 m/s average speed to 0.855 m at 15.0 m/s average. BEM alone gave 0.369 m and BEM plus the network 0.285 m on that fastest trajectory. The authors write that the quadratic model's error already exceeds their model's worst case "at average speeds below 7 m s⁻¹".

Review points: 116, 112, 150.

Cheapest Clew test: The paper's code and dataset are public (rpg.ifi.uzh.ch/NeuroBEM.html). Fit a BEM thrust curve, or at least a linear thrust loss with airspeed, to their data. Put it in `sixdof.py` and rerun the d1 dash. `drone/LOG.md` already notes that the paper model reaches 100 km/h in 0.65 to 0.70 s against Agilicious's measured 1.01 s.

Main risk: the data come from one 6-inch racing frame with 5-inch props. Clew's 30 cm vehicle with a pod has different props and drag.

### 4d. Collision physics

No source opened gives a collision model for small drones. CERBERUS (**read in part**) used collision-tolerant aerial designs (Gagarin, and the 1.46 kg RMF-Owl), which shows that a field team planned for contact rather than assuming none.

Cheapest Clew test: treat any contact as mission failure (review point 119) before adding physics. A spring-damper wall contact with a restitution coefficient is the next step, but its parameters would need a drop or bump test on the real frame.

### 4e. Payload release

Source: "AeroThrow: An Autonomous Aerial Throwing System for Precise Payload Delivery", arXiv 2507.13903 (2025). **Read in part** (introduction). Search also found a simulation-only feed-forward PID release study (Emerald, 2024), **not opened**.

What it says: Releasing a payload changes the vehicle's mass and inertia suddenly. The authors write that aerial throwing systems "should incorporate adaptive controllers or disturbance observers" to handle model changes from release, and that landing error is sensitive to the release timing.

Strongest number: none extracted.

Review points: 120, 121, 137, 140.

Cheapest Clew test: In `sixdof.py`, drop the pod mass (100 g in plan 8.6) as a step change at the release time and record the attitude and height upset. Then add a simple pod fall and bounce model to check where it lands relative to the person.

Main risk: the pod may roll or snag after landing (review point 140). No simulation answers that; a drop test onto debris does.

---

## 5. Search-and-rescue operations

### 5a. INSARAG: what decides where rescue teams go

Source: INSARAG Guidelines 2020, Volume II, Manual B: Operations (copy hosted by learnkenya.pcpm.org.pl; I did not confirm it matches the insarag.org file byte for byte). **Read in part** (sections 5.7 to 5.8, 6.3).

What it says:
- Worksites are ranked first by victim information: "All worksites with confirmed live victims are complete before the structures with possible live victims."
- Triage categories: A = confirmed live victims, operation under 12 hours; B = confirmed live victims, over 12 hours; C = possible live victims; D = deceased only (Table 6).
- "The duration can only be estimated if the assessors have an idea of where the victim is located."
- ASR Level 3 (rapid search and rescue): searches and rescues "normally possible to complete within one operational period, e.g. a few hours", with "limited penetration into the structure".
- Teams should depart "within ten hours after the request for assistance".
- Victim marking uses "L" for a confirmed live victim.

Strongest number: the 12-hour line between triage categories A and B, and the 10-hour departure target.

Review points: 22, 23, 24, 26, 27, 28.

What it means for Clew: the INSARAG process rewards turning "possible live victims" into "confirmed live victims at this location". A located-and-confirmed report moves a site up the priority list and lets the team estimate duration. Nothing in the parts I read depends on delivering supplies in the first 10 s. This favours a location report as the first output, with the pod second.

Cheapest Clew test: not a simulation. Write a one-page mock Clew output (a floor plan with a victim region, a confidence, a time stamp) and ask two or three USAR responders whether it would count as "confirmed" and which category it would put the site in.

Main risk: whether a radar breathing detection counts as "confirmed live victim" is a judgement for the team leader, not a rule in the manual. If responders treat it as "possible", the report's value falls.

### 5b. Survival time after entrapment

Search found time-to-rescue studies (Macintyre et al., "Surviving collapsed structure entrapment after earthquakes: a time-to-rescue analysis", Prehospital and Disaster Medicine; a 2023 Turkey cohort on PMC). **Not opened**. I took no numbers from them. They should be read before Clew sets any time requirement, because review point 24 asks for evidence that seconds matter, and these studies report survival in hours and days.

### 5c. Surfside: what drones were used for

Source: Murphy, Merrick, Adams, Broder, Bush, Hart, Hawkins, "How Robots Helped Out After the Surfside Condo Collapse", IEEE Spectrum, 2 August 2021. **Read in full**.

What it says: Drones flew 304 strategic missions from 24 June to 7 July 2021, at least 9 drone models, mostly mapping. Maps were made every 2 to 4 hours in daylight. Bomb squad ground robots were used on at least two occasions but were too large for anywhere except the standing part. Indoor and night flight needed wider lighting and 360° obstacle avoidance. Thermal cameras lacked resolution and materials at similar temperatures hid heat signatures. Responders may prefer general apps such as WhatsApp over new software.

Strongest number: 304 strategic missions in 14 days; maps every 2 to 4 hours.

Review points: 23, 25, 27, 28, 138, 141.

What it means for Clew: the drone work responders used most was repeated mapping and situation awareness, refreshed every few hours. That matches a "partial map early, updated" output (review point 27) more than a single fast pod flight.

Main risk: a magazine article by the team that flew. It is a field account, not a controlled study.

### 5d. DARPA SubT: what the single human supervisor did

Source: CERBERUS paper (2e). **Read in part**.

What it says: an artifact report scored only if its position was within 5 m of the true location. During the final run the human supervisor spent "most of the time" processing incoming artifact reports. The supervisor could not tell that one robot was still working but stuck, because it had no link to the base station.

Strongest number: 5 m report tolerance, set by DARPA as the scoring rule.

Review points: 141, 142, 144, 23.

Cheapest Clew test: make the operator view show for each region one of four states, with the time it was last observed: known occupied or free (from 1a), inferred (only by a model, not observed), stale (observed more than N minutes ago), unknown. Then check that a person reading it can say which regions were never observed.

Main risk: I found no source that I opened which tests a known / inferred / stale / unknown display with responders. Yanco and Drury's "Where am I?" (2004) is the likely starting point; I found it in search but **did not open** it.

### 5e. Fukushima

Nagatani et al., "Emergency response to the nuclear accident at the Fukushima Daiichi Nuclear Power Plants using mobile rescue robots", Journal of Field Robotics 30(1), 2013. **Not opened** (search records only). Search summaries say wireless links were unreliable inside the reactor buildings and a wired link was added. I did not verify this in the paper. If true, it bears on review point 144 (one link-loss policy).

---

## 6. Evidence and reproducibility

### 6a. NASA-STD-7009B: records and results reporting for models and simulations

Source: NASA-STD-7009B, Standard for Models and Simulations, approved 5 March 2024. **Read in part** (sections 4.3.1, 4.3.6, 4.3.8).

What it says:
- Keep a record of each intended use of a simulation, of whether the simulation suits that use, of every input with its pedigree, and of the setup process and rationale ([M&S 22] to [M&S 25]).
- Either keep uses inside the domain where the simulation was verified and validated, or say that you did not ([M&S 26]).
- Assess each result on six factors: use assessment, input pedigree, uncertainty characterization, results robustness, technical review, and process management ([M&S 31]).
- When results go to decision makers, include a quantitative uncertainty estimate, a qualitative one, or "a clear statement that no quantitative estimate or qualitative description of uncertainty is available" ([M&S 33]).

Strongest number: none; it is a process standard. NASA lists it as active but not mandatory.

Review points: 6, 7, 10, 136, 153, 157, 160.

Cheapest Clew test: add three fields to every result JSON: `inputs_from_truth` (a list such as `["person_location", "true_map_fallback", "true_state"]`), `domain` (which building, which scenario), and `uncertainty_statement`. Make `tools/verify.py` print them. This takes an hour and answers review points 6 and 7 directly.

Main risk: a standard written for NASA programmes can turn into paperwork. Use the three fields, not the whole standard.

### 6b. Separating "experiment ran", "result scored" and "requirement passed"

No robotics source that I opened sets out this split. NASA-STD-7009B's split between the M&S capability assessment and the results assessment is the closest. The review already names the defect: the E4 gate does not require `meets_5_1` to be true, the drone gate checks that four files exist, and the people gate passes with no detection (review points 154 to 156).

Method I suggest: each gate returns one of `NOT_RUN`, `RAN`, `SCORED`, `PASSED`, `FAILED`, and the status page counts only `PASSED` against requirements.

### 6c. Simulation-to-reality gap register

Source: Höfer et al., "Perspectives on Sim2Real Transfer for Robotics: A Summary of the R:SS 2020 Workshop", arXiv 2012.03806. **Read in part** (debate summary, key directions).

What it says: the workshop's practitioner advice is to use simulation for bootstrapping and early hypothesis tests, and that "real data should be preferred if available in sufficient quantities". Both debate sides agreed that a reality gap exists at any level of simulator detail.

Strongest number: none.

Review points: 6, 136, 149, 150, 152.

Cheapest Clew test: one table, one row per simulator shortcut (true map fallback, true person location, true state, collision as flag, isotropic antennas, no prop loss, and so on). Columns: what the real system must supply instead, which result depends on it, and the experiment that would remove it. The review's points 1 to 7 are the first rows.

### 6d. Run identifiers and provenance

I did not open MLflow, DVC or W3C PROV documentation in this session, so I cite none of them.

Method I suggest (no source): a run identifier made of the source code hash, a hash of the settings file, and hashes of the input files, written into every result JSON and every figure's metadata. A figure whose stored input hash no longer matches its inputs is marked stale. This covers review points 157, 158 and 159.

---

## Sources not found or not opened

- A calibration study of radar occupancy maps: not found.
- A paper on goal-region planning for rescue drones: not found.
- Radar-inertial odometry error numbers in smoke on a drone: I found Michalczyk SSRR 2023 and Kramer and Heckman ISER 2020 in search but did not open them.
- A collision model for small drones hitting walls: not found.
- A test of a known / inferred / stale / unknown display with responders: not found. Yanco and Drury 2004 is the likely starting point; I did not open it.
- FEMA US&R documents: not opened in this session.
- Survival-time-versus-rescue-time studies: I found them in search but did not open them.
- OctoMap's independence assumption: inferred from its per-voxel update, not quoted.

---

## Ranked: five methods most likely to change a Clew design decision this week

1. **Three-state map with radar free-space evidence (1a, 1b).**
   Decision: whether the rebuilt map can carry a flight at all without the true-map fallback.
   Experiment: change `e6_path.py` line 87 so unknown cubes are blocked, remove the fallback in lines 122 to 127, and rerun E6 on the rebuilt map. Report three numbers: paths found, paths crossing a true wall, and refusals. If every run refuses, flight results so far rest on the fallback (review point 2), and mapping is the next engineering task, not flight.

2. **Location report first, pod second (5a, 5c).**
   Decision: whether the drone and the 10 s flight stay in the first deployment.
   Experiment: show a mock Clew report (floor plan, victim region, confidence, time stamp) to two or three USAR responders. Ask two questions: does this move the site from triage category C to A or B, and what would they want delivered, if anything. If the report alone moves the category, the first product is the trucks and the report, and the drone becomes a later add-on.

3. **Estimated state in the flight loop, at errors from real VIO and gap-flight results (3a, 3c).**
   Decision: which localization sensor the drone must carry, and how slow the door pass must be.
   Experiment: in d3, replace true state with true state plus a drifting error of 0.05, 0.10 and 0.30 m, with 0.2 s dropouts, and give the door correction a measured offset with 0.06 m noise. Run 300 runs per level. The error level where the contact rate passes 5 % sets the localization requirement.

4. **Committed trajectory with a safe stop inside known-free space (2a).**
   Decision: whether 10 s from launch to delivery survives a safety rule.
   Experiment: at each replan in d2, cap speed so a full-braking stop ends inside confirmed-free cubes (needs ranked item 1). Report mission time and top speed. D0 already shows about 2.8 m of stopping distance from 10 m/s (modelled), so short rooms will force low speeds.

5. **Goal region from the detector, with refusal counted as correct (2c, 2d).**
   Decision: whether delivering "next to the person" is a valid requirement with the current detector.
   Experiment: feed the people detector's actual output, including its six `detected: false` cases and empty-building cases, into a multi-goal planner. Add three no-route scenes. Score correct deliveries, correct refusals and wrong deliveries. With 1.35 to 1.45 m location errors, "within about 30 cm of the person" may not be reachable, and the requirement would need to become "within the room" or "report only".

Next after these: battery sag under full-throttle current (4a) and forward-flight thrust loss from the public NeuroBEM data (4c), because both change the dash time that D0 and D1 report.
