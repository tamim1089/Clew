"""Use pole and boom together to settle the depths where the outside filter cannot tell a wall from an echo.
A real wall keeps its depth when the antenna moves 1.2 m toward the house. A street front moves 2.4 m, an upstairs edge a few decimetres
(idea: aspect dependence of ghosts, Rambika et al. 2022, doi 10.1186/s13634-022-00894-z; there along the wall, here toward it).
  settle: dots outside the predicted bands stay, from either mount. A dot inside its band stays only if the other mount has a dot
          within DY in depth and one x step, and that partner is outside its own band.
  agree:  every dot needs such a partner, in a band or not.
Usage: VILLA=G21 HARD=1 python two_mounts.py <pole dots> <boom dots>      prints one JSON line.      python two_mounts.py selftest"""
import sys, json, os
import numpy as np
DY, TOL, YP, YB = 0.10, 0.12, -3.0, -1.8


def partner(a, b, bok, xbin):
    """For each dot of a: is there a dot of b (with bok true) within DY in depth and one x step?"""
    b = b[bok]; o = np.argsort(b[:, 0]); b = b[o]; out = np.zeros(len(a), bool)
    for i, (x, y) in enumerate(a[:, :2]):
        j, k = np.searchsorted(b[:, 0], [x - 1.5 * xbin, x + 1.5 * xbin]); out[i] = np.any(np.abs(b[j:k, 1] - y) <= DY)
    return out


def combine(p, b, inp, inb, xbin):
    pp, pb = partner(p, b, ~inb, xbin), partner(b, p, ~inp, xbin); near = lambda d: d[:, 1] <= 0.3
    return np.vstack([p[~inp | pp | near(p)], b[~inb | pb | near(b)]]), np.vstack([p[(pp & ~inp) | near(p)], b[(pb & ~inb) | near(b)]])


def selftest():
    x = np.arange(0, 10, 0.05); row = lambda y, z: np.c_[x, np.full(len(x), y), np.full(len(x), z), x * 0, x * 0].astype(np.float32); band = lambda d, L: np.array([any(abs(y - q) <= TOL for q in L) for y in d[:, 1]])
    p = np.vstack([row(4.0, 2.6), row(9.0, 2.6), row(6.0, 2.6)]); b = np.vstack([row(4.02, 2.55), row(6.6, 2.55), row(6.0, 2.55)])      # wall 4.0 in a pole band, street 9.0 -> 6.6, wall 6.0 free
    S, A = combine(p, b, band(p, [4.0, 9.0]), band(b, [6.6]), 0.05); ys = lambda d: sorted(set(np.round(d[:, 1], 1).tolist()))
    assert ys(S) == [4.0, 6.0], ys(S); assert ys(A) == [6.0] or ys(A) == [4.0, 6.0], ys(A); print("two_mounts selftest ok", ys(S), ys(A))


if __name__ == "__main__":
    if sys.argv[1] == "selftest": selftest(); sys.exit()
    import villas20_score as S, outside_filter as F
    load = lambda f, lo, hi: (lambda D: D[(D[:, 2] >= lo - 0.05) & (D[:, 2] <= hi + 0.05)])(np.fromfile(f, np.float32).reshape(-1, 5))
    p, b = load(sys.argv[1], 2.6, 2.85), load(sys.argv[2], 2.55, 2.8); zt = 2.7
    def inband(d, yp):
        zz = np.round(d[:, 2], 2); L = {z: F.lines(float(z), yp) for z in np.unique(zz)}; return np.array([bool(y > 0.3 and np.any(np.abs(L[z] - y) <= TOL)) for y, z in zip(d[:, 1], zz)], bool)
    inp, inb = inband(p, YP), inband(b, YB); s, a = combine(p, b, inp, inb, S.O.XBIN)
    R = dict(pole=p, boom=b, pole_filtered=p[~inp], boom_filtered=b[~inb], union=np.vstack([p, b]), union_filtered=np.vstack([p[~inp], b[~inb]]), settle=s, agree=a)
    print(json.dumps(dict(status="simulated", villa=os.environ["VILLA"], garden_wall_m=S.V.HARD_INFO["garden_wall_m"], z=zt, **{k: F.stats(d, zt) for k, d in R.items()})))
