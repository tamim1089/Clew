"""Fox: per piece, own echo (v1 minus v2) against walls and leftovers at the same depth, G502 west, from fox_furnpix.py slices. SIMULATED."""
import sys, os, glob, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import things_score as T
Z = [np.load(f"{sys.argv[1]}/pix{i}.npz") for i in range(4)]
u, d, ref = Z[0]["u"], np.concatenate([z["d"] for z in Z]), float(Z[0]["ref"])
I = np.concatenate([z["img"] for z in Z], axis=-1)                     # scan, group, height, u, d
pw = lambda x: (np.abs(x) ** 2).mean(0).max(0)                          # combine row groups by power, best height
dB = lambda p: 10 * np.log10(p / ref + 1e-30)
field, raw, v2, own, sc = pw(I[1]), pw(I[0]), pw(I[3]), pw(I[2] - I[3]), pw(I[4] - I[2])
Hs = T.house_from_villa("G502"); P = Hs["pieces"]
import villa as V
mat = {f["name"]: f.get("mat", "?").replace("itu_", "") for f in V.FURNITURE}
def box(y0, y1, x0):                                                   # near face window in (u, d)
    return np.flatnonzero((u >= y0 - 0.1) & (u <= y1 + 0.1)), np.flatnonzero((d >= x0 - 0.15) & (d <= x0 + 0.35))
used = np.zeros(field.shape, bool)
for p in P:
    x0, x1, y0, y1 = p["box"][:4]; used[np.ix_((u >= y0 - 0.2) & (u <= y1 + 0.2), (d >= x0 - 0.2) & (d <= x1 + 0.4))] = True
living = [b for _, b in T.LIVING[("G502", "v4_people")]]
for x0, x1, y0, y1 in living: sc[np.ix_((u >= y0 - 0.5) & (u <= y1 + 0.5), (d >= x0 - 0.3) & (d <= x1 + 0.8))] = np.nan
walls = [w for w in T.walls_of(Hs, "west")]
rows = []
for p in P:
    x0, x1, y0, y1, z0, z1 = p["box"]; iu, idd = box(y0, y1, x0); n = len(iu)
    o = own[np.ix_(iu, idd)].max(); fp = field[np.ix_(iu, idd)].max(); rp = raw[np.ix_(iu, idd)].max()
    decoy = [(field[s:s + n][:, idd].max(), raw[s:s + n][:, idd].max(), v2[s:s + n][:, idd].max())
             for s in range(0, len(u) - n + 1, 4) if used[s:s + n][:, idd].mean() < 0.1]
    band = np.zeros(field.shape, bool); band[:, idd] = True
    dec = np.array(decoy) if decoy else np.full((1, 3), np.nan)
    front = [w["name"] for w in walls if w["depth"] < x0 - 0.05 and min(y1, w["b"]) - max(y0, w["a"]) > 0.3 * (y1 - y0)]
    rows.append(dict(name=p["name"], mat=mat[p["name"]], w=y1 - y0, h=z1, x=x0, front=",".join(front) or "no",
                     own=dB(o), field=dB(fp), raw=dB(rp), wall=dB(v2[np.ix_(iu, idd)].max()),
                     left=dB(np.median(dec[:, 0])), leftmax=dB(dec[:, 0].max()), beat=float(np.mean(fp > dec[:, 0])), beatraw=float(np.mean(rp > dec[:, 1])),
                     nd=len(decoy), sc=dB(np.nanpercentile(sc[band & ~used], 95))))
rows.sort(key=lambda r: r["x"])
print("piece | material | width m | height m | behind outer wall m | inner wall in front | own echo | as scanned, wall removed | empty house there | leftover typical/loudest | share of same-size decoys beaten (wall removed / raw) | scatter bound | decoys")
for r in rows:
    print(f"{r['name']} | {r['mat']} | {r['w']:.1f} | {r['h']:.2f} | {r['x']:.1f} | {r['front']} | {r['own']:.0f} | {r['field']:.0f} | {r['wall']:.0f} | {r['left']:.0f}/{r['leftmax']:.0f} | {r['beat']:.2f}/{r['beatraw']:.2f} | {r['sc']:.0f} | {r['nd']}")
