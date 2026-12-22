# Lynx: sender at one place, receiver at another, for moving people. Saved coverage runs s3 (simulated, -7 dBsm, 8 bodies a floor).
import numpy as np
D = "results/oneside/around/people/v4/s3/"
st = np.load(D + "cover_G501_0.npz")["stops"]; side = st[:, 0].astype(int)
for v in ("G501", "G502"):
    R = np.concatenate([np.load(D + f"cover_{v}_{f}.npz")["R"][0] for f in (0, 1)])   # bodies x 32 x 32
    d = np.einsum("pii->pi", R); iu = np.triu_indices(32, 1)
    cross = R[:, iu[0], iu[1]]; best = np.maximum(d[:, iu[0]], d[:, iu[1]])
    kind = np.where(side[iu[0]] == side[iu[1]], "same side", np.where(np.abs(side[iu[0]] - side[iu[1]]) % 2 == 0, "opposite", "neighbour"))
    print(v, "side ids", sorted(set(side)), f"pair beats both its single places in {np.mean(cross > best)*100:.1f} % of cases")
    for k in ("same side", "neighbour", "opposite"):
        m = kind == k
        print(f"   {k:10s}: share {np.mean(cross[:, m] > best[:, m])*100:5.1f} %, middle pair/best single {10*np.log10(np.median(cross[:, m]/np.maximum(best[:, m],1e-9))):6.1f} dB")
    lost = d.sum(1) < 60
    print(f"   bodies not found by 32 singles: {lost.sum()} of {len(d)}; of those, a single cross pair reaches 60: {(cross[lost].max(1) >= 60).sum() if lost.any() else 0}")
