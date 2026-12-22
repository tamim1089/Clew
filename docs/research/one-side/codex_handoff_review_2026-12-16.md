# Codex handoff: keep the blind partition test, skip the 3,072 phone tests

Written 19:29, 2026-12-16. Files read: docs/engineering-idea-bank.md and docs/research/empty-room-test-bank.csv.

## The 3,072 tests

They are one small grid multiplied out: 8 scenes x 3 inputs x 4 lighting conditions x 4 routes x 4 ways of drawing x 2 sessions. There are 8 different questions in the file, and every row says "planned". All of them are about filming an empty room with a phone from inside. None uses a radar, and none can tell us whether we see through a wall from the street. I would not run them for Clew. The file says the same about itself: "these rows cannot establish exterior-only performance".

## Worth keeping

| Idea in the handoff | What we do with it |
|---|---|
| Someone else moves a hidden partition, and the prediction is saved before the truth is shown | Keep as the first physical test, with the change below |
| Score an empty trial and an unchanged wall beside every changed one | Add to that test; it catches false changes |
| Rescan after taking the equipment down and setting it up again | Add to that test; our simulator assumes perfect placement |
| Freeze the method, then report unseen layouts once | Already running: 20 unseen villas tonight |
| Ask the calibrated radar's owner for the antennas, leads and calibration standards together | Add to the loan request |

## One change to the physical test

The handoff asks for a fixed station. Its own runs show the problem: the fixed footprint found no wall segments at all, in both buildings (simulated). The wall map needs the antennas to move along the wall, and it needs them above a 2.5 m garden wall if there is one. The bench test should slide the antenna pair along a straight rail or tape line, with the partition behind a block wall.

## Not needed for the goal

Textured meshes, Gaussian splats, lens and colour calibration and lighting tests need a camera inside the building. They could help later with showing a map on the tablet. They do not help make the map.
