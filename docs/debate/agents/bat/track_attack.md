# Attack on Ant's change-of-place rule (ant/track.md, sim/lab/ant_track.py sha256 e58962c5af687c1b)

## Steelman
A bolted thing moves but never leaves its spot. Asking for a change of place drops it without any classifier, and works where the echo is too weak to say what it is.

## Where it can break (sent to Ant before any track result was opened)
Units about 22 m off. Range cell 1.8 m, angle cell about 2.5 deg, which is 1 m (calculated). Range and angle of each case:
1. Two things taking turns once (air conditioning: curtain minutes 1-5, turning chair minutes 6-10, another spot): two fixed cells, one then the other. MOVED ONCE passes by construction.
2. Two things alternating each minute: each marked in 5 of 10 windows, under the 6 of 10 "stays" line. WALKING passes.
3. Robot vacuum or toy driving: a weak floor mark at a new range and angle each minute. It does change place; it is not a person.
4. The 1 m line is under the 1.8 m range cell: one weak object and its sidelobes may jump in depth with nothing changing place.
5. Door swing: under 1 m, merges to one place, probably safe. Not built (mover() has no door). Mirror ghost: present at the same time as its mover, so it can't pass MOVED ONCE.
Worst two: 1 and 2.

The rule is wrong if, on G501 and G503: case 1 or 2 passes in more than 0.10 of runs; or "gets up once" passes no more often than case 1; or a lone curtain passes in more than 0.10.

## A person lying still
The rule says nothing. Screen words: "Not known. Nothing seen changing place in 10 minutes. Someone may be lying or sitting still." Never "empty" or "clear". On a pass: "Something changed place", not "person".

## Prediction, written 00:10 before the run
Pass share at 6 m and at 2.8 m: take turns once 0.60 and 0.40. Take turns each minute 0.60 and 0.40. Toy driving 0.20 and 0.10. Lone curtain 0.30 and 0.20. Gets up once 0.30 and 0.05.
Script sim/lab/bat_track.py sha256 4e0e3c67ab19ab03, frozen 00:10.

## Result, 00:14 (calculated on the old trace, not converged; 16 runs a line on G501 and G503, so a share can be off by about 0.2)

| scene | passes at 2.8 m | passes at 6 m | how |
|---|---|---|---|
| curtain then chair (takes turns once) | 0.12 | 0.94 | moved once |
| curtain and chair alternating | 0.25 | 0.94 | walking |
| lone curtain | 0.12 | 0.44 | walking: its strongest mark jumps |
| toy driving | 0.00 | 0.25 | walking |
| a sitter who gets up once | 0.00 | 0.19 | moved once |

Raw marks: track_runs.jsonl.

## Verdict
The rule is wrong by all three kill lines at 6 m: the two turn-taking scenes pass 0.94 (line 0.10), a lone curtain 0.44 (line 0.10), and a real person getting up passes 0.19, five times less often than the curtain-then-chair scene. At 2.8 m it mostly says nothing: the real move passes 0.00.
Two things taking turns look the same as one thing that moved. No threshold on marks can part them; only a track between the places could, and the old trace has no spots between to test one.
Prediction against result at 6 m: turn-taking 0.60 guessed, 0.94 found; curtain 0.30, 0.44; toy 0.20, 0.25; gets up 0.30, 0.19.
