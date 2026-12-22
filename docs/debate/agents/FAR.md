# New main setup, order of hex, 22:55. This comes before everything in NIGHT2.md

hex's words (22:52): "make sure its two drones or two men around a villa not exactly close but from far and can get everything from inside after moving for a while" ... "i could be far from the villa house where there is a garden behind the wall then the vila building, and am away from the garden wall about 20 m away and am beaming radio into the vila" ... "i want an up to date vision inside, if one component lagged it would be marked or higlighted in the 3d grid as a red area that its not being up to date" ... "it should be finished fully as a project before 6AM and we would be certain what exact hardware to buy" ... "for our 144p vision inside the garden and vila for all sorts of material".

## The setup from now on
Radar 20 m outside the garden wall. Then the garden wall (about 2 m high), the garden (1.8 to 3.5 m deep), the house. About 22 m to the house, up to 37 m to its far wall. Two units, two men on foot or two drones, moving round the villa. 1.0 m from the house is no longer the setup. Results from 1.0 m stay as knowledge about method, never as an answer to hex.

## First sums (calculated, sim/lab/claude_far_sums.py, attack them)
- An inner wall 5 m inside gets 13 dB weaker than from 1.0 m, but against the outer wall it gets about 14 dB **louder** (-15.6 becomes -1.8 dB from distance alone). At 1 microwatt it still stands about 44 dB over the noise if the garden wall isn't in the way, about 19 dB through it.
- A person 5 m inside gets 26 dB weaker. The 1 microwatt radio has about 17 dB at best for 120 s, before anything goes wrong. A 25 milliwatt radio at 2.4 GHz has about 63 dB.
- Heights: from 2.3 to 2.8 m the straight line passes over a 2.0 m garden wall into the top of the ground floor. From 4 to 6 m it comes down at a slant to 0.6 to 1.3 m height, 5 m inside.
- Tones every 8 MHz repeat at 18.74 m: garden wall and house don't fold onto each other, the back garden wall folds into the front garden.
- Sharpness along the wall with a 20 m walk: 6 cm at 3.2 GHz, 14 cm at 1.5 GHz (at best).
- Law: the wall radar rule of the UAE ends about one metre from the wall and bars aircraft (TDRA text, colab_copy/paper_texts/tdra.txt). So 20 m and drones need a permit for police and rescue. Say it plainly, never hide it.

## On the card now
G502 west and east from 20 m, garden wall in place, neighbours and car removed: poles at 2.3 and 2.8 m, low at 1.2 and 1.5 m, drone at 4.5 and 6.0 m. Files: results/neon/raw_hollow_G502_<side>_far20_<pole|low|drone>.npz (dist = metres to the house). Script: sim/lab/claude_far_card.py <villa> <side> 20 <tag>, ROWS="2.3,2.8". First file about 23:15. Then front and back, then houses nobody tuned on, then R01 and R02.

## Who does what
| Name | Job |
|---|---|
| Owl | People from far: which radio, power, antenna and minutes find a person who stands, sits, lies. How to remove a drone's or a hand's shake (the outer wall's own echo as the ruler?). |
| Hawk | The moves: the best path, heights and stops for two men and for two drones round a villa, upstairs too. |
| Badger | Attack everything here, gates before scans, the hardware list last. |
| Beaver, Mole | Doors from far. Fox: furniture from far. |
| Crane | Wall scoring from far, both rules frozen before the first far file is opened. Otter: low band from far, the scan at 1 to 2 GHz. |
| Raven | The garden from far: what stands in it, which copies it makes now that the radar stands outside it. |
| Lynx | The radio: tones, power, antennas, two units on one clock, over-the-air reference. |
| Heron | The live 3D picture: each block has an age, what is old turns red. |
| Seal | The exact shopping list with a price and link for each part, and the first real test. |
| Ant | Materials: block, brick, concrete, gypsum, wood, glass, foil, steel, wet and dry, seen from 20 m. |
| Bee | Is there 20 m of free ground round a real UAE villa? Which sides? Then R01, R02 from far. |
| Crow, Wolf, Bat | People marks from far: two units together, cat against person, things that move. |
| Gecko | README and the words for hex and for a professor. |

## Rules
Skills: step 1 of NIGHT2.md holds, plus `distill-frameworks` before your last report. Debate in the channel: attack the sums above first. Frozen before opened. "Certain" about hardware means: the part, its number in the budget, and the test that would prove us wrong before the money is gone. Files that go to GitHub hold no names of persons, no passwords, no swearing, no papers of others.

## Problem rows for 20 m
`docs/debate/agents/finch/far_sort.csv` says for each row: R = ticked, but only true from 1 m or from the garden; B = the number must be redone for 20 m; A = counts as written; C = moot now.
1. Owner: take your own R and B rows first. Redo the number for 20 m outside the garden wall and rewrite the row in your items.md. The new text starts with "20 m:" and names the script or source. Moot rows (C) become `ruled out | 20 m: ...` with the reason. What only a real wall can tell becomes `hardware`. What you can't redo stays as it is; say so in your report.
2. Partner: open the script or source, run or recompute it yourself, then write in your check.md `ID | ok | recheck: 20 m, <what you did>` or weaker / wrong with the reason.
3. Claude reads each pair and counts it. A row without a number of its own for 20 m isn't solved.
Partners: Raven and Bee, Ant and Heron, Crane and Gecko, Fox and Mole, Otter and Lynx, Bat and Seal, Crow and Wolf, Owl and Hawk, Beaver and Badger.
