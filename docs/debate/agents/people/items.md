# Items for P6 and P9 (Owl). status | fact | where

P6.1.1 | solved | Main sign. Chest 3.1 mm standing, belly 9.0 mm lying, end to end (measured, Kaneko 2013); lying belly 5.5 mm in quiet breathing (measured, Takashima 2017) | part 3.14; J Phys Ther Sci 29 (2017)
P6.1.2 | open | Heart moves the chest far less than breathing; not looked at for amplitude | -
P6.1.3 | solved | Standing trunk sways 2.5 to 8 mm rms front to back, 2.3 mm above 0.05 Hz (measured, 48 people) | part 3.14 (Santos and Duarte 2016)
P6.1.4 | open | Shifts 9.6 to 62 an hour (measured on office work), size in cm not found | part 3.18
P6.1.5 | open | Turns 1.6 an hour, small shifts 6.8 to 11 an hour asleep (measured); too rare for a 2 minute look | part 3.18
P6.1.6 | open | not looked at | -
P6.1.7 | open | Walking is not modelled in the v4 detector | code people_v4_run.py
P6.1.8 | open | not looked at | -
P6.1.9 | open | not looked at | -
P6.1.10 | open | A still body cannot be told from furniture without a before picture (reasoned, not tested) | -
P6.1.11 | open | Sender on one side, receiver on the other (Gemini idea), not tested | blueprint round
P6.1.12 | ruled out | A thermal camera reads surface heat only; a person behind 20 cm block is not seen | physics
P6.1.13 | open | not looked at | -
P6.1.14 | open | not looked at | -
P6.1.15 | open | not looked at | -
P6.1.16 | open | not looked at | -
P6.1.17 | hex | Listening to phones needs a legal answer we do not have | -
P6.1.18 | open | not looked at | -
P6.1.19 | open | Our picture is too coarse to show a weapon (guess) | -
P6.1.20 | open | Needs the same antenna places to a few mm on the second visit; not tested | -
P6.2.1 | test | Found 73 of 109 today (simulated). At 1 m, 32 spots of 8 minutes: 0.90, or 1.00 with 8 receive chains. Two radars in 16 minutes: 0.69, or 0.94 (calculated) | sim/lab/people_owl_budget.py
P6.2.2 | open | not looked at | -
P6.2.3 | open | not looked at | -
P6.2.4 | open | Walking is not modelled | -
P6.2.5 | open | Walking is not modelled | -
P6.2.6 | test | 12 of 107 today (simulated). 0.72 needs 8 receive chains and 8 minutes at each of 32 spots; two radars in 16 minutes with one analyser each: 0.14 (calculated) | people_owl_budget.py
P6.2.7 | test | Same as sitting on a chair; floor height not traced | people_owl_budget.py
P6.2.8 | open | not looked at | -
P6.2.9 | open | not modelled | -
P6.2.10 | open | not modelled | -
P6.2.11 | open | Seen side-on, motion is 6 to 10 dB weaker than simulated (measured motion against the code, calculated) | Takashima 2017; people_v4_run.py
P6.2.12 | open | Facing toward or away from the radar the full chest motion points at it; the back echoes about 5 times the front (measured, 20 adults) | Kiriazi 2021
P6.2.13 | open | Back echo at least 4 times the front, breathing depth about half of lying on the back (measured) | Kiriazi 2021
P6.2.14 | open | 3 of 108 lying found today (simulated). 0.40 needs 8 receive chains and 8 minutes at 32 spots, and 0.07 for back sleepers seen side-on; two radars in 16 minutes: 0.03 with one analyser each (calculated) | people_owl_budget.py
P6.2.15 | open | Same height as a cat, so height alone would call them a cat (Wolf) | helpers.md 20:22
P6.2.16 | open | not looked at | -
P6.2.17 | open | not looked at | -
P6.2.18 | open | Only breathing moves; treat as sitting | -
P6.2.19 | open | not looked at | -
P6.2.20 | open | Not tested: the closest pair on the 108 test floors is 4.2 m apart (counted) | results/oneside/around/people/v4/s3/echo
P6.3.1 | test | All 324 bodies are adults of one strength spread (simulated) | part 2
P6.3.2 | open | not looked at | -
P6.3.3 | test | 2 year olds breathe 26 a minute, 0.43 Hz (measured, review), above today's 0.33 Hz search limit; widen to 0.5 Hz | Fleming 2011 abstract
P6.3.4 | open | Newborns 44 a minute, 0.73 Hz (measured); chest motion tiny; not looked at | Fleming 2011 abstract
P6.3.5 | open | not looked at | -
P6.3.6 | open | not looked at | -
P6.3.7 | open | not looked at | -
P6.3.8 | open | Only breathing moves; same as a sleeper | -
P6.3.9 | open | not looked at | -
P6.3.10 | open | No rhythm while holding; a look of minutes catches later breaths (reasoned) | -
P6.3.11 | open | Fast breathing above 0.33 Hz is outside today's search; widen | code RATES 0.20 to 0.33
P6.3.12 | open | Slow sleeping breathing needs long looks; search band starts at 0.20 Hz | code
P6.3.13 | open | not looked at | -
P6.3.14 | open | not looked at | -
P6.3.15 | open | A cited study says a sheet or quilt still lets radar see breathing (not opened) | Kiriazi 2021 ref 24
P6.3.16 | open | not looked at | -
P6.3.17 | open | not looked at | -
P6.3.18 | open | Two close people not tested | -
P6.3.19 | open | Groups not tested; 3 per floor at most | part 2
P6.3.20 | test | 300 empty floors: highest score 4.8 against limit 6.0, receiver noise only (simulated) | part 3.11
P6.4.1 | test | Near the outer wall is the strongest case (calculated distance gain) | people_owl_budget.py
P6.4.2 | open | not looked at | -
P6.4.3 | open | One inner 10 cm block wall costs 7 dB each way (simulated wall model, calculated) | villa.py materials
P6.4.4 | open | Two inner walls cost about 29 dB there and back (calculated from the same model) | villa.py materials
P6.4.5 | open | Simulator 2 to 4 dB low behind three walls (simulated check) | part 3.9
P6.4.6 | open | not looked at | -
P6.4.7 | open | not looked at | -
P6.4.8 | open | not looked at | -
P6.4.9 | open | not looked at | -
P6.4.10 | open | Stairs not modelled | -
P6.4.11 | ruled out | A closed metal lift car blocks our radio | physics
P6.4.12 | open | not looked at | -
P6.4.13 | test | Upper floor: standing 33 of 51, sitting 2 of 45, lying 0 of 48 (simulated, antennas at 4.1 and 5.5 m) | people_owl_budget.py
P6.4.14 | open | The roof is outside; a camera answers it better (guess) | -
P6.4.15 | open | A camera sees a balcony (guess) | -
P6.4.16 | open | A camera sees the garden (guess) | -
P6.4.17 | open | Excluding the neighbour by position is not tested | -
P6.4.18 | test | Someone behind the radar is mirrored inside, 7 to 21 dB louder than a real inside body (calculated) | blueprints/Owl.md
P6.4.19 | open | not looked at | -
P6.4.20 | open | not looked at | -
P6.5.1 | test | Half of sitting people need +12 dB, 9 in 10 need +22 dB (calculated from saved runs) | people_owl_budget.py
P6.5.2 | test | Half of lying people need +17 dB, 9 in 10 need +28 dB (calculated); more for back sleepers side-on | people_owl_budget.py
P6.5.3 | open | Body -11 dBsm rests on one measured person; side view 5 to 9 dB less (measured) | part 3.12; Kiriazi 2021
P6.5.4 | solved | Lying on the back the belly moves up 5.5 mm, the sides only 0.4 to 0.8 mm outward (measured, 15 men) | Takashima 2017
P6.5.5 | open | Sources give -3 to -15 dBsm for one standing person; no new measurement | part 3.12
P6.5.6 | open | Outer 20 cm block: 13.5 dB each way in our model (calculated); no real wall measured | villa.py materials
P6.5.7 | open | Inner 10 cm block: 7 dB each way in our model (calculated); no real wall measured | villa.py materials
P6.5.8 | solved | 1 m from the wall gives +2 to +4.5 dB median, 0.5 m gives +3 to +7 dB (calculated) | people_owl_budget.py; done.txt
P6.5.9 | test | 8 minutes a spot instead of 2 gives +3 to +6 dB if nothing drifts, and 32 spots then take over 2 hours with two radars (calculated) | people_owl_budget.py
P6.5.10 | solved | 32 places heard 0.72 of spots from two places, 10 places only 0.19 (simulated) | part 3.10
P6.5.11 | open | not looked at | -
P6.5.12 | solved | 8 receivers sampled together add 9 dB and lose no view, because beams are formed afterwards in software (calculated). It costs 8 receive chains; one LibreVNA has 2 port receivers and a reference | noise model in blueprint; github.com/jankae/LibreVNA
P6.5.13 | test | 2x2 patch adds 2 to 6 dB by tone (calculated); coverage 0.84 to 0.94 receive side (simulated) | part 3.13
P6.5.14 | hex | 1 uW is the wall-probing class peak; more power needs a TDRA licence | TDRA V5.0; ETSI EN 302 066
P6.5.15 | test | A 2.4 GHz radio at 25 mW is allowed and has about 44 dB more power (calculated) | TDRA V5.0 p.12; Claude P6
P6.5.16 | open | 6 dB noise figure assumed | sim/oneside.py
P6.5.17 | open | Claude: oscillator flicker may leave only 20 dB of the 44 (calculated, not checked by me) | claude_P6.md
P6.5.18 | open | A windy palm next to a standoff radar was detected (measured) | NIJ 240231 p.41
P6.5.19 | solved | The radar must stand still: 0.1 mm rms shake gave 9 false people a house; wall reference fixes up to about 1 mm (simulated) | part 3.6
P6.5.20 | solved | The signal decides, not the rule: 0 of 199 bodies found below score 20, 72 of 72 above 160 (simulated) | part 2
P6.6.1 | test | A ceiling fan at 4 frames a second folds into the breathing band; faster frames alone do not stop folding (calculated) | sampling rule
P6.6.2 | test | Same as ceiling fan, faster blades | -
P6.6.3 | open | A swinging louvre can move at breathing speed; mounted high (guess) | -
P6.6.4 | open | not looked at | -
P6.6.5 | open | A 1 m pendulum swings at 0.5 Hz, inside a 0.2 to 0.5 Hz search (calculated) | physics
P6.6.6 | open | not looked at | -
P6.6.7 | open | not looked at | -
P6.6.8 | open | not looked at | -
P6.6.9 | open | not looked at | -
P6.6.10 | open | not looked at | -
P6.6.11 | open | not looked at | -
P6.6.12 | open | A garden plant behind the radar is mirrored inside like a person (calculated path) | blueprints/Owl.md
P6.6.13 | open | A windy palm was detected by a standoff radar (measured) | NIJ 240231 p.41
P6.6.14 | open | not looked at | -
P6.6.15 | test | A person behind the radar is mirrored inside, 7 to 21 dB louder (calculated) | blueprints/Owl.md
P6.6.16 | open | Next door lies behind the radar; the screen should block its mirror (not tested) | blueprints/Owl.md
P6.6.17 | test | Our own officer behind the radar appears inside; back antenna and screen (not tested) | blueprints/Owl.md
P6.6.18 | ruled out | A hovering drone drifts 5 to 50 mm (sources), the method breaks above 1 mm, and wall-probing radio rules exclude aircraft | part 3.6; ETSI EN 302 066
P6.6.19 | open | not looked at | -
P6.6.20 | open | not looked at | -
P6.7.1 | open | Walking cats not modelled | -
P6.7.2 | open | Cats asleep about 21 breaths a minute, under 30 (measured); overlaps small children | Ljungvall 2014 abstract
P6.7.3 | open | A cat on a table reads as high as a person (Wolf) | helpers.md 20:22
P6.7.4 | open | Reads like a person; show "person or animal" (rule) | blueprints/Owl.md
P6.7.5 | open | Dogs asleep 13 breaths a minute, none above 23 (measured, 114 dogs); inside the adult band | Rishniw 2012 abstract
P6.7.6 | open | Same rate and height as a person lying on the floor; not separable by either (reasoned) | Rishniw 2012
P6.7.7 | open | not looked at | -
P6.7.8 | open | not looked at | -
P6.7.9 | open | not looked at | -
P6.7.10 | open | not looked at | -
P6.7.11 | open | Moves steadily without breathing rhythm; not tested | -
P6.7.12 | solved | A shoe does not move, so a still radar gets no rhythm from it (simulated; moving radar: no false mark from it either) | part 3.6
P6.7.13 | solved | A bag does not move, so it gives no rhythm (as the shoe) | part 3.6
P6.7.14 | solved | A still bottle gives no rhythm (as the shoe) | part 3.6
P6.7.15 | open | not looked at | -
P6.7.16 | solved | A doll does not breathe, so it gives no rhythm (as the shoe) | part 3.6
P6.7.17 | open | A hanging coat can sway in a draught; not tested | -
P6.7.18 | open | not looked at | -
P6.7.19 | open | not looked at | -
P6.7.20 | open | not looked at | -
P6.8.1 | test | Two antenna rows read people at 1.19 m and cats at 0.16 m (simulated); fails on furniture and floor | part 3.3
P6.8.2 | open | Echo strength overlaps in the tails (-11 person, -15 cat dBsm, assumed) | part 3.12
P6.8.3 | ruled out | Breathing rate cannot separate: dogs sleep at 13 a minute inside the adult range, cats at 21 near children's 26 | Rishniw 2012; Ljungvall 2014; Fleming 2011
P6.8.4 | open | not looked at | -
P6.8.5 | open | not looked at | -
P6.8.6 | open | Cat heart about 132 a minute (Claude's source, not opened by me); needs far more signal | claude_P6.md
P6.8.7 | open | Legs do not move in breathing, so length is hard to see (reasoned) | -
P6.8.8 | open | Walking not modelled | -
P6.8.9 | open | not looked at | -
P6.8.10 | open | not looked at | -
P6.8.11 | open | not looked at | -
P6.8.12 | open | not looked at | -
P6.8.13 | hex | Making a noise may warn a hostage taker; police choice | -
P6.8.14 | hex | A phone call is a police choice | -
P6.8.15 | hex | A loudspeaker is a police choice | -
P6.8.16 | open | not looked at | -
P6.8.17 | open | not looked at | -
P6.8.18 | open | not looked at | -
P6.8.19 | open | not looked at | -
P6.8.20 | solved | Low or weak marks are shown as "person or animal" and stay on screen (rule in blueprint, Wolf) | blueprints/Owl.md
P6.9.1 | test | 5 of 11 false marks were one copy of a person, 19 to 24 dB weaker (simulated); rhythm match | part 3.15, 3.16
P6.9.2 | open | not looked at | -
P6.9.3 | open | not looked at | -
P6.9.4 | test | Outside movers land at inside depths (calculated) | blueprints/Owl.md
P6.9.5 | test | Same rhythm at two places: rhythm match cut 11 false to 4 or 5 on G501 (simulated, tuning house) | part 3.16
P6.9.6 | solved | It is a copy of the person at 12.94, 2.7, seen mainly from one front place; not noise (simulated) | part 3.15
P6.9.7 | solved | Averaging cells instead of taking the highest of 9 cut the empty level from 25 to 9.4 (simulated) | part 3.3
P6.9.8 | open | not looked at | -
P6.9.9 | open | not looked at | -
P6.9.10 | open | not looked at | -
P6.9.11 | test | The officer is one more mirrored mover; keep out of view and watch backwards | blueprints/Owl.md
P6.9.12 | open | not looked at | -
P6.9.13 | open | No alarm rate for long watches was counted | part 3.18
P6.9.14 | test | Pair test fixed on G501; one count on G502 still sealed | part 3.16
P6.9.15 | test | Match at 0.5 to 0.8 removed 6 or 7 of 11 false, lost no real person in that run (simulated, G501 only) | part 3.16
P6.9.16 | open | Two people in step would look like a copy; the same-rate run did not finish | part 3.16
P6.9.17 | open | not looked at | -
P6.9.18 | open | not looked at | -
P6.9.19 | test | Merging marks within 1 m removes doubles (tuning house) | sim/lab/people_owl_ghost.py
P6.9.20 | open | not looked at | -
P6.10.1 | test | Rows at 2.0 and 0.6 m give height roughly | part 3.3
P6.10.2 | test | Pole at 4.0 to 4.3 m within 1 m of the wall for upstairs | blueprints/Owl.md
P6.10.3 | ruled out | Wall-probing radio rules exclude radars on aircraft (ETSI scope), and a hovering drone drifts too much | ETSI EN 302 066; part 3.6
P6.10.4 | open | not looked at | -
P6.10.5 | open | not looked at | -
P6.10.6 | open | not looked at | -
P6.10.7 | open | not looked at | -
P6.10.8 | open | not looked at | -
P6.10.9 | open | not looked at | -
P6.10.10 | open | not looked at | -
P6.10.11 | open | not looked at | -
P6.10.12 | test | Trace sitting 0.8 m and lying 0.55 m paths once (GPU) | part 3.14
P6.10.13 | open | not looked at | -
P6.10.14 | open | not looked at | -
P6.10.15 | open | not looked at | -
P6.10.16 | open | not looked at | -
P6.10.17 | open | not looked at | -
P6.10.18 | open | not looked at | -
P6.10.19 | open | not looked at | -
P6.10.20 | open | Rule not written: show the floor as unknown when rows disagree (idea) | -
P6.11.1 | test | Router inside as sender: estimate 15 to 22 dB gain with no inner wall (calculated by the lead); script not run yet | part 3.20
P6.11.2 | open | not looked at | -
P6.11.3 | open | This route dies with the power or the router | part 3.20
P6.11.4 | hex | Legal question | -
P6.11.5 | test | Tripods near the wall, not on it: sitting 0.42 to 0.67 in 60 min, movement size assumed (calculated) | part 3.18
P6.11.6 | test | Large movements help if their size is known; size assumed so far | part 3.18
P6.11.7 | hex | More power needs a TDRA licence | TDRA V5.0
P6.11.8 | open | not looked at | -
P6.11.9 | ruled out | We may not touch the house | done.txt
P6.11.10 | open | Gemini idea, not tested | blueprint round
P6.11.11 | solved | Adding all places before deciding was tested and kept (simulated) | part 3.11; done.txt
P6.11.12 | open | Longer join in time not run | -
P6.11.13 | open | not looked at | -
P6.11.14 | open | not looked at | -
P6.11.15 | open | not looked at | -
P6.11.16 | hex | Needs utility data | -
P6.11.17 | hex | Police choice | -
P6.11.18 | hex | Police choice | -
P6.11.19 | hex | Entry action, police choice | -
P6.11.20 | hex | Entry action, police choice | -
P6.12.1 | open | Scoring uses 1 m today | part 1
P6.12.2 | open | not scored | -
P6.12.3 | open | not scored | -
P6.12.4 | open | Our tests put 3 per floor | part 1
P6.12.5 | open | One third each posture in the tests, a choice in code; real share unknown | people_v4_run.py
P6.12.6 | open | Same as lying | people_v4_run.py
P6.12.7 | open | No child bodies tested | -
P6.12.8 | test | 300 empty floors, noise only | part 3.11
P6.12.9 | open | Lone cat only with the old movement: 0 of 48 | part 3.11
P6.12.10 | open | 39 per 100 houses today against 1 (simulated, 54 houses) | part 2
P6.12.11 | solved | To show at most 1 in 100 with 95 % confidence needs about 300 houses with zero false; 99 % found needs 300 people with no miss (rule of three) | statistics
P6.12.12 | solved | Only 2 houses and 32 body spots: draws are not independent (counted) | echo files
P6.12.13 | open | One body strength spread for all | part 3.12
P6.12.14 | open | One sine per body | people_v4_run.py
P6.12.15 | open | Standing sway is real data, breathing is a made sine | people_v4_run.py
P6.12.16 | solved | Moving radar: hovering closed, shake under 1 mm correctable (simulated) | part 3.6
P6.12.17 | test | Neighbours behind the radar are mirrored movers | blueprints/Owl.md
P6.12.18 | open | Fans not simulated | -
P6.12.19 | hex | The most useful real test; needs a radar (LibreVNA EUR 380) | saved product page
P6.12.20 | hex | The cost of a miss is for police to say | -
P9.1.1 | test | Beacons alone fail beyond 2 m behind a 16 cm wall (measured, UCL 2020) | part 3.20
P9.1.2 | test | Full traffic: breathing seen at 1, 2 and 4 m behind 16 cm (measured) | part 3.20
P9.1.3 | open | UAE allows 100 mW at 2.4 GHz and more at 5 and 6 GHz (V4.0 text; V5 not checked for Wi-Fi) | part 3.20
P9.1.4 | open | not looked at | -
P9.1.5 | hex | Listening to phones is a legal question | -
P9.1.6 | hex | Legal question | -
P9.1.7 | open | not looked at | -
P9.1.8 | open | not looked at | -
P9.1.9 | open | not looked at | -
P9.1.10 | open | not looked at | -
P9.1.11 | open | not looked at | -
P9.1.12 | open | not looked at | -
P9.1.13 | open | not looked at | -
P9.1.14 | hex | Needs owner access | -
P9.1.15 | hex | Alarm motion data needs owner access | -
P9.1.16 | open | not looked at | -
P9.1.17 | open | not looked at | -
P9.1.18 | open | not looked at | -
P9.1.19 | hex | Needs utility access | -
P9.1.20 | open | not looked at | -
P9.2.1 | open | not looked at | -
P9.2.2 | open | not looked at | -
P9.2.3 | open | not looked at | -
P9.2.4 | open | not looked at | -
P9.2.5 | open | not looked at | -
P9.2.6 | open | not looked at | -
P9.2.7 | open | not looked at | -
P9.2.8 | open | not looked at | -
P9.2.9 | open | Too rare to plan on (guess) | -
P9.2.10 | open | not looked at | -
P9.2.11 | open | Likely far too slow for people (reasoned, not calculated) | -
P9.2.12 | open | not looked at | -
P9.2.13 | open | not looked at | -
P9.2.14 | open | not looked at | -
P9.2.15 | open | not looked at | -
P9.2.16 | open | not looked at | -
P9.2.17 | open | not looked at | -
P9.2.18 | open | not looked at | -
P9.2.19 | open | not looked at | -
P9.2.20 | hex | Asking a mast operator is a police or regulator step | -
P9.3.1 | ruled out | A microphone on the wall touches the house | hex limit
P9.3.2 | ruled out | Microphones on the wall touch the house | hex limit
P9.3.3 | hex | Laser on a window is non contact but a legal and police choice | -
P9.3.4 | open | not looked at | -
P9.3.5 | open | Ground sensor touches ground, not the wall; not looked at | -
P9.3.6 | open | not looked at | -
P9.3.7 | hex | Listening to voices is a legal choice | -
P9.3.8 | ruled out | Knocking touches the house | hex limit
P9.3.9 | ruled out | Knocking on its pipes touches the house | hex limit
P9.3.10 | hex | A loud sweep warns people inside; police choice | -
P9.3.11 | open | not looked at | -
P9.3.12 | open | not looked at | -
P9.3.13 | open | not looked at | -
P9.3.14 | ruled out | Contact ultrasound touches the wall | hex limit
P9.3.15 | open | not looked at | -
P9.3.16 | ruled out | Impact echo means hitting the wall | hex limit
P9.3.17 | open | not looked at | -
P9.3.18 | ruled out | Making water hammer means working the house pipes | hex limit
P9.3.19 | open | not looked at | -
P9.3.20 | open | Silence proves nothing about a sleeping or quiet person (reasoned) | -
P9.4.1 | open | Sees warm spots on walls and open windows, not people behind block walls | physics
P9.4.2 | open | not looked at | -
P9.4.3 | open | not looked at | -
P9.4.4 | open | not looked at | -
P9.4.5 | open | not looked at | -
P9.4.6 | ruled out | Window glass blocks thermal infrared, so a closed window hides a person | physics
P9.4.7 | open | not looked at | -
P9.4.8 | open | not looked at | -
P9.4.9 | solved | Glass blocks thermal infrared | physics
P9.4.10 | open | Foam outside should hide wall heat patterns (guess) | -
P9.4.11 | open | not looked at | -
P9.4.12 | open | not looked at | -
P9.4.13 | open | not looked at | -
P9.4.14 | open | A facade scan gives outside shape only; useful for the yard map | blueprints/Owl.md
P9.4.15 | open | Same: outside shape only | -
P9.4.16 | open | not looked at | -
P9.4.17 | open | not looked at | -
P9.4.18 | ruled out | Terahertz does not pass a 20 cm block wall | physics
P9.4.19 | open | not looked at | -
P9.4.20 | open | not looked at | -
P9.5.1 | ruled out | Needs a neutron source near people | safety
P9.5.2 | ruled out | Ionising radiation near people | safety
P9.5.3 | ruled out | Ionising radiation near people | safety
P9.5.4 | open | Muon pictures take hours (reasoned) | -
P9.5.5 | open | not looked at | -
P9.5.6 | open | not looked at | -
P9.5.7 | ruled out | A metal detector must be on the wall | hex limit
P9.5.8 | open | not looked at | -
P9.5.9 | open | not looked at | -
P9.5.10 | open | not looked at | -
P9.5.11 | open | not looked at | -
P9.5.12 | open | not looked at | -
P9.5.13 | open | not looked at | -
P9.5.14 | open | not looked at | -
P9.5.15 | hex | Pressure test needs sealed openings; police choice | -
P9.5.16 | hex | Needs utility access | -
P9.5.17 | hex | Needs utility access | -
P9.5.18 | open | not looked at | -
P9.5.19 | ruled out | Capacitive sensing needs the wall touched | hex limit
P9.5.20 | hex | Radiation sources need a UAE licence; which others are allowed is a legal question | -
P9.6.1 | ruled out | A tag on the wall touches the house | hex limit
P9.6.2 | ruled out | A tag on the window touches the house | hex limit
P9.6.3 | hex | Entry action | -
P9.6.4 | hex | Entry action | -
P9.6.5 | hex | Entry action | -
P9.6.6 | hex | Entry action | -
P9.6.7 | hex | Entry action | -
P9.6.8 | hex | Needs access to the roof | -
P9.6.9 | hex | Entry action | -
P9.6.10 | ruled out | A sticker on the house touches it | hex limit
P9.6.11 | open | A reflector in the yard behind the house; not tested | -
P9.6.12 | open | not looked at | -
P9.6.13 | test | Cheap receivers around the house, the parked units | part 3.18
P9.6.14 | open | not looked at | -
P9.6.15 | hex | Police choice | -
P9.6.16 | hex | Police choice | -
P9.6.17 | hex | Police choice | -
P9.6.18 | hex | Police choice | -
P9.6.19 | hex | Police choice | -
P9.6.20 | open | The upstairs radar pole, within 1 m, not touching | blueprints/Owl.md
P9.7.1 | hex | Police procedure | -
P9.7.2 | hex | Police procedure | -
P9.7.3 | hex | Police procedure | -
P9.7.4 | hex | Police procedure | -
P9.7.5 | hex | Police procedure | -
P9.7.6 | hex | Police procedure | -
P9.7.7 | hex | Police procedure | -
P9.7.8 | hex | Police procedure | -
P9.7.9 | hex | Police procedure | -
P9.7.10 | hex | Police procedure | -
P9.7.11 | hex | Police procedure | -
P9.7.12 | hex | Police procedure | -
P9.7.13 | hex | Legal choice | -
P9.7.14 | hex | Legal choice | -
P9.7.15 | hex | Legal choice | -
P9.7.16 | hex | Legal choice | -
P9.7.17 | hex | Legal choice | -
P9.7.18 | hex | Legal choice | -
P9.7.19 | open | An officer tap on the plan should count as "likely" only (idea) | -
P9.7.20 | open | Same: witness marks shown as likely (idea) | -
P9.8.1 | open | not looked at | -
P9.8.2 | test | A scan of the outside gives the map of blind zones (Claude) | blueprints/Owl.md
P9.8.3 | open | not looked at | -
P9.8.4 | test | Router as sender, radar receivers | part 3.20
P9.8.5 | hex | Legal choice | -
P9.8.6 | open | not looked at | -
P9.8.7 | ruled out | Knocking touches the house | hex limit
P9.8.8 | open | Known plan stays a separate track (hex rule) | ROUND.md
P9.8.9 | open | not looked at | -
P9.8.10 | open | Magnet pipe finders need contact | -
P9.8.11 | ruled out | 20 m: a 120 dB loudspeaker on the street moves a free 30 kg inner door about 0.24 um at 20 Hz through block; the door echo would need 109 dB over noise, we have about 44 dB at 1 microwatt and about 71 dB at 25 mW (all calculated, speaker and door assumed). Window wide open: needs 82 dB, still short. | sim/lab/crow_senses.py
P9.8.12 | open | not looked at | -
P9.8.13 | open | not looked at | -
P9.8.14 | open | not looked at | -
P9.8.15 | open | not looked at | -
P9.8.16 | open | not looked at | -
P9.8.17 | open | not looked at | -
P9.8.18 | open | not looked at | -
P9.8.19 | open | not looked at | -
P9.8.20 | test | An officer moving behind the radar appears inside; use it as a trap test for false people | blueprints/Owl.md
P9.9.1 | solved | 20 m: from 22 m the only helpers with a hidden target are the second radio (breathing), router listening (movement), phone (presence), geophone (walking) and window laser (sound). None draws a wall or finds furniture. | docs/debate/agents/crow/senses.md
P9.9.2 | solved | 20 m: router listening crosses one wall of loss, not two, but needs power; geophone and window laser do not use our radio, but miss a silent still person; the second radio shares our shake and flicker errors. | docs/debate/agents/crow/senses.md
P9.9.3 | test | About 44 dB more power than our radar (calculated) | TDRA V5.0 p.12
P9.9.4 | open | Still walls plus oscillator flicker; not measured | claude_P6.md
P9.9.5 | open | not computed | -
P9.9.6 | open | My 8 minute guess was wrong for people: 16 spots of 2 minutes take 16 minutes with two radars (calculated). Other helpers not timed | sim/lab/people_owl_budget.py
P9.9.7 | open | not priced | -
P9.9.8 | open | not weighed | -
P9.9.9 | open | Silent; tripods can be seen (guess) | -
P9.9.10 | solved | 25 mW at 2400 to 2483.5 MHz is allowed for radiodetermination (TDRA V5.0 p.12) | TDRA V5.0
P9.9.11 | solved | 25 mW is a quarter of a home router's allowed 100 mW | TDRA V4.0 text in part 3.20
P9.9.12 | solved | 20 m: none of the five kept helpers needs light, so all work at night; how loud traffic and air conditioners are to each is not measured. | docs/debate/agents/crow/senses.md
P9.9.13 | open | not checked for 50 C heat | -
P9.9.14 | open | Foam passes radio; foil backed boards would block (guess) | -
P9.9.15 | solved | 20 m: a shutter over a window stops the window laser and reflects radio at that window; paths through block walls and the ground are unchanged. A foil layer costs over 100 dB (calculated, P9.9.14). | docs/debate/agents/crow/items.md
P9.9.16 | solved | 20 m: with power cut, router listening dies; our radios, geophone, window laser and a charged phone still work. | docs/debate/agents/crow/senses.md
P9.9.17 | open | not tested upstairs | -
P9.9.18 | open | Lying is weak by geometry for any side radio | Takashima 2017
P9.9.19 | test | One person behind one block wall, 2 minutes, then empty room | part 6
P9.9.20 | test | Kill if sitting found under 0.60 with 30 dB gain (Claude) | claude_P6.md
P9.10.1 | open | not looked at | -
P9.10.2 | open | not looked at | -
P9.10.3 | open | Near field sensing needs very short range | -
P9.10.4 | open | not looked at | -
P9.10.5 | open | not looked at | -
P9.10.6 | open | Could choose the next standing place (idea) | -
P9.10.7 | open | not looked at | -
P9.10.8 | open | Joining four partial views like reads (idea) | -
P9.10.9 | open | Solving for unknown antenna places (idea) | -
P9.10.10 | ruled out | 20 m: crystallography rebuilds lost phase; each unit records phase, so it has no target. What is unknown between places is antenna position (needed to about 12 mm at 1.5 GHz, calculated by Lynx), which is fitted directly. Between the two units only strength is used. | docs/debate/agents/lynx/radio.md
P9.10.11 | open | Model based source finding, as the fit we already use (idea) | -
P9.10.12 | open | Loudspeaker pushes, radar watches (idea) | -
P9.10.13 | open | not looked at | -
P9.10.14 | test | Count a mark only when two views agree, like coincidence counting | blueprints/Owl.md
P9.10.15 | open | Fit a wall model to the raw signal (idea) | -
P9.10.16 | ruled out | 20 m: signals the house sends give distance cells of 7.5 m at 20 MHz and 0.94 m at 160 MHz (calculated), far coarser than our 4.7 cm; drawing walls from them was not tried. Movement listening is the router row, not this one. | sim/lab/crow_senses.py
P9.10.17 | test | Block the strong near echo with a screen, like a coronagraph | blueprints/Owl.md
P9.10.18 | open | Closure phase ignores antenna phase errors (idea) | -
P9.10.19 | open | not looked at | -
P9.10.20 | test | Separating bodies by their own rhythm is already used | part 3.2
P9.10.21 | open | Known plan parts as cribs, separate track (idea) | -
P9.10.22 | open | not looked at | -
P9.10.23 | open | not looked at | -
P9.10.24 | open | Track before detect for walkers (idea) | -
P9.10.25 | open | Full matrix focusing as in weld testing (idea) | -
P9.10.26 | ruled out | 20 m: mine clearing confirms a hit with a second physics; from 22 m none reaches a still person or a shoe (thermal stops at glass and block, lasers see outside or sound only, geophone needs footsteps). A shoe or cat call rests on radio alone. | docs/debate/agents/crow/senses.md
P9.10.27 | open | Radar search for breathing under snow (idea) | -
P9.10.28 | open | not looked at | -
P9.10.29 | open | not looked at | -
P9.10.30 | open | not looked at | -
