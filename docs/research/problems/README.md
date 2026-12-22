# Six key problems: the paper, what it gives us, our own test

16 December 2026. One reader per problem; details, sources and limits are in the numbered files. "Full" means the reader read the whole text. The main session checked the numbers marked (checked).

| Problem | Key paper | What it gives us | Where it fails for us | Our test and result (simulated unless marked) |
|---|---|---|---|---|
| 1. Other echoes hide the walls | Slob, Thorbecke, Wapenaar 2016, SEG (full, 5 pages); MERL patent US9335408 (full) | Removing repeated bounces needs data from both sides when the walls absorb (checked in the text) | Beams, ducts and the neighbour send first echoes, and no bounce-removal step touches those | Taking the street out cuts false dots from 0.88 to 0.38 (3.0/3.4 m, 4 hard villas); taking out beams, columns, ceilings and ducts lifts inner walls from 0.06 to 0.51 |
| 2. The signal dies in the walls | Zhekov et al. 2018, IEEE AWPL (full); NIST IR 6055 (part) | Going around a wall beats more power: each block wall costs 11 to 15 dB one way (NIST, measured) | Coated windows are worse than block: 23.6 to 26.3 dB mean (measured) | Garden wall under 2.53 m: inner walls shown 0.53; taller: 0.03 (20 hard villas). New idea under test: carry the antennas over the garden wall on a boom, above the furniture and under the beam |
| 3. Doors | Liu 2015, NTU thesis (part); Haslinger et al., crack edges with ultrasound (part) | A door is about as wide as the radio spot on the wall, so it dims the echo by 5 to 13 dB (modelled) | At 3.0 and 3.4 m the spot lies above the door top, so there is nothing to see | Queued: low standing unit and walker at 1.6 and 2.0 m |
| 4. Furniture | RISE, arXiv 2511.14019 (full); Wave-Former, arXiv 2511.14152 (full) | RISE reaches 58% overlap with the radar inside the room (source) | No paper found does it through a wall from one side | Furniture is 13.1% of the picture. Drawing it helps only when it is placed within about 0.4 m |
| 5. People | Peabody et al. 2012, Lincoln Laboratory Journal (full); Wang et al. 2019 (full) | People who stand still were seen through 10 and 20 cm concrete by their sway (source) | Their radar sent about 60 dB more power | Two dry walls, 5 mm sway, 16 ideal pairs: 91% seen in 3 s, 100% in 6 s; 2 mm sway: 62% in 30 s (checked, `sim/lab/sway_test.py`). The reader's 0.7 s was wrong |
| 6. Is the side-wall method new? | Dai and Schuster 2013, SEG (full); PMC5038719 (full) | The two-bounce imaging step comes from oil exploration, so we credit it (checked) | | No through-wall paper or patent found that does it from one side with separate units; web search only, some papers would not open |

## The one shape behind problems 1, 2 and 3

All three have the same cause: the signal meets something it did not need to meet (garden wall, beam, door top, street). Choosing where the antennas stand removes it. Choosing better software does not bring it back.

| Field | Same shape | What it predicts for us | Check | Where it breaks |
|---|---|---|---|---|
| Oil exploration: seismic while the source stands still (Dai and Schuster 2013, read) | A steep face shows only through a second bounce off a flat layer | Side walls show once the facing walls are known | Done: 0.56 of side walls found, 0.10 false, 20 unseen simple villas | Rock has no doors and no street behind the source |
| Microphones: the cardioid (two elements, one delayed) | Sound from behind arrives in the opposite order, so a delay cancels it | A second row 2.5 cm behind the first removes about 28 dB straight behind and 10 dB at 45 degrees off (calculated) | Queued: hard villas with 40 dB instead of 20 dB front-to-back | Needs matched rows; 0.5 mm and 0.5 dB errors were included |
| Keyhole surgery: go past the skin, then look | Put the sensor beyond the first barrier when it fits through a gap you can see | Antennas hung inside the garden wall lose no signal in it and use it as a shield | Antennas over the wall at 2.55/2.8 m, four villas: G3 0.21 to 0.50 shown, G4 0 to 0.21, G1 the same (0.68 and 0.63). 20 new villas are running | The officer must reach over the wall, and the unit can be seen from the house |

The microphone and surgery rows are my own reasoning. No source was opened for them yet, so they stay as ideas until the tests and sources are in.

## False walls from outside the house (added 2026-12-17 01:33)

- **Where they come from (simulated, G1 to G20, pole):** half of the false dots sit at depths that can be worked out from outside: street fronts and upstairs window, slab and roof edges. Random dots would match 16%.
- **Paper, read in full:** [Rambika et al. 2022](https://doi.org/10.1186/s13634-022-00894-z). A false echo moves when the viewpoint moves, a real surface stays. They compare two halves of the array and merge the two pictures with some tolerance for neighbouring pixels, because plain multiplication erased the target. Their test is a 2D simulation of one room.
- **What does not carry over:** a street front runs parallel to the walk, so it keeps its depth from every point along it. Sideways comparison cannot remove it.
- **What we do:** compare the pole in the street with the boom 1.2 m closer. A street echo moves 2.4 m between them (geometry), a wall stays. Rule `sim/lab/two_mounts.py`, frozen before the 20 new villas were scored.
- **Opened and not useful here:** [Luo et al. 2023](https://www.mdpi.com/2072-4292/15/20/4903), a 60 GHz ceiling radar that needs the room plan to predict false people. Read in part.
