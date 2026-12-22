# Ten runs that would settle the most `test` rows (Bee, 2026-12-22 about 21:05)

I read all 1135 `test` rows. These ten cover 221 of them, 103 in the top three. 'Settle' means the run gives the number the row's kill line asks for, simulated unless it says people or bench. Times are guesses; a G502 east and west low scan takes about 10 min on the card.
Left out: what is queued (G503/G504 frozen limit, wide curtain, front low rows, upstairs, doors open, raised floor, people from 1 m, five-version low rows).

## 1. Moving things that are not people: 40 rows
- Run: One people trace of G502 with the fans, curtain, cat, dog, car, walker, plants, shaking antenna and the rest as extra moving bodies, one at a time in the sum. Run the frozen people rule and count marks.
- Cost: card 30 to 60 min (guess).
- Answers: Does anything that moves and is not a person get called a person?
- Limit: Rows that need hundreds of houses are not here.
- Rows: 2.1.18, 2.2.9, 2.4.10, 5.2.9, 5.10.18, 6.5.18, 6.6.1, 6.6.2, 6.6.5, 6.6.6, 6.6.8, 6.6.10, 6.6.11, 6.6.12, 6.6.13, 6.6.14, 6.6.15, 6.6.16, 6.6.20, 6.7.1, 6.7.5, 6.7.7, 6.7.9, 6.7.11, 6.7.15, 6.7.17, 6.7.18, 6.7.19, 6.9.3, 6.12.8, 6.12.17, 6.12.18, 8.1.19, 8.7.8, 8.7.14, 8.7.17, 9.8.16, 9.8.17, 10.3.14, 10.3.15

## 2. Yard and facade objects, labelled by path: 34 rows
- Run: One G502 east scan at 1.0 m with every listed object added (car, posts, bins, tank, columns, ledge, balcony and so on). Split the echo by which object each path touched. Rerun alone only the loud ones.
- Cost: card 15 min plus about 5 min for each loud object (guess).
- Answers: Which outside things put a false wall inside, and at what depth?
- Limit: Needs the stored paths to keep object ids. Row 8.9.10 says they keep touched objects; I have not checked the code.
- Rows: 1.2.20, 1.4.9, 1.4.11, 2.1.4, 2.1.6, 2.1.7, 2.1.11, 2.1.12, 2.1.14, 2.1.15, 2.1.16, 2.1.17, 2.1.19, 2.2.4, 2.2.6, 2.2.7, 2.2.8, 2.2.10, 2.2.11, 2.2.15, 2.2.16, 2.2.17, 2.3.6, 2.3.8, 2.3.9, 2.3.10, 2.3.11, 2.3.12, 2.3.15, 2.3.16, 2.3.17, 2.3.18, 2.4.11, 2.4.12

## 3. Five people read the screen: 29 rows
- Run: Make the listed page fixes, then five people on a 390 px phone answer the questions written in the rows, timed. No explanation given first.
- Cost: no card, no money, 5 x 30 min.
- Answers: Does a reader take a guess, a gap or an old mark for a fact?
- Limit: Stand-ins can fail a row. A row that asks for an officer cannot pass without one.
- Rows: 4.11.10, 4.11.17, 7.7.15, 7.9.7, 7.9.8, 9.7.19, 9.7.20, 9.10.22, 11.1.1, 11.3.9, 11.3.10, 11.3.19, 11.5.5, 11.5.6, 11.5.7, 11.5.8, 11.5.10, 11.5.11, 11.5.12, 11.5.13, 11.6.1, 11.6.8, 11.6.10, 11.6.12, 11.6.16, 11.6.17, 11.6.19, 11.6.20, 11.7.16

## 4. Missing furniture and fittings, one trace: 23 rows
- Run: Add the armchair, cushions, metal chair, bunk, cot, desk, TV, sink, bath, shower, lamp, plant, columns, electric board, lift and pipe shaft to G502. East and west, low rows, with and without them.
- Cost: card 20 min (guess from about 10 min per side pair).
- Answers: Which items show at all above the empty scan?
- Limit: The tracer makes small things too loud (17 to 25 dB, row 5.10.2). 'Not seen' closes a row; 'seen' stays open.
- Rows: 4.6.10, 4.6.13, 4.6.14, 5.4.9, 5.6.8, 5.7.2, 5.7.3, 5.7.6, 5.7.8, 5.7.9, 5.7.10, 5.7.12, 5.7.13, 5.7.14, 5.7.16, 5.7.18, 5.7.21, 5.7.22, 5.7.23, 5.7.24, 5.7.25, 5.7.29, 5.7.30

## 5. Furniture fit on sound scans: 21 rows
- Run: Trace G501 and G503 furnished, east and west, low rows. Then run sim/lab/things_fit.py and things_score.py on G501, G502 (queued Q1) and G503, leaving one villa out each time.
- Cost: card 20 min (guess), then laptop.
- Answers: Can we place, size or name any piece today?
- Limit: Three villas give a range, not a rate. Laptop jobs may need splitting to fit 90 s.
- Rows: 5.8.1, 5.8.3, 5.8.4, 5.8.5, 5.8.6, 5.8.16, 5.8.17, 5.8.18, 5.9.13, 5.10.1, 5.10.3, 5.10.11, 5.10.12, 5.10.15, 5.10.16, 5.10.20, 5.11.1, 5.11.6, 5.11.7, 10.1.6, 10.1.7

## 6. One wall scoring script with switches: 20 rows
- Run: After the queued G503 and G504 scans: one script that rescores stored scans with one change at a time (snap off, run length, side weights, depth offset, mirrored villa, shuffled tones, swapped sides, random lines).
- Cost: no card, laptop, cached paths.
- Answers: Which steps earn their place, and does any score survive the cheating controls?
- Limit: Limits chosen with the true plan flatter every switch. Use Crane's frozen -32.5 dB.
- Rows: 4.2.17, 4.2.19, 4.3.8, 4.3.11, 4.3.16, 4.4.2, 4.5.5, 4.5.6, 4.5.7, 4.5.11, 4.5.16, 4.5.17, 4.11.16, 10.3.3, 10.3.7, 10.3.8, 10.3.9, 10.3.11, 10.3.12, 10.6.8

## 7. Body poses and places, one trace: 18 rows
- Run: One G502 people trace with the listed poses and places (kneeling, curled, face down, on stairs, in corner, under table, at bed height, child size, moving arm). Low rows from 0.35 m, 8 receivers.
- Cost: card 30 to 60 min (guess).
- Answers: Which postures and places are lost?
- Limit: Bodies are ellipsoid formulas, so pose strength is only as good as the shape drawn.
- Rows: 6.1.6, 6.1.9, 6.2.2, 6.2.3, 6.2.7, 6.2.9, 6.2.10, 6.2.12, 6.2.13, 6.2.15, 6.2.17, 6.4.10, 6.4.16, 6.4.19, 6.4.20, 6.10.6, 6.10.9, 6.12.7

## 8. Read 50 public villa plans once: 14 rows
- Run: One table, one line per plan: door to corner distance, door facing corridor, doors stacked, corridor width, service door side, outside doors, bedroom windows, family room, maid room, prayer room, guest toilet, master suite.
- Cost: no card, no money, about 50 x 10 min of reading (guess).
- Answers: Which house habits are true often enough to use as a hint?
- Limit: Changes hints only. No radar number moves. Public plans are recent designs.
- Rows: 5.5.10, 5.5.11, 5.5.12, 7.1.8, 7.1.13, 7.1.14, 7.1.19, 7.2.3, 7.2.4, 7.2.6, 7.2.7, 7.2.8, 7.7.1, 7.8.13

## 9. Listen to house devices through one block wall: 12 rows
- Run: A receiver in listening mode behind the bench wall: phone, watch, TV, speaker, plugs, baby monitor, camera, game pad, printer, keys, 2.4 and 5 GHz, count packets per second for 10 min each.
- Cost: money: one monitor mode adapter, price not checked; needs hex.
- Answers: Which devices send often enough to help find a person?
- Limit: Only our own devices, on our own wall. Reading other people's signals is hex's call.
- Rows: 9.1.3, 9.1.5, 9.1.7, 9.1.8, 9.1.9, 9.1.10, 9.1.11, 9.1.12, 9.1.14, 9.1.16, 9.1.17, 9.1.18

## 10. New people, cat and empty houses: 10 rows
- Run: 300 new houses on at least 20 practice villas, frozen rule, people, walking cats and empty ones, both current and new rule on the same houses, resampled by villa.
- Cost: card hours (not timed).
- Answers: What are the real found and false person numbers, with their range?
- Limit: Never G401 to G440 or the sealed G502 count.
- Rows: 6.7.2, 6.9.1, 6.9.14, 6.12.9, 10.1.8, 10.1.9, 10.1.10, 10.2.18, 10.4.4, 10.4.6

## Checks on this list

- The one question that changes what we build: run 1. If a fan or curtain is called a person, the people rule changes before anything is drawn.
- Weakest of my claims, worst first: the card minutes (not timed); that moving bodies added to a traced house get the right wall and yard copies (not checked); that paths can be split by object (not checked).
- Strongest case against: a long row list is not value. Run 8 moves no radar number and run 9 is a side channel. Runs 1, 2 and 4 are the ones for the card first.
- Rules: (1) add objects to one scene, do not trace one scene per row; (2) a tracer 'seen' on a small thing is not proof (17 to 25 dB too loud); (3) freeze the limit before the run (-32.5 dB for walls).
