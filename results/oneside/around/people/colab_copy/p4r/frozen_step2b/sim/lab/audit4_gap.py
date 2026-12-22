"""around.py with the plot walls GAP m from the house in place of 2.0 m (the walk stays 1.8 m from the house). Simulated. Everything else, also the neighbour-free yard, is the same.
Usage: GAP=2.5 OUTX=_gap2.5 VILLA=G113 HARD=1 python audit4_gap.py west"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); g = float(os.environ["GAP"]); s = open(os.path.join(HERE, "around.py")).read()
for a, b in (('name="plot_w", axis="y", at=-2.0', f'name="plot_w", axis="y", at=-{g}'), ('name="plot_e", axis="y", at=W + 2', f'name="plot_e", axis="y", at=W + {g}'), ('name="plot_b", axis="x", at=DEPTH + 2', f'name="plot_b", axis="x", at=DEPTH + {g}')):
    assert s.count(a) == 1, a; s = s.replace(a, b)
sys.argv = ["around.py", "trace", sys.argv[1]]; exec(compile(s, os.path.join(HERE, "around.py"), "exec"))
