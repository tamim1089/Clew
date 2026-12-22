"""Which member of the family costs the second wall most? Made-up walls, all four rows, 1 m of wall summed, every echo wrong by 5 mm, random ray error added. Simulated by formula, no scan.
Found = right depth (9 cm) and stronger than 95 % of the best second walls in the same house WITHOUT a second wall. Usage: PYTHONPATH=sim:sim/lab python lines5_which.py [ray error, dB under the outer wall] [mm]"""
import os, sys; os.environ.setdefault("VILLA", "G501"); os.environ["HARD"] = "1"
import numpy as np, lines5_family as L, lines5_joint as N
from up_subtract import pic
ERR, MM = float(sys.argv[1]) if len(sys.argv) > 1 else -60., float(sys.argv[2]) if len(sys.argv) > 2 else 5.; A = dict(g=3.04, a=2.79, n=6.34); ROW = ((.35, .65), (1.5, 1.8), (2., 2.3), (2.9, 3.2)); L.GYP[0] = 2.8; dB = lambda q: 10 * np.log10(np.maximum(q, 1e-30))
NAMES = ("ground of inner walls", "ground of outer wall", "bounce between outer and inner wall", "garden wall and neighbour copies")
def record(walls, off, seed):
    q = [L.made(walls, z=z, mm=MM, seed=seed + i, off=off, **A) for i, z in enumerate(ROW)]; S, x, d, f = np.concatenate([u[0] for u in q]), *q[0][1:4]; r = np.random.default_rng(seed); F = L.tones(f * 1e9); w = np.hanning(len(F) + 2)[1:-1][:, None]; o = np.abs(S[:, :, np.abs(d) < .1]).max(2).mean(); g = r.normal(size=S.shape[:2] + F.shape) + 1j * r.normal(size=S.shape[:2] + F.shape); e = pic(w * g, d, F); S = S + e * o * 10 ** (ERR / 20) / np.sqrt((np.abs(e) ** 2).mean()); return L.Record(S, x, d, f, A["a"], np.concatenate([u[4] for u in q]).astype(float))
def second(J, walls):
    """{how: (evidence dB, depth) per place}, places with a first wall well inside it"""
    E1, E2, al = J.run(.5); k = E1.argmax(1); b = E2.argmax(1); one = E1.max(1); two = E2.max(1); x = J.R.x; m = J.ok & (x > 1) & (x < 14.2) & np.any([(x > p + .4) & (x < q - .4) for D, p, q in walls if D < 2], 0); e = E1.copy()
    for i in range(len(e)): e[i, np.abs(J.Ds - J.Ds[k[i]]) < .2] = 0
    return dict(single=(dB(e.max(1) / al)[m], J.Ds[e.argmax(1)][:, None][m]), pair=(dB((al - one * .999) / (al - two * .999))[m], np.stack([J.Ds[J.i[b]], J.Ds[J.j[b]]], 1)[m]))
def found(D2, off, model):
    first = [(1.9, 0, 6.), (1.4, 8., 15.)]; out = {}; R1, R0 = record(first + [(D2, 0, 15.)], off, 10), record(first, off, 50)
    for name, kw in model.items():
        a, b = (second(N.Joint(R, A["g"], A["n"], **kw), first) for R in (R1, R0))
        for h in ("single", "pair"): right = np.abs(a[h][1] - D2 - .087).min(1) < .09; out[f"{name}, {h}"] = (np.mean(right & (a[h][0] > np.percentile(b[h][0], 95))), right.mean(), len(right))
    return out
if __name__ == "__main__":
    print(f"ray error {ERR:.0f} dB under the outer wall per place, band part and height pair; echoes wrong by {MM:.0f} mm. Numbers: found at 5 % false (right depth without limit)")
    for D2, note in [q for q in ((2.5, "clear of all"), (3.2, "on the ground partner of the garden wall copy"), (3.55, "on the bounce of the first wall at 1.9 m")) if "SPOT" not in os.environ or float(os.environ["SPOT"]) == q[0]]:
        print(f"\nSECOND WALL at {D2} m, {note}")
        for off in ((),) + tuple((n,) for n in NAMES) + (NAMES,):
            r = found(D2, off, {"shell free": dict(), "shell tied": dict(shell_tied=True), "shell tied, bounce in model": dict(shell_tied=True, bounce=True)} if not off else {"shell tied": dict(shell_tied=True)}); print(f"  taken out of the record: {'nothing' if not off else 'ALL FOUR' if len(off) > 1 else off[0]:36s} " + " | ".join(f"{k} {v[0]:.2f} ({v[1]:.2f})" for k, v in r.items()) + f" | {list(r.values())[0][2]} places", flush=True)
