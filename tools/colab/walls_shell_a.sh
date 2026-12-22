# walls agent: 1. check, wrapper with nothing filtered against the present scan of G502 west at three places. 2. fair shell, west. Also brings the real house's hollow copies home under a clear name.
. /content/clew/tools/colab/walls_shell_do.sh; date
for s in west east back boom; do cp /content/out/results/oneside/around/profile_hollow/G502_$s.npz $O/tmp_$s.npz && mv $O/tmp_$s.npz $O/REAL_hollow_G502_${s/boom/front}.npz; done
for p in 0:0.4,0.6 1:4.8,5.0 2:8.8,9.0; do export PART=p${p%%:*} ONLYX=${p#*:}; trace all west check$PART; done; unset PART ONLYX
python3 - <<'P'
import numpy as np
a = np.load("/content/clew/data/oneside/walk_A_bnd_h_west_vG502.npz"); key = lambda q: [tuple(np.round(np.r_[t, r], 3)) for t, r in zip(q["tx"], q["rx"])]; ix = {k: i for i, k in enumerate(key(a))}
for p in range(3):
    b = np.load(f"data/oneside/walk_A_bnd_h_west_vG502_SHELL_allp{p}.npz"); o = [ix[k] for k in key(b)]
    for h in ("H", "H_hollow"): A, B = a[h][o], b[h]; print(f"place {p} {h}: {len(o)} pairs, difference {10 * np.log10((abs(A - B) ** 2).sum() / (abs(A) ** 2).sum()):.1f} dB under the signal")
P
trace fair west fair_west; bring fair west; echo END
