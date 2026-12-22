# Doorways and furniture, version 4 (simulated)
## Rule 1, frozen 2026-12-22 06:23:20, before I opened any door-height scan of G111 to G120 for it
Only the older rule open_doors.py had been run on G111 and G112 (0 of 3 open doorways, 1 mark, 0 right). The foot scans of these villas were opened by the lead for things.py; I have not looked at them.
Fitted on 12 practice villas: G41 to G46, G101 to G106. Unit of the test is the villa: 10 villas, each scored once.
Files in frozen1/ (sha256, first 16):
  doors4_find.py 5b37b2e65c235cab
  doors4.py c36e78cc49583989
  doors4_why.py 29b00312c8d92d0c
  things4_box.py c7179a130319e264
  things4_cmp.py ce83439d5a19b0ff
  things4_depth.py a3296f11110ef521
  things4_house.py 2cd5425da68b7529
  things4.py 693629f90c48b419
  model.json becb28f10324d3f8
Settings: doorway score over 0.3, at most one doorway per wall piece between two crossing walls (ONE4=1); furniture score over 0.35; low is drawn 0.8 m high, tall 1.9 m; depth 0.6 m where it was not seen.
Practice, each villa left out of its own fit: doorways 53 marks, 0.72 right (luck 0.11), open 15 of 21, shut 23 of 59; furniture 91 boxes, 0.66 right (0.75 with the staircase), 56 of 107 pieces, width error 0.17 m, height class right 53 of 60 (always the commoner class: 0.63).
Right means: a doorway mark whose middle is within 0.5 m of a real doorway's middle on the same wall; a box whose middle is within 0.4 m of a real piece.
Predictions for G111 to G120:
1. at least 0.55 of the doorway marks are right
2. at least 0.45 of the open and at least 0.25 of the shut doorways are found
3. at least 0.58 of the boxes are right without counting the staircase
4. at least 0.40 of the pieces are found
5. the middle width error is at most 0.25 m
6. the height class is right for at least 0.78 of the pieces found
### Result of rule 1, 06:38:20, 10 villas (G111 to G120), each scored once (score1.txt; boxes in v1/)
1. right marks 25 of 33 = 0.76 (luck 0.09): predicted at least 0.55. PASSED
2. open 9 of 25 = 0.36, predicted at least 0.45: FAILED. Shut 16 of 38 = 0.42, predicted at least 0.25: passed
3. right boxes 0.66 of 67 (0.75 with the staircase): predicted at least 0.58. PASSED
4. pieces 40 of 86 = 0.47: predicted at least 0.40. PASSED
5. width error 0.15 m (one fixed width 0.35): predicted at most 0.25. PASSED. Depth error 0.20 m (0.10 m for the 12 seen from two sides)
6. height class 40 of 44 = 0.91 (commoner class 0.59): predicted at least 0.78. PASSED
Worst: G112 (6.0 dB of damp) 0 of 9 doorways and 1 of 10 pieces.

## The older frozen rule open_doors.py on the same 10 villas, scored once (results/oneside/around/things4/frozen_open_doors)
14 of 15 marks are real doorways = 0.93 (predicted at least 0.60: PASSED), 8 of 25 open doorways found = 0.32 (predicted 0.25 to 0.60: PASSED). 6 of its 14 right marks sit on shut doors.

## Rule 2, frozen 2026-12-22 06:41:37, before any door-height scan of G47 to G54 was mapped by me or looked at
New against rule 1: doorways are looked for in the version 4 walls (lines4.py, files in v4/test); a second doorway in one wall piece is allowed when its score is over 0.5; fitted on 23 villas (G41 to G46, G101 to G107, G111 to G120; the last ten were the test of rule 1); a standing person, the cat and the staircase count as real things in the fit, and tall boxes at most 0.65 m wide are flagged person_size.
Files in frozen2/ (sha256, first 16):
  doors4_find.py c634a7420ecbf749
  doors4.py c36e78cc49583989
  doors4_why.py 29b00312c8d92d0c
  things4_box.py c7179a130319e264
  things4_cmp.py ce83439d5a19b0ff
  things4_depth.py a3296f11110ef521
  things4_house.py 434a533a8aa39ae0
  things4_leftout.py 493d58a1fab55e1f
  things4_name.py 52e4dc6a372d958a
  things4.py e8edbb31ef4b6918
  model.json 8b4d68ba20e35987
Settings: ONE4=1, SEC4=0.5, doorway score over 0.3, furniture score over 0.35.
Practice, each villa left out of its own fit (practice2.txt): doorways 127 marks, 0.69 right (luck 0.09), open 31 of 49, shut 57 of 101; 190 boxes, 0.63 on furniture, 0.84 on something real, 105 of 202 pieces, width error 0.15 m, height class right 108 of 120. The version 4 walls were tuned on these same villas, so the doorway numbers are flattering.
Test villas: G47 to G54, those whose scans and version 4 walls are ready by 07:08, each scored once. The villa is the unit.
Predictions:
1. at least 0.58 of the doorway marks are right
2. at least 0.42 of the open and at least 0.38 of the shut doorways are found
3. at least 0.72 of the boxes stand on something real (furniture, staircase, person, cat), at least 0.52 on furniture
4. at least 0.42 of the pieces are found
5. the middle width error is at most 0.25 m
6. the height class is right for at least 0.80 of the pieces found
### Result of rule 2, 07:08:26, 4 villas (G47 to G50; the scans of G51 to G54 were not ready by 07:08), each scored once (score2.txt; boxes in v2/)
1. right marks 15 of 25 = 0.60 (luck 0.09): predicted at least 0.58. PASSED, barely
2. open 7 of 9 = 0.78, predicted at least 0.42: passed. Shut 8 of 22 = 0.36, predicted at least 0.38: FAILED
3. on something real 0.87 of 31, on furniture 0.71: predicted 0.72 and 0.52. PASSED
4. pieces 19 of 37 = 0.51: predicted at least 0.42. PASSED
5. width error 0.22 m (one fixed width 0.35): predicted at most 0.25. PASSED
6. height class 19 of 22 = 0.86 (commoner class 0.73): predicted at least 0.80. PASSED
Four villas are few. Rule 1 had 0.76 of its marks right on ten other villas, so rule 2 is not shown to be more often right, only to mark more. G50 has two wrong walls that carry wrong doorways.
