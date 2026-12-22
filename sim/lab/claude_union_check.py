"""Does tracing each window several times with other random numbers and joining the paths (UNION in sim/walk_hollow.py, turn() in sim/aim_rays.py) cure the ray luck from 20 m?
Badger's check (badger_far_check.py), his pass lines unchanged: 22 dB or more under the loudest inner echo in every metre of depth = pass, under 13 = wrong scan, between = marginal. Pole window and the plain wall only.
Base = 4 turns from seed 42. Against it: 4 other turns, 3 others, 2 others, 1 other.
Prediction before the run (23:33): 4 turns against 4 others: worst metre -20 dB; 3: -17; 2: -14; 1: -9. The plain wall stays within 0.1 dB of -0.02.
  AIM=0.9 UNION=4 python3 -u sim/lab/claude_union_check.py   -> /content/neon_out/union_check.txt, .npz. Simulated."""
import os
assert os.environ.get("AIM") and os.environ.get("UNION") == "4", "set AIM and UNION=4"
HERE = os.path.dirname(os.path.abspath(__file__)); s = open(os.path.join(HERE, "badger_far_check.py")).read(); R = os.environ.get("CHECK_RAYS", "8_000_000")
def put(a, b):
    global s; assert s.count(a) == 1, (s.count(a), a); s = s.replace(a, b)
i, j = s.index("RUNS = ["), s.index("Z = np.arange(-.3"); s = s[:i] + f'RUNS = [("base", 42, 2**27, {R}), ("4 others", 43, 2**27, {R}), ("3 others", 44, 2**27, {R}), ("2 others", 45, 2**27, {R}), ("1 other", 46, 2**27, {R})]\nTURNS = {{"3 others": 3, "2 others": 2, "1 other": 1}}\n' + s[j:]
put('SAVE = "/content/neon_out/badger_far_check"', f'SAVE = "/content/neon_out/{os.environ.get("AIM_OUT", "union_check")}"')
put(', ("drone", (8.0,), 6.7)]', ']')
put("K.SEED, K.SPEC_TABLE = seed, table; K.PATH_COUNT.clear()", "K.SEED, K.SPEC_TABLE, K.UNION = seed, table, TURNS.get(name, 4); K.PATH_COUNT.clear()")
exec(compile(s, os.path.join(HERE, "badger_far_check.py"), "exec"), dict(__name__="__main__", __file__=os.path.join(HERE, "badger_far_check.py")))
