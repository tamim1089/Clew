"""Second cure for the ray luck from 20 m, after union_check2 failed (23:43): EVEN=1 (sim/aim_rays.py: a ray that looks for paths bounces or passes with equal chance) and repeats taken out directly after joining (fast_sum.drop_repeats).
Badger's check, his pass lines unchanged (22 dB or more under the loudest inner echo in every metre = pass, under 13 = wrong scan). Pole window and the plain wall.
Base = 2 turns from seed 42. Against it: 2 other turns, 1 other turn, 3 others.
Prediction before the run (23:50): face -40 dB or better again (it was +2); 2 turns against 2 others: worst metre -20 dB; 1: -15; 3: -21. Plain wall within 0.1 dB of -0.02.
  AIM=0.9 UNION=2 EVEN=1 python3 -u sim/lab/claude_even_check.py   -> /content/neon_out/even_check.txt, .npz. Simulated."""
import os
assert os.environ.get("AIM") and os.environ.get("UNION") == "2" and os.environ.get("EVEN") == "1", "set AIM, UNION=2, EVEN=1"
HERE = os.path.dirname(os.path.abspath(__file__)); s = open(os.path.join(HERE, "badger_far_check.py")).read(); R = os.environ.get("CHECK_RAYS", "8_000_000")
def put(a, b):
    global s; assert s.count(a) == 1, (s.count(a), a); s = s.replace(a, b)
i, j = s.index("RUNS = ["), s.index("Z = np.arange(-.3"); s = s[:i] + f'RUNS = [("base", 42, 2**27, {R}), ("2 others", 43, 2**27, {R}), ("1 other", 44, 2**27, {R}), ("3 others", 45, 2**27, {R})]\nTURNS = {{"1 other": 1, "3 others": 3}}\n' + s[j:]
put('SAVE = "/content/neon_out/badger_far_check"', f'SAVE = "/content/neon_out/{os.environ.get("AIM_OUT", "even_check")}"')
if os.environ.get("DRONE") != "1": put(', ("drone", (8.0,), 6.7)]', ']')
put("K.SEED, K.SPEC_TABLE = seed, table; K.PATH_COUNT.clear()", "K.SEED, K.SPEC_TABLE, K.UNION = seed, table, TURNS.get(name, 2); K.PATH_COUNT.clear()")
exec(compile(s, os.path.join(HERE, "badger_far_check.py"), "exec"), dict(__name__="__main__", __file__=os.path.join(HERE, "badger_far_check.py")))
