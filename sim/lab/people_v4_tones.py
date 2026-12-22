"""How much does the edge factor per tone (sim/hollow_rims.py, edge_tones) change one-way links to bodies and the image peak of a body? One place, every call traced once and summed with and without it. Simulated.
Usage: VILLA=G501 PSIDE=back Q=7.5 ... python people_v4_tones.py <out.npz>      NS=8 first spots only"""
import os, sys, time, numpy as np, people_v4_paths as P4, sionna.rt as RT, fast_sum, hollow_rims as X
W, V, PA = P4.W, P4.V, P4.PA; side, q0 = os.environ.get("PSIDE", "back"), float(os.environ.get("Q", 7.5)); F = np.asarray(W.FREQS); P = (P4.few(P4.spots(0)) if "NSPOT" in os.environ else P4.spots(0))[:int(os.environ.get("NS", 999))]; B = [(x, y, z, "p") for z in (1.2, .2) for x, y in P]
os.environ["VILLA"] += f"_tones{os.getpid()}"; xml, objs = W.build("A_bnd"); W.PANEL_W = 99.0; W.COUPLING_RESIDUAL_DB = -400.0; keep, n = RT.PlanarArray, [0]
def arr(**k): n[0] += 1; return keep(**(dict(k, pattern="iso", polarization="V") if n[0] % 2 == 0 else k))
RT.PlanarArray = arr; W.YAW_DEG = PA.A.YAW[side]; ant = np.concatenate([P4.ants(side, q0, z) for z in PA.ZA]); G = np.zeros((2, 16, len(B), len(F)), complex); edge = np.zeros((16, len(B)))
X.switch_H(W, True); cur = {}
def both(m, a, tau, f, fc, *k):
    u, off = X._H["sums"](m, a, tau, f, fc, *k); v, on = X.edge_tones(a, tau, f, fc, m, X._H["sums"]); assert (np.asarray(u) == np.asarray(v)).all()
    for s, h in ((0, off), (1, on)): G[s, cur["j"], cur["b"] + np.asarray(u)] = np.asarray(h).reshape(len(u), -1)
    e = (X._H["paths"][0] == 8).any(0); w = (np.abs(a.reshape(-1, len(m)) if a.shape[-1] == len(m) else a.reshape(len(m), -1).T) ** 2).sum(0); edge[cur["j"], cur["b"] + np.asarray(u)] = np.bincount(m, w * e, len(B))[np.asarray(u)] / np.bincount(m, w, len(B))[np.asarray(u)]; return v, on
fast_sum.tone_sums = both; t0 = time.time()
for j in range(16):
    for b0 in range(0, len(B), 16): cur.update(j=j, b=b0); P4.window(xml, objs, [(*ant[j], "p")], B[b0:b0 + 16], n)
print("traced", f"{time.time() - t0:.0f} s; edges {X.COUNT}"); np.savez_compressed(sys.argv[1], G=G.astype(np.complex64), edge=edge, ant=ant, P=P, switches=P4.switches())
def walls(a, b):
    c = 0
    for w in V.WALLS:
        if not w["z"][0] < 1.1 < w["z"][1]: continue
        k = 1 if w["axis"] == "x" else 0; u, v = a[k] - w["at"], b[k] - w["at"]
        if u * v < 0: s = a[1 - k] + (b[1 - k] - a[1 - k]) * u / (u - v); c += w["a"] <= s <= w["b"]
    return max(c - 1, 0)
nw = np.array([walls(ant[3], b) for b in B]); db = lambda x: 10 * np.log10(np.maximum(x, 1e-30)); ok = (np.abs(G[0]) > 0).any(-1); lv = db((np.abs(G) ** 2).mean(-1)); d = lv[1] - lv[0]; like = np.abs((G[0].conj() * G[1]).sum(-1)) / np.maximum(np.linalg.norm(G[0], axis=-1) * np.linalg.norm(G[1], axis=-1), 1e-30); q = lambda x: np.quantile(x, [.05, .5, .95]).round(2).tolist()
def say(nm, x, m=None): x = x if m is None else x[m]; print(f"{nm:46s} {x.size:5d} | change dB 5 50 95 % {q(x)} | middle size {np.median(np.abs(x)):.2f} | within 1 dB {np.mean(np.abs(x) < 1):.3f}")
say("level of a link, whole band", d, ok)
for lo, hi, nm in ((0, 0, "outer wall only"), (1, 1, "+ 1 inner"), (2, 2, "+ 2 inner"), (3, 9, "+ 3 or more")):
    m = ok & ((nw >= lo) & (nw <= hi))[None]
    if m.any(): say("   " + nm, d, m)
for nm, s in (("lowest fifth of the band", slice(0, len(F) // 5)), ("highest fifth of the band", slice(-(len(F) // 5), None))): x = db((np.abs(G[..., s]) ** 2).mean(-1)); say(nm, x[1] - x[0], ok)
print("likeness of the band 5 50 %", np.quantile(like[ok], [.05, .5]).round(3).tolist(), "| share of the path power with an edge, middle", round(float(np.median(edge[ok])), 3))
# the detector's quantity: peak of the two-way image within 1 m of the body, Hann window over the tones, senders 0 2 5 7, receivers 1 3 4 6
g = np.arange(-1, 1.01, .05); gx, gy = (v.ravel() for v in np.meshgrid(g, g)); win = np.hanning(len(F)); K = 2j * np.pi * F / 299792458.0; pk = []; mv = []
for b in range(len(B)):
    for z in (0, 8):
        if not ok[z:z + 8, b].all(): continue
        Y = np.c_[B[b][0] + gx, B[b][1] + gy, np.full(len(gx), B[b][2])]; E = [np.exp(np.linalg.norm(Y - ant[z + j], axis=1)[:, None] * K) for j in range(8)]; r = [np.abs((sum(G[s, z + i, b] * E[i] for i in (0, 2, 5, 7)) * sum(G[s, z + j, b] * E[j] for j in (1, 3, 4, 6)) * win).sum(1)) ** 2 for s in (0, 1)]; i0, i1 = r[0].argmax(), r[1].argmax(); pk.append((b, db(r[1][i1]) - db(r[0][i0]), np.hypot(gx[i0] - gx[i1], gy[i0] - gy[i1])))
pk = np.array(pk); say("peak of a body in the two-way image", pk[:, 1]); say("   chest points", pk[pk[:, 0] < len(P), 1]); say("   behind 2 or more inner walls", pk[nw[pk[:, 0].astype(int)] >= 2, 1]) if (nw[pk[:, 0].astype(int)] >= 2).any() else None; print("peak moves by, 50 90 %, m", np.quantile(pk[:, 2], [.5, .9]).round(2).tolist())
