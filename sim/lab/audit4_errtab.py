"""Table of the error levels, always on the villas that have every level (paired). Simulated. Usage: python audit4_errtab.py <folder> [levels]"""
import sys, glob, json, re, numpy as np
F = sys.argv[1]; LV = sys.argv[2].split(",") if len(sys.argv) > 2 else ["c0", "c1", "c2", "c3", "d1", "n6"]; N = dict(c0="no error", c1="1 cm rms", c2="2 cm rms", c3="3 cm rms", d1="1 cm rms + 5 mm per m drift", n6="6 dB more noise")
for t in ("street", "nostreet"):
    Q = {}
    for f in glob.glob(f"{F}/*_{t}.npz"): v, l, u = f.split("/")[-1][:-4].split("_"); m = json.loads(str(np.load(f)["meta"])); Q[(l, v)] = [sum(m["S"][a][i] for a in "xy") for i in range(4)] + m["tr"][2:] + m["tq"][2:]
    V = sorted(v for v in {k[1] for k in Q} if all((l, v) in Q for l in LV)); print("clean street map kept" if t == "street" else "no street map at all", "|", len(V), "villas:", " ".join(V))
    if not V: continue
    b = np.array([Q[("c0", v)] for v in V])
    for l in LV: s = np.array([Q[(l, v)] for v in V]); d = s[:, 0] / s[:, 1] - b[:, 0] / b[:, 1]; print(f"  {N[l]:28s} shown {np.mean(s[:,0]/s[:,1]):.3f} (change {d.mean():+.3f}, worst villa {d.min():+.2f})  false marks {s[:,2].sum()/max(s[:,3].sum(),1):.3f}  wrong {s[:,5].sum():5.1f} of {s[:,4].sum():5.1f} m, after tidy {s[:,7].sum():5.1f} m | per villa {(s[:,0]/s[:,1]).round(2).tolist()}")
