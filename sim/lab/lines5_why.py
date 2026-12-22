"""Why the second wall at 3.2 m is lost: grid, shell, ties (lead's three checks). Made-up walls by formula."""
import os; os.environ.setdefault("VILLA", "G501"); os.environ["HARD"] = "1"
import numpy as np, lines5_family as L, lines5_joint as N
A = dict(g=3.04, a=2.79, n=6.34); ROW = ((.35, .65), (1.5, 1.8), (2., 2.3), (2.9, 3.2)); L.GYP[0] = 2.8; dB = lambda q: 10 * np.log10(np.maximum(q, 1e-30)); a = A["a"]
print("CHECK 1. Maker: outer wall delay .2 (root 3.2 - 1) =", round(.2 * (3.2 ** .5 - 1), 3), ", first wall .1 (root 3.5 - 1) =", round(.1 * (3.5 ** .5 - 1), 3), "-> read at", round(3.2 + .2 * (3.2 ** .5 - 1) + .1 * (3.5 ** .5 - 1), 3), "| model: grid depth + 0.17, answer list 3.2 + 0.087 =", 3.287, "-> read at", round(3.287 + .17, 3))
print("copy at g and its ground partner by row:", {h: round(float(np.hypot(a + A['g'], h) - a), 2) for h in (.5, 1.65, 2.15, 3.05)})
for D2 in (2.5, 3.2):
    walls = [(1.9, 0, 6.), (1.4, 8., 15.), (D2, 0, 15.)]; q = [L.made(walls, z=z, seed=i, **A) for i, z in enumerate(ROW)]; S, x, d, f = np.concatenate([u[0] for u in q]), *q[0][1:4]; R = L.Record(S, x, d, f, a, np.concatenate([u[4] for u in q]).astype(float))
    for tied in (False, True):
        J = N.Joint(R, A["g"], A["n"], shell_tied=tied); E1, E2, al = J.run(.5); t = int(np.abs(J.Ds - D2 - .087).argmin()); lost = 1 - (np.abs(J.T[t]) ** 2).sum((0, 2)).reshape(-1, J.nd).sum(1) / (np.abs(J.T0[t]) ** 2).sum((0, 2)).reshape(-1, J.nd).sum(1)
        print(f"\nsecond wall {D2} m, shell {'TIED' if tied else 'free'}. CHECK 1 grid has {J.Ds[t]:.2f} m, off by {J.Ds[t] - D2 - .087:+.3f} | CHECK 2 share of the wall's own echo the shell can explain, by height pair:", " ".join(f"{R.z[k].mean():.2f}m:{lost[k]:.2f}" for k in range(len(lost))))
        for X in (3., 11.):
            p = np.abs(x - X).argmin(); D1 = 1.9 if X < 6 else 1.4; pr = [(dB(al[p] - E2[p][(np.abs(J.Ds[J.i] - D1) < u) & (np.abs(J.Ds[J.j] - D2 - .087) < u)].max()) if 0 else (al[p] - E2[p][(np.abs(J.Ds[J.i] - D1) < u) & (np.abs(J.Ds[J.j] - D2 - .087) < u)].max()) / al[p]) for u in (.021, .09)]; o = np.argsort(-E2[p])[:4]
            print(f"   CHECK 3 at {X:.0f} m along: rest of all behind the shell, dB: best single {dB(1 - E1[p].max() / al[p]):.1f} ({J.Ds[E1[p].argmax()]:.2f}), true pair {dB(pr[0]):.1f}, within 9 cm {dB(pr[1]):.1f}, winners " + ", ".join(f"{J.Ds[J.i[k]]:.2f}+{J.Ds[J.j[k]]:.2f}: {dB(1 - E2[p][k] / al[p]):.1f}" for k in o) + f" | left after the shell {dB(al[p] / (np.abs(J.T0[int(np.abs(J.Ds - D1).argmin())]) ** 2).sum()):.0f}", flush=True)
        r = N.rate(J, walls, .5); print("   picked in the pair:", {("first", "second")[k]: round(float(v[1]), 2) for k, v in r.items()})
