"""Hollow block of Stone's shape (NISTIR 6055, 194 mm, bare) with empty cores against foam-filled cores. CALCULATED, straight on, 10 waves."""
import numpy as np, block_shape as B
F = np.arange(1.6e9, 4.81e9, .05e9)
for e, tan in ((5., .05), (6., .1)):
    c = B.eps(e, tan); s = (.034, [(1., c)])
    def run(core):
        L = [s, (.126, [(.0695 / .1975, c), (.128 / .1975, core)]), s]
        return np.array([B.layers([(a, [(w, q(f)) for w, q in b]) for a, b in L], f, .1975, 0, N=10) for f in F])
    empty = run(B.air)
    for ef in (1.05, 1.1, 1.5):
        foam = run(B.eps(ef, .002))
        for k, name in ((1, "passage"), (0, "echo")):
            all_ = 10 * np.log10(np.mean(abs(foam[:, k]) ** 2) / np.mean(abs(empty[:, k]) ** 2))
            band = [10 * np.log10(np.mean(abs(foam[m, k]) ** 2) / np.mean(abs(empty[m, k]) ** 2)) for m in ((F >= a - 1e6) & (F <= a + .8e9 + 1e6) for a in (1.6e9, 2.4e9, 3.2e9, 4.0e9))]
            tone = np.abs(20 * np.log10(abs(foam[:, k]) / abs(empty[:, k]))).max()
            print(f"concrete {e}, foam {ef}: {name:7s} 1.6-4.8 GHz {all_:+.1f} dB, by band {np.round(band, 1)}, worst tone {tone:.1f} dB")
