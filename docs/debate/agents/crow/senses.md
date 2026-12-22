# Other sensors for the real job: two units, 20 m outside the garden wall (Crow, group 21)

Nothing measured. "Not measured" means no number exists in our files. A street only 10 to 12 m wide cuts the stand-off on street sides to about that; no verdict below changes with it.

| helper | what it answers | noise or clutter at 22 m | weight | smallest test | number that kills it |
|---|---|---|---|---|---|
| second radio, 2.4 GHz 25 mW | somebody breathing | 63 dB over noise at best for a person 5 m in (calculated, FAR.md); radio flicker not measured | not weighed | one person, one block wall, then empty room | sitting found under 0.60 |
| house router, we only listen | somebody moves, not where | signal about 16 dB weaker than at 1 m (calculated); dies without power | receiver not weighed | one inside sender, sitting person, then empty | sitting under 0.60 found |
| phone inside | a phone is there | 7 to 39 dB over noise through one wall (calculated); idle phone sends too rarely to see movement | receiver not weighed | hex must allow it first | hex says no |
| geophone (footsteps) | somebody walks | traffic, not measured | not weighed | one night, walker in three rooms | rooms confused over 1 in 4 |
| laser on window glass | somebody makes sound | wind and traffic on the pane, not measured; shutters block it | not weighed | one window, talker 3 m and 8 m in | nothing heard beyond 3 m |
| thermal camera | nothing inside | glass and block stop it | not weighed | none needed | already dead |
| laser scan of outside | yard shape only | nothing inside | not weighed | none for inside | already dead for inside |
| loudspeaker shakes a door | nothing we can read | 38 dB or more short through block (calculated) | large speaker | none | already dead |
| radio noise from the house used like earthquake noise | no walls | distance cell 0.94 to 7.5 m (calculated) | receiver not weighed | none for walls | already dead for walls |

## Rows

P9.8.11 | ruled out | 20 m: a 120 dB loudspeaker on the street moves a free 30 kg inner door about 0.24 um at 20 Hz through block; the door echo would need 109 dB over noise, we have about 44 dB at 1 microwatt and about 71 dB at 25 mW (all calculated, speaker and door assumed). Window wide open: needs 82 dB, still short. | sim/lab/crow_senses.py
P9.9.1 | solved | 20 m: from 22 m the only helpers with a hidden target are the second radio (breathing), router listening (movement), phone (presence), geophone (walking) and window laser (sound). None draws a wall or finds furniture. | docs/debate/agents/crow/senses.md
P9.9.2 | solved | 20 m: router listening crosses one wall of loss, not two, but needs power; geophone and window laser do not use our radio, but miss a silent still person; the second radio shares our shake and flicker errors. | docs/debate/agents/crow/senses.md
P9.9.12 | solved | 20 m: none of the five kept helpers needs light, so all work at night; how loud traffic and air conditioners are to each is not measured. | docs/debate/agents/crow/senses.md
P9.9.15 | solved | 20 m: a shutter over a window stops the window laser and reflects radio at that window; paths through block walls and the ground are unchanged. A foil layer costs over 100 dB (calculated, P9.9.14). | docs/debate/agents/crow/items.md
P9.9.16 | solved | 20 m: with power cut, router listening dies; our radios, geophone, window laser and a charged phone still work. | docs/debate/agents/crow/senses.md
P9.10.10 | ruled out | 20 m: crystallography rebuilds lost phase; each unit records phase, so it has no target. What is unknown between places is antenna position (needed to about 12 mm at 1.5 GHz, calculated by Lynx), which is fitted directly. Between the two units only strength is used. | docs/debate/agents/lynx/radio.md
P9.10.16 | ruled out | 20 m: signals the house sends give distance cells of 7.5 m at 20 MHz and 0.94 m at 160 MHz (calculated), our radar 4.7 cm; they cannot draw walls. Movement listening is the router row, not this one. | sim/lab/crow_senses.py
P9.10.26 | ruled out | 20 m: mine clearing confirms a hit with a second physics; from 22 m none reaches a still person or a shoe (thermal stops at glass and block, lasers see outside or sound only, geophone needs footsteps). A shoe or cat call rests on radio alone. | docs/debate/agents/crow/senses.md

## Not settled (kept as they are)

P9.9.4 clutter: not measured for any non-radar helper. P9.9.8 weight: nothing weighed. P9.9.18 lying: no non-radio helper finds a silent lying person; the strong radio at 22 m is untested. P9.9.19 and P9.9.20: tests and kill numbers are written above, but a plan is not a result. P9.10.4 owls (passive listening): same as the router row, clutter not tested.
