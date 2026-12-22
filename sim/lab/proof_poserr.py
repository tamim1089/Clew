"""How exactly must the walking antennas know their distance to the wall, and how good must the receiver be? Simulated G502,
1.0 m, yard removed, west + east.
The stored scans assume every position is exact. Here the data get the phase of an antenna that stood e metres closer than
believed (both antennas of a rigid panel, path -2e, good near normal incidence). The image and the scorer are the team's own:
neon_hood_reconstruct.focus_side_fullband and claude_p1_score4.score, unchanged.
Kinds: exact | seed<n> (exact positions, another draw of the 1 uW noise) | noise<dB> (receiver that much noisier than
the 6 dB noise figure assumed everywhere else) | rand<mm> (independent per panel place and row) | sway<cm> (walking sway, peak to peak, step pair 1.33 m)
| move<ms> (the panel sways 5 cm peak to peak at 1.5 Hz WHILE one sweep of <ms> milliseconds runs, so each tone is taken at
another distance; 40 ms is a LibreVNA at 50 kHz IF bandwidth, 400 ms at 1 kHz)
Usage: taskset -c 1 nice -n 19 .venv/bin/python sim/lab/proof_poserr.py exact rand5 sway5"""
import os, sys, tempfile, zlib
os.environ.setdefault("PAIRS", "west")
sys.path[:0] = ["sim", "sim/lab"]
import numpy as np
import claude_p1_score4 as S4
import neon_hood_reconstruct as H

D = "results/neon/raw_hollow_G502_%s_d100_noext_fb40.npz"
T = tempfile.mkdtemp()


def offset(kind, x, z, rng):
    kind = kind.split("#")[0]  # "rand5#2": the same size, another draw
    if kind == "exact" or kind.startswith(("seed", "noise", "move")):
        return np.zeros_like(x)
    place, inv = np.unique(np.round(x, 3) * 1000 + np.round(z, 2), return_inverse=True)
    if kind.startswith("rand"):
        return rng.normal(0, float(kind[4:]) * 1e-3, len(place))[inv]
    pp = float(kind[4:]) * 1e-2
    phase = dict(zip(np.unique(np.round(z, 2)), rng.uniform(0, 2 * np.pi, 8)))
    return 0.5 * pp * np.sin(2 * np.pi * x / 1.33 + np.array([phase[v] for v in np.round(z, 2)]))


def moved(s, kind):
    seed = int(kind[4:]) if kind.startswith("seed") else 42
    q = dict(np.load(D % s))
    rng = np.random.default_rng(zlib.crc32(f"{kind} {s}".encode()))
    e = offset(kind, q["tx"][:, 0].astype(float), q["tx"][:, 2].astype(float), rng)
    q["H_hollow"] = q["H_hollow"] * np.exp(2j * np.pi * q["freqs"][None] * 2 * e[:, None] / 299792458.0).astype(np.complex64)
    if kind.startswith("move"):
        t = np.arange(len(q["freqs"])) / len(q["freqs"]) * float(kind[4:].split("#")[0]) * 1e-3
        e2 = 0.025 * np.sin(2 * np.pi * 1.5 * t[None] + rng.uniform(0, 2 * np.pi, len(e))[:, None])
        q["H_hollow"] = (q["H_hollow"] * np.exp(2j * np.pi * q["freqs"][None] * 2 * e2 / 299792458.0)).astype(np.complex64)
    if kind.startswith("noise"):  # same budget as focus_side_fullband, raised by X dB
        t_tone = (128 / 8 / 1.2) / (len(q["tx"]) / (np.ptp(q["tx"][:, 0]) + 0.4)) / len(q["freqs"])
        s2 = 1.380649e-23 * 290 * 10 ** 0.6 / (t_tone * 1e-6 * 10 ** 0.6) * (10 ** (float(kind[5:].split("#")[0]) / 10) - 1)
        H_ = q["H_hollow"]
        q["H_hollow"] = H_ + np.complex64(np.sqrt(s2 / 2)) * (rng.standard_normal(H_.shape) + 1j * rng.standard_normal(H_.shape)).astype(np.complex64)
    p = f"{T}/raw_hollow_G502_{s}_moved.npz"
    np.savez(p, **q)
    _, x, d, M, _ = H.focus_side_fullband(p, "G502", s, seed=seed)
    os.remove(p)
    return x, d, M


if __name__ == "__main__":
    for k in sys.argv[1:]:
        S4.score(moved, k)
    os.rmdir(T)
