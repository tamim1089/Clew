"""The practice house scanned from 20 m without its inner walls: how many metres does the frozen rule still draw? Every one is false. Limit for a pass: under 5 m a side. Simulated.
  python sim/lab/claude_noin_score.py results/neon/raw_hollow_G502_front_far20_pole_noin.npz [more files]"""
import sys, os, re; sys.path[:0] = ["sim", "sim/lab"]
h, s = re.search(r"raw_hollow_(\w+?)_(west|east|front|back)_", sys.argv[1]).groups(); os.environ.update(HARD="1", VILLA=h, SIDE=s)
import collections as C, crane_far_v3 as V3
T, R = V3.T, V3.R
for f in sys.argv[1:]:
    q = R.load(f); L = [round(float(T.from_face(q, p)), 1) for _, p in R.lines(q, "C") if not T.unseen_depth(q, T.from_face(q, p))]; n = len(L) * .1
    print(f"{q['h']} {q['side']} {q['kind']}: {n:.1f} m drawn, {'every metre false, ' + ('pass' if n < 5 else 'FAIL') if q['kind'].endswith('_noin') else 'house WITH inner walls, no verdict'}; by depth", {k: round(v * .1, 1) for k, v in sorted(C.Counter(L).items())})
