"""Can marks tell a true wall from empty floor at the same depth, before and after the garden wall copy is removed? G501, west, east, back, ground floor, simulated, no wall rule. 0.5 m pieces, 0.25 m deep; score = share of antenna heights with a mark."""
import numpy as np, json
B = "results/oneside/around/echo5/"; m = json.loads(str(np.load("data/err/v6b/cache/G501.npz")["meta"])); W, D = m["W"], m["DEPTH"]; across = dict(west=lambda t: t, east=lambda t: W - t, back=lambda t: D - t); DX, DY = .5, .05; S, INFO = {}, None
for k, f in (("raw", "raw/soft"), ("mask", "mask/soft"), ("echo5b", "v2/soft")):
    rows = []; band = []; inf = []
    for s in ("west", "east", "back"):
        d = np.fromfile(f"{B}{f}/spray_G501_h_{s}_cf0.3_rep.bin", np.float32).reshape(-1, 5); w, dep = (W, D) if s == "back" else (D, W); d = d[(d[:, 0] > 0) & (d[:, 0] < w) & (d[:, 1] > .2) & (d[:, 1] < dep)]; hs = np.unique(np.round(d[:, 2], 2)); nx, ny = int(w / DX), int(9 / DY); A = np.zeros((len(hs), nx, ny), bool)
        i, j, h = (d[:, 0] / DX).astype(int).clip(0, nx - 1), np.floor(d[:, 1] / DY).astype(int), np.searchsorted(hs, np.round(d[:, 2], 2)); ok = j < ny; A[h[ok], i[ok], j[ok]] = True; print(k, s, "marks", len(d), "heights", hs)
        V = np.array([A[:, :, max(q - 2, 0):q + 3].any(2).mean(0) for q in range(ny)]).T; none = ~A.any((0, 1)); empty = np.array([none[max(q - 2, 0):q + 3].any() for q in range(ny)])
        walls = [(across[s](t), sp) for t, sp in m["T"]["x" if s == "back" else "y"]]
        for a in range(nx):
            p = (a + .5) * DX; T = [e + .087 * n for n, e in enumerate(sorted(e for e, sp in walls if any(u <= p <= v for u, v in sp)))]
            for q in range(int(.7 / DY), ny):
                y = (q + .5) * DY; g = min([abs(y - t) for t in T] or [9]); c = 1 if g <= .05 else 0 if g > .35 else -1
                if c >= 0: rows.append(V[a, q]); band.append(empty[q]); inf.append((c, y, "web".index(s[0]), bool(T) and y > T[0] + .1))
    S[k] = np.array(rows); INFO = np.array(inf, float); S[k + "_band"] = np.array(band)
c, y, side, behind = INFO.T; behind = behind > 0
def beat(v, use):
    u = []
    for s in range(3):
        for lo in np.arange(.7, 9, .5):
            b = use & (side == s) & (y >= lo) & (y < lo + .5); t, e = v[b & (c == 1)], v[b & (c == 0)]
            if len(t) and len(e): u.append((len(t), np.mean([(e < x).mean() + .5 * (e == x).mean() for x in t]), np.mean([(e >= x).mean() < .01 for x in t])))
    u = np.array(u); g = u[:, 0] / u[:, 0].sum(); return (g * u[:, 1]).sum(), (g * u[:, 2]).sum(), int(u[:, 0].sum())
out = ~S["mask_band"]; print("depths the mask empties: %.2f of the empty places, %.2f of the true places" % (S["mask_band"][c == 0].mean(), S["mask_band"][c == 1].mean()))
for n, sel in (("all walls", np.ones(len(c), bool)), ("walls behind another wall", (c == 0) | behind)):
    for w, o in (("all depths", np.ones(len(c), bool)), ("only depths the mask leaves", out)):
        print(f"{n}, {w}:", "; ".join("%s beats an empty place %.2f, over 99 %% of them %.2f" % (k, *beat(S[k], sel & o)[:2]) for k in ("raw", "mask", "echo5b")), f"({beat(S['raw'], sel & o)[2]} true places)")
t = c == 1
for n, u in (("first walls", t & ~behind), ("walls behind", t & behind)): print(f"{n}: true places with marks at half the heights or more: raw {(S['raw'][u] >= .5).mean():.2f};", "; ".join(f"{k} {(S[k][u] >= .5).mean():.2f}, lost {((S['raw'][u] >= .5) & (S[k][u] < .5)).sum() / max((S['raw'][u] >= .5).sum(), 1):.2f} of those raw had" for k in ("mask", "echo5b")))
e = c == 0; print("empty places with marks at half the heights or more:", "; ".join(f"{k} {(S[k][e] >= .5).mean():.2f}" for k in ("raw", "mask", "echo5b")))
