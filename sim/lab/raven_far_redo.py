"""My 8 rows of redo_20m.txt: one number with its status each."""
import sys as _s; _s.exit("REFUSED: old row text, would overwrite later fixes in raven/items.md (guard, audit 2)")
import sys; sys.path[:0] = ["sim/lab"]; from raven_far_lib import emit
rk = "sim/lab/raven_rank3.py (docs/debate/agents/crane/auto/raw_hollow_G502_west_far20_pole_aim.rank3.txt)"
cp = "sim/lab/raven_copy_check.py (docs/debate/agents/raven/copy_check.txt)"
emit({
 "P2.7.6": ("test", "the garden-wall copy reads -39 dB against the face on the west side (simulated). A photo or laser model of the outside is not built or scored; rule C only skips the copy's depth, which also hides a real wall there.", cp),
 "P2.8.1": ("test", "subtraction by strength from an outside model is not redone. A removal that needs no model cuts false wall on G502 west from 31.0 to 10.0 m at -40 dB with 16.1 m true both times (simulated, practice house).", rk),
 "P2.8.9": ("test", "two men see the garden-wall copy at the same depth, -39 dB (simulated, one scan), so agreeing is no proof; moving the second man to catch things behind us (0.5 m for 0.5 m, calculated) is not scored.", cp),
 "P2.9.6": ("test", "the antenna alone cannot reject the garden-wall copy, which comes from the front. Against things behind, the listed antenna has about 17 dB front to back (maker's plot, straight back only).", "docs/debate/agents/raven/remove_far.md"),
 "P2.10.14": ("test", "neither a phone photo model nor a perfect outside model is tried; the copy it would have to remove reads -39 dB against the face on the west side (simulated).", cp),
 "P3.2.2": ("test", "a row at 1.2 m looks through the garden wall, about 25 dB assumed; no chest row is scored from there and the door dips found at 1 m are not carried over.", "sim/lab/raven_far_p3.py; sim/lab/raven_far.py"),
 "P3.2.3": ("test", "from a 2.3 m row an open door reads about 4 dB weaker than wall at 27 to 30 m (calculated, Mole); not scored on a traced scan.", "sim/lab/mole_far_calc.py"),
 "P3.2.11": ("test", "a straight ray clears the garden wall only above 1.96 m at the wall itself (geometry), so door heads and table tops are behind it from low rows; no height between them is scored.", "sim/lab/raven_far_p3.py; sim/lab/raven_far.py"),
})
