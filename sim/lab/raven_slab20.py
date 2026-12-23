"""Ant's 2D slab check (sim/lab/ant_fullwave.py, unchanged) run at the 20 m stand, antennas 0 to 4 m apart. Calculated."""
import sys
src = open("sim/lab/ant_fullwave.py").read().replace("for dist in (1.0, 3.0):", "for dist in (20.0,):").split('if __name__ == "__main__":')[0]
exec(src.replace("n=6000", "n=int(sys.argv[1])")); slab_check()
