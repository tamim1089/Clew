"""Raven: 20 m rows its checkers called wrong or weaker, rewritten. Numbers: sim/lab/raven_copy_check.py (copy_check.txt), mole_far_calc.py, otter_far_rows.py, raven_far_lib.py, crane far_c_practice.txt."""
import sys as _s; _s.exit("REFUSED: old row text, would overwrite later fixes in raven/items.md (guard, audit 2)")
import sys; sys.path[:0] = ["sim/lab"]
from raven_far_lib import *
C = "sim/lab/raven_copy_check.py (docs/debate/agents/raven/copy_check.txt)"; O = "sim/lab/otter_far_rows.py"; S = "sim/lab/raven_far_fix.py"
M = "from a 2.3 and 2.8 m pole the garden-wall copy is still there: at the garden depth 2.49 m, lanes with no wall read -39 dB against the face and pass the -34 limit in 47 % (west); -54 dB and 10 % on the front (simulated)"
s45, s6 = seen_beyond(4.5, .5), seen_beyond(6, .5)
emit({
"P2.7.2": ("test", f"{M}; a plate test is still needed, not simulated.", C),
"P2.7.4": ("test", f"{M}. With antennas at 4.5 and 6.0 m it reads -48 dB and never passes the limit (west), so a higher second height does separate it; 2.3 against 2.8 alone is not tried.", C),
"P2.7.6": ("test", f"{M}. A screen at the antennas cannot touch it (it comes from the front); whether a garden model is needed once the known garden depth is masked is open.", C),
"P2.7.11": ("test", f"{M}. Its depth equals the measured garden depth, so masking that depth is tried first (Crane's rule C); a fitted model is not tested at 20 m.", C),
"P2.7.13": ("test", f"{M}; a window model is not redone at 20 m, the 15 to 19 dB fall was at 1 m.", C),
"P2.8.1": ("test", f"{M}; subtracting a model by strength only is not redone at 20 m.", C),
"P2.9.1": ("test", f"{M}. The copy is 5 dB under the -34 limit at its median, so masking the known depth, or a higher antenna (-48 dB from 4.5 and 6.0 m), is the way; no weakening target is set.", C),
"P2.9.2": ("test", f"{M}; the 14 dB target from the garden set-up is not carried over.", C),
"P2.9.7": ("ruled out", f"a curtain behind the antennas cannot remove the garden copy, which arrives from the front: {M}.", C),
"P2.9.8": ("test", f"height alone does not remove it at pole height (-39 dB, west); from 4.5 and 6.0 m it falls to -48 dB median and passes the limit in 0 % (simulated, west only), where ground walls also fall by 26 dB.", C + "; docs/debate/agents/raven/floors.txt"),
"P2.9.10": ("test", f"{M}; pole height and two distances together are not scored.", C),
"P2.9.11": ("test", f"{M}; average removal is not tried at 20 m, and at 1 m it fell to 0 percent with 6 mm errors and a 10 dB screen.", C + "; docs/debate/agents/raven/results.txt"),
"P2.10.4": ("test", f"the west pole scan shows -39 dB at 2.49 m against -55 at 1.8 and -47 at 3.0 m, as a copy at the garden depth should; the front shows -54 at 1.82, so not on every side. The moved-wall scan is not run.", C),
"P2.10.14": ("test", f"{M}; a refit of an outside model is not tried at 20 m.", C),
"P3.2.5": ("test", f"above the wall the copy falls but stays: -39 dB from 2.3 and 2.8 m, -48 from 4.5 and 6.0 m, at 2.49 m (simulated, west).", C),
"P2.8.9": ("test", f"two men see the garden-wall copy at the same depth (-39 dB west, one scan); what lies behind them reaches the inside by way of our wall and moves by the step between them, 0.5 m for 0.5 m (calculated, not scored).", C),
"P2.9.19": ("ruled out", "there is no screen at 20 m; the garden copy it was meant for comes from the front at -39 dB (west, simulated).", C),
"P2.9.3": ("test", "at 20 m Crane's rule C shows 0.37 of the wall places of both floors with 0.12 wrong on G502 west pole (practice side, limit tuned on it); nothing reaches 90 percent.", "docs/debate/agents/crane/far_c_practice.txt"),
"P2.9.4": ("test", f"a person 5 m inside has about {person_snr(-30, LAM):.0f} dB over noise at 1 microwatt and {person_snr(14, .122):.0f} dB at 25 mW in 120 s, garden wall not counted (calculated); no detection rate is claimed from this.", S + "; sim/lab/claude_far_sums.py"),
"P3.1.3": ("test", f"1 m is not the setup (house face 22.5 m away); a person 5 m inside has about {person_snr(-30, LAM):.0f} dB over noise at 1 microwatt and {person_snr(14, .122):.0f} dB at 25 mW in 120 s (calculated). The legal power class at 20 m is not checked by me.", S),
"P3.1.16": ("test", "things behind the man copy into the house by way of our wall with ONE front to back: a block wall 3 m behind -30 dB, a car side -21 dB, a metal plate 45 by 40 cm at 2 m -21 dB, at front to back 20 dB; 20 dB lower at 40 dB (calculated, Otter rerun). Two distances apart should remove it, not scored.", O),
"P3.2.3": ("test", "a 2.3 m row looks partly over the 2.1 m door top: an open door reads about 4 dB weaker than wall at 27 to 30 m (calculated, Mole), a weak sign that is not scored on a file.", "sim/lab/mole_far_calc.py"),
"P3.2.13": ("test", f"how deep a 0.5 m target is seen over the garden wall depends on the standing distance; at 20 m: from 4.5 m up only deeper than {s45:.1f} m, from 6 m deeper than {s6:.1f} m, at pole height not at all (calculated, straight lines).", S),
"P3.2.17": ("test", f"along the line of sight 1 mm is {PHASE_MM:.1f} degrees of phase at 3.2 GHz; a height error counts by the sine of the look angle: 1 cm of height moves the path 0.1 cm at 5 degrees and 0.9 cm at 63 degrees down (calculated).", S),
"P3.3.8": ("hardware", "a small ground car outside the garden wall: no 20 m number of my own; log its bumps with an accelerometer on a real street.", "docs/debate/agents/FAR.md"),
"P3.3.14": ("ruled out", f"a second distance leaves the garden-wall copy at the same depth, 2.49 m on G502 west (-39 dB, simulated); it can only move what lies behind the man.", C),
"P3.4.2": ("test", "phone tracking drifts about 2 cm per second (benchmark seen as a search summary), 20 times the 1 mm need at 22 m as at 1 m; use it for rough place only.", "https://www.ncbi.nlm.nih.gov/pmc/articles/PMC9785098/"),
})
