"""Does walk.short_bounces(True) (paths with a piece under 1 cm between two bounces are kept) change one-way links to bodies and the image peak of a body? One place, every call traced off, on, off again (repeat noise). Edge factor on in all three. Simulated.
Usage: VILLA=G501 PSIDE=back Q=7.5 ... python people_v4_short.py <out.npz>"""
import os, sys, time, numpy as np, people_v4_paths as P4, sionna.rt as RT, fast_sum, hollow_rims as X
W, V, PA = P4.W, P4.V, P4.PA; side, q0 = os.environ.get("PSIDE", "back"), float(os.environ.get("Q", 7.5)); F = np.asarray(W.FREQS); P = (P4.few(P4.spots(0)) if "NSPOT" in os.environ else P4.spots(0))[:int(os.environ.get("NS", 999))]; B = [(x, y, z, "p") for z in (1.2, .2) for x, y in P]
os.environ["VILLA"] += f"_tones{os.getpid()}"; xml, objs = W.build("A_bnd"); W.PANEL_W = 99.0; W.COUPLING_RESIDUAL_DB = -400.0; keep, n = RT.PlanarArray, [0]
def arr(**k): n[0] += 1; return keep(**(dict(k, pattern="iso", polarization="V") if n[0] % 2 == 0 else k))
RT.PlanarArray = arr; W.YAW_DEG = PA.A.YAW[side]; ant = np.concatenate([P4.ants(side, q0, z) for z in PA.ZA]); G = np.zeros((3, 16, len(B), len(F)), complex); N = np.zeros((3, 16, len(B)), int)
X.switch_H(W, True); cur = {}
def keep_(m, a, tau, f, fc, *k):
    v, on = X.edge_tones(a, tau, f, fc, m, X._H["sums"]); G[cur["s"], cur["j"], cur["b"] + np.asarray(v)] = np.asarray(on).reshape(len(v), -1); u, c = np.unique(m, return_counts=True); N[cur["s"], cur["j"], cur["b"] + u] = c; return v, on
fast_sum.tone_sums = keep_; t0 = time.time()
for j in {'0': range(8), '1': range(8, 16)}.get(os.environ.get('ROW'), range(16)):          # ROW=0 upper row of antennas only, 1 lower
    for b0 in range(0, len(B), 16):
        for s_ in range(3): W.short_bounces(s_ == 1); cur.update(s=s_, j=j, b=b0); P4.window(xml, objs, [(*ant[j], "p")], B[b0:b0 + 16], n)
print(f"rays {os.environ['RAYS']}, {time.time() - t0:.0f} s; paths off, on, off again {N.sum((1, 2)).tolist()}"); np.savez_compressed(sys.argv[1], G=G.astype(np.complex64), N=N, ant=ant, P=P, switches=P4.switches())
db = lambda x: 10 * np.log10(np.maximum(x, 1e-30)); ok = (np.abs(G) > 0).any(-1).all(0); lv = db((np.abs(G) ** 2).mean(-1)); q = lambda x: np.quantile(x, [.05, .5, .95]).round(3).tolist()
def say(nm, x): print(f"{nm:52s} {x.size:5d} | change dB 5 50 95 % {q(x)} | largest {np.abs(x).max():.2f} | within 1 dB {np.mean(np.abs(x) < 1):.3f}")
say("link, on against off", (lv[1] - lv[0])[ok]); say("link, off again against off (repeat noise)", (lv[2] - lv[0])[ok])
g = np.arange(-1, 1.01, .05); gx, gy = (v.ravel() for v in np.meshgrid(g, g)); win = np.hanning(len(F)); K = 2j * np.pi * F / 299792458.0; pk = []
for b in range(len(B)):
    for z in (0, 8):
        if not ok[z:z + 8, b].all(): continue
        Y = np.c_[B[b][0] + gx, B[b][1] + gy, np.full(len(gx), B[b][2])]; E = [np.exp(np.linalg.norm(Y - ant[z + j], axis=1)[:, None] * K) for j in range(8)]; pk.append([db(np.abs((sum(G[s, z + i, b] * E[i] for i in (0, 2, 5, 7)) * sum(G[s, z + j, b] * E[j] for j in (1, 3, 4, 6)) * win).sum(1)) ** 2).max() for s in range(3)])
pk = np.array(pk); say("image peak of a body, on against off", pk[:, 1] - pk[:, 0]); say("image peak, off again against off", pk[:, 2] - pk[:, 0])
