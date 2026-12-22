# Group 7 PRIORS: house habits scored as guesses

## Prediction, written 23:53 before any habit was run
Added length is split into true (a wall there that no seen mark covered) and false (no wall within 0.3 m). Each habit is compared with the same pieces put down at random.

| habit | predicted true share of added length | predicted verdict |
|---|---|---|
| fill gaps up to 1 m in a straight wall | 0.45 (0.25 to 0.65) | beats random, still too many false; drop |
| fill gaps up to 2 m | 0.35 | drop |
| run each wall end on by 1 m | 0.35 | drop |
| run a long wall across the whole side | 0.25 | drop |
| copy ground walls to the upper floor | 0.15, because our villas stack few walls | drop |
| put a 0.9 m door near one end of each wall | same as random | drop |

## The run
`sim/lab/gecko_priors.py`, simulated. 8 maps at 1 m (method test: west and east of G501 to G505, front and back of G501, G503, G504) and 3 at 20 m under 6 m depth (G502 west and front, G503 front; G502 west had no mark there). Guessed marks are stored apart from seen marks in `priors_marks/`, under the habit's name. No habit reads a plan of the house; truth only scores.

| habit, 1 m (8 maps) | guessed m | true m | false m | at random: true, false | verdict |
|---|---|---|---|---|---|
| fill gaps up to 1 m | 4.4 | 2.2 | 0.7 | 0.1, 4.0 | beats random; do not draw |
| fill gaps up to 2 m | 9.5 | 4.8 | 2.6 | 0.2, 8.6 | do not draw |
| run wall ends on 1 m | 64.6 | 25.2 | 34.7 | 1.7, 58.2 | drop |
| wall across the whole side | 226.8 | 49.6 | 170.7 | 6.1, 204.9 | drop |
| copy ground walls upstairs | 127.6 | 7.4 | 118.6 | 6.5, 118.0 | drop |
| 0.9 m door near one end | 34 doors | 8.5 right | | 6.8 right | drop |

| habit, 20 m under 6 m (3 maps) | guessed m | true m | false m | at random: true, false |
|---|---|---|---|---|
| fill gaps up to 1 m | 1.7 | 1.2 | 0.5 | 0.1, 1.3 |
| fill gaps up to 2 m | 4.5 | 2.9 | 1.6 | 0.3, 3.7 |
| run wall ends on 1 m | 14.5 | 4.9 | 9.6 | 0.9, 11.7 |
| wall across the whole side | 32.5 | 6.9 | 25.6 | 2.1, 26.4 |
| 0.9 m door near one end | 9 doors | 1.5 right | | 1.3 right |

Guessed metres that are neither true nor false sit within 0.2 to 0.3 m of a wall or repeat one already seen.

Against the prediction: true share of guessed length came out 0.50 and 0.51 for the two gap fills (predicted 0.45 and 0.35), 0.39 for wall ends (0.35), 0.22 across the side (0.25) and 0.06 upstairs (0.15).

## Gap filling is the only habit that works, and it shuts doorways
At 1 m the 1 m gap fill is wrong in 16 % of its length, against 25 % for the seen marks. Every one of those false metres (0.7 of 0.7 m at 1 m, 0.5 of 0.5 m at 20 m) is a doorway painted shut. An officer could read it as a seen wall and miss a way in. It also adds little: 2.2 m of true wall beside 128 m seen. So no guessed wall is drawn; the gap stays open on the page, as it does now.

Weakness: 8 maps from 5 made-up villas, one limit, and only 1.7 m of gap fill at 20 m. Our villas stack walls less than real ones may, so the upstairs copy says nothing about real houses.

## Rows

| id | verdict | text |
|---|---|---|
| P4.8.7 | ruled out | 20 m: a door put near one end of each wall is right 1.5 of 9 times, 1.3 by chance (8.5 and 6.8 of 34 at 1 m). |
| P4.8.8 | test | No stored map closes a room, so "no room without access" could not be applied. |
| P4.8.10 | test | A room graph needs closed rooms, which the maps do not have. |
| P4.11.5 | ruled out | Copying ground walls upstairs gave 7.4 true and 118.6 false metres, random 6.5 and 118.0 (1 m, our villas, which stack few walls). |
| P4.11.6 | test | No doors or furniture are found to guess walls from. |
| P4.11.16 | solved | 20 m: guessed marks are stored apart from seen marks under the habit's name, and none is drawn (priors_marks/). |
| P5.10.9 | test | A room type prior places objects, not walls; not run here. |
| P5.10.10 | test | Needs named objects; not run here. |
| P5.10.11 | test | A furniture place rule; not run here. |
| P7.1.3 | test | No column spacing from real drawings was read. |
| P7.1.12 | test | Reaching every room needs closed rooms and a door score. |
| P7.1.14 | test | Where two seen marks on one line of sight are under 1 m apart (57 cases at 1 m), only 4 have both true, so one is mostly false. Which one to drop is not scored. |
| P7.7.1 | ruled out | The room grammar names rooms and gives no wall position, so it adds no wall; a guessed room name could be read as seen. |
| P7.7.10 | test | The calibration table needs held-out scans. |
| P7.7.14 | test | No weight between habit and echo was fitted. |
| P7.7.15 | test | Stored apart, but not tried on officers. |
| P7.7.19 | test | No sampler was run. |
| P7.7.20 | test | No empty shell trace exists. |
| P7.8.1 | test | 20 m: gap filling alone gives 1.2 true and 0.5 false m under 6 m, all the false on doorways; support between jambs and walls is not scored. |
| P7.8.2 | test | Needs furniture distances from real homes. |
| P7.8.5 | test | The upstairs copy fails on our villas (7.4 true, 118.6 false m); villas with stacked walls have not been built. |
| P7.8.10 | test | Needs door marks and closed rooms. |
| P7.8.11 | test | No mesh was built. |
| P7.8.12 | test | No occupancy map was made. |
| P7.8.13 | test | The rectangle-cut program is not written. |
| P7.8.16 | test | No solver was run. |
| P7.8.17 | test | No joint door and wall score exists. |
| P7.8.18 | test | Needs a people search after a wall pass. |
| P7.8.19 | test | No rerun with frozen parts. |
| P7.8.20 | test | No planted wrong wall was scored. |
| P7.9.2 | solved | 20 m: holds here: every habit that draws what was not heard adds false walls or shuts doorways, so habits may rank and not draw. |
| P7.9.10 | test | Rules alone, without radar, were not scored. |
| P9.10.11 | test | Not run. |
| P9.10.30 | test | Not run. |
