"""Seal, rows settled from stored numbers and sums. Calculated from measured times (docs/debate/mass/LEVERS.md) and the tracer checks in docs/handover/parts/simulator_and_realism.md."""
C = 299792458.
# P8.9.1 LEVERS.md: new program 2 min a side after 2.5 min (248 s first house) of start-up. Worst case: every side pays the longest start-up
t = 4 * (248 + 120) / 60; print(f"P8.9.1 | four sides, each with 248 s start-up and 120 s scan: {t:.0f} min (kill over 55) | {'KILLED' if t > 55 else 'passed'}")
# P8.9.6 a raw echo can be filled in between places only if they stand closer than a quarter wavelength (two-way path)
q = C / 4.8e9 / 4; print(f"P8.9.6 | quarter wavelength at 4.8 GHz {100 * q:.1f} cm, places to fill from stand 40 cm apart: {0.4 / q:.0f} times too far (kill over 5) | KILLED")
# P8.8.16 our own full-field code against the tracer, dB off: wall end 1.0, window front 4.7, wooden box corner 10
d = dict(wall_end=1.0, window_front=4.7, box_corner=10.0); print(f"P8.8.16 | {d} dB (kill over 3) | {'KILLED' if max(d.values()) > 3 else 'passed'}")
# P8.9.6 the same if nothing arrives more than 35 degrees off the beam
import math; q35 = q / math.sin(math.radians(35)); print(f"P8.9.6 | at most 35 degrees off the beam: {100 * q35:.1f} cm, places 40 cm apart are {0.4 / q35:.0f} times too far")
