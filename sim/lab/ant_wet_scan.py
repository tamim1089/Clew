"""neon_hood_test.py unchanged, with every hollow block and its render made damp: permittivity x DAMP_K (default 1.5), loss tangent + DAMP_TAN (default 0.05). ASSUMED values, a harsh case.
Note: rewrites data/.../hollow_<villa>_hollow.npz (the block table cache); the next dry run rebuilds it (50 s). Run: python3 -u sim/lab/ant_wet_scan.py G503 west 1.0 40 d100_wet_fb40 no_ext_bound
  20 m: FAR=1 ROWS=2.3,2.8 ... ant_wet_scan.py G503 west 20 far20_pole_wet (same arguments as claude_far_card.py)
  ... ant_wet_scan.py check   (no tracing: prints the dry and damp block of G503)"""
import os, sys, runpy
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.dirname(here), here]
k, dt = float(os.environ.get("DAMP_K", "1.5")), float(os.environ.get("DAMP_TAN", "0.05"))
def patch():
    import hollow as H
    dry = dict(H.RANGE); H.RANGE.update(eps=tuple(x * k for x in dry["eps"]), plaster_eps=tuple(x * k for x in dry["plaster_eps"]), loss=tuple(x + dt for x in dry["loss"])); return H, dry
if sys.argv[1] == "check":
    os.environ.update(HARD="1", VILLA="G503", SIDE="west"); import hollow as H
    a = H.draw("out", "G503", 0.)[1]; patch(); b = H.draw("out", "G503", 0.)[1]; print({x: (round(a[x], 3), round(b[x], 3)) for x in ("eps", "loss", "plaster_eps", "shell", "period")})
else:
    os.environ.setdefault("HARD", "1"); os.environ.setdefault("VILLA", sys.argv[1]); os.environ.setdefault("SIDE", sys.argv[2])
    patch(); runpy.run_path(os.path.join(here, "claude_far_card.py" if os.environ.get("FAR") == "1" else "neon_hood_test.py"), run_name="__main__")
