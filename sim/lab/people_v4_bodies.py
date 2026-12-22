"""May many placements share one trace of the empty house? Links antenna to body spot, one way, with three other people (tissue boxes 0.4 x 0.25 x 1.75 m) in the scene against the empty house; the empty house with another seed is the control. Simulated.
Usage: VILLA=G501 ... RAYS= RAY_PASS= DEPTH= people_v4_bodies.py <out.npz>"""
import os, sys, time, numpy as np, people_v4_paths as P4, sionna.rt as RT
W, V, PA = P4.W, P4.V, P4.PA; got = {}; name = os.environ["VILLA"]; P4.patch(W, lambda j, i, a, t, v, c: got.__setitem__((j, i), (a.astype(complex), t.astype(complex))))
P = P4.spots(0); F = np.asarray(W.FREQS); keep, n = RT.PlanarArray, [0]; W.PANEL_W = 99.0; W.COUPLING_RESIDUAL_DB = -400.0; base = list(V.PEOPLE)
def arr(**k): n[0] += 1; return keep(**(dict(k, pattern="iso", polarization="V") if n[0] % 2 == 0 else k))
RT.PlanarArray = arr; W.YAW_DEG = PA.A.YAW["back"]; an = [(*P4.ants("back", 7.5, z)[3], "p") for z in PA.ZA]; rng = np.random.default_rng(5); D = [rng.permutation(len(P))[:19] for _ in range(int(os.environ.get("NDRAW", 5)))]
def links(tag, extra, who, seed):
    V.PEOPLE[:] = base + [dict(name=f"T{k}", box=(x - .2, x + .2, y - .125, y + .125, 0.0, 1.75), cls="test", mat="human") for k, (x, y) in enumerate(extra)]
    os.environ["VILLA"] = f"{name}_bod{os.getpid()}_{tag}"; W.SEED = seed; xml, objs = W.build("A_bnd"); H = np.zeros((2, len(who), len(F)), complex)
    for j in (0, 1):
        got.clear(); P4.window(xml, objs, [an[j]], [(*P[b], 1.2, "p") for b in who], n)
        for (_, i), (a, t) in got.items(): H[j, i] = (a[:, None] * np.exp(-2j * np.pi * t[:, None] * (F - W.FC))).sum(0)
    return H
t0 = time.time(); R = []
for d, q in enumerate(D):
    who, ex = q[3:], P[q[:3]].copy(); a0 = np.array(an[0][:2])
    for k in range(3): v = P[who[k]] - a0; w = np.radians(rng.uniform(90, 270)) if os.environ.get("BESIDE") else 0; c_, s_ = np.cos(w), np.sin(w); v = np.array([c_ * v[0] - s_ * v[1], s_ * v[0] + c_ * v[1]]); ex[k] = P[who[k]] - v / np.linalg.norm(v) * 1.0          # planted: one person 1 m in front of each of the first three spots
    e, c, b = links(f"e{d}", [], who, 42), links(f"c{d}", [], who, 7), links(f"b{d}", ex, who, 42); lv = lambda h: 10 * np.log10(np.maximum((np.abs(h) ** 2).mean(-1), 1e-30))
    A = np.array([p[:2] for p in an])[:, None]; X = P[who][None]; u = X - A; L = np.linalg.norm(u, axis=2, keepdims=True); off = np.min([np.where(((s - A) * u).sum(2) / L[..., 0] < L[..., 0], np.abs((s - A)[..., 0] * u[..., 1] - (s - A)[..., 1] * u[..., 0]) / L[..., 0], 9) for s in ex], 0)          # how far the line antenna to spot passes from the nearest person
    R.append([lv(b) - lv(e), lv(c) - lv(e), off, lv(e), lv(b - e) - lv(e), np.arange(len(who))[None].repeat(2, 0)]); print(d, f"{time.time() - t0:.0f} s", flush=True)
R = np.array(R).transpose(1, 0, 2, 3).reshape(6, -1); np.savez(sys.argv[1], R=R, switches=P4.switches()); q = lambda x: np.quantile(x, [.05, .25, .5, .75, .95]).round(1).tolist()
for nm, k in (("all links", R[2] > -1), ("person on the line (under 0.1 m)", R[2] < .1), ("person 0.1 to 0.5 m beside it", (R[2] >= .1) & (R[2] < .5)), ("nobody within 0.5 m", R[2] >= .5), ("nobody within 1 m", R[2] >= 1)): print(f"{nm:32s} {int(k.sum()):4d} links | with 3 people minus empty, dB 5 25 50 75 95 % {q(R[0][k]) if k.any() else '-'} | other seed minus empty {q(R[1][k]) if k.any() else '-'}")
k = R[5] < 3; print("the three spots with a planted person 1 m away:", int(k.sum()), "links | level change dB", q(R[0][k]), "| other seed", q(R[1][k]), "| added field against the field of the empty house, dB", q(R[4][k]))
