
## Twelve ways, mass solving, 07:14
Groups: A radio listening, B outside sensors and near fields, C weather and disturbances, D simulator checks and speed.
1. Purpose: A, B, C tell the officer whether a person is there; D only decides whether to trust or afford the scans.
2. Good: docs/prompt-99.md (people 99 %, false 1 %; walls 99 %, wrong 1 %); no owner mark exists for speed or simulator error.
3. Concept: A, B "does a signal from a person reach 20 m?"; C "does this disturbance make or hide a person?"; D "is the tracer right and cheap enough?"
4. Parts: A, B the way back and the receiver decide; C the wall echo and antenna position; D the tracer.
5. Mechanism: near fields spread out with distance, so detail and body effects die by 22 m; sensors on the wall or door are outside the set-up.
6. Model: seal_mass.py (dipole 81 dB, two-electrode share, number spacing, file size).
7. Deduction: half places should hold if neighbours repeat information; written kill line 0.02 before the run.
8. Procedure: seal_now.py half; variants seed43, rays16m, front_door_open, car_in_street.
9. Evidence: stored G502 aimed scans; a second house with a worse score would undo P8.9.3.
10. Induction: P8.9.3 is one house; G503 not tried.
11. System: fewer places means fewer traces per side (owner of speed rows); hardware rows share one receiver night and one wall day.
12. Scenario: wind, rain, hose, night, pump, officer walking: each is a hardware row with the people mark under that condition.
