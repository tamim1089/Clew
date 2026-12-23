# Clew

Clew is a plan for a radar that lets police or rescue teams see inside a villa before they go in: walls, rooms, doors, furniture and people, on both floors. So far it exists only as computer simulation: no radar has been built, bought or tried on a real wall.

**The project is paused since 23 December 2026.** To pick it up again, start with [the restart note](docs/handover/START_HERE.md).

![Ground floor drawing of a simulated house](docs/figures/ground_floor_1m.png)

*A simulated house, ground floor, scanned from 1 metre away (method test). Black dashed lines are walls the computer drew, dashed boxes are things it marked, grey means it can't tell. People were not listened for in this picture and upstairs was not searched.*

## The goal: see inside from 20 m

Two people, or two drones, stay about 20 m outside the garden wall. They send weak radio waves at the villa while they move and build a live picture from the echoes. Any part of the picture that is old should turn red. That is the goal, and it is not reached.

**A normal street gives less than 20 m.** From garden wall to the opposite garden wall an access lane is about 9 to 12 m and a residential street about 12 to 17 m (our sum from the Abu Dhabi street design manual; Dubai and Sharjah widths were not found). Use 20 m only on a wide road or an empty plot ([where to stand](docs/debate/agents/bee/where_to_stand.md)). Everything there is simulated or calculated, **nothing is tested on a real villa**, and **people are not covered**.

### Three houses nobody had looked at, scored once: one passed, so the method is not good enough yet

The rules were fixed before the scans and nothing was changed afterwards. Two men, street side and back, about 20 m outside the garden wall, simulated, 2026-12-23. A house passes with at least 30 % of its walls shown and at most 30 % of the drawn line wrong.

| House | Part | Walls shown | Drawn line that is wrong | Passes |
|---|---|---|---|---|
| G901 | Ground floor | 100 % | 33 % | no |
| G901 | Upstairs, from a 4.1 m mast | 48 % | 20 % | yes |
| G901 | Whole house | 65 % | 27 % | **yes** |
| G902 | Ground floor | 0 % | 100 % | no |
| G902 | Upstairs, from a 4.1 m mast | 66 % | 37 % | no |
| G902 | Whole house | 41 % | 70 % | **no** |
| G903 | Ground floor | 18 % | 93 % | no |
| G903 | Upstairs, from a 4.1 m mast | 87 % | 45 % | no |
| G903 | Whole house | 53 % | 74 % | **no** |

An earlier rule, also fixed beforehand, failed on all three houses it had not seen (G501, G504, G505). Lines put at random depths show only 3 to 8 % of the walls, so the walls found upstairs, and on G901's ground floor, are real finds. One caution: G903's upstairs lines also match 20 % of walls that we moved on purpose (limit 5 %), so part of its 87 % may be luck. The trouble is the false lines drawn next to them. On the ground floor of G902 and G903 nearly every line was wrong. The longest of those false lines, 12 and 14 m, are the edge of the roof heard by way of the ground in front of the house: the geometry gives their depth in all 12 stored rows within 1.2 cm ([sum](sim/lab/claude_roof_echo.py), calculated against simulated scans). Leaving that depth out did not help on the houses we have already seen, because the reader then draws the next echo instead, and it showed that G903's one ground-floor wall was a lucky match. We had set the mark at two houses of three beforehand, and it was missed. A doorway finder on the same scans found 4 of 16 doorways, and 17 of its 22 marks were wrong; luck alone finds about 3. Sources: [G901](results/oneside/r901_unseen.txt), [G902](results/oneside/r902_unseen.txt), [G903](results/oneside/r903_unseen.txt).

### From 20 m, walls work in part and the rest mostly fails

Made-up practice houses, ground floor. Figures marked "old scan" come from scans that are being repeated because the simulator had faults.

| What | From 20 m | Status and source |
|---|---|---|
| Walls | Some walls that face the unit are drawn on the house the rule was set on. On the one other house tried it failed: lines lay on 18 % of the wall length, probably by luck, and 73 % of what it drew was wrong. Walls running away from the unit send no straight echo back | simulated, old scan, [rule](docs/debate/agents/crane/far_rules.md), [street rules](docs/debate/agents/things/street_rules.md) |
| Doors | It can say "there is a wall here". An open and a shut door differ by 1 dB or less from a pole, so it cannot say which | calculated, [doors](docs/debate/agents/mole/far_doors.md) |
| Furniture | Not found. 184 things were marked and 11 sat on a piece; chance gives 6.5 | simulated, old scan, [furniture](docs/debate/agents/fox/furniture.md) |
| People | At best "something moves". The movement detector marks a sitting person in 0.62 of placements from 6 m height (0.12 from 2.8 m) and a curtain in 0.94 from 6 m. A newer rule that looks for a change of place failed too; it reported a still sitter in only 6 of 100 runs. A third rule that follows someone walking 3 m also failed: it caught a walking adult in 2 of 16 tries from 6 m height and in none from 2.8 m. A quiet picture does not mean the house is empty | calculated, old scan, two units on opposite sides, 8 minutes each in the first test, [movers](docs/debate/agents/ant/movers.md), [change of place](docs/debate/agents/ant/track.md), [walking test](docs/debate/agents/ant/journey.md) |
| Upstairs | Weak. Two antenna heights let it name the floor of a line. From the west side, 82 % of the line metres called upstairs were on an upstairs wall, but it drew only 17 % of the upstairs wall places. From the street side it drew none | simulated, practice house, [scores](docs/debate/agents/crane/auto) |
| Materials | One house traced with two computer models of its block walls: the rule as set draws 16.5 m of wall with one and 0 m with the other. A lower limit brings walls back, not yet tested blind | simulated, old scan, [block walls](docs/debate/agents/crane/solid.md) |

Whether a still person could be heard at all depends on what two real walls cost, and we have not measured that ([sums](docs/debate/agents/finch/people_gap.md)). Distance alone costs a lot: a person 5 m inside gives an echo 26 dB weaker from 20 m than from 1 m (calculated, [sums](docs/debate/claude_far_sums.txt)).

### Wall scores from 20 m

Newest scans, 2026-12-23: antennas about 20 m outside the garden wall, at 2.3 and 2.8 m height, 1.6 to 4.8 GHz. Practice house G502, the house the rule was tuned on. Simulated. "Right floor" is the share of that floor's wall places that got a line with the right floor on it.

| Where the unit stood | Inner walls shown | Drawn lines that are wrong | Still drawn when the picture is blanked within 40 cm of every true wall | Right floor: ground, upstairs |
|---|---|---|---|---|
| Street side | 30 % of 23.7 m | 23 % of 9.1 m | 0.0 m | 48 %, 0 % |
| West side | 35 % of 36.9 m | 21 % of 18.4 m | 7.1 m | 57 %, 17 % |
| Both sides in one plan | 33 % of 60.6 m | 21 % of 27.5 m | 7.1 m | |

"Both sides" adds up the wall places and lines of the two rows above it. When the true walls are moved by 1 m, none of the lines match them, so their depths are real. Their places along the house are weaker: with those places shuffled, the ground floor score still reaches 29 % instead of 60 % from the west and 25 % instead of 50 % from the street. On the other house, G503, shuffling does not lower it at all, 49 % against 44 % in the older count (simulated, ground floor only and counted a little differently from the table, [check](docs/debate/agents/crow/far_ctrl.txt)). The west scan still has a fault: the simulator made the end of the garden gate too loud. The repeat with the repair was lost when the rented computer shut down. **Three houses the rule has never seen were next in line and have not been scanned**, so these numbers do not say how it does on a new house. The one other house tried from 20 m, G503 from the street side with an older scan, **failed**: its lines lie on 18 % of 34.6 m, 73 % of its 24.0 m of lines are wrong, and 10.4 m stay after the same blanking (simulated, [count](docs/debate/claude_g503_count.txt)). The 18 % is one long line beside one hall wall, and it is drawn more often where that wall has a door or has ended (89 % of the places) than where it stands (70 %), so it does not show that the wall was found ([check](sim/lab/ibis_g503_lanes.py)). **The blanking test is weak:** it hides the walls in the finished picture and leaves their echoes in. A scan of the same house built without inner walls has not been made yet.

The simulator uses random numbers, so two runs of the same scan differ a little. We added noise of that size to both scans, five times each, and the scores moved by up to 4 points ([test](sim/lab/claude_seed_noise.py)). A real second run has not been made.

**How exactly must two men hold the antennas?** Less exactly than we thought. The program can line up every sweep on the echo of the house's own front. Then each stop may be 10 cm off and a light pole may sway 45 mm, and the wall score stays about the same: 19 of 20 tries, west 0.34 to 0.39 of the walls shown with 0.15 to 0.26 of the lines wrong (simulated, one house, all errors at once, one sweep in half a second; [result](docs/debate/claude_field_shake_rows.txt)). Without the lining-up, up to 0.65 of the lines are wrong. Two antennas per man do most of it if he walks along the house twice, once with them at 2.3 m and once at 2.8 m, and stops every 10 cm for half a second. With all those errors in, the west shows 0.46 to 0.61 of the ground floor walls and 0.16 to 0.19 of the upstairs ones, and 0.27 to 0.31 of the lines are wrong, which is worse than the 0.21 of the full scan (simulated, one house, five tries, [result](docs/debate/claude_there_and_back.txt)). With one walk the walls show but the floor is not known. The program still groups antennas by height rounded to 1 cm, so tell it the height you meant, 2.3 or 2.8 m. [line_up.py](sim/line_up.py) does the lining-up on a scan file, before the main program reads it.

![What the radar shows next to the real house](docs/pictures/scan_vs_truth_20m.png)

*Practice house G502, both sides, simulated. Here a line only counts as right on the right floor, and the grey areas are left out, so the picture says 29 % found and 26 % wrong where the table says 33 % and 21 %.*

Source: [scores](docs/debate/agents/crane/auto), [rule](docs/debate/agents/crane/far_rules.md), run `python sim/lab/crane_far_two.py <west file> <front file>`.

The results further down come from 1 metre and tell us about the method only.

## Results so far: some walls pass, people mostly missed

All numbers are simulated. "Shown" is the share of the true wall length that got drawn. "Wrong" is the share of the drawn length that is not on a wall.

| What | Result from 1 metre, method test | Source |
|---|---|---|
| Walls running front to back, ground floor, two houses the rule was not tuned on | 52 % shown, 9 % wrong and 55 % shown, 16 % wrong | [result](docs/debate/claude_wall_rule_G501_G505.txt) |
| Walls running left to right, three other houses | **Failed.** 81 % shown with 39 % wrong, 35 % with 41 % wrong, 41 % with 40 % wrong | [result](docs/debate/claude_wall_rule_fb.txt) |
| A house with no inner walls | **Failed.** The rule still draws 7.5 to 39.8 m of wall. It cannot say "nothing here" | [test](docs/debate/agents/crane/hall_and_control.md) |
| Walls behind another inner wall | Not found | [split](docs/debate/claude_wall_split.txt) |
| Doors | Open doors can sometimes be cut out of a wall line. Shut doors mostly can't | [test](docs/debate/agents/mole/door_cut.md) |
| People (32 listening places, 2 minutes each; old scan, before edge repairs) | 88 of 324 found. Standing 73 of 109, sitting 12 of 107, lying 3 of 108 | [notes](docs/handover/parts/people.md) |
| False people | 0.39 false marks per house. The goal is 0.01 | [notes](docs/handover/parts/people.md) |
| Furniture | One house: 7 marks right, 4 wrong. No names, no depth | [marks](docs/debate/agents/fox/boxes_G503.json) |
| Upstairs and stairs | Not known | |

Three things make the wall numbers kinder than real life:

- The garden and everything outside it were taken out of the simulation.
- The program was told the thickness and material of the outer wall.
- The simulated houses all come from one generator, with 10 cm inner walls.

The goal set for this project is 99 % on walls, doors, furniture and people. Nothing is near it. People can be in any empty area of the picture.

## How two people would use it

None of this has been tried.

1. One stands across the street (about 9 to 17 m). The other stands on a side of the house: a lane, a second street or a neighbour's garden.
2. Each carries a pole with two antennas side by side, higher than the 2 m garden wall. He goes along the whole width of the house with them at 2.3 m, then back at 2.8 m, and stops every 10 cm for half a second. The program needs both heights to tell the ground floor from upstairs. The wave still passes through that wall to reach the lower part of the ground floor.
3. With the street side alone, expect at most about a quarter to a half of the inner walls of a block house to show. With the side as well, at most about half to four fifths (calculated, [where to stand](docs/debate/agents/bee/where_to_stand.md)).
4. A drone adds little. Over a neighbour's house it must fly 26 to 38 m up, and then it picks up only the foot of walls within about 2 m of that side (calculated).

![Live view with two units outside the garden wall](docs/pictures/live_view_20m_1440.png)

*Live view from 20 m. Simulated, practice house G502, the house the wall limit was tuned on. The west scan still has the gate fault.*

[app/live.html](app/live.html) is that screen. Open the file in a browser: two markers walk the front and the west side (the second walks once, then stands), and parts that were not looked at for a while turn red. It is a mock-up. The walls come from simulated scans, and the walking, the ageing and the lost link follow a demo rule.

## Parts to buy: nothing bought yet

1. **The wall number decides people.** It is the signal lost on one trip through the house wall and the garden wall, and lower is better. At 2.4 GHz a sitting person needs 20 dB or less, a walking one 22 dB or less (calculated). A phone test says go only at 14 dB or under and no at 26 or over, so it is optional. The real wall test needs one radio, two antennas and a permit.
2. **First order, only after the wall rule passes on a simulated house it has never seen** (on G503 it showed nothing): two Nuand bladeRF 2.0 micro xA4 radios with six attenuators, two dividers and five cables, about USD 1,645 before Nuand's shipping and duties (from the shop pages, read 22 December 2026). The dividers were out of stock until 24 December.
3. **First day with the radios:** [the desk test page](docs/desk_test.md). Cables only, no antenna.
4. **Permit:** any outdoor or antenna transmitting needs a TDRA permit. TDRA asks for an approved wireless device, and bare radio boards may not count as one. Ask TDRA about this first. This is our reading, not legal advice.

The full list, with prices and what not to buy yet, is in [docs/hardware.md](docs/hardware.md).

## Faults we found in the simulator, and fixed

- **A 6 cm gate end became the loudest thing "inside" the house,** about 25 dB too strong, because the ray tracer treats every edge as endless ([fix](sim/short_edges.py)).
- **The tracer had the sign of part of each edge echo wrong,** so small faces echoed like endless mirrors ([fix](sim/edge_fix.py)).
- **Walls built of flat pieces echoed from their joins.** At the back of one house 10,338 of 14,597 echo paths were such false edges ([fix](sim/seam_rays.py)).
- **Most echoes from inside were missed:** 200,000 rays gave 18 paths that touched inner walls or furniture, 2,000,000 gave 172 ([fix](sim/ray_share.py)).
- **From 20 m only 1.6 % of the rays hit the house,** so two runs of one scan disagreed. Rays can now be aimed at it with `AIM=0.9` ([fix](sim/aim_rays.py)).

These five figures come from simulation, and none of the fixes has been checked against a real wall.

## A block wall costs 25 dB, and metal stops the radar

**The radar can't look into a house whose outside walls are poured concrete or are lined with metal.** The figures below are the loss there and back through a dry wall at 2.4 GHz. Every 10 dB means ten times less signal. Some are measured by others on samples abroad and some are calculated. No UAE wall has been measured. The full table, with damp walls, other frequencies and the source of each number, is in [docs/materials.md](docs/materials.md).

| Outside wall | Loss there and back at 2.4 GHz |
|---|---|
| Hollow block, 20 cm (the wall we assume; nobody has counted how common it is) | 25 dB |
| Solid block, 20 cm | 29 dB, calculated |
| Brick, one leaf | 9 dB at 2.4 GHz, 15 to 30 dB at 3.2 GHz (two sources disagree) |
| Coated (low-e) glass | 50 dB |
| Poured concrete, 20 cm, with or without steel | 75 to 79 dB |
| Foil insulation | over 100 dB |

## Run it on your computer with Python 3.12

You need Python 3.12. The first command installs the packages, the second runs the distance calculation and needs no graphics card.

```bash
uv venv --python /usr/bin/python3.12 .venv && uv pip install --python .venv/bin/python -r tools/requirements.txt
.venv/bin/python sim/lab/claude_far_sums.py
```

The scans are made with the Sionna RT ray tracer and need an NVIDIA graphics card. This command traces the west side of one villa from 20 m and writes a file of echoes. It was written for a Google Colab machine and saves under `/content`.

```bash
AIM=0.9 ROWS="2.3,2.8" .venv/bin/python sim/lab/claude_far_card.py G502 west 20 far20_pole
```

The large scan files are not stored in this repository.

## The folders

| Folder | What is in it |
|---|---|
| `sim/` | The simulator: villas, walls, people, ray tracing |
| `sim/lab/` | Trial scripts. Many are one-off tries without a second check |
| `results/` | Stored results and figures |
| `docs/handover/` | What was tried, what failed and why. Start with `START_HERE.md` |
| `docs/debate/` | The work log: open questions, checks and attacks on our own results |
| `docs/research/` | Reading notes on papers, standards and hardware |
| `app/` | The 3D view in the browser |
| `drone/` | Older drone flight models |
| `tools/` | Setup and helper scripts |

## Still untested on a real wall

- How much a real block wall, window and garden wall weaken the signal, dry and damp.
- Whether an echo from an inner wall can be seen at all with the radio we can buy.
- Whether a person who sits still behind a wall can be found, and how long it takes.
- Whether a cat, a fan or a curtain is taken for a person.
- How much the shake of a hand or a drone spoils the picture, and whether two units can share one clock.
- Whether any of this works outside a computer, from 20 m or from across a street.

## Older work

Earlier versions studied two trucks that image walls from the street and a small drone that flies in along a planned route. That code is still in `sim/` and `drone/`. The mirror method for walls used there follows the paper [Determining building interior structures using compressive sensing](https://orbilu.uni.lu/bitstream/10993/25000/1/DEFINITIU.pdf) (Journal of Electronic Imaging, 2013).
