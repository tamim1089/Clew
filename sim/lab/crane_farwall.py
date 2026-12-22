"""One try: per-column drawing limit from the far outer wall's echo (docs/debate/agents/crane/limit.md). G502 east+west, 1.0 m, yard removed. Simulated. Truth only scores. No arguments."""
import sys; sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, crane_limit_maps as L, things_physics as P
C = L.C; u, v, WL = C.u, C.v, C.WL; db = lambda x: 10 * np.log10(np.mean(np.abs(x) ** 2))
loss2 = -2 * db(P.T_IN); refl = db(P.R_IN) - db(P.R_OUT); W, at, has, hd = C.truth(WL); E = []
for s in ("west", "east"):
    far = L.EXT[s][:, (L.vx >= 14.5) & (L.vx <= 15.4)].max(1); T = np.where(far > -900, far + loss2 + refl, np.nan)
    print(f"{s}: far wall value in {np.isfinite(T).sum()} of {len(u)} columns, limit median {np.nanmedian(T):.1f} dB over side middle (10 to 90 %: {np.nanpercentile(T,10):.1f} to {np.nanpercentile(T,90):.1f})")
    E.append(np.where(np.isfinite(T)[:, None] & (L.IN[s] > -900), L.IN[s] - T[:, None], -999.))
on = C.on_at(np.fmax(*E), 0.)
print(f"two-way loss of one inner wall {loss2:.1f} dB, reflection term {refl:.1f} dB")
med = np.median(u)
for name, m in (("whole walk", u > -1), ("first half", u < med), ("second half", u >= med)):
    o = on & m[:, None]
    for forgive in (False, True):
        _, d, w, _ = C.count(o, WL, forgive); hit = sum((np.abs(v[o[k]] - at[n]) <= .2).any() for n in range(len(W)) for k in np.flatnonzero(has[n] & m))
        s, wr = hit / (has & m[None]).sum(), w / max(d, 1e-9)
        print(f"{name:12s}{' doorways forgiven' if forgive else '':19s} shown {s:.2f} wrong {wr:.2f}, {d:.1f} m drawn" + ("" if forgive else (" PASS" if s >= .6 and wr <= .2 else " FAIL")))
