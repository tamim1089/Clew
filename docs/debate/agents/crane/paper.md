# Crane, mass sorting of 2026-12-23: the twelve steps per group of rows (all numbers simulated)

## Group A: wall ends, doorways, run length (P4.3.1, 3.5, 3.11, 4.2)
1 Purpose: the officer needs to see where a wall stops. 2 Good: the owner's live picture; kill lines written in the rows. 3 One question: does a line end where the wall ends?
4 Parts: the picture step decides (peak kept over a run of lanes). 5 Mechanism: a beam from 22 m covers metres of wall, and over-door wall echoes at the same depth. 6 Model: kept if a peak above -32 dB holds n lanes of 0.1 m.
7 Deduction: longer runs drop stray lines first. 8 Procedure: sim/lab/crane_far_sums.py. 9 Evidence: far_sums.txt. 10 One house. 11 System: doorway reading belongs to the low rows. 12 Scenario: an open door changes it.

## Group B: walls crossed, stairs, wardrobes (P4.5.7, 5.11, 6.7, 7.7, 7.10)
1 Purpose: no false walls. 2 Good: 0.3 m off no wall is wrong. 3 Do inner things bend or fake lines? 4 Object and way back. 5 Each wall crossed adds delay; boxes add echoes.
6 Model: signed depth error per walls in front. 7 Deduction: error should grow with walls crossed. 8 crane_far_sums.py. 9 It did not grow by 0.1 m per wall. 10 One house. 11 None. 12 A moved wardrobe.

## Group C: blind strips (P4.5.8, 10.7)
1 Purpose: the officer must know where nothing was looked at. 2 Good: unseen is drawn as unseen. 3 How much wall do the strips hide? 4 Picture. 5 Ping-pong between garden wall and house.
6 Model: places within 0.25 m of 1 or 2 garden depths. 7 0 on G502. 8 crane_far_strips.py. 9 far_strips.txt. 10 Five houses. 11 A second garden depth moves the strips. 12 A locked gate stops the tape measure.

## Group D: second side or far-side sender (P4.4.17, 4.18, 5.1, 5.5, 5.6, 5.14)
1 Purpose: see walls one side cannot. 2 Good: owner's set-up, 20 m out. 3 May we stand on a second side? 4 Way back. 5-7 No file exists; no number follows. 8-9 Owner's answer first. 10-12 A street front usually has one free side.

## Group E: phase and position (P4.4.9, 5.10, 9.7)
1 Purpose: sharper picture. 3 Can position be known finely enough? 6 Two-way phase 4 pi d / wavelength: 5 mm at 4.8 GHz is 58 degrees. 8-9 Bench measurement. 12 Wind on a pole.

## Group F: 1.0 m scans (P4.3.2, 3.13, 3.14, 5.2, 7.9, 7.20, 10.11)
1 Purpose: none left for the officer. 2 Owner: 1.0 m is method test only. Steps 3 to 12 not walked.
