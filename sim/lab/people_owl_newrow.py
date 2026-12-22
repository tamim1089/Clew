"""Owl: Wolf's traced far paths, rebuilt for another antenna row. Wolf traces 2 antennas a row (index 1 and 5) and builds the other 6 by
a mirror rule (wolf_people_far.slim). The same rule gives any position along the row: from one copy we get each path's departure
direction along the row, then the path for a new antenna. Same trust as Wolf's own row: it assumes nearby antennas see the same paths.
load(file, offsets) returns a dict like wolf_people_far.load, with 8 antennas a row at the offsets (m from the row's middle).
Run as a script to check that the old offsets rebuild Wolf's file: python sim/lab/people_owl_newrow.py <folder with slim_G501.npz>"""
import sys
import numpy as np

C0, FC = 299792458.0, 3.2e9
OLD = np.linspace(-.7, .7, 8)
OFFSETS = np.array([-.72, -.24, -.18, -.06, .06, .18, .24, .72])          # send at -72, -24, 24, 72 cm; listen at -18, -6, 6, 18 cm
TX, RX = [0, 1, 6, 7], [2, 3, 4, 5]


def load(path, offsets=OFFSETS):
    Z = np.load(path)
    I, a, tau, fac, u, ant = Z["I"].astype(int), Z["a"].astype(np.complex128), Z["tau"].astype(np.complex128), Z["fac"], Z["u"], Z["ant"]
    along = (ant[:, 7] - ant[:, 0]) / np.linalg.norm(ant[:, 7] - ant[:, 0], axis=1)[:, None]                    # [stop, 3], per stop
    mid = {r: ant[:, 8 * r:8 * r + 8].mean(1) for r in (0, 1)}
    blocks = [np.flatnonzero(I[:, 1] % 8 == j) for j in range(8)]
    got = []
    for q, other in ((1, 0), (5, 4)):                                       # a traced antenna and one of its copies
        k, c = blocks[q], blocks[other]
        assert len(k) == len(c) and (I[k][:, [0, 2]] == I[c][:, [0, 2]]).all()
        R = C0 * tau[k].real
        d = C0 * (tau[c] - tau[k]).real
        step = OLD[other] - OLD[q]
        urow = (step ** 2 - d * (2 * R + d)) / (2 * R * step)               # departure direction along the row
        for new, x in enumerate(offsets):
            if (5 if abs(x - OLD[5]) < abs(x - OLD[1]) - 1e-9 else 1) != q:          # nearest traced antenna, a tie goes to 1 (Wolf's rule)
                continue
            s = x - OLD[q]
            dn = np.sqrt(R ** 2 - 2 * R * s * urow + s ** 2) - R
            J = I[k].copy()
            J[:, 1] += new - q
            got.append((J, a[k] * np.exp(-2j * np.pi * FC * dn / C0) * R / (R + dn), tau[k] + dn / C0, fac[k], u[k]))
    I2, a2, tau2, fac2, u2 = (np.concatenate([g[n] for g in got]) for n in range(5))
    new_ant = np.stack([np.concatenate([mid[r][st] + offsets[:, None] * along[st] for r in (0, 1)]) for st in range(len(ant))])
    S = dict(I=I2.astype(np.int16), a=a2.astype(np.complex64), tau=tau2.astype(np.complex64), fac=fac2, u=u2, ant=new_ant, P=Z["P"], stops=Z["stops"])
    key = (S["I"][:, 0].astype(int) * 2 * len(S["P"]) + S["I"][:, 2]) * 16 + S["I"][:, 1]
    o = np.argsort(key, kind="stable")
    for name in ("I", "a", "tau", "fac", "u"):
        S[name] = S[name][o]
    S["key"] = key[o]
    return S


if __name__ == "__main__":
    f = f"{sys.argv[1]}/slim_G501.npz"
    Z, S = np.load(f), load(f, OLD)
    I = Z["I"].astype(int)
    key = (I[:, 0] * 2 * len(Z["P"]) + I[:, 2]) * 16 + I[:, 1]
    o = np.argsort(key, kind="stable")
    assert (key[o] == S["key"]).all()
    err_t = np.abs(Z["tau"][o].real - S["tau"].real).max() * C0
    err_a = np.median(np.abs(Z["a"][o] - S["a"]) / np.maximum(np.abs(Z["a"][o]), 1e-30))
    worst = np.quantile(np.abs(Z["a"][o] - S["a"]) / np.maximum(np.abs(Z["a"][o]), 1e-30), .999)
    print(f"old row rebuilt: path length off by {err_t * 1000:.3f} mm at most, field off by {err_a:.1e} (middle), {worst:.1e} (999 in 1000); "
          f"antennas off by {np.abs(S['ant'] - Z['ant']).max() * 1000:.2f} mm; {len(S['a'])} paths")
