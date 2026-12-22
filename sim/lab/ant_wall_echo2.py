"""(1) Roof edge (top of the face, 7 m): depth of its echo, straight there and back, or one leg by way of the ground; against the even file's peaks. (2) G503 outer block alone against the G503 front file. Calculated."""
import os, io, contextlib, sys, numpy as np
a = 22.49; direct = lambda h: np.hypot(a, 7 - h) - a; ground = lambda h: np.hypot(a, 7 + h) - a
for t, r in ((2.3, 2.3), (2.3, 2.8), (2.8, 2.3), (2.8, 2.8)):
    print(f"tx {t} rx {r} m: roof edge straight {(direct(t) + direct(r)) / 2:.2f} m; out by ground back straight {(ground(t) + direct(r)) / 2:.2f} m, or the other way {(direct(t) + ground(r)) / 2:.2f} m")
os.environ.update(HARD="1", VILLA="G503", SIDE="front"); sys.path[:0] = ["sim/lab", "sim"]
with contextlib.redirect_stdout(io.StringIO()):
    g = {}; exec(open("sim/lab/ant_ridge.py").read().split("for side in")[0].replace('VILLA="G502", SIDE="west"', 'VILLA="G503", SIDE="front"').replace('H.draw("out", "G502"', 'H.draw("out", "G503"'), g)
r = np.abs(g["R"]); D = np.round(np.arange(.30, 1.301, .05), 2); v = 20 * np.log10(np.interp(D, np.arange(2000) * g["dd"], r[:2000]) / r.max())
print("G503 outer block alone, calculated, 0.30 to 1.30 m:", " ".join(f"{x:.0f}" for x in v))
