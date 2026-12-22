"""Loss once through a plastered 20 cm hollow block against its share of concrete (calculated, straight on, all arrivals, dry, 1.6 to 4.8 GHz). Material, plaster and shell ranges as sim/hollow.py; only the web width differs."""
import sys; sys.path[:0] = ["sim", "sim/lab"]; import numpy as np, block_shape as B
R = dict(eps=(5.2, 6.5), loss=(.045, .07), pe=(3.5, 5.), pl=(.010, .020), shell=(.028, .042), per=(.13, .20))
def loss(L, per): return -np.mean([20 * np.log10(abs(B.layers([(t, [(w, e(f)) for w, e in c]) for t, c in L], f, per, N=6)[1])) for f in np.arange(1.6e9, 4.81e9, .1e9)])
if __name__ == "__main__":
    for name in ("webs as sim/hollow.py, 28 to 42 mm", "concrete share 0.60 to 0.65"):
        r = np.random.default_rng(1222); o = []
        for _ in range(24):
            p = {k: float(r.uniform(*v)) for k, v in R.items()}; web, s = float(r.uniform(.028, .042)), float(r.uniform(.60, .65)); a = 2 * p["shell"] / (.2 - 0)
            if name[0] == "c": web = (s - a) / (1 - a) * p["per"]
            o.append((a + (1 - a) * web / p["per"], loss(B.hollow(p["shell"], web, p["per"], p["pl"], B.eps(p["eps"], p["loss"]), B.eps(p["pe"], .03), .2), p["per"])))
        o = np.array(o); print(f"{name:38s} 24 blocks: concrete share {o[:, 0].min():.2f} to {o[:, 0].max():.2f}, middle {np.median(o[:, 0]):.2f} | loss middle {np.median(o[:, 1]):.1f} dB, from {o[:, 1].min():.1f} to {o[:, 1].max():.1f}", flush=True)
