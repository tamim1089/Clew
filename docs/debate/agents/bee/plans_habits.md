# Habits and kill lines, written 2026-12-22 21:09 before reading the drawings (only page thumbnails seen)
Kill line for every habit: true in fewer than 80 % of the plans where it can be read = no hint. Wilson 95 % interval beside every share.
Front = the side with the main entrance porch. Empty cell = could not be read.

| col | row | habit counted as true when |
|---|---|---|
| door_corner | 5.5.10 | most ground floor inner doors start within about 0.3 m of a wall corner |
| small_door_hall | 5.5.11 | the guest toilet or small ground room opens off a corridor or hall |
| doors_stacked | 5.5.12 | at least half of upper doors stand over a ground door |
| service_door | 7.1.8 | kitchen or service area has its own outside door at side or rear |
| beds_window | 7.1.13 | every bedroom has a window |
| corridor_ge1m | 7.1.14 | every corridor with a printed width is at least 1.0 m |
| outdoors_1to3 | 7.1.19 | ground floor has 1 to 3 outside doors (glass doors to the garden count) |
| family_back_or_up | 7.2.3 | family living room is in the rear half or upstairs |
| maid_by_kitchen | 7.2.4 | maid room touches kitchen or its laundry (only plans with a maid room) |
| prayer_room | 7.2.6 | a prayer room is labelled |
| guest_wc_by_majlis | 7.2.7 | a guest toilet sits next to or in the passage of the majlis |
| master_suite | 7.2.8 | master bedroom has its own bath and dressing room |
| grammar | 7.7.1 | majlis or main reception at front, kitchen in rear half, most bedrooms upstairs |
| right_angles | 7.8.13 | every wall is at a right angle (can be written as cuts of rectangles) |

## Results (2026-12-22, one reader, by eye, table in plans.csv)

29 plans, not 50. 17 ordinary (Dubai government typical villas 7, consultant models 2, Saudi and Bahrain developer types 8) and 12 show pieces (Abu Dhabi luxury developers and one Sharjah signature villa). Attached houses, apartments, near-copy variants and one repeated Saudi design are left out. Two Saudi brochures rendered blank. Government portals in Bahrain and Saudi Arabia refused the fetch, so they are missing. Only plans that could be downloaded openly are in, so this is not a random sample. Plans from one office are alike, so the true ranges are wider than the Wilson 95 % ranges below. The 80 % line is applied to the measured share.

| row | habit | all plans | ordinary only | result |
|---|---|---|---|---|
| 5.5.10 | inner doors start near a corner | 19/19, 100 % (83-100) | 16/16 | holds (by eye, no distances measured) |
| 5.5.11 | small ground room opens off hall | 27/28, 96 % (82-99) | 15/16 | holds |
| 5.5.12 | upper doors over ground doors | not read | not read | still open |
| 7.1.8 | kitchen side or rear outside door | 17/21, 81 % (60-92) | 14/17 | passes barely, range crosses 80 % |
| 7.1.13 | every bedroom has a window | 28/28, 100 % (88-100) | 16/16 | above 95 % not proven; that needs about 73 plans with no exception |
| 7.1.14 | printed corridors 1.0 m or wider | 8/8, 100 % (68-100) | 8/8 | width holds; whether the rule removes false walls is still open |
| 7.1.19 | 1 to 3 outside doors | 5/16, 31 % (14-56) | 5/12 | ruled out |
| 7.2.3 | family space at back or upstairs | 23/28, 82 % (64-92) | 11/16, 69 % (44-86) | ruled out: fails in ordinary houses |
| 7.2.4 | maid room touches kitchen | 12/29, 41 % (26-59) | 8/17 | ruled out |
| 7.2.6 | a prayer room is drawn | 0/29, 0 % (0-12) | 0/17 | ruled out |
| 7.2.7 | guest toilet near majlis | 16/19, 84 % (62-94) | 14/14, 100 % (78-100) | holds where there is a majlis; show pieces 2/5 |
| 7.2.8 | master has bath and dressing | 26/28, 93 % (77-98) | 14/16 | holds |
| 7.7.1 | majlis front, kitchen rear, bedrooms up | 16/29, 55 % (38-72) | 15/17, 88 % (66-97) | holds only for ordinary houses; show pieces 1/12; no hand tracing done |
| 7.8.13 | all walls at right angles | 29/29, 100 % (88-100) | 17/17 | shape condition met; the rectangle-cut program was not run on them |

## Proposal: could a habit turn "can't tell" into a dotted "likely"? (not on the picture; hex decides)

Any such mark would be drawn dotted and labelled "usual in such houses, not heard".

| habit | exact rule | on the 29 plans | how often it would mislead | radar must first have found |
|---|---|---|---|---|
| corner door | On a heard ground floor wall with no doorway found, draw one 0.9 m door starting 0.3 m from one end. | habit seen in 19/19 plans (most doors, by eye) | per door not measured; with two ends to choose from, the chosen end is wrong at least half the time even if every door sat in a corner | that wall |
| bedroom window | On each upstairs outer room, draw a 1.2 m window in the middle of its outer wall. | 28/28 plans give every bedroom a window | the habit says nothing about where on the wall, or which room is a bedroom | the upstairs side walls (no valid upstairs result yet) |
| small room door | In a room under 5 m2, draw a door on the side facing the largest neighbouring space. | 27/28 open off a hall | the radar cannot tell which neighbour is the hall | all walls of the small room and its neighbours |
| master bath, majlis toilet, kitchen side door | not drawable | 26/28, 16/19, 17/21 | all three need a room name, which the radar does not give | a named bedroom, majlis or kitchen |

Score on G502 to G505 with the true walls handed to the rule (best case, `sim/lab/bee_habit_dots.py`, simulated, run once):

| rule | dotted marks right | same mark at random | false marks in 4 houses |
|---|---|---|---|
| corner door | 24.5 of 100, 24 % | 26 % | 75.5 |
| bedroom window | 8 of 42, 19 % | 19 % | 34 |
| small room door | 5 of 12, 42 % | 41 % | 7 |

All three equal chance here. The house generator (`sim/villa_real.py`) puts doors and windows at random places, so these houses cannot test a habit about position. This does not show the habits are false in real houses. It does show that nothing supports drawing them. Proposal: draw none. Change the generator to put inner doors near corners (19/19 real plans) before any radar door score relies on where doors sit.
