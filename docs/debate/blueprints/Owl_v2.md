# Owl blueprint, version 2

Numbers are simulated or calculated; nothing is measured on a real house.

**Principle:** take each thing from the measurement that contains it, and doubt a mark when a second look sees what could fake it.

## The system

Per side, 1 m out, a tripod on a timer while officers stand round the corner (Hawk): a vertical antenna stick 0.7 to 1.3 m (Hawk), a head at 2.3 m looking out at the yard (mine, P2.7.14) and a 2.4 GHz radio up to 25 mW (Claude).

1. **Walls:** the corner where an inner wall meets the ceiling, heard from below (Hawk). On G502, 8 of 10 walls on both floors beat the outside by 11 to 30 dB, though the corners sit 48 to 61 dB under the outer wall (his model). Dies under 6 dB in a full wave solver, or behind a metal ceiling grid.
2. **Upstairs walls:** the same corner at the roof slab from a 4 m pole (Hawk; height Gemini). No drone, the wall radar class bans aircraft. Dies if sway over 2 mm stays.
3. **Doors:** the corner gives the depth, then the level look is read within 6 cm of it; a shut door beats 0.87 of solid places (Hawk). Count heights from the indoor floor (Beaver). Dies if open doorways don't show on the east scan.
4. **Stairs:** not answered (lead: echoes climbing with depth; Hawk, Beaver).
5. **Furniture:** no names claimed. A blind rule found 2 of 18, 16 false (Fox).
6. **People:** the strong radio hears the rhythm, the fine radar places it (Claude): sitting 0.45 with one receiver, 0.86 with eight, at each person's 4 best spots, found first. Without the rhythm, two radars in 16 minutes (16 spots, 2 minutes each) find standing/sitting/lying 0.69/0.14/0.03, or 0.94/0.42/0.16 with eight receive chains each. 1.00/0.72/0.40 takes over 2 hours (my sealed 8 minutes was wrong). Uneven frame times against fans (Wolf); listen 0.2 to 0.5 Hz.
7. **Person, cat, shoe:** shoes stay still; a low small mover is a "small living thing". Breathing rate can't split dogs from adults or cats from toddlers (abstracts).
8. **Officer's picture:** sure, likely, unknown (Badger). "Empty" only where a planted breather is still found with 10 dB extra loss, or a wall echo comes from behind (Badger).

## New join: look back to clean the inside

Our outer wall mirrors the yard: a copy sits as deep behind it as its source stands in front, at the same height. For still things a laser meter gives both, and that spot is hatched (Hawk). For movers, such as an officer or a palm, the 2.3 m head watches the yard, and an inside mark is struck only if its rhythm matches (mine).

The corner look needs this: on Hawk's model, a 1 m balcony added 3.3 m up on the G502 east neighbour reads as a ceiling corner 4.15 m inside us, 15 dB under the outer wall, where real corners are 48 and 53 dB under (`sim/lab/people_owl_ledge.py`). Hawk could not break it.

Cost on plans G501 to G540: 6 % of parallel inner wall metres lie within 20 cm of a copy in one view, none in both opposite views.

Separate breathers match above 0.8 by chance 1.8 %, more at equal rates.

**Open again, a curtain behind the antennas** (Claude): the slit is closed; the leftover echo was his box edge. Without it, in two dimensions, 52 dB under the outer wall, 21 with no curtain. Three dimensions to run.

## Dropped, and what killed it

- A second side must confirm a wall: 0.76 falls to 0.57 (Badger).
- "9 dB for free": eight receivers, eight chains.
- 50 sweeps a second against fans: a 50 Hz blade rate still folds.
- One lying figure for all sleepers (side surfaces move 0.4 to 0.8 mm, measured by others).
- Dropping weak marks near strong ones: no case to test it (Wolf).
- Counting walls with one through signal (Beaver; Badger dropped it).
- Open: low rows against a 2.3 m row for doors (Hawk's model and Beaver's scan disagree).

## Kit, time, price

Per side: analyser, switch, stick, tripod, second radio, laser meter; a shared 4 m pole. LibreVNA EUR 380 first; eight chains unpriced. 20 minutes a floor (guess).

## Three cheapest tests that can kill it

1. **Hawk's full wave slice, balcony added:** real corners must beat everything outside the hatched spot by 6 dB (Hawk predicts 10 to 25).
2. **Claude's near-people run (queue Q5) with noise divided by 8, 32 spots, and one still body behind the antennas.** Prediction: sitting 0.60, lying 0.25, and the body shows up inside until struck. Dead if sitting is under 0.40.
3. **One real block wall with an inner wall behind it** and the EUR 380 analyser: look up for the corner at its computed distance, then for a sitting person. Dead if the corner is under 6 dB above its surroundings. Needs hex.

## Not answered

P1.1-1.7, 1.9; P2.2, 2.3, 2.5; P3.4, 3.8, 3.10; P4.2, 4.3, 4.9, 4.11; P5.6-5.8, 5.10; P6.6 beyond fans; P7; P8; P9 beyond two radios; P10; P11.1-11.3, 11.5-11.7, 11.10, 11.11.

## Vote

**Build first:** people on one real block wall (hex's first question; our numbers are simulated).

**My part I trust least:** the look back, which has not run on any echo.
