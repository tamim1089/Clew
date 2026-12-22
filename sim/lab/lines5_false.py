"""False second walls against found ones. Made-up houses by formula, no scan. Every house is made twice: with ONE inner wall in line, and with a second behind it. Garden wall with a top edge: copies fade above it, neighbour copies fade below it.
A second wall is drawn where the best pair holds the picked first wall and explains more than a limit beyond the best single wall. The limit is set on the first half of the houses (false metres allowed there), then used once on the other half.
What the model is told: distances a, g, n, garden wall top (all measurable from outside: laser, tape), ceiling 2.80 for all. Never the walls.
Usage: python lines5_false.py houses mm ray_error_dB [seed]"""
import os, sys; os.environ.setdefault("VILLA", "G501"); os.environ["HARD"] = "1"
import numpy as np, time, lines5_family as L, lines5_joint as N
from up_subtract import pic
ROW = ((.35, .65), (1.5, 1.8), (2., 2.3), (2.9, 3.2)); L.GYP[0] = 2.8; NH, MM, ERR, SEED = int(sys.argv[1]), float(sys.argv[2]), float(sys.argv[3]), int(sys.argv[4]) if len(sys.argv) > 4 else 0
TOPS = (1.8, 3.0); MODELS = {"free": lambda t: dict(), "tied in two groups": lambda t: dict(shell_tied=True, gtop=t), "tied below, free above": lambda t: dict(shell_tied="below", gtop=t), "same, top read 0.10 m wrong": lambda t: dict(shell_tied="below", gtop=t + .1), "tied, height unknown (2.57)": lambda t: dict(shell_tied=True)}
def record(walls, seed, t, gyp, A):
    q = [L.made(walls, z=z, mm=MM, seed=seed + i, gtop=t, gyp=gyp, **A) for i, z in enumerate(ROW)]; S, x, d, f = np.concatenate([u[0] for u in q]), *q[0][1:4]; r = np.random.default_rng(seed); F = L.tones(f * 1e9); w = np.hanning(len(F) + 2)[1:-1][:, None]; o = np.abs(S[:, :, np.abs(d) < .1]).max(2).mean(); s = S.shape[:2] + F.shape; e = pic(w * (r.normal(size=s) + 1j * r.normal(size=s)), d, F); return L.Record(S + e * o * 10 ** (ERR / 20) / np.sqrt((np.abs(e) ** 2).mean()), x, d, f, A["a"], np.concatenate([u[4] for u in q]).astype(float))
def picks(J):
    E1, E2, al = J.run(.5); k = E1.argmax(1); b = E2.argmax(1); one, two = E1.max(1), E2.max(1); D = np.stack([J.Ds[J.i[b]], J.Ds[J.j[b]]], 1); near = np.abs(D - J.Ds[k][:, None]); first = np.take_along_axis(D, near.argmin(1)[:, None], 1)[:, 0]; other = np.take_along_axis(D, near.argmax(1)[:, None], 1)[:, 0]
    return J.Ds[k], first, other, np.where(near.min(1) < .13, 10 * np.log10((al - one * .999) / (al - two * .999)), -9), (J.R.x > 1) & (J.R.x < 14.2) & J.ok
if __name__ == "__main__":
    rows = {m: [] for m in MODELS}; r = np.random.default_rng(1000 + SEED); t0 = time.time()
    for h in range(NH):
        g = r.uniform(2.4, 4.); A = dict(a=min(g - .25, r.uniform(2.2, 2.9)), g=g, n=g + r.uniform(2.5, 4.)); t = r.uniform(*TOPS); gyp = r.uniform(2.69, 2.9); D1 = r.uniform(1.2, 2.4); D2 = r.uniform(D1 + 1., 3.75)
        for two in (0, 1):
            R = record([(D1, 0, 15.)] + [(D2, 0, 15.)] * two, SEED * 1000 + h * 20 + two * 10, t, gyp, A)
            for m, kw in MODELS.items(): s1, fi, ot, sc, ok = picks(N.Joint(R, A["g"], A["n"], **kw(t))); rows[m].append((h, two, np.abs(s1 - D1)[ok] < .09, (np.abs(ot - D2 - .087) < .09)[ok] & (two == 1), sc[ok]))
        print(f"  house {h}: g {g:.2f}, a {A['a']:.2f}, garden wall top {t:.2f}, walls {D1:.2f} and {D2:.2f}, {time.time() - t0:.0f} s", flush=True)
    print(f"\nMADE UP, {NH} houses, echoes wrong by {MM:.0f} mm, ray error {ERR:.0f} dB. Limit set on the first {NH // 2} houses, numbers from the other {NH - NH // 2}. False = second wall drawn where there is none (houses with one inner wall) or at a wrong depth (houses with two), metres per 100 m of walk")
    for m, q in rows.items():
        cal, tst = [[u for u in q if (u[0] < NH // 2) == c] for c in (True, False)]; f0 = np.concatenate([u[4] for u in cal if not u[1]]); line = f"  {m:30s} first wall alone right {np.mean(np.concatenate([u[2] for u in tst])):.2f}, second at right depth without limit {np.mean(np.concatenate([u[3] for u in tst if u[1]])):.2f}"
        for al in (.01, .05, .2):
            lim = max(np.quantile(f0, 1 - al), 0); hit = np.mean(np.concatenate([u[3] & (u[4] > lim) for u in tst if u[1]])); fa = np.mean(np.concatenate([u[4] > lim for u in tst if not u[1]])); wr = np.mean(np.concatenate([~u[3] & (u[4] > lim) for u in tst if u[1]])); line += f" | set for {al * 100:.0f} m: found {hit:.2f}, false {fa * 100:.0f} m in one-wall houses, {wr * 100:.0f} m wrong depth in two-wall houses"
        print(line, flush=True)
