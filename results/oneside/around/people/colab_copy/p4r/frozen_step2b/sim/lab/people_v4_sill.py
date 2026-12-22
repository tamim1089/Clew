"""How many image peaks of a body have a window sill edge among their strongest paths, and how much does the edge factor of the sill alone move them? Simulated. Usage: as people_v4_tones.py, <out.npz>"""
import os, sys, numpy as np, people_v4_paths as P4, sionna.rt as RT, fast_sum, hollow_rims as X
W, V, PA = P4.W, P4.V, P4.PA; F = np.asarray(W.FREQS); T5 = np.array([1.6e9, 2.4e9, 3.2e9, 4.0e9, 4.8e9]); os.environ["VILLA"] += f"_worst{os.getpid()}"
db = lambda x: 20 * np.log10(np.maximum(np.abs(x), 1e-20)); P = P4.few(P4.spots(0)) if P4.NSPOT else P4.spots(0); B = [(x, y, z) for z in (1.2, .2) for x, y in P]; ant = np.concatenate([P4.ants(os.environ['PSIDE'], float(os.environ['Q']), z) for z in PA.ZA])
xml, objs = W.build("A_bnd"); W.PANEL_W = 99.0; W.COUPLING_RESIDUAL_DB = -400.0; keep, n = RT.PlanarArray, [0]
def arr(**k): n[0] += 1; return keep(**(dict(k, pattern="iso", polarization="V") if n[0] % 2 == 0 else k))
RT.PlanarArray = arr; W.YAW_DEG = PA.A.YAW[os.environ.get("PSIDE", "back")]; X.switch_H(W, True); W.short_bounces(os.environ.get("SHORT_BOUNCES", "1") != "0"); got = {}
def sums(m, a, tau, f, fc, *k):
    v, on = X.edge_tones(a, tau, f, fc, m, X._H["sums"]); X._H["pair"] = m; a = np.asarray(a).reshape(len(m), -1)[:, 0] if np.asarray(a).shape[0] == len(m) else np.asarray(a).reshape(-1, len(m))[0]; t = P4.TONES; got.update(m=m, a=a, tau=tau, fac=P4.edge_factor(T5), full=P4.edge_factor(F), last=dict(X._S["last"]), geo=X._S["geo"], paths=X._H["paths"], names={int(o_.object_id): k_ for k_, o_ in X._H["sc"].objects.items()}); return v, on
fast_sum.tone_sums = sums; KIND = {1: "mirror", 4: "through", 8: "EDGE"}
def sheet(nm): o_ = objs[nm]; return f"{nm} ({o_['mat']} {o_['t'] * 100:.0f} cm)"
def trace(j, pts): got.clear(); P4.window(xml, objs, [(*ant[j], "p")], [(*q, "p") for q in pts], n)

G = np.zeros((3, 16, len(B), len(F)), complex); top = [[[] for _ in B] for _ in range(16)]
for j in range(16):
    for b0 in range(0, len(B), P4.NB):
        trace(j, B[b0:b0 + P4.NB])
        if not got: continue
        m, a, tau, full = np.asarray(got["m"]), got["a"], got["tau"], got["full"]; I, O, Y, st = got["paths"]; L = got["last"]; sill = np.zeros(len(m), bool)
        for g, p in enumerate(L["p"]):
            e = int(L["d"][g]); sill[p] = got["names"].get(int(O[e, p]), "").startswith("win_") and abs(got["geo"][4][g][2]) > .5
        for c in range(0, len(m), 4000):
            k = slice(c, c + 4000); w = a[k, None] * np.exp(-2j * np.pi * tau[k, None] * (F - W.FC))
            for s_, f_ in enumerate((np.ones_like(full[k]), full[k], np.where(sill[k, None], 1, full[k]))): np.add.at(G[s_, j], b0 + m[k], w * f_)
        z = np.abs(a) * np.sqrt((np.abs(full) ** 2).mean(1))
        for q in range(len(B[b0:b0 + P4.NB])): i = np.flatnonzero(m == q); i = i[np.argsort(-z[i])][:5]; top[j][b0 + q] = [(float(z[x]), bool(sill[x])) for x in i]
g = np.arange(-1, 1.01, .05); gx, gy = (v.ravel() for v in np.meshgrid(g, g)); win = np.hanning(len(F)); K = 2j * np.pi * F / 299792458.0; out = []
for b in range(len(B)):
    for z in (0, 8):
        if not all(top[z + j][b] for j in range(8)): continue
        X_ = np.c_[B[b][0] + gx, B[b][1] + gy, np.full(len(gx), B[b][2])]; E = [np.exp(np.linalg.norm(X_ - ant[z + j], axis=1)[:, None] * K) for j in range(8)]; pk = [10 * np.log10((np.abs((sum(G[s_, z + i, b] * E[i] for i in (0, 2, 5, 7)) * sum(G[s_, z + j, b] * E[j] for j in (1, 3, 4, 6)) * win).sum(1)) ** 2).max()) for s_ in range(3)]
        has = sum(any(x[1] for x in top[z + j][b]) for j in range(8)); pool = sorted((x for j in range(8) for x in top[z + j][b]), reverse=True)[:5]; out.append((b, z, has, any(x[1] for x in pool), pk[1] - pk[0], pk[1] - pk[2]))
o = np.array(out, float); q = lambda x: np.quantile(x, [.05, .5, .95]).round(2).tolist() if len(x) else None; print("rays", os.environ["RAYS"], "peaks", len(o), "| sill edge among the 5 strongest paths: at 1 antenna or more", int((o[:, 2] > 0).sum()), ", at 4 or more of 8", int((o[:, 2] >= 4).sum()), ", among the 5 strongest of the whole row", int(o[:, 3].sum()))
for nm, k in (("all", o[:, 2] >= 0), ("sill at 4 or more antennas", o[:, 2] >= 4), ("no sill at any", o[:, 2] == 0)): print(f"  {nm:28s} {int(k.sum()):4d} | whole factor changes the peak, dB 5 50 95 % {q(o[k, 4])} within 1 dB {np.mean(np.abs(o[k, 4]) < 1) if k.any() else 0:.2f} | factor of the sills alone {q(o[k, 5])} within 1 dB {np.mean(np.abs(o[k, 5]) < 1) if k.any() else 0:.2f}")
np.savez_compressed(sys.argv[1], out=o, ant=ant, P=P, switches=P4.switches())
