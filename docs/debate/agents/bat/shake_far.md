# Faults put into the far scans, walls rescored (group 11 SHAKE)

## Prediction, written 23:50 before any run
Stored G502 west and front pole scans from 20 m, Crane's frozen rule C, true walls under 6 m deep. The wall score (share shown) drops by 0.05 at about:
pole sway toward the house 6 mm rms per place; tilt 0.15 degree rms (antennas 2.5 m up); slow drift 25 mm over the walk; position along the wall wrong by 50 mm rms;
phase noise 60 degrees rms per tone; jitter 30 ps rms per reading; gain steps 6 dB rms per place; cable phase 30 degrees rms per channel.
Kill for a kind: no change at twice the expected size means the guess was wrong by more than 2.
Script sim/lab/bat_shake_far.py sha256 fcacefb7075d6789, frozen 23:50.
First pass 23:55: two runs crashed on a temp file that helpers share by name (late_<scan>). Fixed by unique names, all kinds rerun. Faults, levels and pass line unchanged. Added: all-depth column. New sha256 d1e4884db778d9ae.
Second pass 00:01, after seeing seed 1: all levels run (no early stop), wrong metres printed, phase levels 5, 10, 20 deg added. sha256 7bf794023fa1b52f.

## Result, 00:09 (simulated; numbers in shake_far.out)
Untouched scans: 4.2 m of wall line, all on the front, none false. Share of true wall places shown: 0.12 under 6 m deep (west shows nothing there), 0.375 at all depths (west 0.37, front 0.38).
The score under 6 m never dropped by 0.05 for any fault: faults add false lines and the score holds or rises. So the table gives both.

| fault | size tested up to | share shown down by 0.05 (all depths) | false lines start |
|---|---|---|---|
| pole sway toward the house, rms per place | 16 mm | not reached | 16 mm (2 of 3 seeds, 0.8 m; 1 of 3 at 10 mm) |
| tilt, rms per place, antennas 2.5 m up | 0.8 deg | not reached (down 0.04) | not clearly reached (small ones in 1 of 3 seeds from 0.4) |
| slow drift over the walk | 200 mm | 100 mm (down 0.055) | 100 mm (4 m false) |
| phase noise, rms per tone and reading | 130 deg | not reached by 20 deg; unsteady above | 20 deg (5 to 9 m false); 30 deg 70 m false |
| position along the wall, rms per place (1 seed) | 400 mm | not reached | not reached |
| timing jitter, rms per reading (1 seed) | 160 ps | not reached | not reached (0.4 m at 160 ps) |
| gain steps, rms per place (1 seed) | 16 dB | 16 dB (down 0.05) | not reached |
| cable phase, rms per channel (1 seed) | 130 deg | not reached | not reached |

## Prediction against result
All eight guesses were off by more than a factor of 2. Phase noise is worse than guessed (20 deg against 60). The other seven are milder.

## For buying position gear (walls only)
- Hold the antennas to under 10 mm rms toward the house and 0.2 deg, and drift under 50 mm over one walk. These are inside the tested range with no false line.
- Position along the wall: 10 cm costs nothing here. Flat walls cannot feel it (same finding as the ruler work), so this does NOT clear position along the wall for furniture, doors or a sharp picture.
- Phase noise per tone and reading under 15 deg rms (about 9 dB signal over noise per tone and reading, calculated from the phase spread).
- A light 6 m pole without guys (about 45 mm sway, calculated) is beyond the 16 mm tested. A guyed or heavy mast (about 5 mm) is inside.

## Limits
Only 4.2 m of front line is at stake, so this is a weak probe. Rule C has one fixed limit. Walls only: people were not rescored. G502 west and front pole only, traced rays not converged. Faults are independent from place to place (sway, tilt) or a straight ramp (drift); a slow swing is not tried.

## Aimed west scan (two joined turns), prediction written 00:21 before any run on it
Scan of 00:19; garden gate end at 6.8 m still too strong, a repeat is due. Same faults, same rule C, all depths, 3 seeds (sim/lab/bat_shake_aim.py calls the frozen script's fault()).
Guess: sway 16 mm adds 1 to 4 m of false line and lowers the share shown by less than 0.05. Phase 20 deg adds more than 5 m of false line. Sway 10 mm and phase 10 deg add under 0.5 m.
"False lines start" = false metres at least 0.5 m over the untouched scan in 2 of 3 seeds.
Ruler on the same scan (sim/lab/bat_ruler_aim.py, frozen bat_ruler.py with file and gates moved to the west distance): full band, 5 mm sway, middle place error under 0.2 mm.
Resumed 03:42 after a usage-limit stop, no aimed result seen yet. Same guesses for the front aimed scan (00:39, gate fix). Temp copies now go to /dev/shm (memory), disk is at its limit.

## Result on the aimed scans, 03:44 (simulated; numbers in shake_aim.out)
Mean of 3 seeds. Added false = metres of false line above the untouched scan. Untouched: west 3.8 m false of 18.4 m drawn, share shown 0.350; front 2.1 of 9.1 m, share 0.295. Levels 2 and 4 mm and 3 and 5 deg were added after the first four runs, to find where it stays clean.

| fault | west: added false m, share | front: added false m, share |
|---|---|---|
| sway 2 mm rms | +0.5, 0.340 | +0.0, 0.306 |
| sway 4 mm rms | +0.5, 0.325 | +0.0, 0.342 |
| sway 6 mm rms | +1.3, 0.313 | +0.2, 0.336 |
| sway 10 mm rms | +2.3, 0.311 | +0.9, 0.349 |
| sway 16 mm rms | +2.3, 0.311 | +0.8, 0.342 |
| phase 3 deg rms | +0.7, 0.332 | +0.0, 0.309 |
| phase 5 deg rms | +0.8, 0.333 | +0.0, 0.322 |
| phase 10 deg rms | +1.1, 0.321 | +0.3, 0.352 |
| phase 15 deg rms | +4.9, 0.358 | +0.6, 0.370 |
| phase 20 deg rms | +41.7, 0.457 | +6.3, 0.400 |

My 0.5 m line for "false lines start" was below the scatter of the west picture: 2 mm and 3 deg already cross it in 2 of 3 seeds, by 0.4 to 0.9 m. So read the table by size of the damage.
Phase noise: 15 deg adds 4.9 m of false line on the west side, 20 deg adds 42 m. Guess was more than 5 m at 20 deg: right. 10 deg under 0.5 m: wrong on the west (1.1 m).
Sway: 10 mm adds 2.3 m on the west, 0.9 m on the front. Guess was under 0.5 m at 10 mm: wrong. 16 mm adds 1 to 4 m: right.
New pass lines: phase noise 10 deg rms or less per tone and reading (20 was too loose). Mast sway under 5 mm rms (10 was too loose). Tilt and drift were not rerun on the aimed scans; by the same motion of the antennas 0.2 deg is about 9 mm, so ask for 0.1 deg (calculated, not run).
