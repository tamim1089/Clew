"""The frozen detector (people_v3.py, unchanged) with a radar that moves a little: only House.still is replaced by a faster single-precision one. Simulated.
JIT = movement of the whole mast on each axis, mm rms over a stop (slow sway spectrum). CLEAN = most patterns that may be read from the outer wall's echo and taken out (0 = off). Usage as people_v3.py run; check = same numbers as the slow version."""
import sys, time, numpy as np, torch, people_v3 as P
PA, F, C0, dev, c64, RATE = P.PA, P.F, P.C0, P.dev, P.c64, P.RATE; SLOW = P.House.still


def still(s, i, rng, rms):
    n = s.B.shape[1]; q = np.fft.rfftfreq(n, 1 / RATE); d = np.array([np.fft.irfft(np.fft.rfft(rng.standard_normal(n)) * np.where(q > 0, 1 / np.maximum(q, 0.05), 0) * (q < 0.5), n) for _ in range(3)]); d *= rms / d.std(1)[:, None]
    if not hasattr(s, "pp"): s.pp = {}
    if i not in s.pp:
        R = s.paths[s.paths[:, 0] == i]; f = torch.tensor(np.asarray(F), dtype=torch.float64, device=dev); L = []
        for p in range(len(s.pairs)): r = R[R[:, 1] == p]; a = torch.tensor(r[:, 2] + 1j * r[:, 3], dtype=torch.complex128, device=dev)[:, None] * torch.exp(-2j * np.pi * torch.tensor(r[:, 4] + 1j * r[:, 5], dtype=torch.complex128, device=dev)[:, None] * (f - 3.2e9)); e = (a.abs() ** 2).mean(1); o = e.argsort(descending=True); k = o[: int((e[o].flip(0).cumsum(0).flip(0) > 1e-7 * e.sum()).sum())]; L.append((a[k].to(c64), torch.tensor(r[:, 6:9], dtype=torch.float32, device=dev)[k]))          # the weakest paths, together 70 dB under the rest, are left out
        s.pp[i] = L
    D = torch.tensor(d[:, ::2], dtype=torch.float32, device=dev); B = 2 * torch.tensor(s.B[:, ::2], dtype=torch.float32, device=dev).to(c64); w = torch.tensor(2 * np.pi * np.asarray(F) / C0, dtype=torch.float32, device=dev); out = torch.zeros(s.K, len(s.pairs), len(F), dtype=c64, device=dev)
    for p, (a, u) in enumerate(s.pp[i]):
        if not len(a): continue
        g = u @ D                                                    # path shortening [path, time], metres
        for m in range(0, len(F), 100): out[:, p, m:m + 100] = B @ (a[:, None, m:m + 100] * torch.expm1(1j * (g[:, :, None] * w[m:m + 100]).to(c64))).sum(0)          # minus the still picture, which the patterns drop anyway
    return out * (10 ** (-14 / 20) * 2 / np.sqrt(n)), torch.tensor((s.B @ d[1] / PA.DSW * 2 / np.sqrt(n)).astype(np.float32), device=dev)


P.House.still = still
if __name__ == "__main__" and sys.argv[1] == "check":
    H = P.House()
    for r in (0.5e-3, 5e-3): t = time.time(); a, x = still(H, 0, np.random.default_rng(1), r); a.abs().sum().item(); t1 = time.time(); b, y = SLOW(H, 0, np.random.default_rng(1), r); print(r, "difference", float((a - b).abs().max() / b.abs().max()), "scale over noise, dB", 10 * np.log10(float((b.abs() ** 2).mean()) / (2 * float(H.sig) ** 2)), "time", t1 - t, time.time() - t1)
elif __name__ == "__main__": P.main()
