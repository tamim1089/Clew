"""Small calculations that decide lynx test rows: code side lobes, lens weight, tiles, cloth, long listening. Calculated."""
import numpy as np
c = 299792458.
rng = np.random.default_rng(0)
for N in (10**4, 10**5, 10**6):                       # noise waveform: matched filter side lobe level against N = bandwidth x time
    x = rng.standard_normal(N) + 1j * rng.standard_normal(N); r = np.fft.ifft(np.abs(np.fft.fft(x)) ** 2)
    print(f"noise code N={N:.0e}: rms side lobe {10*np.log10(np.mean(np.abs(r[1:])**2)/abs(r[0])**2):.0f} dB, rule -10log10(N) = {-10*np.log10(N):.0f} dB")
sl = -10 * np.log10(83.5e6 * .25); print(f"83.5 MHz for 0.25 s: side lobes {sl:.0f} dB; under leak -30 dB gives {-30+sl:.0f}, under wall -54 gives {-54+sl:.0f} dB; person -90 dB")
D, n, rho = .6, 1.52, 950.; t = D * D / (8 * D * (n - 1)); m = np.pi * D * D * t / 8 * rho
print(f"solid plastic lens {D} m, focal {D} m: {t*100:.0f} cm thick, {m:.0f} kg")
F = np.linspace(1.6e9, 4.8e9, 321)
def stack(layers):                                     # straight-on reflection and transmission of flat layers in air
    M = np.broadcast_to(np.eye(2, dtype=complex), (len(F), 2, 2)).copy()
    for d, er, sig in layers:
        e = er - 1j * sig / (2 * np.pi * F * 8.854e-12); q = np.sqrt(e); p = 2 * np.pi * F / c * q * d
        L = np.empty_like(M); L[:, 0, 0] = L[:, 1, 1] = np.cos(p); L[:, 0, 1] = 1j * np.sin(p) / q; L[:, 1, 0] = 1j * q * np.sin(p)
        M = M @ L
    a, b, cc, d_ = M[:, 0, 0], M[:, 0, 1], M[:, 1, 0], M[:, 1, 1]; den = a + b + cc + d_
    return (a + b - cc - d_) / den, 2 / den
def echo_depth(T):                                     # extra delay through the layers, as depth
    ph = np.unwrap(np.angle(T)); return -np.polyfit(2 * np.pi * F, ph, 1)[0] * c
db = lambda z: 20 * np.log10(np.median(np.abs(z)))
blk = (.1, 3.5, .08); tile = (.01, 6.0, .01)
for name, lay in (("10 cm block", [blk]), ("block with 1 cm tile", [tile, blk]), ("block tiled both sides", [tile, blk, tile])):
    R, T = stack(lay); print(f"{name:24s}: there-and-back through {2*db(T):.1f} dB, own echo {db(R):.1f} dB, extra depth {echo_depth(T)*100:.1f} cm")
for sig, name in ((.01, "dry curtain"), (.5, "damp curtain")):
    R, T = stack([(.01, 1.5, sig)]); print(f"{name} 1 cm: there-and-back {2*db(T):.1f} dB, own echo {db(R):.1f} dB")
skin = 1 / np.sqrt(np.pi * 3e9 * 4e-7 * np.pi * 3.5e7); R, T = stack([(1e-5, 1, 3.5e7)]); print(f"10 um aluminium foil: there-and-back {2*db(T):.0f} dB, skin depth {skin*1e6:.1f} um")
# long listening and place choice on the saved coverage runs
P = "results/oneside/around/people/v4/s3/"
M = lambda v: np.vstack([np.einsum("pii->pi", np.load(P + f"cover_{v}_{f}.npz")["R"][0]) for f in (0, 1)])
for vn in ("G501", "G502"):
    X = M(vn); out = {k: [] for k in ("8 places", "4x longer at best two, in step", "4x longer, half in step", "6 new places instead", "16 walking + 1 fixed 2.5x", "17 places")}
    for o in range(32):
        first = (4 * np.arange(8) + o) % 32; new = (first[:6] + 2) % 32; walk = (2 * np.arange(16) + o) % 32
        for row in X:
            v = np.sort(row[first])[::-1]; s = v.sum()
            out["8 places"].append(s >= 60); out["4x longer at best two, in step"].append(s + 3 * (v[0] + v[1]) >= 60)
            out["4x longer, half in step"].append(s + v[0] + v[1] >= 60); out["6 new places instead"].append(s + row[new].sum() >= 60)
            rest = [p for p in range(32) if p not in walk]; w = row[walk].sum()
            out["16 walking + 1 fixed 2.5x"] += [w + 2.5 * row[p] >= 60 for p in rest]; out["17 places"] += [w + row[p] >= 60 for p in rest]
    print(vn, " | ".join(f"{k} {np.mean(v):.2f}" for k, v in out.items()))
