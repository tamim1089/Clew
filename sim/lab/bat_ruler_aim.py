"""Bat: the frozen ruler (bat_ruler.py) on any far pole scan: only the file name changes and the two windows move to the scan's own distance. Usage: python bat_ruler_aim.py <far20 npz>"""
import sys, numpy as np
f = sys.argv[1]; dist = float(np.load(f)["dist"]); P = 299792458.0 / 8e6; wall = (2 * dist) % P; garden = (2 * 20.0) % P
src = open("sim/lab/bat_ruler.py").read()
for a, b in (("results/neon/raw_hollow_G502_front_far20_pole.npz", f), ("front=gate(5.6, 6.8), garden=gate(2.0, 3.1)", f"front=gate({wall - .57:.2f}, {wall + .63:.2f}), garden=gate({garden - .53:.2f}, {garden + .57:.2f})")):
    assert src.count(a) == 1; src = src.replace(a, b)
print(f"{f} | distance {dist:.2f} m | scanned wall window {wall - .57:.2f} to {wall + .63:.2f} m, garden {garden - .53:.2f} to {garden + .57:.2f} m of folded path", flush=True)
exec(compile(src, "bat_ruler", "exec"), {"__name__": "__main__"})
