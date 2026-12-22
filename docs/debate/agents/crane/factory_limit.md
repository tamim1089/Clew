# Factory limit: set on a practice house, tried on the next one (Crane, idea Q8 from Badger)

All numbers simulated.

## Rule, written before the first run (2026-12-22 20:50:04)

West and east scans at 1.0 m, antenna rows 2.0 and 2.3 m, yard removed. For each side and each spot along the walk, the level at a depth is counted in dB against the outer wall's own echo at that same spot (strongest value from -0.15 to 0.25 m). Depths 0.6 to 14.4 m. The two sides are joined by the stronger value. A mark is a peak in depth, above the limit, in a run of at least 0.8 m. One limit for the pair. It is set on G502 as the lowest value with no more than 0.20 wrong (doorway lines count as wrong), then frozen.

Prediction: on G502 it shows 0.60 to 0.76. It is touchy: 3 dB too low gives more than 0.30 wrong, 3 dB too high loses over 0.10 of the shown share. On G503 and G504 I expect at least one to fail, as Heron's people curve did (0.30 predicted, 0.67 counted).

## Set and frozen (20:50:36)

**Limit: -32.5 dB** against the outer wall's echo at the same spot.
sim/lab/crane_factory.py, made read-only, sha256 96e000a9690e75ec90f88dcdb9812b8e6217b66cc09163593ed34e087ceb4399

On G502 (the practice house, so this is not a test): 0.75 shown, 0.19 wrong, 10.4 m drawn.

## How far may it be off (G502)

| limit off by | whole shown / wrong | first half | second half |
|---|---|---|---|
| -6 dB | 0.80 / 0.38 | 0.97 / 0.51 | 0.71 / 0.23 |
| -3 dB | 0.79 / 0.34 | 0.97 / 0.51 | 0.69 / 0.09 |
| 0 | 0.75 / 0.19 | 0.97 / 0.29 | 0.62 / 0.08 |
| +3 dB | 0.74 / 0.13 | 0.97 / 0.17 | 0.61 / 0.08 |
| +6 dB | 0.72 / 0.13 | 0.97 / 0.17 | 0.58 / 0.09 |

Too low by 3 dB breaks it (over 0.30 wrong). Too high by 6 dB still holds. So in the next house the right limit may sit up to about 6 dB under ours, or less than 3 dB above it. Even on G502 the first half alone has 0.29 wrong at the frozen limit.
My prediction was right on the low side. It was wrong on the high side: +3 dB loses 0.01 shown, not 0.10.

## Scans to queue (G503 and G504, not used to set or choose anything in this rule)

Same script, mode and settings as the G502 files it was set on (neon_hood_test.py, 1.0 m, 40 dB, rows 2.0 and 2.3 m, 2 million rays, yard removed). Lane file format:

g503_w | 20 | /content/clew | python3 -u sim/lab/neon_hood_test.py G503 west 1.0 40 d100_noext_fb40 no_ext_bound
g503_e | 20 | /content/clew | python3 -u sim/lab/neon_hood_test.py G503 east 1.0 40 d100_noext_fb40 no_ext_bound
g504_w | 20 | /content/clew | python3 -u sim/lab/neon_hood_test.py G504 west 1.0 40 d100_noext_fb40 no_ext_bound
g504_e | 20 | /content/clew | python3 -u sim/lab/neon_hood_test.py G504 east 1.0 40 d100_noext_fb40 no_ext_bound

Time: the G502 traces took 151 and 178 s. Expect 3 to 4 minutes each (G503 is 10.8 m deep, G504 12.1 m, G502 11.4 m), up to 6 if the other lane is busy; about 15 minutes for all four in one lane. 20 is the time allowed.
The card must have the same simulator files as at 19:37 today. watch.py fetches only G502 names, so fetch these by hand: /content/neon_out/raw_hollow_<villa>_<side>_d100_noext_fb40.npz

Score, once per house:
slot.sh .venv/bin/python -W ignore sim/lab/crane_factory.py G503 results/neon/raw_hollow_G503_west_d100_noext_fb40.npz results/neon/raw_hollow_G503_east_d100_noext_fb40.npz
(the same with G504)

**Kill line:** more than 0.30 wrong or under 0.50 shown on either house.

Not handled: at a spot with an outer window the reference is glass, not wall. Both houses have far more front-to-back inner walls (8 and 6) than G502 (3).

## Queued by Claude (2026-12-22, before any G503 or G504 scan ran)
Second prediction, Claude: at least one house fails (75 % sure). G503 0.50 shown and 0.35 wrong, G504 0.55 and 0.30.

## Wrong metres on G502 at the frozen limit (simulated)

Three weakest claims of mine, worst first: (1) "-32.5 dB holds in the next house" (set and checked on one house); (2) "low rows remove doorway mistakes" (limit picked with the truth, one side); (3) "3 dB low breaks it" (one house, so the tolerance is as untested as the limit).
The question that changes what we build: are the wrong metres things an officer can see or measure from outside, or things he cannot?
This is a case of: false alarms with a fixed detector threshold; the solved relative is radar clutter handled by a second look that changes the clutter but not the target (another height or angle).
Hand estimate written before listing (20:55:40): 0.19 of 10.4 m is about 2.0 m wrong. I expect more than half to be lines across doorways, the rest furniture or lines running past a wall's end.

### Result (sim/lab/crane_wrong.py): 10.4 m drawn, 2.0 m wrong, 4 pieces

| metres | along the walk | depth from west | what stands there | heard from |
|---|---|---|---|---|
| 0.8 | 1.8 to 2.6 | 14.16 m | metal fridge, its face about 0.8 m behind the east wall (wardrobe behind it) | east |
| 0.4 | 4.3 to 4.7 | 13.50 m | shut door of g_y_street0 and the wall over it (13.37 m) | west |
| 0.4 | 4.7 to 5.1 | 13.47 m | the same doorway | west |
| 0.4 | 10.5 to 10.9 | 11.46 m | shut door of g_y_back0 (11.34 m), where a cross wall ends | west |

No double bounce, window, side wall or far face among them. My estimate held: 1.2 of 2.0 m are lines across doorways (with doorways forgiven, wrong is 0.08), 0.8 m is furniture. The first half has 1.6 of the 2.0 m.

**Class:** flat things at a believable wall depth that are not wall all the way from floor to ceiling: a shut door with wall above it (top 2.1 m), a fridge (top 1.8 m).
**What an officer could measure:** the same walk at a second antenna height. A real wall gives the same echo at both; a doorway is weaker below 2.1 m than above; a fridge stops at 1.8 m. Low rows (0.5 to 1.5 m) cut the doorway mistakes on the west when the truth picked the limit; with this frozen limit it is untested.

**The 11 cm delay:** the doorway marks sit 0.10 to 0.13 m deeper than their wall, so the delay is there. It does not make any wrong metre. Each side moved 0.12 m toward its own face: 0.75 shown (same), 0.21 wrong (was 0.19). Moving all marks one way is wrong: shown falls to 0.64.

**Strongest case against this class:** it rests on 4 pieces in one house. G503 and G504 can break it.

## Fox's height rule on these marks (sim/lab/crane_rows.py, 21:00:41, simulated)

Level against the outer wall at the same spot, dB, median. Rows 0.5 to 1.5 m from the low files, 2.0 and 2.3 m from the d100 files.

| marks | metres | 0.5 | 0.8 | 1.2 | 1.5 | 2.0 | 2.3 | change 0.8 to 2.0 |
|---|---|---|---|---|---|---|---|---|
| right walls, west | 7.2 | -28.0 | -23.7 | -27.9 | -25.2 | -21.9 | -25.3 | 2 dB stronger upward |
| right walls, east | 1.2 | -23.2 | -25.0 | -25.7 | -25.0 | -25.6 | -20.5 | 1 dB weaker upward |
| doorway g_y_back0 | 0.4 | -36.3 | -31.2 | -31.5 | -26.1 | -20.8 | -23.0 | 10 dB stronger upward |
| doorway g_y_street0 | 0.8 | -33.8 | -29.6 | -28.9 | -27.8 | -25.8 | -26.3 | 5 dB stronger upward |
| fridge | 0.8 | -31.5 | -31.6 | -31.4 | -29.7 | -27.2 | -48.0 | 4 dB stronger to 2.0, then 21 dB down at 2.3 |

**None of the wrong marks fades from 0.8 to 2.0 m**, so Fox's rule as stated removes 0 of the 2.0 m. No version 2 is written for G505. The pattern here is the other way: a shut door gets stronger upward (wall above the door), and the fridge drops out between 2.0 and 2.3 m.

## Version 2: three names for each mark (frozen 21:10:55, before any G503 low row exists)

sim/lab/crane_factory2.py, read-only, sha256 eb0455500af01d296ba44391c680c549f62b2a353f293495862a60739af47e9a. Version 1 is imported unchanged and is scored first.

Practice on G502 (not a test): T1 = 6 dB (door), T2 = 14 dB (tall furniture). Doorways named right 2 of 2, false doors 1, fridge 0.8 m named furniture, no wall lost to "furniture", 0.0 m wrong, wall shown 6.8 of 11.2 m.
Weak points already seen: T1 = 6 is the only value with a positive score (5 and 7 dB give nothing), so it sits on a knife edge. Even on practice there is one false door. Door names eat wall metres.

**Prediction for G503.** Four doorways in front-to-back walls: two open (g_y_street0 0.88 m at 10.15 m, g_y_street2 0.95 m at 5.28 m), two shut (g_y_hallend 1.2 m at 5.87 m, g_y_back0 0.81 m at 10.09 m), depths from the west.
An open door should still be heard high (the wall above it) and give nothing at 0.5 and 0.8 m, so high minus low should be LARGER than at a shut door. It can only be named if version 1 drew a mark across it.
Prediction: **DEAD.** I expect 1 or 2 of 4 doorways named right and more than one false door. If any are right, the open ones first.

## G503, scored once with version 1 unchanged (21:16:26, simulated)

| limit | shown | wrong | drawn |
|---|---|---|---|
| -32.5 dB (frozen) | 0.00 | 0.11 (halves 0.22 and 0.00) | 16.6 m |

**DEAD** by the kill line written before (under 0.50 shown). This verdict stands.

Why, looked at afterwards and changing nothing: all 166 marks sit 0.24 to 0.28 m too deep from the face that heard them (0.11 m on G502), and "shown" counts only within 0.20 m. Counted within 0.30 m they would be 0.49 (diagnosis, not a score; Otter got 0.49 / 0.11 with a calculated delay). The limit itself carried over at this wrong share; the depth did not.

## Front and back: walls running left to right (frozen 21:17:20, before any front or back file of G503 or G504 exists)

sim/lab/crane_factory_fb.py, read-only, sha256 3383af6801ba027b902c8cccf526aeee87707c80aac0a62c7b48736ee2cce072. Same -32.5 dB, same 0.20 and 0.30 m windows, front and back joined, depth of the house taken as measured outside. Same kill line (more than 0.30 wrong or under 0.50 shown). On G502 west and east it gives back version 1's 0.75 / 0.19, so the new code counts the same way. It has never seen a front or back scan.

**Prediction.** G503 left-to-right walls: DEAD, shown under 0.25, because the same outer wall delays every echo by about 0.25 m. G504: DEAD too, shown under 0.50. All ground-floor inner walls together: under 0.50 shown on both houses. Wrong share between 0.10 and 0.35.

### Can the far wall tell the officer the delay? (sim/lab/crane_delay.py, a look, not a rule)

Apparent depth of the far outer wall: G502 15.18 m from both sides (tight). G503 15.30 m from the west and 15.21 m from the east, spread 14.9 to 15.7. So the difference between the houses reads +0.12 m from the west and +0.03 m from the east, against about +0.14 m for the inner-wall marks. Not reliable enough to use yet.

## G504, scored once with version 1 unchanged (run by Claude, docs/debate/claude_crane_G504.txt, written up 21:25:01, simulated)

| limit | shown | wrong | drawn |
|---|---|---|---|
| -32.5 dB (frozen) | 0.00 | 0.00 | 0.0 m |

**DEAD.** It draws nothing at all. Script hash checked: 96e000a9.

Against what was written before: "at least one of G503 and G504 fails" held; both fail, for two different reasons. G503: the level carried over, the depth is about 26 cm out. G504: the level did not carry over; every echo is under the limit. The table beside the verdict shows 0.76 shown / 0.27 wrong with the limit 6 dB lower, seen after the fact and not a result. On G502 I had said the next house's limit might sit up to 6 dB under ours.

**One limit set on one practice house does not hold in the next: 0 of 2.** crane_factory_fb.py stays as frozen (3383af68); its predictions for the front and back files stand.

## Three rules from tonight's limit work (all simulated)

1. A drawing limit taken from one house does not move to the next: G502 0.75 shown, G503 0.00, G504 0.00.
2. Level and depth fail separately: G503 needs a depth correction (0.49 within 0.30 m), G504 needs about 6 dB.
3. A limit picked from places with no wall sets itself too low inside the house: 0.35 to 0.60 wrong on G502.

## Front and back, scored once with my frozen script (docs/debate/claude_crane_fb.txt, run by Claude, written up 22:46, simulated)

| house | left to right shown / wrong | all ground-floor inner walls | verdict |
|---|---|---|---|
| G503 | 0.00 of 14.4 m / 0.45 of 17.2 m drawn | 0.00 of 44.3 m / 0.28 | DEAD |
| G504 | 0.09 of 24.5 m / 0.04 of 2.3 m drawn | 0.05 of 45.3 m / 0.04 | DEAD |

My prediction (both dead, under 0.50 shown) held. The fixed -32.5 dB rule is finished.

## Why is g_x_hall1 of G504 mostly missed by Claude's wall rule?
Hand estimate before the run: it is the deepest-seen wall from both sides (8.0 m from the front, 4.1 m from the back), so I expect most missed places to be under the limit, with walls or cupboards in front of it, and only a small part lost to the drawing steps.
