# Clew: project realism review

Review date: 10 December 2026.

This review covers the local project plan, source, experiment logs, verification code, figure scripts, stored numerical results, and selected figures. All 12 local gate checks were run. Remote simulations were not rerun, and cited literature was not independently verified. Files were being updated during the review.

The observations below include demonstrated defects, assumptions, missing experiments, and unresolved decisions; they are not all established physical facts. AI cannot be established as the cause of each issue. The recurring patterns are plausible storytelling, disconnected expertise, convenient assumptions, premature certainty, and excessive restrictions.

The user's own building is the intended test site. Testing on a blinded or unfamiliar building is not a requirement of this review.

## Main finding

Clew needs a disciplined connection between its claims and what its experiments actually establish. The project has extensive research and useful failure logs, but its simulated world supplies knowledge and capabilities that the real system would have to earn.

## Central reasoning problems

1. The project needs one successful experiment connecting measured signals, reconstructed geometry, detected people, planning, flight, and delivery without substituting ground truth.
2. Present flight results depend on a true building map after the reconstructed map fails, so they establish conditional flight performance rather than the complete mission.
3. The planner receives the person's true location, bypassing the people detector that should supply its destination.
4. The controller receives exact simulated position and velocity, bypassing the localization problem that dominates doorway safety.
5. Individually reasonable shortcuts compound into a much easier mission than the one described.
6. The project needs an explicit register of every capability supplied by the simulator rather than produced by the system.
7. Each reported result needs to state which upstream failures it bypasses.
8. The strongest evidence concerns idealized component behavior, while the strongest claims concern an integrated rescue system.
9. The research reports need reconciliation into one consistent design rather than a summary leaving conflicting prescriptions active.
10. A concern mentioned in prose should remain an open requirement until code or a physical test addresses it.
11. The number of papers, methods, figures, and experiments does not measure how much uncertainty has been removed.
12. The next experiment should be selected by the decision it could change rather than by which numbered experiment remains unfinished.

Evidence: `sim/e6_path.py`, `drone/LOG.md`, `drone/sixdof.py`.

## Rescue mission assumptions

13. The project needs a narrower first deployment scenario than earthquakes, explosions, and fires together.
14. Standing buildings, partly collapsed buildings, and rubble piles require different access and sensing assumptions.
15. The first supported building class needs explicit limits on size, materials, damage, occupancy, and accessible sides.
16. Four-side vehicle access needs checking against the actual site's roads, adjacent buildings, fences, courtyards, and exclusion zones.
17. The mission needs a useful operating mode when only one or two sides are accessible.
18. The assumed three-metre scanning clearance needs checking against the actual response-site conditions.
19. The drone needs an entry-opening discovery or confirmation step rather than relying solely on a predefined front door.
20. An opening must be checked for closed glass, hanging debris, and a usable approach.
21. A located person may occupy a void with no flyable route from outside.
22. The system needs a useful answer when it can locate someone but cannot reach them.
23. The project needs a comparison between delivering a pod and reporting a location that helps responders reach the person.
24. The ten-second flight target needs evidence that the saved seconds change an operational outcome.
25. The mission timeline needs to explain how a map acquired over minutes remains useful for a building considered capable of changing within seconds.
26. The total response metric should include setup, calibration, scanning, interpretation, authorization, launch, delivery, and confirmation.
27. The first useful output may be a partial map or victim region delivered early rather than a completed building model.
28. The system needs responder feedback before payload and timing priorities become fixed requirements.

## Simulated building limitations

29. Results from the current modeled building establish performance for that scene; claims about other buildings require separate evidence.
30. For the user's building, test settings and evaluation conditions should be recorded so tuning changes remain distinguishable from measured improvements.
31. Clean axis-aligned geometry needs comparison with the actual building's irregular, slanted, damaged, or incomplete structures where applicable.
32. Interior furniture needs inclusion because it competes with walls in sensing and navigation.
33. Rebar needs explicit representation or a validated approximation.
34. Metal doors, ducts, elevator cores, and foil-backed materials need dedicated cases where present.
35. Wet walls and firefighting water need coupled material and sensing tests for scenarios involving them.
36. Closed doors need representation as objects with uncertain state.
37. Hanging cables and thin rods need tests because a wall-only world omits obstacles relevant to flight.
38. Ceiling fixtures and obstacles above the flight slice need representation.
39. Rubble needs more than a shifted wall because it changes topology, surface orientation, and accessibility.
40. Moving responders and moving debris need inclusion in relevant sensing scenarios.
41. The stair hole is not a demonstrated three-dimensional stairwell traversal.
42. The project needs scenarios with no safe route, with refusal counted as correct behavior.

Evidence: `sim/building.py`.

## Radar assumptions needing physical accountability

43. The system needs an acquisition schedule explaining how moving vehicles collect the simulated transmitter–receiver combinations.
44. Receiver locations distributed along an entire side are not automatically equivalent to receivers carried together on one moving truck.
45. Measurements taken at different times need explicit treatment when people or the building move.
46. The scan budget needs frequency settling, dwell time, switching, transfer overhead, and calibration.
47. The link budget needs consistent accounting of transmitted energy, observation time, bandwidth, and processing gain.
48. Quoted processing gains need checking under a fixed total acquisition-time budget.
49. Receiver saturation needs modeling separately from thermal noise.
50. Direct transmitter leakage needs a hardware cancellation or isolation budget.
51. ADC resolution and usable dynamic range need inclusion before weak interior echoes are treated as recoverable.
52. Phase noise and oscillator drift need simulation beyond a fixed clock offset.
53. Antenna position error needs propagation into reconstruction rather than remaining a survey requirement.
54. Real antenna patterns and orientation need replacement of the isotropic-antenna assumption.
55. Vehicle body scattering and mast movement need inclusion or measured bounds.
56. Calibration recorded on open ground needs testing for transfer to a different ground surface beside the building.
57. Subtracting large responses needs sensitivity tests for small gain, phase, position, and environmental mismatches.
58. The patched wall-delay model needs validation beyond agreement with the formula used to construct the patch.
59. The broad frequency band needs testing against frequency-dependent material and antenna behavior.
60. Diffraction and diffuse scattering are disabled in the main generator, so their omission needs a quantified effect on conclusions.

Evidence: `sim/e3_scene.py`, `sim/e1_wall.py`.

## Mapping and inference gaps

61. The implemented map needs separate occupied, confirmed-free, and unknown states.
62. A voxel with no strong echo must not automatically become navigable space.
63. The system needs evidence for free space rather than only evidence for walls.
64. Occupancy confidence needs calibration against actual error frequencies.
65. The hand-scaled echo and shadow values are not yet demonstrated probability estimates.
66. Fusion needs to account for dependence between evidence derived from the same radio measurements.
67. The wall-error metric excludes predicted cells more than one metre from truth, so its meaning needs clearer reporting.
68. Average wall error needs a companion measure exposing severe local errors near the route.
69. Doorway detection and doorway-width error need their own scores.
70. Room connectivity needs scoring because a small geometric error can create a nonexistent passage.
71. Global wall recall should be supplemented by missed obstacles along candidate routes.
72. The 30-centimetre matching tolerance needs comparison with the drone's required clearances.
73. The E5 initializer searches near true wall positions, so it does not establish wall discovery.
74. E5 receives the wall layout and door structure, leaving major parts of reconstruction unsolved.
75. Lower simulated signal mismatch needs checking against geometric accuracy because the stored long fit improves one while worsening the other.
76. Material, thickness, wall position, and calibration errors need joint identifiability tests.
77. Two floor slices do not demonstrate a full three-dimensional reconstruction.
78. More sensing sides need comparison at matched acquisition effort and a controlled detection threshold.

Evidence: `sim/e4_image.py`, `sim/e5_fit.py`.

## People detection gaps

79. The breathing demonstration injects clean periodic motion, so recovering its frequency is a limited signal-processing check.
80. The detector needs empty-building cases in which it must report no person.
81. Selecting the brightest point always produces a location even when no credible human signal exists.
82. False alarms need reporting per building or observation period.
83. Detection confidence needs separation from position accuracy.
84. Multiple people need testing within the same floor and overlapping sensing regions.
85. Different breathing rates and phases need inclusion rather than moving both people together.
86. Shallow, irregular, interrupted, and absent detectable motion need explicit test cases.
87. Body orientation needs variation because translating a whole box differs from localized chest motion.
88. Prone and partly obscured people need representation.
89. Fans, curtains, vibrating panels, and responders need tests as competing motion sources.
90. Multipath copies need an association method so one person does not become several reported victims.
91. The system needs a distinction between no person detected and an area that could not be assessed.
92. At review time, the local people results failed the stated localization criterion despite the people gate passing.

Evidence: all six cases in `results/people/people.json` reported `detected: false`; noise-free errors were 1.45 m and 1.35 m.

## Planning assumptions

93. A* runtime alone does not establish a sub-second replanning system.
94. Replanning time must include sensing, map updates, trajectory generation, feasibility checks, and command transfer.
95. The planner needs uncertainty about the target location rather than a single exact goal.
96. Start and goal positions must be validated instead of forcing their grid cells free.
97. Diagonal grid moves need checks against cutting through blocked corners.
98. Straight-line shortcuts need conservative collision checks over the entire segment.
99. Rounded corners need collision validation after smoothing.
100. Grid-distance inflation needs accounting for cell geometry rather than treating centre-to-centre distance as exact surface clearance.
101. Upsampling a 20-centimetre map to five centimetres does not create five-centimetre knowledge.
102. The vehicle needs a swept-volume model reflecting orientation and protruding equipment.
103. The planner needs a verified stopping trajectory at each committed state.
104. Slowing down needs to follow observed clearance and uncertainty rather than only predefined door zones.
105. Unknown-space traversal needs an explicit exploration policy and stopping condition.
106. Route selection needs to consider communication coverage and localization quality.
107. The mission needs recovery behavior when an opening closes after commitment.
108. A safe retreat or landing location needs discovery or verification rather than assumption.

Evidence: `sim/e6_path.py`, `drone/common.py`.

## Flight and vehicle realism

109. The flight controller needs an estimated-state interface that can replace perfect simulator state.
110. Sensor noise, bias, dropout, and delayed measurements need to enter the control loop.
111. Yaw-rate damping alone needs checking against directional sensor coverage and payload orientation.
112. Reported 90–92° tilt excursions need explicit consequences for sensing and available lift.
113. The airframe comparison needs measured or justified inertia for each complete configuration.
114. Additional hardware mass needs its actual location represented because inertia does not scale only with total mass.
115. Battery sag needs to reduce available thrust during the simulated mission.
116. Propeller thrust loss with forward airflow needs inclusion before trusting sprint performance.
117. Ground, wall, and ceiling effects need testing at the clearances used by the planned route.
118. Collision flags need separation from a physical impact model because the present vehicle can continue through geometry.
119. Success must require both arrival and freedom from disqualifying contact.
120. Arrival within 30 cm while moving below 2 m/s does not yet demonstrate a controlled payload handover.
121. The mission needs payload release dynamics and confirmation that the payload actually leaves the vehicle.
122. Return, safe landing, or intentional abandonment needs inclusion in the mass, power, and mission definition.

Evidence: `drone/sixdof.py`, `drone/d1.py`, `drone/d2.py`.

## Limits of the Monte Carlo conclusions

123. Three hundred runs on one course measure repeated scenarios on that course, not reliability across different buildings.
124. D3 samples detection range and delay from chosen distributions needing empirical support.
125. Its door detection trigger uses distance without a sensor visibility or occlusion model.
126. The trigger calculation uses the nominal door location despite the comment describing detection of the true door.
127. The corrective action receives the exact door offset, bypassing measurement uncertainty.
128. Moving one wall along its length samples a narrow kind of map error.
129. The experiment needs missing walls, blocked doors, changed widths, and incorrect connectivity.
130. The canted vehicle is modeled as a quad plus an extra lateral force channel rather than a physical six-rotor allocation.
131. Lateral force needs coupling to rotor thrust, torque, and saturation before supporting an airframe choice.
132. The gas model needs pressure-dependent force, realistic nozzle allocation, and changing mass if those effects matter to the decision.
133. Each vehicle needs a credible controller before the comparison is interpreted as a hardware ranking.
134. Runs that fail to progress or finish need counting alongside contacts.
135. Reported contact rate needs a separate measure for successful completion of the intended task.
136. Confidence intervals describe variation within the chosen model and scenario distribution, not uncertainty about whether the model represents reality.

Evidence: `drone/d3.py`.

## Practical human system

137. A delivered pod needs a tested way to remain reachable by a person who cannot move.
138. The voice link needs testing while the drone's motors run nearby.
139. The payload needs confirmation that a responder can hear and understand the person.
140. Handover needs testing for rolling, snagging, damage, and loss behind debris.
141. The operator needs a clear display of what is known, inferred, stale, and unobserved.
142. The system needs a defined response when its map and onboard sensors disagree.
143. An abort command needs a physically feasible action rather than a generic instruction to hover or land.
144. The project needs one consistent link-loss policy because different sections prescribe different behavior.

## Restrictive or falsely certain reasoning

145. The statement that nothing found rules the idea out needs a paired statement of what evidence would rule out each version.
146. Four-side access should be checked against mission needs rather than treated as a permanent condition excluding inconvenient sites.
147. Comparing unconventional propulsion concepts should not force repeated work after evidence makes them irrelevant.
148. A rescue purpose does not remove accidental or deliberate interference from the operating environment, so resilience should be scoped by mission need.
149. Hardware and simulator options should be rejected using reproducible capability checks rather than categorical statements in research prose.
150. A paper's component capability should not transfer to Clew without its supporting hardware, calibration, compute, and environmental conditions.
151. Sensor-chip mass and power should not be used as complete installed-system budgets.
152. Cross-field analogies should generate experiments rather than serve as evidence that a mechanism will work here.

## Evidence, reproducibility, and project control

153. The gate system needs distinct outcomes for experiment completed, result scored, and requirement passed.
154. The E4 gate checks score fields without requiring `meets_5_1` to be true.
155. The drone gate checks that four JSON files exist without evaluating flight success.
156. The people gate checks that both floor keys exist without requiring any detection.
157. Results need immutable run identifiers linking source, settings, dependencies, raw inputs, and derived figures.
158. Cached images need invalidation when reconstruction settings or input data change.
159. Figure captions need automatic consistency checks because the E4 figure says 1–5 GHz while its generator uses 1–3 GHz, and the drone figure script says 21 cm while the collision model uses a 30 cm diameter.
160. The project needs one authoritative current-status page so completed runs, failed requirements, stale plans, and proposed work cannot be mistaken for one another.

Evidence: `tools/verify.py`, `sim/figs/fig_e4.py`, `sim/figs/fig_drone.py`. At review time, 11 gate checks returned success, including people detection; E8 failed because its result file was absent.

## Immediate priority for the user's building

Connect the actual outputs of mapping, people detection, planning, localization, and flight on the user's building. Keep surveyed ground truth available for evaluation and clearly label experiments that intentionally use it as an input. Measure where the chain succeeds, fails, or cannot safely complete, then use those results to choose the next engineering task.
