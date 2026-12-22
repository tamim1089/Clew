"""Damp walls: does weighting the band by the loss of the outer wall lift the echoes behind it? Simulated. Runs damp_raw_level.py with another window in oneside.profiles.
WT=hann (as now), loss (weight = the amplitude that comes through the outer wall and back, the best weight against noise), hannloss (both), flat (no window). The loss curve is the one the scan was made with, so this is the best case; on site it would be measured on the outer wall.
The scans hold damp as extra loss with the slope of dry block, NOT the steeper loss of water. Usage: WT=loss OUT=<folder> python damp_weight.py <villa> <map> ..."""
import os, sys, numpy as np
v = sys.argv[1]; os.environ.update(VILLA=v, HARD="1", WALK_Y="-1.8")
import oneside as O, villa as V
WT = os.environ.get("WT", "hann")


def weight(f):
    I = V.HARD_INFO; a = 10 ** (-2 * (I["block_db"] + I["damp_db"]) * (f / 3.2e9) ** V.HB_D / 20); h = np.hanning(len(f)); return dict(hann=h, loss=a / a.max(), hannloss=h * a / a.max(), flat=np.ones(len(f)))[WT]


def profiles(H, freqs):
    nf = len(freqs); nfft = 1 << int(np.ceil(np.log2(nf * O.OS))); P = np.fft.ifft(H * weight(np.asarray(freqs, float))[None, :], n=nfft, axis=1).astype(np.complex64); dL = O.C0 / (nfft * (freqs[1] - freqs[0])); g = int(O.GATE_M / dL); P[:, :g] = 0; P[:, -g:] = 0
    return P, dL


O.profiles = profiles; p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "damp_raw_level.py"); exec(compile(open(p).read(), p, "exec"))
