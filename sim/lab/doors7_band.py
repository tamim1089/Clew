"""Can a shut door leaf be told from the wall beside it by a change of the band shape alone? Calculated with layered slab formulas, straight on; no scan. 0.5 = chance, 1 = always.
Echo of a stretch in four band parts = reflection + clutter (random phase, same strength inside and beside). The mean over the band parts is taken off, so a plain drop in strength does not count. The reader knows the family of leaves (solid wood, chipboard, hollow core with 4 mm skins, 3 to 5 cm), not which one: average likelihood over the family. Second reader knows nothing: size of the change.
Assumed: independent clutter per look; a look is one separate piece of wall 0.3 m long at one height. Door 1.0 m with 2 pieces inside, 4 beside. Heights that count as separate: 1, 2 or 6.
Clutter in band parts: 'spread' = not in step over the band, so each quarter has 6 dB less ratio than the whole band; 'same depth' = as good as the whole band."""
import numpy as np
C0 = 299792458.; E0 = 8.8541878e-12; F = np.linspace(1.6e9, 4.8e9, 401); ED = np.array([1.6, 2.4, 3.2, 4., 4.8]) * 1e9; RNG = np.random.default_rng(0)
WOOD = (1.99, lambda f: .0047 * f ** 1.0718); CHIP = (2.58, lambda f: .0217 * f ** .78); AIR = (1., lambda f: 0 * f); BLOCK = (3.5, lambda f: .0543 * f ** .268)


def refl(layers):
    """Reflection of a stack [(material, thickness)] in air, wave impedance step by step from the back."""
    z = np.ones(len(F), complex)
    for (e, s), t in layers[::-1]: n = np.sqrt(e - 1j * s(F / 1e9) / (2 * np.pi * F * E0)); q = np.tanh(1j * 2 * np.pi * F / C0 * n * t); y = 1 / n; z = y * (z + y * q) / (y + z * q)
    return (z - 1) / (z + 1)


band = lambda R: np.array([np.mean(np.abs(R[(F >= a) & (F <= b)]) ** 2) for a, b in zip(ED[:-1], ED[1:])]); T = np.arange(.03, .0501, .0025)
LEAF = {"solid wood": [band(refl([(WOOD, t)])) for t in T], "chipboard": [band(refl([(CHIP, t)])) for t in T], "hollow core": [band(refl([(WOOD, .004), (AIR, t - .008), (WOOD, .004)])) for t in T]}
WALL = {"solid block 10 cm": band(refl([(BLOCK, .10)])), "hollow block 10 cm (2.5 + 5 + 2.5)": band(refl([(BLOCK, .025), (AIR, .05), (BLOCK, .025)]))}


def look(P, c, n, m):
    """m draws of the shape in dB: mean power of n looks, clutter power c, band mean taken off."""
    a = np.sqrt(P)[None, None] + np.sqrt(c / 2) * (RNG.normal(size=(m, n, 4)) + 1j * RNG.normal(size=(m, n, 4))); d = 10 * np.log10((np.abs(a) ** 2).mean(1)); return d


def gauss(x, S): m = S.mean(0); C = np.cov(S.T) + .01 * np.eye(3); d = x - m; return -.5 * (np.einsum("ij,jk,ik->i", d, np.linalg.inv(C), d) + np.linalg.slogdet(C)[1])


def tells(a, b): b = np.sort(b); return float((.5 * (np.searchsorted(b, a) + np.searchsorted(b, a, "right")) / len(b)).mean())


if __name__ == "__main__":
    db = lambda p: (10 * np.log10(p)).round(1).tolist(); B = np.linalg.svd(np.eye(4) - .25)[0][:, :3]       # three numbers hold the shape
    assert np.allclose(refl([(WOOD, .03)]), refl([(WOOD, .01), (WOOD, .02)]))                       # a slab cut in two is the same slab
    for n, P in WALL.items(): print(n, db(P))
    for n, q in LEAF.items(): print(n, {f"{100 * t:.1f} cm": db(P) for t, P in zip(T, q) if round(t * 100, 1) in (3., 4., 5.)})
    fam = [P for q in LEAF.values() for P in q]
    for wn, W in WALL.items():
        for cl, less in (("spread", 6.), ("same depth", 0.)):
            for h in (1, 2, 6):
                row = []
                for r in (4, 8, 12, 16, 20):
                    c = W.mean() / 10 ** ((r - less) / 10); d = lambda P, m, B=B: (look(P, c, 2 * h, m) - look(W, c, 4 * h, m)) @ B; N = d(W, 2000); TR = [d(P, 600) for P in fam]; te0 = d(W, 6000); te = {n: np.concatenate([d(P, 300) for P in q]) for n, q in LEAF.items()}; s = lambda x: np.logaddexp.reduce([gauss(x, S) for S in TR], 0) - gauss(x, N); s0 = s(te0); cut = np.quantile(s0, .99); al = np.concatenate(list(te.values())); z = lambda x: -gauss(x, N); row.append(f"{r} dB: {tells(s(al), s0):.2f} (knows nothing {tells(z(al), z(te0)):.2f}; found at 1 false in 100 {np.mean(s(al) > cut):.2f}; " + ", ".join(f"{n} {tells(s(x), s0):.2f}" for n, x in te.items()) + ")")
                print(f"\n{wn}, clutter {cl}, {h} separate heights\n  " + "\n  ".join(row), flush=True)
