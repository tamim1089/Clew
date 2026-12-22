"""Do aimed rays (sim/aim_rays.py) cure the ray luck? Badger's check (badger_far_check.py) again with AIM=0.9, his pass lines unchanged: two seeds and twice the rays differ by 22 dB or more under the loudest inner echo in every metre of depth.
Prediction before the run (23:26): seed 43 and 16e6 rays move from -5 to at least -15 dB at 8 to 10 m; kept paths rise from 12,800 to 2 to 5 times that; the plain wall stays within 0.1 dB of -0.02.
  AIM=0.9 python3 -u sim/lab/claude_aim_check.py   -> /content/neon_out/aim_check.txt, .npz. Simulated."""
import os
assert os.environ.get("AIM"), "set AIM"
HERE = os.path.dirname(os.path.abspath(__file__)); s = open(os.path.join(HERE, "badger_far_check.py")).read()
def put(a, b):
    global s; assert s.count(a) == 1, (s.count(a), a); s = s.replace(a, b)
put('SAVE = "/content/neon_out/badger_far_check"', f'SAVE = "/content/neon_out/{os.environ.get("AIM_OUT", "aim_check")}"')
put('("4e6 rays", 42, 2**27, 4_000_000),', '')
put('("table 2^28", 42, 2**28, 8_000_000), ', '')
exec(compile(s, os.path.join(HERE, "badger_far_check.py"), "exec"), dict(__name__="__main__", __file__=os.path.join(HERE, "badger_far_check.py")))
