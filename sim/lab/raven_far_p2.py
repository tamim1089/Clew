"""Raven: 20 m rows of part P2 (garden and false walls). Numbers calculated here or quoted from the named script."""
import sys as _s; _s.exit("REFUSED: this script writes old rows over docs/debate/agents/raven/items.md (guard, audit 2)")
import sys; sys.path[:0] = ["sim/lab"]
from raven_far_lib import *
S = "sim/lab/raven_far_p2.py"; F2 = S + "; sim/lab/raven_far.py"; B = S + "; sim/lab/raven_behind.py"
g = ", ".join(f"{k} {v}" for k, v in GAPS.items()); lo = min(over(1.5, 1.0, 3), 25); po = over(2.3, 2.3, 3)
two = {D: 2 * D for D in (.25, .5)}
rows = {
"P2.7.1": ("test", f"a yard-only scan is no longer needed for the front: from {F:.1f} m the house is in the same beam, so measure what comes from behind with two distances; the copy behind moves {two[.5]:.1f} m for 0.5 m (calculated); not run.", B),
"P2.7.2": ("test", f"the garden-wall copy is full strength only for antennas below {H} m; above it, it is 15 to 22 dB weaker (Otter, edge loss), so a plate test is needed for 1.2 to 1.5 m only; pole antennas at 2.3 m and higher get it 15 to 22 dB weaker (Otter, calculated); plate not simulated.", F2),
"P2.7.3": ("ruled out", f"two distances still cannot split off the garden-wall copy: it sits at the garden depth ({g} m) behind the face from any distance (calculated); they do split off things behind the man, which move by twice the step.", B),
"P2.7.4": ("test", f"height decides it: below {H} m the garden-wall copy is made, at 2.3 and 2.8 m it is 15 and 22 dB weaker, so two heights can separate copy from wall (calculated); not yet seen in the far files.", F2),
"P2.7.5": ("ruled out", f"a screen is not needed with nobody in the garden; subtracting two passes would still need positions repeated to about 1.3 mm, which a man walking {R0:.0f} m away will not do (calculated).", F2),
"P2.7.6": ("ruled out", "a garden model and a curtain are both unneeded: the pole looks over the garden wall, which weakens the wall-to-house copy by 15 to 22 dB (Otter, calculated).", F2),
"P2.7.11": ("ruled out", f"fitting a model of what lies outside is not needed for the garden copy from a pole, which is 15 to 22 dB weaker there (Otter, calculated); for low antennas it is at {', '.join(str(v) for v in GAPS.values())} m and known from the garden depth.", F2),
"P2.7.12": ("test", f"a row past the corner is now a walk at {F:.1f} m, where it adds look angle of only {np.degrees(np.arctan(3 / F)):.0f} degrees for 3 m (calculated); score it on a far scan before using it.", S),
"P2.7.13": ("test", f"a window model matters only for antennas under {H} m, since the pole's garden-wall copy is 15 to 22 dB weaker (calculated); the 15 to 19 dB fall was at 1 m and is not redone.", F2),
"P2.7.14": ("test", f"a rear antenna now listens to the street and houses behind: they reach the villa's delays at {behind(15):.0f} dB (front to back 15) or {behind(20):.0f} dB (20) against the face, so it is a reference for behind, not for the garden (calculated).", B),
"P2.7.18": ("ruled out", "cancelling the wall echo in hardware still does not touch false walls, which arrive later than the wall itself; it only helps receiver range, which matters more at 20 m.", S),
"P2.7.19": ("ruled out", f"standing farther does not move the garden-wall copy: it stays at the garden depth behind the face, {g} m on G502 (calculated).", F2),
"P2.8.1": ("test", "the strength-only result was with an outside model at 1 m and is not redone; from a pole the garden copy is 15 to 22 dB weaker (calculated), so it matters only for low antennas.", F2),
"P2.8.6": ("ruled out", "no curtain: nobody stands in the garden in the 20 m setup.", "docs/debate/agents/FAR.md"),
"P2.8.9": ("test", "two men on one side now share the same garden wall and the same copy depth, but differ for things behind them when they stand at different distances (calculated).", B),
"P2.9.1": ("ruled out", f"the 11 to 12 dB of garden weakening is not asked for any more: from 2.3 m and higher the copy is 15 to 22 dB weaker, from 1.5 m it does and both walls and copy cross the garden wall (calculated).", F2),
"P2.9.2": ("ruled out", "the 14 dB target belonged to a radar in the garden; with the man outside the wall the answer is mostly height (copy 15 to 22 dB weaker), not a screen (calculated).", F2),
"P2.9.3": ("test", "the 76 percent was from 1 m and says nothing for 20 m; the far pole and low files must be scored with Crane's frozen rules.", "sim/lab/crane_far_score.py"),
"P2.9.4": ("test", f"a person 5 m inside has about {person_snr(-30, LAM):.0f} dB over noise at 1 microwatt and {person_snr(14, .122):.0f} dB at 25 mW in 120 s, garden wall not counted (calculated); the 16.5 dB deficit at 1 m is replaced by this.", S),
"P2.9.5": ("test", f"ranked anew for 20 m against the face: metal gate +10, AC face +7, full tank -5, car -11, tree -16, person -24 dB, all square on (calculated); behind the man at 24.5 m: car -13, lamp post -10 dB before front to back.", "sim/lab/raven_far.py; sim/lab/raven_behind.py"),
"P2.9.6": ("test", f"the antenna cannot reject the garden-wall copy, which arrives from the front; it does reject things behind: front to back 20 dB one way puts them at {behind(20):.0f} dB against the face (calculated).", B),
"P2.9.7": ("ruled out", "no curtain is needed outside the garden wall.", "docs/debate/agents/FAR.md"),
"P2.9.8": ("test", f"over a {H} m wall a level ray needs an antenna above it: at 2.3 m the loss to a point at its own height is {po:.0f} dB, at 1.5 m the wall is in the way (through loss about 25 dB assumed) (calculated); check on the far pole and low files.", F2),
"P2.9.9": ("test", "processing numbers from 1.8 m and 1 m are not carried over; no filter is tested on a far scan yet.", "sim/lab/crane_far_score.py"),
"P2.9.10": ("test", f"the parts for 20 m are pole height and two distances: the first weakens the garden copy 15 to 22 dB, the second things behind (moved {two[.25]:.1f} to {two[.5]:.1f} m for 0.25 to 0.5 m steps); their joint score is not run (calculated).", B),
"P2.9.11": ("test", "average removal was tried only on 1 m scans; from 20 m at pole height the garden copy is already 15 to 22 dB down, so it is not planned.", F2),
"P2.9.12": ("solved", f"two men at two distances cost no extra walking; one man walking the loop twice costs about {2 * 2 * ((15 + 45) + (11.4 + 45)) / 60:.0f} minutes at 1 m/s for a 15 by 11.4 m house (calculated).", S),
"P2.9.17": ("test", "a neighbour 3 m from the villa now stands between the man and that side: G502 has one 3.16 m past the west garden wall and one 2.07 m past the east, so a 20 m stand is possible only from street or empty-plot sides (from the villa file).", "sim/villa_hard.py"),
"P2.9.18": ("test", f"a 4 m garden wall is above any pole: the straight line to the ground floor crosses it until a drone is higher than 4 m (calculated); not traced.", S),
"P2.9.19": ("ruled out", "screen plus average removal is not used outside the garden wall: there is no screen.", "docs/debate/agents/FAR.md"),
"P2.9.20": ("test", "the 76 to 82 percent ceiling was at 1 m; the straight-line ceiling from four sides is 0.72 to 1.00 of inner wall metres (geometry, five houses) and no far score exists yet.", "sim/lab/raven_sight.py"),
"P2.10.4": ("test", f"moving the garden wall by 1 m must move the low-antenna copy by 1 m, as copy depth equals garden depth (calculated); the pole file must show nothing at either depth.", F2),
"P2.10.9": ("test", "moving the man 0.5 m farther must leave the garden copy at the same depth and move anything behind him by 1.0 m (calculated); street scan queued.", "sim/lab/raven_behind_score.py"),
"P2.10.13": ("hardware", f"the real test is a two port analyser with the house wall in front and a wall behind the man at a known distance b: a line at range b must appear at about {behind(20):.0f} dB with 20 dB front to back (calculated), needs a real wall.", B),
"P2.10.14": ("ruled out", "a refit of an outside model is not planned where the copy is weak (pole height); not redone at 20 m.", F2),
}
emit(rows)
