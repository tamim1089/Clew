# Who changes place? A movement rule from 20 m

Calculated on the old trace (not converged). Written 2026-12-23 00:08:52, before any run.

## Rule, frozen
- 10 minutes, cut into 10 windows of 1 minute. In a window each of the two units (opposite sides) listens 20 s at each of its 3 places.
- Each window gives its own movement map. Marks are peaks over a line that noise alone crosses in 1 window in 1000. At most 6 marks a window.
- Marks within 1 m of each other are one place. A place marked in 6 or more of the 10 windows is thrown away: it stays.
- MOVED ONCE: two places 1 m or more apart, each marked in 2 or more windows, every window of one before every window of the other.
- WALKING: 3 windows in a row in which the strongest remaining mark is 1 m or more from the strongest remaining mark of the window before.
- A run passes ("someone moved") if either holds.
- "Track between them" cannot be tested: the old trace has people at 8 spots only, nothing between. The two rules above stand in for it.
- Pole 2.8 m and 6 m, 25 mW. 21 tones over 2.400 to 2.4835 GHz (ranges repeat every 36 m, not 21.5 m), tapered, so that things near the radar stop folding into the house.

## Predictions (share of runs that pass)
| thing | 2.8 m | 6 m |
|---|---|---|
| person who gets up once | 0.05 | 0.35 |
| walking person (new spot each minute) | 0.20 | 0.60 |
| person who never moves | 0.00 | 0.03 |
| empty house | 0.00 | 0.00 |
| curtain, turning chair | 0.10 | 0.35 |
| fan, lamp, toy, washer | 0.03 | 0.10 |
| walking dog, walking cat | 0.05, 0.00 | 0.30, 0.05 |
| car, tree, passer-by outside, with the finer tones | 0.20 | 0.30 |
Guess: the weak point is that curtain and chair marks flicker around the line and look like walking. Echo strength will not separate an adult from a large dog or a child.

## Attack and result (2026-12-23, calculated on the old trace, not converged)
Bat attacked before any of my runs (`bat/track_attack.md`): the rule is wrong by all three of his lines at 6 m. Curtain then chair passes 0.94, the two alternating 0.94, a lone curtain 0.44, a sitter who gets up 0.19. Two things taking turns look like one thing that moved.

My run, frozen rule, 16 placements a line (`track_output.txt`):
| thing | 2.8 m | 6 m | predicted 2.8 / 6 m |
|---|---|---|---|
| walking person | 0.50 | 1.00 | 0.20 / 0.60 |
| gets up once | 0.00 | 0.12 | 0.05 / 0.35 |
| never moves (sitting) | 0.00 | 0.06 | 0.00 / 0.03 |
| empty house | 0.00 | 0.00 | 0.00 / 0.00 |
| curtain | 0.12 | 0.50 | 0.10 / 0.35 |
| turning chair | 0.00 | 0.19 | 0.10 / 0.35 |
| fan, lamp, toy, washer | 0.00 to 0.12 | 0.00 to 0.25 | 0.03 / 0.10 |
| walking dog, walking cat | 0.06, 0.00 | 0.31, 0.19 | 0.05, 0.00 / 0.30, 0.05 |
| car, tree, passer-by | 0.06 to 0.19 | 0.38 | 0.20 / 0.30 |

**The rule fails.** It hears a walker (1.00 at 6 m) but passes a curtain half as often, and it misses the one-time move it was made for.

1. Change of place: only continuous walking passes well, and only from 6 m.
2. Pets (`track_pets_output.txt`): echo level at the same spot, adult middle -11 dB (10 to 90 %: -17 to -6), child -14, dog -24, cat -30. The best single line is wrong 34 % of the time for a child, 13 % for a dog, 5 % for a cat. Sizes are assumed (no measured dog or child value found); dog and cat also sit lower, which is part of their gap.
3. Lying or sitting still: never found this way. Screen words (Bat): "Not known. Nothing seen changing place in 10 minutes. Someone may be lying or sitting still." Never "empty" or "clear". On a pass: "Something changed place", not "person".
4. Depth gate (21 tones, tapered): does not remove outside things. A car, tree or passer-by still marks all 10 windows, most likely because their echo is so far above the line (17 to 28 dB, middle) that its side lobes reach the house depths; not tested.
The "track between places" could not be tested: the old trace has no spots between.

Limits: "walking" is a jump to another traced spot each minute, not a path; outside things are modelled in free space.

Rerun on a new trace, one command (give a new output name, or the old rows are kept):
`T=<folder with slim_G501.npz, slim_G503.npz>; O=docs/debate/agents/ant/track_new.jsonl; until /home/hex/ai-bridge/slot.sh .venv/bin/python -B sim/lab/ant_track.py $T $O | tee /dev/stderr | grep -q DONE; do :; done; .venv/bin/python -B sim/lab/ant_track.py table $O`
