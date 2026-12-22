"""Raw picture stacks for the doorway and furniture work: every side scan focused on a flat grid at every antenna height, with no filter and no threshold. Simulated, receiver noise added as in oneside.py.
Each point of the grid adds the pairs whose middle lies within an aperture around it (waves traced back to where they came from, as migration in oil exploration), so the edge of a wall is as sharp as the aperture allows.
Two apertures: narrow 0.4 m and wide min(1.5, 0.35 * distance). Level in dB as uint8 (0.5 dB steps from -200). Outer wall delay taken off, inner walls not (each one crossed puts a thing 0.087 m too deep).
Usage: VILLA=G41 HARD=1 PYTHONPATH=sim:sim/lab python doors5_vol.py <scan folder> <out folder>     writes <villa>.npz: <side> (2 apertures, 12 heights, along, depth) in the side's own frame, z, and truth as json"""
import os, sys, json
import numpy as np, oneside as O, villa as V
C0 = 299792458.0; STEP, DSTEP = 0.05, 0.04; SIDES = ("west", "east", "back", "front"); KINDS = ("foot", "low", ""); Z = (0.35, 0.50, 0.65, 1.50, 1.65, 1.80, 2.00, 2.15, 2.30, 2.55, 2.67, 2.80); W = 15.0; NF = 4096


def image(H, tx, rx, f, far, deep):
    """(narrow, wide) |image| on (along, depth)."""
    P = np.fft.ifft(H * np.hanning(len(f)), n=NF, axis=1).astype(np.complex64); dL = C0 / (NF * (f[1] - f[0])); u = np.arange(STEP / 2, far, STEP); y = np.arange(DSTEP / 2, deep, DSTEP); mid = (tx[:, 0] + rx[:, 0]) / 2; dist = -float(tx[0, 1])
    order = np.argsort(mid); P, tx, rx, mid = P[order], tx[order], rx[order], mid[order]; out = np.zeros((2, len(u), len(y)), np.float32); ap = np.minimum(1.5, .35 * (y + dist)); k0 = 2 * np.pi * f[0] / C0
    for i, x in enumerate(u):
        a, b = np.searchsorted(mid, (x - 1.5, x + 1.5)); g = slice(a, b); L = 0
        for q in (tx[g], rx[g]):
            dx = np.abs(q[:, 0] - x)[:, None]; r = np.hypot(dx, y + dist); c = (y + dist) / r; L = L + r + V.EXT_T * (np.sqrt(V.HB_EPS - (1 - c * c)) - c)
        s = L / dL; j = s.astype(np.int32); w = s - j; j = np.minimum(j, NF - 2); n = np.arange(a, b)[:, None]; v = ((1 - w) * P[n, j] + w * P[n, j + 1]) * np.exp(1j * k0 * L); m = np.abs(mid[g] - x)[:, None]
        for q, t in enumerate((m < .4, m < ap)): t = np.broadcast_to(t, v.shape) * (np.cos(np.pi / 2 * np.minimum(m / (ap if q else .4), 1)) ** 2); out[q, i] = np.abs((v * t).sum(0)) / np.maximum(t.sum(0), 1)
    return out


def image_gpu(H, tx, rx, f, far, deep, n=20):
    """The same as image(), on the graphics card, n columns at a time."""
    import torch
    c = lambda a, d=torch.float32: torch.as_tensor(a, dtype=d, device="cuda"); mid = (tx[:, 0] + rx[:, 0]) / 2; o = np.argsort(mid); H, tx, rx, mid = H[o], tx[o], rx[o], mid[o]; dist = -float(tx[0, 1])
    P = torch.fft.ifft(c(H * np.hanning(len(f)), torch.complex64), n=NF, dim=1); dL = C0 / (NF * (f[1] - f[0])); u = np.arange(STEP / 2, far, STEP); y = c(np.arange(DSTEP / 2, deep, DSTEP), torch.float64); ap = torch.clamp(.35 * (y + dist), max=1.5); k0 = 2 * np.pi * f[0] / C0; out = []
    for i in range(0, len(u), n):
        x = u[i:i + n]; a, b = np.searchsorted(mid, (x[0] - 1.5, x[-1] + 1.5)); X = c(x, torch.float64)[:, None]; L = 0
        for q in (tx[a:b, 0], rx[a:b, 0]): r = torch.hypot((c(q, torch.float64)[None] - X)[..., None], y + dist); g = (y + dist) / r; L = L + r + V.EXT_T * (torch.sqrt(V.HB_EPS - (1 - g * g)) - g)
        s = L / dL; j = s.long().clamp(max=NF - 2); w = (s - j).float(); p = torch.arange(a, b, device="cuda")[None, :, None].expand_as(j); v = ((1 - w) * P[p, j] + w * P[p, j + 1]) * torch.polar(torch.ones_like(w), (k0 * L % (2 * np.pi)).float()); m = (c(mid[a:b], torch.float64)[None] - X).abs()[..., None]; o2 = []
        for A in (torch.full_like(ap, .4), ap): t = (m < A) * torch.cos(np.pi / 2 * torch.clamp(m / A, max=1)) ** 2; o2.append((v * t).sum(1).abs() / t.sum(1).clamp(min=1))
        out.append(torch.stack(o2).float().cpu().numpy())
    return np.concatenate(out, 1)


def truth():
    T = [dict(axis=w["axis"], at=w["at"], a=a, b=b, shut=any(f["name"] == f"door_{w['name']}_{i}" for f in V.FURNITURE)) for w in V.WALLS if w["name"].startswith("g_") for i, (a, b) in enumerate(w["doors"])]
    F = [dict(name=f["name"], cls=f["cls"], mat=f.get("mat"), box=[float(q) for q in f["box"]]) for f in V.FURNITURE if f["box"][4] < 3.4]
    return dict(doors=T, things=F, people=[dict(name=p["name"], box=[float(q) for q in p["box"]]) for p in V.PEOPLE if p["box"][4] < 3.4], stairs={k: v for k, v in V.STAIRS.items()}, walls=[dict(name=w["name"], axis=w["axis"], at=w["at"], a=w["a"], b=w["b"]) for w in V.WALLS if w["name"].startswith("g_")], damp=V.HARD_INFO.get("damp_db"), D=next(w["at"] for w in V.WALLS if w["name"] == "back"))


if __name__ == "__main__":
    v = os.environ["VILLA"]; T = truth(); D = T["D"]; out = {}; rng = np.random.default_rng(int(v[1:]))
    for s in SIDES:
        far, deep = (W, D) if s in ("back", "front") else (D, W); vol = {}
        for k in KINDS:
            p = f"{sys.argv[1]}/walk_A_bnd_h_{s}{k}_v{v}.npz"
            if not os.path.exists(p): continue                     # a height that was not scanned stays 0 = nothing measured
            z = np.load(p); H, tx, rx, f = z["H"], z["tx"].astype(float), z["rx"].astype(float), z["freqs"]; mz = (tx[:, 2] + rx[:, 2]) / 2
            for h in [q for q in Z if np.any(np.abs(mz - q) < .02)]:
                m = np.abs(mz - h) < .02; Hn = O.add_noise(H[m], f, O.t_eq(tx, m), rng)[0]; vol[h] = (image_gpu if os.environ.get("GPU") else image)(Hn, tx[m], rx[m], f, far, min(deep, 12.6))
        if vol: e = np.zeros_like(next(iter(vol.values()))); a = np.array([vol.get(h, e) for h in Z]).transpose(1, 0, 2, 3); out[s] = np.where(a > 0, np.clip((20 * np.log10(a + 1e-12) + 200) * 2, 1, 255), 0).astype(np.uint8)
    T["dist"] = -float(tx[0, 1]); T["gaps"] = getattr(V, "GAPS", None)
    np.savez_compressed(f"{sys.argv[2]}/{v}.tmp.npz", truth=json.dumps(T, default=float), z=np.array(Z), **out); os.replace(f"{sys.argv[2]}/{v}.tmp.npz", f"{sys.argv[2]}/{v}.npz"); print(v, {k: q.shape for k, q in out.items()}, flush=True)
