"""Fewer places picked out of the stored 20 m scans (40 spots 0.4 m apart, poles 2.3 and 2.8 m), scored with crane_far_v4. Simulated, G502. Usage: <side> <name>"""
import os, sys; sys.path[:0] = ["sim", "sim/lab"]
side, name = sys.argv[1:3]; sys.argv = ["x", "-", side]
exec(open("sim/lab/raven_p1.py").read().split("if mode == \"mean\":")[0].replace("mode, side = sys.argv[1], sys.argv[2]", "mode = '-'"))
z = dict(np.load(src)); tx = z["tx"]; x = np.unique(np.round(tx[:, 0], 2)); i = np.searchsorted(x, np.round(tx[:, 0], 2)); h = np.round(tx[:, 2], 1); n = len(x)
keep = dict(all=np.ones(len(tx), bool), every2=i % 2 == 0, every4=i % 4 == 0, every8=i % 8 == 0, low=h == 2.3, high=h == 2.8, lowboth=(h == 2.3) & (np.round(z["rx"][:, 2], 1) == 2.3), highboth=(h == 2.8) & (np.round(z["rx"][:, 2], 1) == 2.8), middle=(i >= n // 4) & (i < 3 * n // 4), ends=(i < n // 4) | (i >= 3 * n // 4))[name]
for k in ("H_hollow", "tx", "rx"): z[k] = z[k][keep]
print(f"{side} {name:7s} {len(np.unique(i[keep]))} spots, {keep.sum()} pairs: {score(save(z, 'k'))[2]}", flush=True)
