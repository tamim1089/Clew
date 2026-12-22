"""Focus the side scans on horizontal slices of the house (simulated data). A sofa or a bed is lower than the antennas, so its face sends nothing straight back;
the corner where it meets the floor does. All antenna heights are summed in phase, so an echo is placed by its height as well as its depth.
Usage: python floor_map.py <walk.npz> <out.npz>      complex slices (nz, ny, nx) on a 5 cm grid in the side's own frame; slices of several scans of one side can be added."""
import os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.dirname(HERE)]
import numpy as np
C0 = 299792458.0; ZS = (0.0, 0.3, 0.6, 0.9, 1.3, 1.65, 2.1); STEP = 0.05; WALL = 0.2 * (np.sqrt(3.5) - 1)


def slices(H, tx, rx, f, L=15.0, D=15.0, dev=None):
    import torch
    dev = dev or ("cuda" if torch.cuda.is_available() else "cpu"); T = lambda a, t=torch.float32: torch.as_tensor(np.asarray(a), dtype=t, device=dev)
    n = 4096; w = np.hanning(len(f) + 2)[1:-1]; df = f[1] - f[0]; P = torch.fft.ifft(T(H * w, torch.complex64), n=n, dim=1); dr = C0 / (n * df)
    x = np.arange(STEP / 2, L, STEP); y = np.arange(STEP / 2, D, STEP); gx, gy = T(x)[None, :], T(y)[:, None]; out = torch.zeros((len(ZS), len(y), len(x)), dtype=torch.complex64, device=dev)
    k0 = 2 * np.pi * f[0] / C0
    for i in range(len(tx)):
        mid = (tx[i][0] + rx[i][0]) / 2
        for q, z in enumerate(ZS):
            a = torch.sqrt((gx - float(tx[i][0])) ** 2 + (gy - float(tx[i][1])) ** 2 + (z - float(tx[i][2])) ** 2) + torch.sqrt((gx - float(rx[i][0])) ** 2 + (gy - float(rx[i][1])) ** 2 + (z - float(rx[i][2])) ** 2) + 2 * WALL
            u = a / dr; j = u.long().clamp(0, n - 2); g = u - j; s = P[i][j] * (1 - g) + P[i][j + 1] * g
            out[q] += s * torch.exp(1j * k0 * a) * ((gx - mid).abs() < 0.7 * (gy + 1.8))     # only spots within about 35 degrees of straight ahead
    return out.cpu().numpy()


if __name__ == "__main__":
    d = np.load(sys.argv[1]); t = time.time(); I = slices(d["H"], d["tx"], d["rx"], d["freqs"].astype(float)); np.savez(sys.argv[2], I=I, zs=ZS, pairs=len(d["tx"]), status="simulated"); print(sys.argv[2], I.shape, f"{time.time() - t:.0f} s")
