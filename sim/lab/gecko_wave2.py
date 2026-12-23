"""Gecko wave 2: depth step c/(2B) for the two bands, and peak memory of one wall scorer run (seen houses)."""
import subprocess, resource, time
for name, lo, hi in (("1.6 to 4.8 GHz", 1.6e9, 4.8e9), ("0.5 to 1.5 GHz", 0.5e9, 1.5e9)):
    print(f"{name}: depth step {299792458 / (2 * (hi - lo)) * 100:.1f} cm (calculated)")
t = time.time()
r = subprocess.run([".venv/bin/python", "sim/lab/claude_honest_lines.py"], capture_output=True, text=True, timeout=70)
print(f"claude_honest_lines.py: exit {r.returncode}, {time.time() - t:.0f} s, peak {resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss / 1e6:.2f} GB (measured)")
