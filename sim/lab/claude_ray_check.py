"""Do far fewer rays give the same picture? Same pole window as share_check (G502 west, 20 m outside the garden wall), two turns, 0.8 through in turn 0 and 0.5 in turn 1.
  8M 42, 8M 43 = as the far scans; 2M 42, 2M 43 and 1M 42 = a quarter and an eighth of the rays (all aimed at the house, about 31 times denser there than spread rays).
Pass line, set before the run: every 2M run differs from every 8M run by -38 dB or lower under the face at each metre from 1 to 10 m, or by no more than 1 dB above what 8M 42 and 8M 43 differ. Then the far scans go to 2M rays.
Prediction (00:12): 2M passes to 8 m and sits at -37 dB at 9 m; 1M fails with -33 at 9 m; a 2M window takes a third of the time of an 8M one.
  AIM=0.9 UNION=2 python3 -u sim/lab/claude_ray_check.py  -> /content/neon_out/ray_check.txt, .npz. Simulated."""
import os
assert os.environ.get("AIM") and os.environ.get("UNION") == "2" and not os.environ.get("EVEN"), "set AIM and UNION=2, leave EVEN out"
HERE = os.path.dirname(os.path.abspath(__file__)); s = open(os.path.join(HERE, "badger_far_check.py")).read()
def put(a, b):
    global s; assert s.count(a) == 1, (s.count(a), a); s = s.replace(a, b)
i, j = s.index("RUNS = ["), s.index("Z = np.arange(-.3"); s = s[:i] + 'RUNS = [("base", 42, 2**27, 8_000_000), ("8M 43", 43, 2**27, 8_000_000), ("2M 42", 42, 2**27, 2_000_000), ("2M 43", 43, 2**27, 2_000_000), ("1M 42", 42, 2**27, 1_000_000)]\n' + s[j:]
put('SAVE = "/content/neon_out/badger_far_check"', 'SAVE = "/content/neon_out/ray_check"')
put('T = [("facade", (2.3, 2.8), 3.1), ("pole", (2.3, 2.8), 6.7), ("drone", (8.0,), 6.7)]', 'T = [("pole", (2.3, 2.8), 6.7)]')
put("K.SEED, K.SPEC_TABLE = seed, table; K.PATH_COUNT.clear()", "K.SEED, K.SPEC_TABLE = seed, table; import ray_share, aim_rays; aim_rays.shares([.8, .5]); say(f'  {name}: shares {aim_rays.SHARES}, ray_share {ray_share.P}, turns {K.UNION}'); K.PATH_COUNT.clear()")
exec(compile(s, os.path.join(HERE, "badger_far_check.py"), "exec"), dict(__name__="__main__", __file__=os.path.join(HERE, "badger_far_check.py")))
