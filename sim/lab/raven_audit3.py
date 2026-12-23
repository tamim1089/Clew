"""Last audit round, four rows."""
p = "docs/debate/agents/raven/items.md"; cc = "sim/lab/raven_copy_check.py (docs/debate/agents/raven/copy_check_aim.txt)"
R = {
 "P2.9.19": ("test", "20 m: what is left of the garden-wall copy after the best two removal methods is not computed; before any removal it reads -28 dB (west) and -22 dB (front) against the face, middle lane (simulated, aimed scans). Sum needed: the level at the garden depth after two methods together, on both sides.", cc),
 "P2.9.7": ("test", "20 m: a curtain behind the antennas cannot touch the garden-wall copy, which arrives from the front (geometry; -28 dB west and -22 dB front, simulated). How many dB it takes off the copies of things behind us is not calculated or measured. Settle: that sum for the curtain against the rear lobe, or one pass with and without it.", cc),
 "P3.3.17": ("test", "In a made-up house run for a 1 m setup, echo-only correction kept people up to about 1 mm of sway at a cost of about a third of their power and failed from 2 mm (simulated, no edges). It is not tested at 20 m. Settle: the same shake run at 20 m with 1 and 2 mm.", "docs/handover/parts/people.md"),
 "P2.10.17": ("solved", "20 m: the moved wall control is run and is not zero everywhere: with walls moved 2.5 m, rule C at -32 dB on the aimed G502 scans shows 0 percent on the front (0.0 of 23.7 m) and 6 percent on the west (2.1 of 36.9 m) (simulated).", "docs/debate/agents/crane/auto/raw_hollow_G502_front_far20_pole_aim.rank3.txt; docs/debate/agents/crane/auto/raw_hollow_G502_west_far20_pole_aim.rank3.txt"),
}
L = open(p).read().split("\n")
for i, l in enumerate(L):
    k = l.split(" | ")[0]
    if k in R: L[i] = " | ".join((k,) + R.pop(k))
assert not R, list(R)
open(p, "w").write("\n".join(L))
