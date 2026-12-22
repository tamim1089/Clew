"""Which way should the searching rays go? Badger's check on the pole window (G502 west, 20 m outside the garden wall), two turns per run, seeds 42 and 43 for each of two ways:
  mix  turn 0 lets 0.8 of the rays through at a surface, turn 1 half of them
  p80  0.8 in both turns, as in every villa scan since 09:05 (so: does the clean joining alone do it?)
Before (even_check, 0.5 in both turns): two runs differ by -36 dB under the face at 9 m, -42 to -44 at 6 to 7 m.
Prediction (23:55): mix -40 dB at 9 m and -42 at 6 to 7 m; p80 -38 at 9 m and -33 at 6 to 7 m (corner chains missed). The way with the lower worst metre is taken for all far scans.
  AIM=0.9 UNION=2 python3 -u sim/lab/claude_share_check.py  -> /content/neon_out/share_check.txt, .npz. Simulated."""
import os
assert os.environ.get("AIM") and os.environ.get("UNION") == "2" and not os.environ.get("EVEN"), "set AIM and UNION=2, leave EVEN out"
HERE = os.path.dirname(os.path.abspath(__file__)); s = open(os.path.join(HERE, "badger_far_check.py")).read(); R = os.environ.get("CHECK_RAYS", "8_000_000")
def put(a, b):
    global s; assert s.count(a) == 1, (s.count(a), a); s = s.replace(a, b)
i, j = s.index("RUNS = ["), s.index("Z = np.arange(-.3"); s = s[:i] + f'RUNS = [("base", 42, 2**27, {R}), ("mix 43", 43, 2**27, {R}), ("p80 42", 42, 2**27, {R}), ("p80 43", 43, 2**27, {R})]\n' + s[j:]
put('SAVE = "/content/neon_out/badger_far_check"', 'SAVE = "/content/neon_out/share_check"')
put('T = [("facade", (2.3, 2.8), 3.1), ("pole", (2.3, 2.8), 6.7), ("drone", (8.0,), 6.7)]', 'T = [("pole", (2.3, 2.8), 6.7)]')
put("K.SEED, K.SPEC_TABLE = seed, table; K.PATH_COUNT.clear()", "K.SEED, K.SPEC_TABLE = seed, table; import ray_share, aim_rays; aim_rays.shares([] if name.startswith('p80') else [.8, .5]); say(f'  {name}: shares {aim_rays.SHARES}, ray_share {ray_share.P}, turns {K.UNION}'); K.PATH_COUNT.clear()")
exec(compile(s, os.path.join(HERE, "badger_far_check.py"), "exec"), dict(__name__="__main__", __file__=os.path.join(HERE, "badger_far_check.py")))
