# Clew

Clew is a plan for a radar that lets police or rescue teams see inside a villa before they go in: walls, rooms, doors, furniture and people, on both floors. So far it exists only as computer simulation: no radar has been built, bought or tried on a real wall.

![Ground floor drawing of a simulated house](docs/figures/ground_floor_1m.png)

*A simulated house, ground floor, scanned from 1 metre away (method test). Black dashed lines are walls the computer drew, dashed boxes are things it marked, grey means it can't tell. People were not listened for in this picture and upstairs was not searched.*

## The goal: see inside from 20 m

Two people, or two drones, stay about 20 m outside the garden wall, send weak radio waves at the villa while they move round it, and build a live picture from the echoes. Any part of the picture that is old should turn red.

That is the goal, and it is not reached. First simulated looks from 20 m, on one practice house, ground floor:

- **Street side:** 54 % of the wall length was drawn, and 30 % of what was drawn is wrong. With the inner walls taken out, 1 m was still drawn.
- **West side:** 77 % drawn and 63 % wrong, with 16 m drawn when the inner walls were taken out. That is a fail. About half of the wrong lines are walls of the floor above.

Both numbers come from the house the program was set up on ([result](docs/debate/agents/crane/far_rules.md)). Houses it has not seen are being scanned now.

**Two places are needed, and one of them is beside the house.** Walls that run away from the street send nothing back to the street from any height. By calculation, one unit on the street can see 21 to 46 % of the inner walls of a block house. A second unit on one side, in a lane, a second street or a neighbour's garden, brings that to 43 to 81 % ([sums](docs/debate/agents/bee/far_plots.md)).

The other results below come from 1 metre and tell us about the method only.

## Results so far: some walls pass, people mostly missed

All numbers are simulated. "Shown" is the share of the true wall length that got drawn. "Wrong" is the share of the drawn length that is not on a wall.

| What | Result from 1 metre, method test | Source |
|---|---|---|
| Walls running front to back, ground floor, two houses the rule was not tuned on | 52 % shown, 9 % wrong and 55 % shown, 16 % wrong | [result](docs/debate/claude_wall_rule_G501_G505.txt) |
| Walls running left to right, two other houses | **Failed.** 81 % shown with 39 % wrong, and 35 % shown with 41 % wrong | [result](docs/debate/claude_wall_rule_fb.txt) |
| A house with no inner walls | **Failed.** The rule still draws 7.5 to 39.8 m of wall. It cannot say "nothing here" | [test](docs/debate/agents/crane/hall_and_control.md) |
| Walls behind another inner wall | Not found | [split](docs/debate/claude_wall_split.txt) |
| Doors | Open doors can sometimes be cut out of a wall line. Shut doors mostly can't | [test](docs/debate/agents/mole/door_cut.md) |
| People (32 listening places, 2 minutes each) | 88 of 324 found. Standing 73 of 109, sitting 12 of 107, lying 3 of 108 | [notes](docs/handover/parts/people.md) |
| False people | 0.39 false marks per house. The goal is 0.01 | [notes](docs/handover/parts/people.md) |
| Furniture | One house: 7 marks right, 4 wrong. No names, no depth | [marks](docs/debate/agents/fox/boxes_G503.json) |
| Upstairs and stairs | Not known | |

Three things make the wall numbers kinder than real life:

- The garden and everything outside it were taken out of the simulation.
- The program was told the thickness and material of the outer wall.
- The simulated houses all come from one generator, with 10 cm inner walls.

The goal set for this project is 99 % on walls, doors, furniture and people. Nothing is near it. People can be in any empty area of the picture.

## How two people or two drones would use it

None of this plan has been tried. Twenty metres of free ground is normal only on the street side of a UAE villa, and on the other sides the neighbour's house is usually 0 to 5 m behind the shared wall, so there the person would have to work from the neighbour's garden or roof ([reading of public street and setback rules](docs/debate/agents/bee/far_plots.md)).

1. One stands about 20 m outside the garden wall on the street. The other stands on a side of the house, where often only a lane or a neighbour's garden is free.
2. They walk round the villa. A pole holds the antenna at 2.3 to 2.8 m to look over a 2 m garden wall. A drone would fly at 4.5 to 6 m and look down into the ground floor.
3. The screen shows a 3D grid of the house. Old blocks turn red.
4. People who stand still have to be listened to for minutes. Sitting and lying people are often missed.

[app/live.html](app/live.html) shows how that screen could look. Open the file in a browser and two markers walk round a simulated house. It is a mock-up: the walls and things come from 1 metre scans, and the walking, the ageing and the lost link follow a demo rule.

Distance costs a lot of signal. In a first calculation, a person 5 m inside gives an echo 26 dB weaker (400 times less power) than from 1 m ([sums](docs/debate/claude_far_sums.txt), script `sim/lab/claude_far_sums.py`).

Rescaling the simulated echoes for a 25 milliwatt radio that looks through the garden wall, a standing person is found about 23 times in 100 with 16 minutes of listening (two units on opposite sides) and about 35 times in 100 with 64 minutes; 53 in 100 comes out if the change of viewing angle from 20 m is ignored. Sitting and lying people are almost never found (6 and 4 in 100, with 64 minutes). Looking over the wall gives far better numbers, but these are best cases that count receiver noise only and leave out shake and clutter (`sim/lab/wolf_far.py`, `sim/lab/ant_person_bridge.py`, `sim/lab/gecko_far.py`, calculated).

## Parts to buy: nothing bought yet

The parts list with prices is in [docs/hardware.md](docs/hardware.md).

## A block wall costs 25 dB, and metal stops the radar

**The radar can't look into a house whose outside walls are poured concrete or are lined with metal.** The figures below are the loss there and back through a dry wall at 2.4 GHz. Every 10 dB means ten times less signal. Some are measured by others on samples abroad and some are calculated. No UAE wall has been measured. The full table, with damp walls, other frequencies and the source of each number, is in [docs/materials.md](docs/materials.md).

| Outside wall | Loss there and back at 2.4 GHz |
|---|---|
| Hollow block, 20 cm (the usual wall here) | 25 dB |
| Solid block, 20 cm | 29 dB, calculated |
| Brick, one leaf | 9 dB at 2.4 GHz, 30 dB at 3.2 GHz |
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
ROWS="2.3,2.8" .venv/bin/python sim/lab/claude_far_card.py G502 west 20 far20_pole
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
- Whether any of this works from 20 m outside a computer.

## The law

As we read the UAE rules, sending radar into a building from 20 m away or from a drone needs a permit from the telecom regulator. This is not legal advice.

## Older work

Earlier versions studied two trucks that image walls from the street and a small drone that flies in along a planned route. That code is still in `sim/` and `drone/`. The mirror method for walls used there follows the paper [Determining building interior structures using compressive sensing](https://orbilu.uni.lu/bitstream/10993/25000/1/DEFINITIU.pdf) (Journal of Electronic Imaging, 2013).
