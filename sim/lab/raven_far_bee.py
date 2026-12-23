"""Bee's second look, six rows."""
import sys as _s; _s.exit("REFUSED: old row text, would overwrite later fixes in raven/items.md (guard, audit 2)")
import sys; sys.path[:0] = ["sim/lab"]; from raven_far_lib import emit
copy = "from a 2.3 and 2.8 m pole the garden-wall copy is still in the data: at the garden depth 2.49 m, lanes with no wall read -39 dB against the face (above the -34 limit of rule B in 47 %, west; front -54 dB and 10 %, simulated). Rule C draws none of it only because it does not look within 0.25 m of that depth, so that strip is unseen"
chk = "sim/lab/raven_copy_check.py (docs/debate/agents/raven/copy_check.txt)"
person = "a person 5 m inside, with the 25 dB of a garden wall in the line, is about 8 dB under noise at 1 microwatt and about 38 dB over it at 25 mW in 120 s (calculated); no detection rate is claimed"
emit({
 "P2.7.4": ("test", copy + ". From 4.5 and 6.0 m it reads -48 dB (west), but walls on the ground also fall about 26 dB at drone height while the copy falls 9, so height does not tell copy from wall.", chk),
 "P2.9.1": ("test", copy + ". Masking the known depth hides it and any real wall there; a higher antenna is not shown to help (copy falls 9 dB, ground walls about 26 dB); no weakening target is set.", chk),
 "P2.9.4": ("test", person + ".", "sim/lab/otter_far_rows.py; sim/lab/raven_far_fix.py"),
 "P2.9.11": ("test", copy + "; average removal is not tried against this copy, and at 1 m it showed 0 percent with 6 mm errors and a 10 dB screen at 0.20 wrong or less (0.52 at 0.50 wrong).", chk + "; docs/debate/agents/raven/results.txt"),
 "P3.1.3": ("test", "1 m is not the setup (house face 22.5 m away); " + person + ". The legal power class at 20 m is not checked by me.", "sim/lab/otter_far_rows.py; sim/lab/raven_far_fix.py"),
 "P3.1.16": ("test", "things behind the man copy into the house by way of our wall with ONE front to back, two equal paths added: a block wall 3 m behind -24 dB, a car side -15 dB, a metal plate 45 by 40 cm at 2 m -15 dB, at front to back 20 dB; 20 dB lower at 40 dB (calculated, Otter rerun). Two distances apart should remove it, not scored.", "sim/lab/otter_far_rows.py"),
})
