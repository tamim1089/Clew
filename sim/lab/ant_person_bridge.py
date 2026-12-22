"""Why .53, .29 and .23 differ: Wolf's code (wolf_far.py, unchanged) with listening time and number of sides moved step by step towards Gecko's. Calculated."""
import io, contextlib, runpy, sys
with contextlib.redirect_stdout(io.StringIO()): g = runpy.run_path("sim/lab/wolf_far.py")
g["SIDES"]["four sides"] = [0, 1, 2, 3]
for cfg, T in (("two, opposite sides", 8), ("two, opposite sides", 16), ("two, opposite sides", 32), ("four sides", 16)):
    print(f"{cfg}, {T} min on each side ({T * len(g['SIDES'][cfg])} min in all):", "standing %.2f sitting %.2f lying %.2f" % tuple(g["found"](k, cfg, T, 46, -25) for k in ("standing", "sitting", "lying")))
