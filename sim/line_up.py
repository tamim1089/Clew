"""Line up every sweep of a scan on the echo of the house's own front, so that small mistakes in where the antennas stood no longer matter for the walls.

  python sim/line_up.py <scan.npz> <lined_up.npz> [rows, default 2.3,2.8]

Each sweep gets one delay and one phase, read from the loudest echo near the place where the house front should be. Nothing about the inside of the house is used.
Antenna heights are set to the nearest intended row, because the focusing program groups antennas by height rounded to 1 cm.
`dist` in the scan (middle distance to the house front, metres) must be taped to 5 cm. Errors of 10 cm from stop to stop are fine (simulated, G502 from 20 m, docs/hardware.md).
"""
import sys
import numpy as np

C0 = 299792458.


def line_up(H, tx, rx, freqs, dist):
    """(sweeps lined up, metres each antenna pair stood too far from the house, against the middle sweep)"""
    f = np.asarray(freqs, float); win = np.blackman(len(f)); n = 16384; step = C0 / (f[1] - f[0]) / n
    path = np.sqrt(((rx - tx)[:, [0, 2]] ** 2).sum(1) + (2 * dist) ** 2)          # out and back to the front, metres
    near = np.arange(-.6, 1.2, .002)                                              # where to look, metres of path; later side is wider because a garden wall delays the echo
    t = np.fft.ifft(H * win, n=n, axis=1); at = ((path[:, None] + near) / step) % n; i = at.astype(int); w = at - i
    a = np.abs((1 - w) * np.take_along_axis(t, i % n, 1) + w * np.take_along_axis(t, (i + 1) % n, 1))
    late = near[a.argmax(1)]; mid = np.median(late)
    G = H * np.exp(2j * np.pi * f * (late - mid)[:, None] / C0)
    front = (G * win * np.exp(2j * np.pi * f * (path + mid)[:, None] / C0)).sum(1)
    return G * np.exp(-1j * np.angle(front))[:, None], (late - mid) / 2


if __name__ == "__main__":
    src, dst = sys.argv[1:3]; rows = np.array([float(r) for r in (sys.argv[3] if len(sys.argv) > 3 else "2.3,2.8").split(",")])
    z = dict(np.load(src)); tx, rx = z["tx"].astype(float), z["rx"].astype(float)
    for p in (tx, rx):
        nearest = np.abs(p[:, 2:3] - rows).argmin(1); off = np.abs(p[:, 2] - rows[nearest]).max()
        assert off < .1, f"an antenna is {off:.2f} m away from every row {rows}: give the right rows"
        p[:, 2] = rows[nearest]
    G, off = line_up(z["H_hollow"].astype(complex), tx, rx, z["freqs"], float(z["dist"]))
    edge = np.mean(np.abs(off - np.median(off)) > .25)
    if edge > .02: print(f"careful: in {100 * edge:.0f} of 100 sweeps the front echo sat over 25 cm from where it should be; check the distance and the front echo")
    z.update(H_hollow=G.astype(np.complex64), tx=tx.astype(np.float32), rx=rx.astype(np.float32), lined_up=1); np.savez(dst, **z)
    print(f"{len(off)} sweeps lined up; stops were {100 * np.std(off):.1f} cm off on average, {100 * np.abs(off).max():.0f} cm at most")
