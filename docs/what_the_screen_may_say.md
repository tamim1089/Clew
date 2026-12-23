# The screen can be wrong about walls, doors and people

**Do not read a solid line as "no way through". It may be an open door.**
**The screen must not show a room as empty.**
**Everything here is simulated on a computer. No real wall has been measured.**

Numbers as of 23 December, 12:50. Four practice houses that we had already seen while building the rules. New houses may be worse.

| The screen shows | It means | It does NOT mean | How often wrong today (simulated) | What would prove it on real walls |
|---|---|---|---|---|
| Wall line | An echo came back from about this depth | That a wall is there, or that you cannot walk through | Ground floor: 44 of every 100 drawn metres are not on a wall. By house: 39, 30, 57, 44. Passes our mark in 1 of 4 houses | A real block house, taped by hand, scanned by people who have not seen the tape |
| "Solid: wall or shut door" | A wall or a shut door is near this line | That it is safe to rule out a way through. **Every open ground floor doorway in view was drawn as solid (5.5 of 5.5 m)** | Wrong by house: 27, 23, 41, 37 of 100 metres. Passes in 2 of 4 houses | The same house, scanned once with doors shut and once with doors open |
| Gap between lines | Nothing was drawn here | A doorway, or a way through | By house, 4 to 71 of every 100 metres of ground floor wall were not drawn at all | Count what a taped house has inside the gaps |
| Doorway mark, upstairs | The echo is weaker here than beside it: maybe a door opening | That the door is open. Open and shut are hardly told apart from the height used (about 3 dB) | One side of one house: 2 of 4 doorways found, 2 marks, none wrong. Upstairs from the same height, 1.5 of 3.1 m of open doorway were still drawn as solid | A real upstairs wall with one open and one shut door, then a furnished house |
| Person moving | Nothing yet. No detector exists | Where the person is, or how many | Cannot be counted. A first test only asked how strong the echo is, with no walls, furniture or other movement in it, at 25 mW and 8 minutes of listening | One person walking behind one real block wall, with empty room trials mixed in |
| No person seen | Nothing was heard | That the room is free of people. A still or lying person may be missed | Not measured. No screen may show this as "clear" | Still and lying people behind real walls; count every miss |
| Cat or person | Nothing. Do not show it | That a small mover is not a child or a lying person | Not tested. Echo strength of person and cat differ by only a few dB | A person and an animal or a same size dummy at the same places |
| Furniture | Nothing. Not drawn from 20 m | That the room is free of obstacles | No rule draws it | Scan a room empty, then furnished |
| Stairs | Nothing. Not found | Where to go up | No rule finds them | A real stair, taped, scanned from both sides |
| Red area (old) | No unit has looked here lately | A person, or danger | The time limits (60 s walls, 5 s people) are our choice and not tested | Officers use it and say what they took red to mean |
| Blank or hatched area | Not looked at | Empty | Behind the garden wall's depth there are strips the rule cannot read. In one practice house 6.2 m of wall are hidden from both sides | Put a panel inside a strip and check that the screen says "not looked at" |

Sources: `docs/debate/NIGHT.md` (23 December, after 10:00), `docs/debate/agents/otter/bins.md`, `recount.md`, `sim/lab/otter_solid.py`, `sim/lab/crane_door_blind.py`, `results/neon/wolf_people/strength.txt`.
