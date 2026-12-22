"""Fox: focus G502 west low-row scans v1 (as it is), v2 (no furniture), v4 (people added) to the full house depth, with Beaver's focuser
(sim/lab/things_score.py, imported unchanged). One depth slice per call: fox_furnpix.py <from_m> <to_m> <out.npz>. SIMULATED."""
import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import things_score as T
p = "results/neon/raw_hollow_G502_west_low_%s.npz"
S = {v: T.load(p % v, 1) for v in ("v1_base", "v2_no_furn", "v4_people")}                    # with 1 uW noise
Q = {v: np.load(p % v) for v in S}                                                           # clean
s1 = S["v1_base"]
for v in S: assert np.allclose(S[v]["tx"], s1["tx"]) and np.allclose(S[v]["rx"], s1["rx"])
Hs = T.house_from_villa("G502")
arrs = [s1["H"], T.remove_same_everywhere(s1)] + [Q[v]["H_hollow"].astype(np.complex64) for v in S]
Ps = []
for a in arrs: P, dL, f0 = T.compress(a, s1["f"]); Ps.append(P)
u = np.arange(0.0, Hs["D"] + 1e-9, 0.08); d = np.arange(float(sys.argv[1]), float(sys.argv[2]) - 1e-9, 0.05); Z = T.ZPIX
G = T.groups(s1["tx"], s1["rx"]); dd, zz = np.meshgrid(d, Z, indexing="ij")
img = np.zeros((len(Ps), 2, len(Z), len(u), len(d)), np.complex64)
for i, ui in enumerate(u):
    for g in (0, 1):
        v = T.focus_column(Ps, dL, f0, s1["tx"], s1["rx"], s1["a"], ui, dd.ravel(), zz.ravel(), G[g])
        for k in range(len(Ps)): img[k, g, :, i] = v[k].reshape(len(d), len(Z)).T
np.savez(sys.argv[3], u=u, d=d, img=img, ref=T.outer_ref(s1, "west", Hs))
