"""Table and verdict from edge_rule.py files. Usage: python edge_rule_sum.py <folder>"""
import sys, glob, json, numpy as np
W = [q for f in sorted(glob.glob(sys.argv[1] + "/rule_walls_*.json")) for q in json.load(open(f))]; D = [q for f in sorted(glob.glob(sys.argv[1] + "/rule_doors_*.json")) for q in json.load(open(f))]
m = lambda v: 10 * np.log10(np.mean(10 ** (np.array(v) / 10), 0)); s = lambda v: "".join(f"{x:7.1f}" for x in v)
for g in ("window", "plain wall"):
    r = [q for q in W if q["group"] == g]
    if r:
        e, a, b = (m([q[k] for q in r]) for k in ("echo", "seed", "slab")); A, B = (np.array([q[k] for q in r]) for k in ("seed", "slab")); print(f"{g}, {len(r)} places, dB under the outer wall echo, 0.5-2, 2-4, 4-7, 7-10 m (power mean)\n  echo {s(e)}\n  seed {s(a)}\n  slab {s(b)}\n  slab minus seed, middle over places {s(np.median(B - A, 0))} | places where slab > seed {(B > A).sum(0).tolist()}\n  -> {'PASSES the rule for a restart' if (b > a)[:3].any() else 'below the seed difference at every depth to 7 m'}")
for name, k, c in (("leaf, straight on", "face", True), ("rim of shut door (leaf and jamb)", "rim", True), ("jamb of open door", "rim", False)):
    r = [q for q in D if q["shut"] == c]
    if r:
        x = np.array([[abs(q[k]["slab"] - q[k]["lib"]), abs(q[k]["seed"] - q[k]["lib"])] for q in r]); print(f"{name}: {len(r)} places, absolute change: slab middle {np.median(x[:, 0]):.1f} dB, over 3 dB in {(x[:, 0] > 3).sum()} | seed middle {np.median(x[:, 1]):.1f} dB, over 3 dB in {(x[:, 1] > 3).sum()}  -> {'PASSES' if np.median(x[:, 0]) > 2 or np.mean(x[:, 0] > 3) > .25 else 'below the rule'}")
