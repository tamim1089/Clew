"""Back-projection on the GPU with Dr.Jit (installed with Sionna). Same maths as e4_image._bp_chunk and
leg_comp, one thread per (pair, pixel), summed per pixel with scatter_reduce. Used when CLEW_GPU=1.
Self-check: python sim/e4_image.py bpcheck (with CLEW_GPU=1) compares it with the CPU image."""
import math
import numpy as np
import drjit as dr
from drjit.cuda import Float, UInt32, Bool

BLOCK = 1024                      # pairs per launch: 1024 x 12,144 pixels = 12 M threads


def _leg(ax, ay, px, py, comp, z, E):
    """Extra apparent path (m) and gain (dB) for one leg, as e4_image.leg_comp."""
    if comp == "none":
        return Float(0.0), Float(0.0)
    dx, dy = px - ax, py - ay
    tx = dr.select(dx > 0, (0.0 - ax) / dx, dr.select(dx < 0, (12.0 - ax) / dx, -math.inf))
    ty = dr.select(dy > 0, (0.0 - ay) / dy, dr.select(dy < 0, (8.0 - ay) / dy, -math.inf))
    L = dr.sqrt(dx * dx + dy * dy)
    via_x = tx > ty
    cos = dr.select(via_x, dr.abs(dx), dr.abs(dy)) / L
    t_in = dr.select(via_x, tx, ty)
    cx, cy = ax + t_in * dx, ay + t_in * dy
    through = Bool(False)
    if z < E.B.DOOR_TOP:
        for name, d0, d1 in E.OPENINGS:
            if name == "south":
                through |= ~via_x & (dy > 0) & (cx >= d0) & (cx <= d1)
            elif name == "north":
                through |= ~via_x & (dy < 0) & (cx >= d0) & (cx <= d1)
            elif name == "west":
                through |= via_x & (dx > 0) & (cy >= d0) & (cy <= d1)
            elif name == "east":
                through |= via_x & (dx < 0) & (cy >= d0) & (cy <= d1)
    inside = (px > 0) & (px < 12) & (py > 0) & (py < 8)
    solid = inside & ~through
    e = dr.select(solid, E.D_EXT * (dr.sqrt(E.ER - (1 - cos * cos)) - cos), 0.0)
    g = Float(0.0)
    if comp in ("amp", "amp_nodoor"):
        d_in = dr.minimum(dr.minimum(px, 12 - px), dr.minimum(py, 8 - py))
        ramp = dr.clip((d_in - E.AMP_START) / E.AMP_RAMP, 0.0, 1.0)
        g = dr.select(solid, E.AMP_LEG_DB * ramp, 0.0)
    if comp == "amp_nodoor":
        g = dr.select(inside & through, -200.0, g)
    return e, g


def backproject_gpu(g, freqs, pairs, tx, rx, comp, z, E):
    f0, df = float(freqs[0]), float(freqs[1] - freqs[0])
    PX, PY = np.meshgrid(E.XC, E.YC, indexing="ij")
    pxn, pyn = Float(PX.ravel().astype(np.float32)), Float(PY.ravel().astype(np.float32))
    npix = PX.size
    out_r, out_i = dr.zeros(Float, npix), dr.zeros(Float, npix)
    k_ph = 2 * math.pi * f0 / E.C                     # phase per metre of path
    k_pos = df * E.NFFT / E.C                         # profile index per metre of path
    for s in range(0, len(pairs), BLOCK):
        pr = pairs[s:s + BLOCK]; nb = len(pr)
        T = np.ascontiguousarray(tx[pr[:, 1]], np.float32); R = np.ascontiguousarray(rx[pr[:, 0]], np.float32)
        idx = dr.arange(UInt32, nb * npix)
        k = idx // npix; p = idx - k * npix
        px, py = dr.gather(Float, pxn, p), dr.gather(Float, pyn, p)
        tax, tay = dr.gather(Float, Float(np.ascontiguousarray(T[:, 0])), k), dr.gather(Float, Float(np.ascontiguousarray(T[:, 1])), k)
        rax, ray = dr.gather(Float, Float(np.ascontiguousarray(R[:, 0])), k), dr.gather(Float, Float(np.ascontiguousarray(R[:, 1])), k)
        dzr = dr.gather(Float, Float(np.ascontiguousarray(R[:, 2] - T[:, 2])), k)     # receivers sit 15 cm lower
        et, gt = _leg(tax, tay, px, py, comp, z, E)
        er, gr = _leg(rax, ray, px, py, comp, z, E)
        L = (dr.sqrt((px - tax) ** 2 + (py - tay) ** 2)
             + dr.sqrt((px - rax) ** 2 + (py - ray) ** 2 + dzr ** 2) + et + er)
        pos = L * k_pos
        i0f = dr.clip(dr.floor(pos), 0.0, E.NFFT - 2.0)
        w = pos - dr.floor(pos)
        gi = k * E.NFFT + UInt32(i0f)
        blk = g[s:s + nb]
        gre, gim = Float(blk.real.ravel()), Float(blk.imag.ravel())
        vr = dr.gather(Float, gre, gi) * (1 - w) + dr.gather(Float, gre, gi + 1) * w
        vi = dr.gather(Float, gim, gi) * (1 - w) + dr.gather(Float, gim, gi + 1) * w
        ph = L * k_ph
        ph = ph - (2 * math.pi) * dr.round(ph * (1 / (2 * math.pi)))   # fast GPU cos is only accurate near 0
        c, sn = dr.cos(ph), dr.sin(ph)
        amp = dr.exp((gt + gr) * (math.log(10) / 20))
        dr.scatter_reduce(dr.ReduceOp.Add, out_r, (vr * c - vi * sn) * amp, p)
        dr.scatter_reduce(dr.ReduceOp.Add, out_i, (vr * sn + vi * c) * amp, p)
        dr.eval(out_r, out_i)
    return (out_r.numpy().astype(np.float64) + 1j * out_i.numpy()).reshape(len(E.XC), len(E.YC))
