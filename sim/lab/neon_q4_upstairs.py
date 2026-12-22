"""Q4: Upper floor (Floor 1, z=3.5..7.0 m) from a drone at a=1.0 m, fb=40 dB, HOLLOW=1.
Tests both z=(4.0, 4.3) m (below coated windows, hits doors & beds) and z=(5.9, 6.2) m
(above every window & doorway, below roof beam/ducts, 4 m above garden wall!)
for both no_ext_bound (screened) and none (unscreened, with 7 m tall neighbour).
"""
import os, sys, time
sys.path[:0] = ["sim", "sim/lab"]
from neon_hood_test import trace_hood_side

if __name__ == "__main__":
    villa = sys.argv[1] if len(sys.argv) > 1 else "G502"
    rows = ((4.0, 4.3), (5.9, 6.2))
    for side in ("west", "east"):
        for mode, tag in (("no_ext_bound", "up_d100_noext_fb40"), ("none", "up_d100_none_fb40")):
            trace_hood_side(villa, side, dist_m=1.0, fb_db=40.0, rays=2000000,
                            rows_list=rows, tag_extra=tag, mode=mode)
