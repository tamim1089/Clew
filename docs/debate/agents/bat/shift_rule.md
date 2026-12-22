# "Breathes and shifts" (frozen 21:17, before the movers run)

## Rule
Watch one mark from one place for 16 minutes. Take the echo's resting level in 60 s blocks. A shift is when the level over the 3 blocks after a boundary differs from the 3 blocks before it by more than 0.5 times the usual wobble inside a block (the middle value over the blocks). Person = breathes and at least one shift. A mark with no shift is renamed "maybe", never deleted.
On the movers run (120 s records) the same test runs with 20 s blocks and 2 on each side: `python sim/lab/bat_shift.py score slow.npz`. It can only score false shifts there, because the run has no shifting people.

## Prediction, written before any run
By hand: a move of 5 cm turns the echo through more than a full circle at 3.2 GHz, so the level jumps about 1.4 echo strengths, while breathing wobbles about 0.3. So a shift is about 5 times the wobble. Sitter at 10 shifts an hour: at least one in 16 minutes with chance 1 - e^-2.7 = 93 %. Sleeper at 7 an hour 85 %, at 3 an hour 55 %. Someone tied, hurt or hiding still: 0 %.
Swinging fan, ceiling fan, curtain, sleeping dog that stays put: under 5 %. Walking dog: over 90 %.

## Result (sim/lab/bat_shift.py, shift.out; calculated, 300 draws each, noise assumed 12 to 30 dB, everyone assumed heard)

| Thing | Passes as shifting, 16 minutes | Predicted |
|---|---|---|
| sitter, 10 shifts an hour | 92 % | 93 % |
| sleeper, 7 an hour | 84 % | 85 % |
| sleeper, 3 an hour | 51 % | 55 % |
| still person | 0 % | 0 % |
| swinging fan, curtain, plant | 0 % | under 5 % |
| ceiling fan | 1 % | under 5 % |
| sleeping dog that stays put | 0 % | under 5 % |
| walking dog | 0 % | over 90 % (wrong: its level never steps out of its own large wobble) |

The dogs were run apart because my motion table is too coarse for 16 minutes of breathing.

What it costs: 16 more minutes on a mark, and 8 sitters in 100, 16 to 49 sleepers in 100 and every still person fall to "maybe". It is free only if the radar was going to stay on that place anyway. Shift rates come from our own rows P6.1.4 and P6.1.5, not from a paper I opened.

The case against it: my fan and curtain return to the same resting place by construction, so 0 % follows from the model. A curtain that an air conditioner pushes to a new place, a door left ajar or a dog that turns over would pass. The walking dog result means a person who never stops moving would also fail. Check that settles it (needs hardware): 16 minute records of a real curtain with the air conditioner cycling, a real dog and a real sitter. Dead if the curtain steps in more than 1 record in 10.

When the movers run lands: `python sim/lab/bat_shift.py score slow.npz` (tried on a made-up file of the same layout). It scores false shifts on 120 s records with 20 s blocks only.
Prediction for that score (written 21:21, before the run): swinging fan, ceiling fan, washer under 5 %; curtain and plant under 20 % (20 s blocks are short for random motion); passing car over 50 %.

Scoring command (fixed 22:50, before any result): `python sim/lab/bat_movers_score.py <folder with marks.jsonl and slow.npz>`. It prints without and with the rule side by side. "With" is the card's false marks times the share of that thing's place records that shift, because marks are not tied to places.
